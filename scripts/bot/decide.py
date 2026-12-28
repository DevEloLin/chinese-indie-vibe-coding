"""把规则检查结果和 AI 结论合成最终决定：accept / needs_info / reject / manual。"""
from dataclasses import dataclass
from typing import Optional, Tuple

from .judge import Verdict

# 这些排除类型一旦高置信度命中，就直接回复并关闭；其余情况转人工。
# dev_tool 不在其中：「是不是开发者工具」边界模糊，一律转人工逐个判断。
HARD_EXCLUDED = ("tutorial", "course", "resource_list", "library_framework", "template", "api_only",
                 "content_site")


@dataclass(frozen=True)
class RuleResult:
    missing: Tuple[str, ...]
    link_ok: bool
    duplicate_of: Optional[str]
    sensitive_hint: bool


@dataclass(frozen=True)
class Decision:
    kind: str  # accept | needs_info | reject | manual | retry
    codes: Tuple[str, ...]


def _decide_excluded(verdict: Verdict) -> Optional[Decision]:
    if verdict.excluded_type == "none":
        return None
    if verdict.confidence == "high" and verdict.excluded_type in HARD_EXCLUDED:
        return Decision("reject", (f"excluded:{verdict.excluded_type}",))
    return Decision("manual", ())


def decide(rules: RuleResult, verdict: Optional[Verdict]) -> Decision:
    if rules.missing:
        return Decision("needs_info", tuple(rules.missing))
    if not rules.link_ok:
        return Decision("needs_info", ("link_unreachable",))
    if rules.duplicate_of:
        return Decision("reject", ("duplicate",))
    if rules.sensitive_hint:
        return Decision("manual", ())
    if verdict is None:
        return Decision("retry", ())  # AI 暂不可用：不评论、不打标签，明天再试
    if verdict.sensitive != "none":
        return Decision("manual", ())
    excluded = _decide_excluded(verdict)
    if excluded:
        return excluded
    if verdict.is_product == "no" and verdict.confidence == "high":
        return Decision("reject", ("not_a_product",))
    if verdict.chinese_audience == "no" and verdict.confidence == "high":
        return Decision("reject", ("not_chinese",))
    needs = []
    if verdict.is_product != "yes":
        needs.append("product_unclear")
    if verdict.chinese_audience != "yes":
        needs.append("no_chinese_audience")
    if needs:
        return Decision("needs_info", tuple(needs))
    if verdict.confidence != "high":
        return Decision("manual", ())
    return Decision("accept", ())
