# 动作导入、Windows 提取器与动作配乐：执行结果

日期：2026-12-07

## 已完成

- Mac 和 Windows 控制面板新增动作选择、动作 JSON 导入、当前动作配乐导入和静音开关。用户导入的文件复制到应用数据目录的 `Motions` 文件夹，动作和静音选择会保留。静音默认为关闭。
- 动作捕捉片段支持没有篮球道具的情况；此时所有图标都用于绘制人体，篮球选择和隐藏球图标名称的行为会禁用。原篮球动作仍使用球图标。
- 为每个捕捉动作按相同文件 ID 关联一首音乐。开始、暂停、继续、停止和动作切换会控制对应音乐；配套音乐由播放器本身提供节拍分析，不同时监听系统声音。
- 增加独立的 Windows Python 视频提取器，使用 MediaPipe Pose Landmarker 和 OpenCV，输出兼容现有 17 关节 JSON 的文件及可选骨架检查图。模型和 Python 依赖不会打进 DanceDesktop 主程序。提取说明见 [Windows 提取器文档](../tools/windows-motion-extractor/README.md)。
- 更新中英文用户文档和 Windows 第三方依赖说明。

## 品牌更新（2026-12-07）

- 应用名统一为 **DanceDesktop**：Windows 窗口、程序集、产品元数据和新构建 exe 使用此名称；Mac 窗口、bundle display name、可执行文件和 app bundle 也改用此名称，并更新 bundle ID。
- 按确认稿替换为简洁的白色桌面屏幕，屏幕内有两枚跳动色块；主图保存在 [dancedesktop-logo.png](../tools/dancedesktop-logo.png)，由 [图标打包器](../tools/make-icon.py) 同步生成 macOS `AppIcon.icns`、Windows `app.ico` 和预览图。需要 Python 3 与 Pillow。
- 文档及命令示例改用新名称。已发布的 v1.0 下载 URL 和其历史包文件名保留，避免更名后链接失效；后续新构建将输出新名称。
- 应用数据目录继续使用既有的 `DesktopDance` 文件夹，保留已有设置、动作、配乐和日志。

## 验证结果

- Windows `.NET` 构建通过：0 警告、0 错误。
- Windows `win-x64` 单文件、自包含 Release 发布成功；发布后的 exe 自检同样通过 55 项、0 项失败。
- Windows 版现有自检通过：55 项通过、0 项失败；涵盖内置动作解码、四种现有队形和离屏渲染、节拍分析，以及中英文控制面板布局。
- Windows 提取器通过 Python 语法编译检查，命令行帮助正常。
- DanceDesktop 更名后的 Windows 单文件发布构建通过；exe 文件名、ProductName 和 FileDescription 均为 `DanceDesktop`，发布版自检 55 项通过、0 项失败。
- 图标生成器在 Windows 运行成功；Pillow 可读取 Windows ICO 的 7 种尺寸和 macOS ICNS 的 1024×1024 主图，预览图已目视检查。

## 当前验证边界

- 本次没有真实源视频和 MediaPipe 模型文件，因此没有实际运行视频提取，也没有验证生成的骨架质量；需要按提取器文档安装依赖并提供视频后检查预览图。
- 当前运行环境是 Windows，没有 macOS / Swift 构建环境；Mac 端改动未在本机编译或实机播放验证。
- macOS 的 ICNS 结构已验证，但应用包构建及 Finder 中的图标效果仍需在 macOS 上确认。
- Windows 自检覆盖的是已有自动化自检集；新导入动作、实际扬声器播放和静音体验仍需在桌面上手动验收。
