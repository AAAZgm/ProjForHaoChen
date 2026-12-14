# 怎样打包和发布轻剪

这份说明给维护者使用。只想安装轻剪，请看[便携版使用指南](PORTABLE_README.md)。

一次完整的三系统发布需要 **4 个压缩包**。Windows 和 Linux 各 1 个，Mac 分 Apple 芯片和 Intel 两个版本。每个包再配 1 个校验文件和 1 份验证报告，合计 12 个附件。

## 1. 准备版本

- 在 `src/modules/runtime.py` 更新版本号。同步检查[首页](../README.md)的四个下载地址、[版本记录](../CHANGELOG.md)和[随包指南](PORTABLE_README.md)。
- 按[开发指南](../src/README.md)准备环境，用 `src/requirements-build.txt` 安装打包依赖。在目标系统上运行 `python scripts/build_portable.py`。Windows、Linux、两种 Mac 各自在对应系统和处理器上构建。
- Windows 通过 [Gyan 的 8.1.2 存档](https://github.com/GyanD/codexffmpeg/releases/tag/8.1.2)取得 ffprobe。Linux 和 Mac 从 FFmpeg 源码编译。构建脚本会验证文件的 SHA256，只有校验通过的缓存才能复用。下载失败时先检查来源和版本，保留校验步骤。

也可以在 GitHub 的 **Actions** 页面手动选择工作流和分支，点 **Run workflow**。两个工作流都能手动启动。

| 工作流 | 自动启动条件 | 产物 |
| --- | --- | --- |
| [Windows](../.github/workflows/build-exe.yml) | 推送到 `main`、推送 `v` 开头的标签，或发起和更新拉取请求 | x64 ZIP |
| [Linux 和 macOS](../.github/workflows/build-posix.yml) | 推送到 `stage-e/platform-packages` | Linux x64、Mac arm64 和 Mac x64 的 tar.gz |

## 2. 检查每个包

构建脚本先跑测试，再打包、重新解压并启动程序，检查能否完成一次本地处理。通过后，在 `dist/` 取出同一版本、同一平台的三份文件。

| 文件 | 核对什么 |
| --- | --- |
| `.zip` 或 `.tar.gz` | 文件名中的版本、系统、架构是否正确。不要发布 `build/` 中的 `.candidate` 临时包。 |
| `.sha256` | 对压缩包重新计算 SHA256，与文件中的值逐字比对。命令见[使用指南](PORTABLE_README.md)。 |
| `-verification.json` | 核对测试结果、文件名、字节数、校验值和构建环境。在 Actions 上构建时，还要核对源码提交编号。 |

从 Actions 下载的附件可能还有一层外包装。取出里面的三份文件，保持原压缩包不变，尤其要保留 Linux 和 Mac 包内的执行权限与符号链接。

## 3. 在桌面上试用

自动测试能确认程序可以启动和处理素材。界面能否正常打开、用户能否找到成品，还要在对应系统的普通账户里试一遍。

1. 用准备发布的压缩包，在没有预装开发环境的电脑上完整解压。Windows 还要在未安装 Python 和 FFmpeg 的环境验证。只清空本机 PATH 无法复现这个环境。
2. 断网后导入本地素材，剪一段、预览、导出，打开成品所在文件夹。再检查中文路径、取消任务和退出程序。
3. 联网测试 B 站完整链接、短链、分享文字及指定分集的链接。抖音用同一作品的分享文案和短链一起提交，确认只下载一次。更新 yt-dlp 后重新测试真实网站，本地模拟下载只能验证程序流程。
4. 把实测系统、处理器、版本、文件校验值、遇到的问题和未测试的功能写进[试用记录](USER_TRIALS.md)或对应版本报告。修复影响使用的问题后，重新验证受影响的包。试用人数沿用既有约定，不设固定门槛。

## 4. 发布到 GitHub

Actions 只保存构建附件。确认检查结果后，由维护者为选定的提交创建版本标签和 Release。试用版勾选 **Pre-release**。发布正式版时去掉测试版本后缀，重新打包并完成验证。

发布说明写清支持的系统、下载和启动步骤、改动、已知限制及许可入口，配上当前界面截图。上传前检查包里没有测试配置、日志、下载素材或用户文件。发布后从首页逐个核对下载链接。

应用里的“检查更新”只查正式发行版。仓库只有试用版时，请通过发布页查看新版本。

## 依赖和许可

- 项目源码使用 [MIT 许可证](../LICENSE)。分发时保留各依赖自己的许可、版本和对应源码获取方式。Python、Gradio、yt-dlp、Pillow 等的信息见包内 `THIRD_PARTY_NOTICES.txt` 和 `_internal` 中的元数据。
- FFmpeg 由 [imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg) 提供。Windows 当前使用 imageio-ffmpeg 0.6.0 中的 FFmpeg 7.1，具体构建和许可信息见包内记录的 `ffmpeg -L` 输出。
- Windows 的 ffprobe 8.1.2 来自 `ffmpeg-8.1.2-essentials_build.zip`，SHA256 为 `db580001caa24ac104c8cb856cd113a87b0a443f7bdf47d8c12b1d740584a2ec`。随包保留发布方的 GPL v3 文本、构建配置、源码提交链接和校验记录。各平台的 ffprobe 来源和最终文件校验值见 `_internal/vendor/ffprobe/source.json`。
