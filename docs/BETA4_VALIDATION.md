# 轻剪 1.2.0-beta.4 导出音频验证记录

2026 年 12 月 28 日，使用同一份[源码提交](https://github.com/AAAZgm/ProjForHaoChen/commit/28d1c7ef42157251edfb151970ae9b2c7cc873d6)构建四个便携包。[Windows 构建](https://github.com/AAAZgm/ProjForHaoChen/actions/runs/52304230408)和 [Linux、macOS 构建](https://github.com/AAAZgm/ProjForHaoChen/actions/runs/52304228695)都在对应系统上运行测试、打包、重新解压并启动应用。Intel Mac 首次排队未分配到机器，单独重试后通过。

## 导出结果

- 四个包均通过本地接口导入样片、分割、调整顺序、消音和变速，再用“仅音频”分别导出 MP3、M4A 和 WAV。每份成品都只有一条音轨，编码依次为 MP3、AAC 和 16 位 PCM。所有文件都能完整解码。
- 在 Windows 上额外解压发布用的 ZIP，用 Edge 自动操作页面，导入一段 8 秒的测试视频。三种格式均能导出，试听控件显示 8 秒。静音播放时进度正常前进，未人工听音。
- 此前在 Ubuntu 24.04.5 x64 上用源码版验证了 128、192 和 320 kbps 的 MP3、原始 AAC 音轨提取、无音轨提示、消音与倍速。这个测试使用本地样片。
- 本轮没有在各系统逐台人工试用，也没有重新测试网站联网下载。Mac 版本未经过 Apple 公证。Mac 上的抖音联网下载仍待验证。

## 如何核对下载

从[预发布页](https://github.com/AAAZgm/ProjForHaoChen/releases/tag/v1.2.0-beta.4)下载对应压缩包，按[使用指南](PORTABLE_README.md)计算 SHA256。下表数值来自下载后的独立复核。各平台的 `-verification.json` 文件中，`http.editor.audio_only` 记录了三种格式的实际编码。

| 系统 | 字节数 | SHA256 |
| --- | ---: | --- |
| Windows x64 | 165,504,569 | `e7338f215f8bb82fe68df2963360dce25b9caebca8abef757d1738e8d3ea17ba` |
| Linux x64 | 152,107,777 | `128fa7c62c57aa983c2d8ccdebfc1137390c3b88d3982015e6aeef4005fe93b9` |
| Mac Apple 芯片 | 112,285,636 | `04a82f8ceee1e514fc3fd45d31f6d7c154d58f423d0b86b616e38dc3c3b8ec5d` |
| Mac Intel | 120,451,341 | `b02be661aefdb7359db5daef7c46dbd7012167af6e76d72231eca9cc91f65bda` |

## Windows 便携版导出界面

<img src="beta4-audio.png" width="500" alt="在导出成品中选择仅音频、MP3 和自动音质">
