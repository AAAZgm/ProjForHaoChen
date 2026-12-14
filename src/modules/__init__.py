# ============================================================
# modules 包：轻剪的核心模块
#
# 模块结构（每个模块都可独立二次开发）：
#   ffmpeg_util.py  - ffmpeg 二进制定位、命令执行、时长/进度读取
#   downloader.py   - 从 B 站或抖音分享文字中识别链接并下载视频
#   douyin.py       - 读取抖音官方播放器提供的视频信息
#   segmenter.py    - 片段时间轴模型（起点/终点 + 处理参数）
#   editor.py       - 给片段消音、调速、裁剪画面或淡化水印
#   audio_export.py - 把声音单独保存成音频文件
#   exporter.py     - 片段拼接 + 导出 mp4 / gif
#   pipeline.py     - 处理管线编排（串联以上所有模块）
#
# 二次开发提示：这些模块不依赖网页界面，可直接在 Python 中调用，
# 例如：
#   from modules.pipeline import VideoPipeline
#   pipe = VideoPipeline()
#   pipe.process("input.mp4", segments=[...], out_format="mp4")
# ============================================================
