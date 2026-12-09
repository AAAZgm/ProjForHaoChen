"""Douyin share input, site resolution and public-player download regressions."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys
import tempfile
import threading
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import yt_dlp
import ui
from modules import douyin, download_job, ffmpeg_util
from modules.downloader import BiliDownloader
from modules.links import extract_url
from modules.workspace import Workspace


SHORT = "https://v.douyin.com/kiNiCsai_uY/"
SHARE = f"0.74 复制打开抖音，看看【林奕邶的作品】那个什么事都要问AI的朋友   {SHORT} DhO:/ :6pm J@i.Cu 09/17"
ITEM = "7697621203423275387"
PAGE = f"https://www.douyin.com/video/{ITEM}"


class DouyinTests(unittest.TestCase):
    def test_clipboard_forms(self):
        for value in (SHARE, SHORT + "，", SHARE + "\n" + SHORT,
                      f"{SHARE}\n[{SHORT}，]({SHORT}，)", SHARE.replace("https:", r"https\:")):
            with self.subTest(value=value):
                self.assertEqual(extract_url(value), SHORT)

    def test_one_download_and_import_per_submission(self):
        project = Workspace()
        with tempfile.TemporaryDirectory() as folder, \
                patch.object(ui.settings, "load", return_value={"download_dir": folder}), \
                patch.object(ui.download_job, "download", return_value=str(Path(folder) / "video.mp4")) as fetch, \
                patch.object(ui, "import_video") as load:
            for count in (1, 2):
                ui.download_video(SHARE + "\n" + SHORT, "最高可用", project)
                self.assertEqual((fetch.call_count, load.call_count), (count, count))
                self.assertEqual(fetch.call_args.args[0], SHORT)
            status = ui.download_video(SHORT + "\nhttps://v.douyin.com/other/", "最高可用", project)
            self.assertIn("多个不同链接", status[7])
            self.assertEqual((fetch.call_count, load.call_count), (2, 2))

    def test_short_redirect_and_single_video_scope(self):
        with patch.object(douyin, "build_opener") as opener:
            response = opener.return_value.open.return_value.__enter__.return_value
            response.geturl.return_value = f"https://www.iesdouyin.com/share/video/{ITEM}/?from=share"
            self.assertEqual(douyin.video_id(SHORT), ITEM)
            self.assertEqual(douyin.video_id(PAGE + "?from=share"), ITEM)
            opener.return_value.open.assert_called_once()
        self.assertIsNone(douyin.video_id("https://www.bilibili.com/video/BV0000000001?p=2"))
        for url in ("https://v.douyin.com/", "https://live.douyin.com/123", "https://www.douyin.com/user/123"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                douyin.video_id(url)
        with self.assertRaisesRegex(ValueError, "站点"):
            douyin._ShareRedirect().redirect_request(None, None, 302, "", {}, "https://other.example/video/123")
        with self.assertRaisesRegex(ValueError, "仅支持 B 站"):
            BiliDownloader().parts(PAGE)

    def test_player_html_and_browser_unavailable(self):
        page = douyin._PlayerPage()
        page.feed('<video src="//cdn.example/item?a=1&amp;b=2"></video>'
                  '<div class="video-title">@作者</div><div class="video-desc false">原片标题</div>')
        self.assertEqual(page.sources, {"//cdn.example/item?a=1&b=2"})
        self.assertEqual((page.title, page.author), ("原片标题", "@作者"))
        with patch.object(douyin, "_browser", return_value=None), self.assertRaisesRegex(ValueError, "Chrome"):
            douyin.player_info(ITEM)

    def test_fallback_download_preserves_original_and_honors_height(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "source.mp4"
            ffmpeg_util.run_ffmpeg(["-f", "lavfi", "-i", "testsrc2=size=120x160:rate=15",
                                    "-f", "lavfi", "-i", "sine=frequency=500", "-t", "0.5",
                                    "-c:v", "libx264", "-c:a", "aac", str(source)])
            handler = partial(SimpleHTTPRequestHandler, directory=temp)
            server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            self.addCleanup(thread.join)
            self.addCleanup(server.server_close)
            self.addCleanup(server.shutdown)
            player = dict(url=f"http://127.0.0.1:{server.server_port}/source.mp4", ext="mp4",
                          title="分享视频", id=ITEM, extractor="Douyin", extractor_key="Douyin")
            with patch.object(yt_dlp.YoutubeDL, "extract_info", side_effect=yt_dlp.utils.DownloadError("Fresh cookies are needed")), \
                    patch.object(douyin, "player_info", side_effect=lambda *_: player.copy()):
                downloader = BiliDownloader()
                full = downloader.download(PAGE, str(root / "saved"), max_height=0)
                small = downloader.download(PAGE, str(root / "saved"), max_height=80)
            self.assertEqual(Path(full).read_bytes(), source.read_bytes())
            info = ffmpeg_util.get_video_info(small)
            self.assertEqual((info["width"], info["height"], info["has_audio"]), (60, 80, True))
            self.assertEqual(len(list((root / "saved").iterdir())), 2)

    def test_unavailable_work_does_not_open_player(self):
        engine = Mock()
        engine.extract_info.side_effect = yt_dlp.utils.DownloadError("Video unavailable")
        with patch.object(douyin, "player_info") as player, self.assertRaises(yt_dlp.utils.DownloadError):
            BiliDownloader()._extract(engine, PAGE, True)
        player.assert_not_called()

    def test_transient_profile_lock_preserves_cancellation(self):
        locked = PermissionError("browser profile still open")
        locked.winerror = 32
        remove = download_job.shutil.rmtree
        attempts = []
        def release_after_first_attempt(path):
            attempts.append(path)
            if len(attempts) == 1:
                raise locked
            return remove(path)
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(download_job.shutil, "rmtree", side_effect=release_after_first_attempt), \
                    self.assertRaises(download_job.tasks.Cancelled), download_job._work_directory(directory):
                raise download_job.tasks.Cancelled("已取消")
            self.assertEqual(len(attempts), 2)
            self.assertEqual(list(Path(directory).iterdir()), [])
