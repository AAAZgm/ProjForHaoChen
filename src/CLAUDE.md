# 轻剪代码维护指南

这份说明供在仓库中维护代码的开发者和 Claude Code 使用。用户操作请看[便携版指南](../docs/PORTABLE_README.md)。

## 先了解程序如何工作

轻剪可以导入本地视频，也可以下载 B 站和抖音视频。用户在 Gradio 页面上安排片段顺序、消音、调速、裁剪画面或淡化水印，再导出视频、动图或音频。核心处理代码放在 `modules/` 中，可以单独调用。修改界面时，注意保留已有回调的参数和返回值。

## 启动、测试和打包

先按[源码运行说明](README.md)创建并启用 `src/.venv`。在仓库根目录按需运行下列命令。第一次安装也可以直接用 `src/install.bat` 或 `bash src/install.sh`，后续用 `src/start.bat` 或 `bash src/start.sh` 启动。

```bash
# 手动安装运行依赖并准备 ffprobe
python -m pip install -r src/requirements.txt
python scripts/prepare_ffprobe.py

# 启动轻剪
python -X utf8 src/main.py

# 运行离线测试
python -m unittest discover -s tests -v

# 安装打包依赖，构建并验证便携包
python -m pip install -r src/requirements-build.txt
python scripts/build_portable.py
```

- 打包配置在 `src/bili_video_tool.spec`；`.github/workflows/build-exe.yml` 提供 Windows 构建，`build-posix.yml` 提供 macOS arm64/x64、Linux x64 原生构建。Windows 输出 ZIP，POSIX 输出保留执行权限和符号链接的 tar.gz，均位于根目录 `dist/`；不得在 Windows 上交叉打包冒充原生包。
- 使用标准库 unittest。测试覆盖输入、UI 回调与真实 FFmpeg 生成/处理的素材；打包后还需验证解压产物的本地服务、上传、处理、下载。
- 运行和构建依赖分别锁定在 `requirements.txt`、`requirements-build.txt`；升级直接依赖时从 `.in` 重新解析并验证。
- ffmpeg 通过 `imageio-ffmpeg` 自带二进制,用户无需安装。
- ffprobe 8.1.2 通过 `scripts/prepare_ffprobe.py` 固定来源并校验 SHA256；Windows 取固定预编译包，macOS/Linux 从官方源码本机构建，不依赖用户安装的 ffprobe。随包放在 `_internal/vendor/ffprobe`，媒体信息只解析 JSON。

## 架构与数据流

### 分层

- **`main.py`** —— 命令行、便携包自检和下载子进程入口；保留早期回调兼容接口。
- **`modules/platform_support.py`** —— 最低 macOS 15.0 的启动检查；必须在 Gradio/orjson 等第三方依赖导入前执行，仅使用标准库。`Start.command` 在冻结程序启动前另有系统版本检查，不提供绕过开关。
- **`ui.py`** —— 导入、编辑、导出回调；每个页面使用独立的 `gr.State(Workspace)`，高级表格保留固定 14 列。
- **`ui_layout.py`** —— 工作台、导出、批量与拼接、设置四页布局及 CSS；不要用 Gradio 自身的 `panel` 等状态类名作为自定义样式类。
- **`studio_ui.py` / `modules/studio.py`** —— 每页面 `Studio` 列表，所有素材均为 Workspace 深拷贝；批量失败继续、取消保留成功文件，相同参数续做跳过已完成项。长任务进入 `tasks.task(studio.id)`，禁止在该上下文内 yield（Gradio 会跨线程恢复生成器）。
- **`modules/project_file.py`** —— `.qjproj` 存储严格清单与带校验值的原素材；恢复到独立缓存，全部验证通过后替换列表。不得按归档任意路径解压，不保存机器专属目录或登录凭据。
- **`modules/audio_export.py`** —— 独立音频管线，保留片段顺序、截取、变速、静音；标准化 PCM 中间音轨后编码为 M4A/MP3/WAV，不渲染视频。
- **`modules/workspace.py`** —— 会话素材、片段选择、分割/重排、效果及最多 50 步撤销/重做；不会修改其他会话。
- **`modules/tasks.py`** —— 每会话取消令牌、单个重型任务执行槽及子进程终止。所有长任务须进入 `tasks.task()`；取消按钮通过非排队回调设置令牌。
- **`modules/download_job.py`** —— 下载在独立子进程中运行，取消时连同合并进程结束，独立临时目录自动清理。
- **`modules/pipeline.py`** —— 处理入口 `VideoPipeline.process()` / `process_many()`:清洗校验片段 → 计算统一分辨率 `_common_size()` → 逐段 `editor.render_segment()` 渲染中间文件 → `exporter` 拼接导出 → 清理临时文件。多文件合并逐源探测解码方式，保持整任务编码一致；显卡失败时重渲染全部来源。
- **`modules/segmenter.py`** —— `Segment` dataclass(数据模型)+ 校验/清洗工具函数。
- **`modules/editor.py`** —— 单段渲染,用 `build_filter_chain()` 生成 ffmpeg 滤镜串。
- **`modules/encoding.py`** —— 实际试编码检测 NVENC，UI 默认 auto，编程调用默认 cpu；显卡失败由管线全任务回退，取消不重试。
- **AV1 解码**：仅 NVENC 配合未旋转 8 位 yuv420p AV1 尝试 av1_cuvid。失败先整任务回退软件解码，若仍有 NVENC 错误再整任务回退 CPU 编码；不得把取消当作回退原因。
- **`modules/web_runtime.py`** —— 在实际服务循环安装窄范围异常处理器；仅完成 Windows Proactor 关闭连接时 WinError 10054 遗漏的清理，保留其他异常。
- **`modules/exporter.py`** —— `concat_videos()` 拼接、`export_mp4()`、`export_gif()`(palettegen/paletteuse 两遍法)。
- **`modules/ffmpeg_util.py`** —— ffmpeg 二进制定位、命令执行、视频信息读取。
- **`modules/process_performance.py`** —— 对本次 FFmpeg 子进程尽力请求 Windows HighQoS，保留非执行速度策略；API 不支持或权限不足只记录日志，不得阻断处理/清理。不得改全局电源、优先级类别或显卡设置。
- **`modules/downloader.py` 和 `modules/douyin.py`** 负责识别视频链接、调用 yt-dlp 和读取抖音官方播放器信息。
- **`modules/settings.py`** —— 当前用户的原子 JSON 配置，损坏备份恢复；目录、导出预设、GIF 和缓存保留天数。
- **`modules/storage.py`** —— 独占创建防覆盖、文件名校验、剩余空间检查，以及只针对已退出运行目录的缓存清理。
- **`modules/lifecycle.py`** —— 用户配置级实例锁、已运行实例验证、可用端口与退出；不得通过猜测 PID 结束进程。
- **`modules/app_window.py`** —— Windows Edge / Chrome 独立应用窗口，使用本次缓存中的独立配置，仅关闭保留的 Popen 子进程及其窗口；禁止按浏览器名称批量结束进程。重复启动由已验证实例处理并优先聚焦现有窗口。
- **`modules/diagnostics.py` / `updates.py`** —— 有容量上限且隐藏凭据的日志、只读 GitHub 正式版本检查。

### 核心约定

- **发行校验**：`scripts/bundle_validation.py` 在 PyInstaller 完成后更新 ffprobe 的 `binary_sha256`，原始输入值保留在 `sha256_before_freeze`；解压候选包后复核哈希。macOS 发行需扫描全部 Mach-O 架构与最低系统版本，不能只修改 ffprobe 部署目标就声称支持旧系统。

- **片段数据模型**:`Segment(start, end, deleted, mute, speed, crop, watermark)`。crop 是 `(x, y, w, h)`,watermark 是 `{x, y, w, h, mode:"delogo"}`。通过 `to_dict()/from_dict()` 与表格/JSON 互转；`modules/table.py` 提供表格转换。片段校验保留输入顺序，不得再按起点排序。
- **画面坐标**：以 FFmpeg 自动旋转后的画面尺寸为准，浏览器框选传归一化坐标及素材 ID，由 Workspace 校验并换算。旧素材选区必须拒绝。
- **进度与清理**：管线统一映射各片段和导出阶段的进度；失败/取消时清理中间目录和本次半成品。成功输出命名避重，保留输入素材。
- **文件边界**：配置/日志/缓存位于用户目录；上传和预览位于本次运行的独立缓存，运行期间不能按时间直接删除。清理不得跟随 symlink/junction 或删除下载/成品。界面只允许访问实际生成的文件，不将整个自定义目录加入 Gradio 文件白名单。
- **进度回调统一签名**:`callback(percent: float, message: str)`,类型别名 `ProgressCallback`(定义在 `ffmpeg_util.py`)。UI 侧通过 `gr.Progress()` 绑定。
- **媒体处理命令走 `ffmpeg_util.run_ffmpeg()`**，进度靠 `-progress pipe:1` 解析 `out_time_us`；编码器检测是有 12 秒超时的独立小样例，不产生文件。
- **截取时间**：渲染在输入前使用准确 `-ss` 和有界 `-t`，滤镜使用相对 0 起点，避免每段解码整条源视频；测试须校验靠后片段首帧及变速时长。
- **帧筛选**：trim/setpts/倍速/fps 先于静态画面滤镜，避免缩放最终丢弃的帧。帧校验覆盖裁剪、水印、缩放的渲染像素一致性；新增涉及时间或帧历史的滤镜时须重新评估顺序。
- **导出状态**：UI 导出回调为生成器，先 yield 新任务状态，再 yield 最终 5 项结果；API 客户端取最后一项。进度仅绑定 task_status，避免每个成品组件重复展示。

### 拼接兼容性(改滤镜时必须遵守)

为了多片段 concat 不花屏/音画不同步,`editor.render_segment()` 会把每个片段**强制标准化**:

- 同一次任务统一 `libx264` 或 `h264_nvenc`，像素格式 `yuv420p`，帧率 `DEFAULT_FPS = 30`，音频 `aac 44100Hz` 双声道；禁止混用两种编码器的片段直接复制拼接
- 分辨率强制偶数(scale/pad 修正),并 `setsar=1` 统一像素宽高比
- **静音片段用 `anullsrc` 补静音音轨而不是去掉音轨**——保证所有片段都有音频流,concat 才能成功
- 变速音频用 `atempo` 链(单次只支持 0.5~2.0,超范围需串联)
- 有裁剪时 `pipeline._common_size()` 取第一个保留片段的裁剪尺寸作为统一输出分辨率,其余片段等比缩放 + 黑边补齐
- `normalized=True` 仅供管线自身标准片段使用，concat demuxer 复制视频流，清单用视频时长；AAC 合并时重新对齐并编码，补齐/裁去尾部到总视频时长。其他调用保留原 concat 滤镜路径。

### 水印淡化的边界要求

`delogo` 会用框外像素填补框内区域。四周必须各留 `DELOGO_MARGIN = 2` 像素，紧贴边缘会报错。所有水印选区（包括界面框选）都要经过 `editor.sanitize_watermark()` 修正。

## 二次开发提示

- 已有 `Segment` 列表时，从 `modules.pipeline` 导入 `VideoPipeline`，再调用 `VideoPipeline().process("input.mp4", segments=segments, out_format="mp4")`。
- 扩展新导出格式、AI 去水印模型等:在对应模块加函数,并在 `pipeline.process()` 中挂载。
- 登录才能下载的视频:在 `BiliDownloader.download()` 给 yt-dlp 传 `cookiesfrombrowser`。
