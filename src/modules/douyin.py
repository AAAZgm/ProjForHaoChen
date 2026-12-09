"""Resolve Douyin shares and read the video displayed by its public embed player."""
from html.parser import HTMLParser
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import urljoin, urlsplit
from urllib.request import build_opener, HTTPRedirectHandler, Request

from . import desktop, tasks


_HOSTS = {"v.douyin.com", "www.douyin.com", "douyin.com", "www.iesdouyin.com", "iesdouyin.com"}


def _official_url(url):
    parts = urlsplit(url)
    return (parts.scheme in ("http", "https") and parts.netloc.lower() in _HOSTS)


class _ShareRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not _official_url(newurl):
            raise ValueError("抖音短链跳转到了无法识别的站点，请复制作品页链接")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def video_id(url):
    """Return None for other sites, and accept only single-video Douyin shares."""
    parts = urlsplit(url)
    host = parts.hostname or ""
    if not any(host == base or host.endswith("." + base) for base in ("douyin.com", "iesdouyin.com")):
        return None
    if not _official_url(url):
        raise ValueError("请粘贴抖音单条视频的作品链接或分享短链")
    if host == "v.douyin.com":
        if not re.fullmatch(r"/[\w-]+/?", parts.path, flags=re.ASCII):
            raise ValueError("抖音短链不完整，请重新复制分享链接")
        with build_opener(_ShareRedirect()).open(Request(url), timeout=20) as response:
            parts = urlsplit(response.geturl())
    match = re.fullmatch(r"/(?:share/)?video/([0-9]+)/?", parts.path)
    if not match:
        raise ValueError("未识别到抖音视频，请使用单条作品的分享链接")
    return match[1]


def _browser():
    if os.name == "nt":
        from .app_window import browser_executable
        return browser_executable(prefer_chrome=True)
    if sys.platform == "darwin":
        for root in (Path("/Applications"), Path.home() / "Applications"):
            for name in ("Google Chrome", "Microsoft Edge", "Chromium"):
                binary = root / f"{name}.app" / "Contents" / "MacOS" / name
                if binary.is_file():
                    return str(binary)
    for name in ("google-chrome", "chromium", "chromium-browser", "microsoft-edge"):
        binary = shutil.which(name)
        if binary:
            return binary
    return None


class _PlayerPage(HTMLParser):
    def __init__(self):
        super().__init__()
        self.sources = set()
        self.title = ""
        self.author = ""
        self._field = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "video" and attrs.get("src"):
            self.sources.add(attrs["src"])
        if tag == "div":
            classes = (attrs.get("class") or "").split()
            if "video-desc" in classes and not self.title:
                self._field = "title"
            elif "video-title" in classes and not self.author:
                self._field = "author"

    def handle_endtag(self, tag):
        if tag == "div":
            self._field = None

    def handle_data(self, data):
        if self._field:
            setattr(self, self._field, getattr(self, self._field) + data)


def player_info(item_id, directory=None):
    browser = _browser()
    if not browser:
        raise ValueError("此作品需要用官方播放器读取，请安装 Chrome、Edge 或 Chromium 后重试，或从抖音保存视频后导入")
    player = f"https://open.douyin.com/player/video?vid={item_id}&autoplay=0"
    # The user's normal browser profile is never opened. Keep this profile inside
    # the worker directory so cancelling the worker also cleans up its files.
    with tempfile.TemporaryDirectory(prefix="player_", dir=directory, ignore_cleanup_errors=True) as profile, tempfile.TemporaryFile() as output:
        command = [browser, "--headless", "--no-first-run", "--no-default-browser-check",
                   "--disable-extensions", "--disable-sync", "--disable-background-mode",
                   f"--user-data-dir={profile}", "--dump-dom", "--timeout=22000",
                   "--virtual-time-budget=12000", player]
        process = subprocess.Popen(command, stdout=output, stderr=subprocess.DEVNULL,
                                   env=desktop.system_environment(),
                                   creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
        try:
            process.wait(timeout=45)
        except subprocess.TimeoutExpired:
            tasks.stop_process(process, tree=True)
            raise ValueError("抖音官方播放器加载超时，请检查网络后重试") from None
        output.seek(0)
        page = _PlayerPage()
        page.feed(output.read(4 * 1024 * 1024).decode("utf-8", "replace"))
        page.close()
    sources = {urljoin(player, link) for link in page.sources
               if link.startswith(("//", "https://"))}
    if len(sources) != 1:
        raise ValueError("抖音官方播放器未提供这条作品的视频，请确认作品可公开播放，或从抖音保存后导入")
    return dict(id=item_id, title=page.title.strip()[:100] or f"抖音视频 {item_id}",
                uploader=page.author.strip().lstrip("@"), url=sources.pop(), ext="mp4",
                extractor="Douyin", extractor_key="Douyin", webpage_url=player,
                http_headers={"Referer": player})
