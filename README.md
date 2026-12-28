# 轻剪 · 视频下载与剪辑

想从一段长视频里截出十几秒，或者把几段视频接成一条？把电脑里的视频拖进轻剪，或粘贴 B 站、抖音的分享文字，就可以开始剪辑。导出时会另存一份，原视频照常保留。

## 下载轻剪

当前公开试用版为 [1.2.0-beta.4](https://github.com/AAAZgm/ProjForHaoChen/releases/tag/v1.2.0-beta.4)。按电脑型号选一行下载，**完整解压**后打开 `BiliVideoTool` 文件夹。无需另装 Python 或 FFmpeg。

| 你的电脑 | 下载 | 解压后怎么启动 |
| --- | --- | --- |
| Windows 10 / 11，x64 | [Windows 版 · ZIP](https://github.com/AAAZgm/ProjForHaoChen/releases/download/v1.2.0-beta.4/bili-video-tool-1.2.0-beta.4-windows-x64.zip) | 双击 `BiliVideoTool.exe` |
| macOS 15 或更新，Apple 芯片（M 系列） | [Mac 版 · Apple 芯片](https://github.com/AAAZgm/ProjForHaoChen/releases/download/v1.2.0-beta.4/bili-video-tool-1.2.0-beta.4-macos-arm64.tar.gz) | 双击 `Start.command` |
| macOS 15 或更新，Intel 处理器 | [Mac 版 · Intel](https://github.com/AAAZgm/ProjForHaoChen/releases/download/v1.2.0-beta.4/bili-video-tool-1.2.0-beta.4-macos-x64.tar.gz) | 双击 `Start.command` |
| Linux x64，按 Ubuntu 22.04（glibc 2.35）构建 | [Linux 版 · tar.gz](https://github.com/AAAZgm/ProjForHaoChen/releases/download/v1.2.0-beta.4/bili-video-tool-1.2.0-beta.4-linux-x64.tar.gz) | 在文件夹里打开终端，运行 `./start.sh` |

Mac 用户可在苹果菜单的“关于本机”里查看芯片和系统版本。Mac 版尚未经过 Apple 公证。遇到首次启动提示、找不到窗口或想核对文件完整性，请看[便携版使用指南](docs/PORTABLE_README.md)。

## 第一次用，先剪出 15 秒

1. 打开“剪辑工作台”，把一段超过 25 秒的视频拖到“本地视频”。如果视频在网上，选“视频链接”，粘贴分享文字，点“下载并载入”。
2. 在“起点（秒）”填 `10`，在“终点（秒）”填 `25`，点“应用起止时间”。
3. 进入“导出成品”，选“通用 MP4”，确认保存文件夹，点“开始导出”。
4. 导出完成后点“打开所在文件夹”。按原速播放，新视频就是原片第 10 秒到第 25 秒的内容。

本地剪辑和导出可以离线完成。下载在线视频时，请确保你有权下载和使用该作品。

## 还有哪些用法？

- **从抖音下载一条视频**　整段分享文案、短链接和作品页都能识别。文案和同一条短链接一起粘贴，只会下载一次。部分公开视频需要电脑上有 Edge、Chrome 或 Chromium。已在 Windows 和 Ubuntu 24.04 上实测抖音下载，macOS 上还没做这项联网测试。
- **从 B 站挑几集下载**　如果同一投稿里有多个分集（多 P），到“批量与拼接”选择需要的几集。只想要其中一集，也可以直接粘贴带分集编号的链接。
- **去掉中间一段**　在这段的开头和结尾各分割一次，删除中间的片段。剩下的片段会按列表顺序导出。也可以单独消音、调速、裁剪画面或做成 GIF 动图。
- **只留声音**　在“导出成品”里选“仅音频”，可保存为 MP3、M4A 或 WAV，导出后可以直接试听。想要完整音轨，导入视频后直接导出即可。剪过的视频会保留片段顺序、截取、倍速和消音。
- **批量导出与拼接**　在“批量与拼接”里排好素材顺序，可以分别导出，也可以合成一个视频或音频文件。
- **下次接着剪**　把当前剪辑加入批量列表，保存为 `.qjproj` 编辑方案。方案里包含原素材，换电脑也能继续编辑。分享前请留意文件大小和素材隐私。

## 按需查阅

| 你想了解什么 | 从这里看 |
| --- | --- |
| 怎么框选画面、找回成品或解决下载失败 | [使用指南](docs/PORTABLE_README.md) |
| 最近加了哪些功能、修了哪些问题 | [版本记录](CHANGELOG.md) · [全部发行版](https://github.com/AAAZgm/ProjForHaoChen/releases) |
| 查看仅音频导出截图、四个包的测试结果和校验值 | [1.2.0-beta.4 验证记录](docs/BETA4_VALIDATION.md) |
| 哪些系统已经试过，接下来做什么 | [项目进度和计划](PROJECT_PLAN.md) · [试用记录](docs/USER_TRIALS.md) |
| 如何从源码启动、测试和打包 | [开发指南](src/README.md) · [发布步骤](docs/RELEASING.md) |

轻剪源码采用 [MIT 许可证](LICENSE)。随包提供的第三方软件各有自己的许可，详情见包内的 `THIRD_PARTY_NOTICES.txt`。
