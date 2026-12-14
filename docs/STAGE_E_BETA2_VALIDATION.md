# E 阶段 beta.2 补上旧版 macOS 提示，修正文件校验记录

2026-11-07，`1.2.0-beta.2` 修复了独立审计发现的两个问题。系统低于 macOS 15 时，启动脚本会说明原因。检查视频信息的工具 ffprobe 在打包后也会重新计算校验值，方便核对用户实际拿到的文件。

两种 Mac 包和 Linux x64 包都通过了自动测试、解压运行和下载后的独立校验。当时这三个包尚未公开发布。

## 2026-11-23 用户确认三种系统都能使用

用户确认 Windows、Linux、macOS 均已跑通，认定 E 阶段的操作系统扩展方向竣工。Windows 沿用已验收的便携版。Linux x64 和 macOS Apple Silicon、Intel 的候选包均为 `1.2.0-beta.2`。各平台的自动化结果见下文，Ubuntu 桌面实测反馈单列记录。

## Ubuntu 24.04 虚拟机桌面试用

2026-11-23，用户在自己电脑上的 Ubuntu 24.04 虚拟机中试用后反馈：“我在Ubuntu上实测过了，没有任何问题”。本次 Linux 候选包桌面试用记为通过，具体操作以用户的整体反馈为准。此前的自动化验证环境为 Ubuntu 22.04 x64。

## 为什么 Mac 仍然需要 macOS 15

复核用户提供的静态审计报告后，修复了启动提示和 ffprobe 清单。系统要求保持不变，Mac 至少需要 macOS 15.0，Linux x64 以 Ubuntu 22.04 / glibc 2.35 为基准。这个版本没有增加下载站点或硬件编码方式。

Apple Silicon 包里的 ffprobe 和 orjson 都需要 macOS 15。即使单独让 ffprobe 支持旧系统，orjson 仍会限制启动。报告提到的“界面一定能启动，导入时才失败”没有在旧版 macOS 上实测。

## 实现与检查

- `Start.command` 使用系统 `sw_vers`，在运行冻结二进制前拒绝低于 15 或无法确认的系统版本；交互终端保留提示到用户回车。
- 直接启动程序时，在 Gradio/orjson 等依赖导入前运行标准库版本检查；不提供环境变量绕过。
- PyInstaller 完成后写入最终 ffprobe 的 `binary_sha256`，保存 `sha256_before_freeze`。不修改已签名二进制，仅更新清单和说明。
- 最终归档解压后重新计算哈希；macOS 扫描全部 Mach-O，校验架构及最低系统要求不高于 15.0，将逐文件结果写入 verification.json 的 `package_audit`。
- 验证保留编辑、拼接、音频、方案恢复、取消及退出流程。Mac 自检经实际启动脚本进入，服务测试经直接可执行文件进入。

## 哪些情况还没在真机上验证

旧版 macOS 的测试用模拟版本号检查了启动脚本。macOS 15 的自动测试没有覆盖从 Finder 首次打开应用、Gatekeeper 检查和桌面操作。Mac 包当时使用 ad-hoc 签名，未使用 Developer ID 签名，也未经过 Apple 公证。

截至 2026-11-07，尚未清理 Linux 构建路径，也尚未改进 macOS .app 和 Linux .desktop 的启动体验。保留了原 beta.1 包及记录，当时 beta.2 尚未公开发布或合并到主分支。

## 本轮验证证据

- 源码提交：`638941a38825827f81924869af31692586856a34`。原生构建：[Actions 42382325936](https://github.com/AAAZgm/ProjForHaoChen/actions/runs/42382325936)。
- Windows 本机运行 103 项测试，100 项通过、3 项 POSIX 专属测试跳过；随后补充非 macOS Mach-O/非 64 位格式拒绝测试，重新执行全部 9 项审计用例，8 项通过、1 项 POSIX shell 测试跳过。
- Linux x64：完整 104 项测试中 100 项通过、4 项 Windows 专属用例跳过；冻结包与解压后的功能流程通过。
- macOS Apple Silicon：完整 104 项测试中 100 项通过、4 项 Windows 专属用例跳过；实际 Start.command 自检、直接程序服务流程、解压哈希及 151 个 Mach-O 检查全部通过。
- macOS Intel：完整 104 项测试中 100 项通过、4 项 Windows 专属用例跳过；实际 Start.command 自检、直接程序服务流程、解压哈希及 151 个 Mach-O 检查全部通过。
- 模拟 macOS 14.7、未知版本等场景确认启动脚本不运行程序，版本 15.0/26.1 保留参数正常执行；入口测试确认低版本在导入 Gradio/orjson 前退出。这些测试在原生 POSIX 任务执行，仍不等于在 macOS 14 实机运行。
- 下载后单独读取实际 tar.gz 内 ffprobe 和 source.json，核对交付文件哈希、GitHub artifact digest、整包字节数及 SHA256，保存原附件字节而不重新打包。接收记录在本地 `build/e-platform/*beta.2*-received.json`。

## 审计发现的处理结果

- macOS 15 是本轮明确保留的支持基线；旧系统提示缺失已修复。Apple Silicon 的 orjson 15.0 要求已纳入逐文件检查，不能通过仅修改 ffprobe 编译目标降低全包要求。
- ffprobe 清单区分 `sha256_before_freeze` 与最终 `binary_sha256`，解压后严格验证；旧 beta.1 中的清单不一致仍作为历史问题保留，不覆写旧包。
- 包内架构、最低系统版本及最终 ffprobe 哈希记录在各包旁的 verification.json → package_audit。

## 最终交付

所有文件位于仓库 `dist/`，每包另附 `.sha256` 和 `-verification.json`，旧 beta.1 不覆盖。运行器环境分别为 macOS 15.8.2 arm64、macOS 15.7.9 x64、Ubuntu 22.04 x64 / glibc 2.35。

| 包 | 字节数 | SHA256 |
| --- | ---: | --- |
| `bili-video-tool-1.2.0-beta.2-macos-arm64.tar.gz` | 112269773 | `0549ba1d3272194c3829298cc9aaf63a634a1ae2624daa42b04543bf44b1d15c` |
| `bili-video-tool-1.2.0-beta.2-macos-x64.tar.gz` | 120435984 | `4a7e0c2602629131cb81940d5e8b10452e72eacb18ea961398ef3c5cd0850bbc` |
| `bili-video-tool-1.2.0-beta.2-linux-x64.tar.gz` | 152089842 | `a65f6351dc6e3bd5e1edabaa4215cc411f887f3bab84b6082a9f8ddf6c0fac51` |

下载后从实际压缩包重新计算的 ffprobe SHA256，与 source.json / verification.json 均一致：

| 平台 | 最终 ffprobe SHA256 |
| --- | --- |
| macOS arm64 | `87f53d1ade7894eb49181c151aa0729196b0f3ee50684e3dc7e61616a29bb461` |
| macOS x64 | `070fe62959620c20eba47dd6efe1f1cc7db371fc9164a34aa422562c06c6426c` |
| Linux x64 | `8d520127946ec478aa015dbeea58325459c39e83b3d303d80663260d96275c8d` |

两个 Mac 包的 ffprobe 字节与 beta.1 相同；本次修复其校验清单，并未为修正元数据改写已签名二进制。三个包的编辑、MP4/GIF、混合拼接、音频、方案跨会话与重启恢复、取消后继续导出及退出清理验证仍全部通过。
