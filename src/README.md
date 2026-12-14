# 从源码运行轻剪

想直接剪视频，可以照着[便携版指南](../docs/PORTABLE_README.md)下载和使用。准备改代码、跑测试或自己打包，请先取得完整仓库。下方命令都在**仓库根目录**执行，那里应当能看到 `src`、`scripts` 和 `tests` 三个文件夹。

## 第一次启动

推荐用 Python 3.12，最低要求为 3.10。请确保 Python 带有 `venv` 和 `pip`。首次安装需要联网，脚本会在 `src/.venv` 创建独立环境，按 `src/requirements.txt` 安装依赖。后续只需运行启动脚本。

### Windows

在 PowerShell 中逐行运行，也可以依次双击 `src` 目录里的两个批处理文件。

```powershell
.\src\install.bat
.\src\start.bat
```

安装脚本会下载并校验 Windows 版 ffprobe，轻剪用它读取视频的尺寸、时长和音轨信息。

### Linux 和 macOS

准备好 C 编译器和 `make`。Mac 需要 macOS 15 或更新版本，可使用 Xcode 命令行工具。Linux 桌面还需要默认浏览器和 `xdg-open`。

```bash
bash src/install.sh
bash src/start.sh
```

安装脚本会下载指定版本的 FFmpeg 源码，校验后编译 ffprobe。首次安装可能需要几分钟。各平台处理视频所用的 FFmpeg 由 `imageio-ffmpeg` 提供。

若安装中断，先按终端提示排查网络、编译工具或 Python 版本。如果虚拟环境已经损坏，关闭轻剪，把 `src/.venv` 改名备份，再运行安装脚本。

## 调试时如何保留自己的设置

用项目里的 Python 直接运行 `src/main.py` 就能传入启动参数。下面的示例把测试数据放到临时目录，启动后在浏览器里打开终端显示的本机地址。

Windows PowerShell

```powershell
$env:BILI_CONFIG_HOME = Join-Path $env:TEMP 'qj-test-config'
$env:BILI_VIDEO_HOME = Join-Path $env:TEMP 'qj-test-files'
.\src\.venv\Scripts\python.exe src\main.py --no-browser --port 7861
```

Linux 和 macOS

```bash
export BILI_CONFIG_HOME="$(mktemp -d)"
export BILI_VIDEO_HOME="$(mktemp -d)"
./src/.venv/bin/python src/main.py --no-browser --port 7861
```

- `BILI_CONFIG_HOME` 决定设置、日志和缓存的位置。两个实例如果共用同一配置目录，重复启动时会尝试打开已有页面。
- `BILI_VIDEO_HOME` 决定默认下载和成品目录的根路径。也可以用 `--data-dir` 设置本次启动的默认路径。先前保存的自定义目录仍优先使用。
- `--no-browser` 仅启动本机服务。若指定端口已被占用，以终端实际打印的地址为准。
- 将启动参数换成 `--self-test 自检结果` 可离线生成样片和自检报告。用 `--version` 查看版本，`--help` 查看全部参数。

这些环境变量会影响当前终端后续启动的程序。完成调试后可关闭终端，再从新终端启动日常使用的轻剪。

## 改完代码后怎么检查

先用项目环境跑测试。需要交付时，再到目标操作系统和对应处理器架构上运行构建脚本。

| 环境 | 运行测试 | 生成便携包 |
| --- | --- | --- |
| Windows PowerShell | `.\src\.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -v` | `.\src\build.bat` |
| Linux 和 macOS | `./src/.venv/bin/python -m unittest discover -s tests -v` | `bash src/build.sh` |

构建脚本会安装 `requirements-build.txt` 中的依赖，调用 [build_portable.py](../scripts/build_portable.py) 运行测试并用 PyInstaller 打包。随后解压成品，实际启动程序，检查导出、取消、重复启动、设置保存、批量拼接和重启后恢复方案等流程。

成功后在 `dist/` 里找 Windows 的 `.zip` 或 Linux、macOS 的 `.tar.gz`，同时核对 `.sha256` 校验文件和 `*-verification.json` 验证报告。发布前还需要检查桌面操作和联网功能，详见[发布指南](../docs/RELEASING.md)。

## 更新依赖

只在调整依赖时需要重新生成版本清单。运行时直接依赖写在 [requirements.in](requirements.in)，额外的打包工具写在 [requirements-build.in](requirements-build.in)。改好后用 uv 按以下顺序生成两份 `.txt`。第二份会读取第一份的结果。

```powershell
uv pip compile src\requirements.in --universal --python-version 3.10 -o src\requirements.txt
uv pip compile src\requirements-build.in --universal --python-version 3.10 -o src\requirements-build.txt
```

在 Bash 中把命令里的路径分隔符换成 `/`。ffprobe 的版本、下载来源和 SHA256 单独维护在 [prepare_ffprobe.py](../scripts/prepare_ffprobe.py)。更新后重新安装、测试和构建，确认各平台的便携包都能运行。

## 要改的功能在哪个文件

程序入口是 [main.py](main.py)，负责启动参数、实例管理、退出、自检和下载子进程入口。界面布局在 [ui_layout.py](ui_layout.py)，剪辑、框选、导出和设置的按钮操作在 [ui.py](ui.py)，批量页操作在 [studio_ui.py](studio_ui.py)。

下表中的文件都在 [modules](modules/) 目录。

| 想看哪部分 | 从这里读起 |
| --- | --- |
| 分享文字、抖音播放器、B 站分集与下载 | `links.py`、`douyin.py`、`downloader.py`、`download_job.py` |
| 片段顺序、分割、撤销与高级参数表 | `workspace.py`、`segmenter.py`、`table.py` |
| 批量列表、拼接、音频与编辑方案 | `studio.py`、`audio_export.py`、`project_file.py` |
| 画面处理、导出与媒体信息 | `pipeline.py`、`editor.py`、`exporter.py`、`ffmpeg_util.py` |
| 显卡探测与 Windows 进程调度 | `encoding.py`、`process_performance.py` |
| 任务排队、取消与退出 | `tasks.py`、`lifecycle.py`、`web_runtime.py` |
| 系统版本、浏览器窗口与文件管理器 | `platform_support.py`、`app_window.py`、`desktop.py` |
| 数据目录、偏好与文件清理 | `runtime.py`、`settings.py`、`storage.py` |
| 诊断、离线自检与正式版检查 | `diagnostics.py`、`selfcheck.py`、`updates.py` |
