"""评论模板：只由固定文案和枚举码拼成，不使用模型生成的任何文字。"""
import hashlib
import re
from typing import Optional, Tuple

MARKER_PREFIX = "<!-- bot:v1 hash="
MARKER_RE = re.compile(r"<!-- bot:v1 hash=([0-9a-f]{12}) -->")
CONTRIBUTING = "https://github.com/DevEloLin/chinese-indie-vibe-coding/blob/main/CONTRIBUTING.md"
FORM = "https://github.com/DevEloLin/chinese-indie-vibe-coding/issues/new?template=submit-project.yml"

CRITERIA = f"""**本清单的收录标准**（须同时满足）
- ✅ **成品**：现在就能打开、能用（网站 / App / 小程序 / 桌面 / 插件），有可访问链接；仅有源码、等待名单、调研问卷不算
- ✅ **独立 / 个人开发者**作品（一个人或很小的团队），不是大公司或机构的官方产品
- ✅ 开发过程**大量借助 AI 编程**（Vibe Coding），请写明用了哪些工具
- ✅ 面向**中文圈**：中文是主要服务语言之一，有中文介绍或界面（简体、繁体都可）；只写「支持简体中文」不够
- ✅ **合规**：不涉及盗版、账号买卖 / 代充 / 共享、绕过平台限制、博彩、成人等
- ❌ 不收：教程、课程、个人网站 / 博客 / 日报等内容站、资源合集、纯代码库 / 框架 / 模板、纯 API / 主要面向开发者的开发者工具

详见 [投稿指南 · 入选标准]({CONTRIBUTING}#入选标准提交前自查)。"""

REASONS = {
    "form": f"投稿内容不是表单格式，请使用 [投稿表单]({FORM}) 重新提交",
    "name": "缺少「产品名」",
    "url": "缺少「产品链接」，或链接栏里没有可访问的网址",
    "desc": "缺少「一句话介绍」",
    "status": "缺少「当前状态」",
    "checks": "「投稿自查」没有全部勾选",
    "link_unreachable": "产品链接目前打不开，请确认链接可公开访问",
    "product_unclear": "看不出这是能直接使用的成品，请补充它具体能做什么、现在怎么用",
    "no_chinese_audience": "看不出主要服务中文用户，请补充中文界面或中文用户群的说明",
    "duplicate": "这个产品已经在清单里（或已有相同链接的投稿）",
    "not_a_product": "它不是能直接使用的成品",
    "excluded:tutorial": "教程不在收录范围内",
    "excluded:course": "课程不在收录范围内",
    "excluded:resource_list": "资源合集不在收录范围内",
    "excluded:library_framework": "纯代码库 / 框架不在收录范围内",
    "excluded:template": "模板不在收录范围内，本清单收录可直接使用的成品",
    "excluded:api_only": "纯 API / 开发者工具不在收录范围内",
    "excluded:content_site": "个人网站 / 博客 / 日报等内容站不在收录范围内，本清单收录可直接使用的产品",
    "not_chinese": "产品主要面向非中文用户，本清单收录面向中文圈的作品",
}
INTRO = {
    "needs_info": "你好，感谢投稿！目前**暂未收录**，还缺少下面这些信息：",
    "reject": "你好，感谢投稿！这次**暂不收录**，原因：",
    "manual": "你好，感谢投稿！你的作品已进入人工复核，维护者会尽快查看，无需重复提交。",
    "accept": "你好，感谢投稿！你的作品已通过审核，并已收录到 README 的作品清单 🎉，本 Issue 即将自动关闭。如需修改介绍或链接，直接留言即可。",
}
OUTRO = {
    "needs_info": "补充后直接在本 Issue 下留言，或编辑投稿正文，机器人会自动重新评估。",
    "reject": "感谢你的分享，也欢迎之后带着其他作品再来投稿 🙌",
}
FALLBACK_REASON = "信息不完整，请对照下面的标准补充"


def body_hash(body: str) -> str:
    return hashlib.sha1((body or "").encode("utf-8")).hexdigest()[:12]


def stored_hash(comment_body: str) -> Optional[str]:
    match = MARKER_RE.search(comment_body or "")
    return match.group(1) if match else None


def build_comment(kind: str, codes: Tuple[str, ...], issue_body: str) -> str:
    parts = [INTRO[kind]]
    if kind in ("needs_info", "reject"):
        reasons = [REASONS.get(code, FALLBACK_REASON) for code in codes] or [FALLBACK_REASON]
        parts.append("\n".join(f"- {reason}" for reason in reasons))
    if kind in OUTRO:
        parts.append(OUTRO[kind])
    if kind in ("needs_info", "reject"):
        parts.append(CRITERIA)
    parts.append(f"{MARKER_PREFIX}{body_hash(issue_body)} -->")
    return "\n\n".join(parts)
