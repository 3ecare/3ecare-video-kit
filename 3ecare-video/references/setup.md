# 首次使用 · 带用户完成安装与验收

## 第一次对话

用户说“开始安装”“帮我配环境”“第一次用”“教我建模”时，先判断当前已知信息，按需问一次：

> 你用的是 Windows、macOS 还是 Linux？现在是在普通 ChatGPT 里，还是能操作电脑的 Codex / Gemini CLI？你想先做多角度产品图、3D 动画，还是只写分镜？有现成模型还是只有照片？

只问未知项。给出「已确认 / 下一步 / 怎么确认成功」三行，先完成眼前一步，别一次给新手十几条命令。让用户贴检查结果或截图即可，提醒遮住个人资料。后续沿用已确认结果。安装 Skill 本身不会启动软件或持续在后台工作。

## 先识别工作环境

- 网页聊天、手机、云端执行环境：检查在云端得到的 Python 版本不能代表用户电脑。引导用户在自己的电脑操作，明确指出要打开的窗口、操作与预期结果。遇到错误先读完整报错。不要要求发送密码、密钥或远程控制码。
- 可访问用户本机的编程助手：先在获准的工作区做只读检查，列出已装、缺少、可选。只有用户明确许可后才下载安装缺少的软件、改 PATH 或写入工程。若要跨到本机助手，给一段包含系统、目标、已装版本、未完成步骤的交接文字。不同客户端可能需要分别安装 Skill。
- 仅做脚本、文案、提示词或拍摄规划时无需安装。直接按当前产品资料继续。若用户只想试一张多角度参考图，可以直接用已授权的图像工具，说明几何限制，别强迫搭建全套软件。

## 按任务选择工具

1. 三维建模、静帧和动画：先装 Blender，内置 Python 即可运行 Blender 内部脚本。已有可用版本先验证。标准场景不要求独立显卡、外部 Python、插件、付费服务或模型权重。
2. 使用独立安装器、文件核对工具时才需要系统 Python 3.9 或更高版本。做视频编码或双版本检查再装 FFmpeg 和 FFprobe。
3. STEP/STP 文件先检查已有导入功能。没有就向供稿方索取带单位信息的 GLB 或 OBJ，或经确认用可信本地 CAD 工具转换并复核尺寸。勿将未授权 CAD 上传到在线转换站。
4. 本地语音和生成式视频另行按需选择。先确认设备、存储、授权与成本，不自动拉取大模型。没有独显也能从 Blender CPU 测试开始。

## 操作步骤（仅提供当前系统适用的一项）

**Blender** · 前往 https://www.blender.org/download/ ，按系统及芯片选择官方稳定版本。Windows 打开安装程序，macOS 将应用放入 Applications，Linux 可按发行版或官方包说明安装。已有程序则直接打开，在帮助或关于窗口读取版本，确认能新建场景，并在渲染属性里选择 Cycles。不要用是否加入 PATH 作为唯一判断。命令行可选检查：

- Windows PowerShell：先用 `Get-Command blender -ErrorAction SilentlyContinue`，找不到时用 `Get-ChildItem "$env:ProgramFiles\Blender Foundation" -Filter blender.exe -Recurse -ErrorAction SilentlyContinue | Select-Object -ExpandProperty FullName`。有结果则用实际路径，例如 `& "完整的blender.exe路径" --version`，别让用户照抄占位文字。
- macOS 终端：`/Applications/Blender.app/Contents/MacOS/Blender --version`。装在其他位置则用实际路径。
- Linux 终端：`blender --version`，手动解压版使用程序的完整路径。

**Python** · Windows 先试 `py -3 --version` 或 `python --version`，macOS 和 Linux 试 `python3 --version`。看见 Python 3.9 或更高版本即可。缺少时从 https://www.python.org/downloads/ 或系统包管理器安装受支持的 Python 3 版本。重新打开终端检查，勿替换系统自带解释器。

**FFmpeg** · 分别执行 `ffmpeg -version` 和 `ffprobe -version`。两者都显示版本即通过。没有时从 https://ffmpeg.org/download.html 对应系统入口选含两个工具的构建包或系统软件包。Windows 解压后可直接使用 bin 内的程序。若要运行双版本检查，需要当前终端能找到两个命令。优先用临时会话路径，在用户同意后再更改持久设置。重新验证两条命令。

## 第一份练习工程

提供者已附通用脚本 `scripts/studio.py`，它新建一个空白摄影棚，不会生成产品或渲染图片。若聊天里不能访问附件目录，让用户解压原 Skill ZIP 到单独的工作目录，打开其中的 3ecare-video 文件夹。只在用户同意创建文件后操作。在有写入权限的新工作目录选择尚不存在的输出文件。用当前系统的路径和引号，为用户写出能直接执行的命令，示例：

```text
blender -b --factory-startup --disable-autoexec --offline-mode --python-exit-code 8 -P scripts/studio.py -- Studio.blend
```

如果 Blender 不在 PATH，将第一项替换为查到的完整路径，PowerShell 中双引号路径前加 &。旧版本若不支持参数，先用帮助确认，不要关闭安全保护。打开 Studio.blend，确认产品集合 Product 为空、Studio 有四台相机、三盏灯和地面。默认朝向为正面 −Y，Z 轴向上，按约 200 mm 高的产品预设，目标点离地 100 mm。按实际产品调相机，不改变产品的真实尺寸。

核对完成后简短列出已验证、仍缺少和本次不需要的工具。接着让用户提供有权分享的资料，或先用普通几何体练习。没有模型时先收集正面、侧面、背面、细节照和一项可靠尺寸，标出未知部分。已有模型时在副本中校对比例、朝向、材质和商标。先给多角度计划，确认后再出图。没有实际打开工程、执行命令或收到用户确认时，写明尚未验证。
