[English](README.md) | **中文**

# DanceIcon · 桌面图标跳舞

让桌面上的图标跟着音乐跳舞。按键盘上的 `Esc`，马上停止并恢复桌面。

![演示](docs/demo.gif)

## 下载

[前往下载 Mac 或 Windows 版](https://github.com/tingshuai/DanceIcon/releases)。打开页面后，选择适合自己电脑的版本即可。无需注册账号。

- **Mac**：需要 macOS 14.2 或更新版本。点屏幕左上角的苹果图标，再点「关于本机」查看版本。
- **Windows**：需要 64 位 Windows 10 或 Windows 11。
- **不确定电脑类型？** 屏幕左上角有苹果图标的是 Mac；一般来说，使用「开始」菜单的是 Windows。

## 第一次打开

### Mac

1. 在「下载」文件夹中双击 `DanceIcon-mac.zip` 解压，再双击出现的 `DanceIcon`。
2. 如果提示无法打开，点「完成」，然后打开「系统设置」→「隐私与安全性」，找到 DanceIcon，点「仍要打开」，再按提示确认。
3. 如果电脑询问是否允许访问桌面或控制访达，请点「允许」。这些权限用于读取桌面图标及其位置。
4. 第一次开始跳舞时，电脑可能询问是否允许录制系统音频。允许后，DanceIcon 才能跟着正在播放的音乐跳；它不使用麦克风，也不录音或保存声音。

### Windows

1. 下载后，打开「下载」文件夹，双击 `DanceIcon.exe`。它无需安装。
2. 如果浏览器询问是否保留文件，选择「保留」。如果 Windows 显示「已保护你的电脑」，点「更多信息」→「仍要运行」。
3. 第一次打开可能需要等几秒，看到屏幕左下角的 DanceIcon 小窗口就可以开始使用了。

## 开始跳舞

1. 在左下角的小窗口里选一个动作。
2. 想跟着音乐跳，就在电脑上播放音乐，然后点击「开始蹦迪」。默认会跟随电脑正在播放的声音；没有声音时会按内置节拍跳。
3. 想停止时，按键盘左上角的 `Esc`，或点击「恢复桌面」。

内置有「坤门第一式」「列队」「律动」「自由」四种动作。小窗口里的速度、幅度和数量可以按喜好调整；不调整也可以直接玩。

### 动作提取

你也可以从本地视频提取动作，再导入 DanceIcon。下载与你的电脑系统对应的提示词文件：

- [下载 macOS 动作提取智能体提示词](https://raw.githubusercontent.com/tingshuai/DanceIcon/refs/heads/main/docs/Mac%E5%8A%A8%E4%BD%9C%E6%8F%90%E5%8F%96%E6%99%BA%E8%83%BD%E4%BD%93%E6%8F%90%E7%A4%BA%E8%AF%8D.md)
- [下载 Windows 动作提取智能体提示词](https://raw.githubusercontent.com/tingshuai/DanceIcon/refs/heads/main/docs/Windows%E5%8A%A8%E4%BD%9C%E6%8F%90%E5%8F%96%E6%99%BA%E8%83%BD%E4%BD%93%E6%8F%90%E7%A4%BA%E8%AF%8D.md)

打开对应文件，复制里面完整的提示词，发给能访问本机文件并运行终端（Windows 上为 PowerShell）的 AI 智能体，然后按提示提供视频路径。智能体会在本机提取并检查动作，生成的 JSON 保存在视频所在文件夹。回到 DanceIcon 控制面板，点击「添加动作」并选择这个 JSON。视频和动作文件不会上传；建议使用单人、全身清晰且镜头连续的视频。

## 常见问题

**会移动、删除或改动我的文件吗？**

不会。DanceIcon 只在自己的窗口里显示图标的活动画面，不会移动、改名或删除真实文件。停止或关闭后，桌面会恢复原样。

**按 `Esc` 没反应怎么办？**

点击 DanceIcon 小窗口里的「恢复桌面」，或直接关闭这个小窗口。

**播放音乐了，但图标没跟着跳？**

确认「跟着电脑正在播放的音乐跳」已开启，并检查电脑是否正在播放声音。Mac 如果显示「没听到声音」，请到「系统设置」→「隐私与安全性」→「录屏与系统录音」中允许 DanceIcon 使用「仅系统录音」。

**怎么删除？**

Mac 把 DanceIcon 拖到废纸篓；Windows 删除 `DanceIcon.exe` 即可。无需卸载。

遇到问题或想反馈，可以[在这里联系作者](https://github.com/tingshuai/DanceIcon/issues/new)。

## 许可

个人和非商业用途可以免费使用。商业用途需要另行授权，详情见[许可说明](LICENSE)。

---

开发者说明、Windows 特别说明和更多项目资料见[项目主页](README.md)及[Windows 使用说明](windows/README.md)。
