"""Extract a video URL from shared text without losing query parameters."""
import re


_URL = re.compile(r'''https?://[^\s<>"'，。；、！？（）【】〔〕\u4e00-\u9fff]+''', re.I)

def extract_url(text) -> str:
    """从一段文字中提取 http(s) 开头的链接。

    适用场景：别人发的分享是"标题 + 链接"混合的文字，例如：
      【你看这个古振兴他饿不饿-哔哩哔哩】 https://b23.tv/7hLWYrn
    会提取出：https://b23.tv/7hLWYrn

    截断规则：从 http 开始，到第一个空白字符 / 中文 / 中文标点为止；
    如果文字里没有 http，则原样返回（可能用户只粘贴了链接）。
    """
    if not text:
        return ""
    text = str(text).strip()
    # 保留 ?p=、&、# 等 URL 字符，仅截断分享文字及包围链接的标点。
    # Markdown 剪贴板可能同时带有链接显示文本和目标地址。
    text = re.sub(r'\]\((?=https?://)', ' ', text, flags=re.I)
    text = re.sub(r'(https?)\\://', r'\1://', text, flags=re.I)
    urls = {match.group().rstrip(".,;!?)]}") for match in _URL.finditer(text)}
    if len(urls) > 1:
        raise ValueError("检测到多个不同链接，请每次粘贴一条视频的分享内容")
    return next(iter(urls), text)


