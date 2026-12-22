# 3ECARE · 从安装到产品建模与视频制作

## 首选：把 Skill 安装到 ChatGPT

1. **[下载 3ecare-video.zip](https://github.com/3ecare/3ecare-video-kit/releases/download/v1.1.0/3ecare-video.zip)**，保留 ZIP。请勿选择 GitHub 的 Source code 压缩包。
2. 在 ChatGPT 侧边栏进入 **Plugins → Skills → Add → Upload from your computer**，选择上面下载的 ZIP，按提示完成扫描和安装。入口因账号和工作区设置而异，见 [OpenAI 官方说明](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)。
3. 在新对话发下面这句话。首次使用先检查电脑，按需要引导安装。软件不会在导入 Skill 时自动安装。

> 请使用 3ecare-video，带我从零开始做产品多角度图。先问我用什么电脑、已有的工具和产品资料，再一步一步教我安装缺少的软件。每一步都告诉我怎么看是否成功，等我确认再继续。如果暂时没有模型，先教我怎么准备参考照片和尺寸。

**找不到 Skills？** [下载单文件指南](https://github.com/3ecare/3ecare-video-kit/releases/download/v1.1.0/3ECARE-ChatGPT.txt)，作为普通附件发给 ChatGPT 或 Gemini，再发送“请按附件带我从零配置制作环境，一次教一步”。这适用于当前对话，无需先安装软件。单文件版不含脚本。网页版能指导操作，直接检查本机需要有相应权限的本机助手。

[引导内容](3ecare-video/references/setup.md) · [制作流程](3ecare-video/SKILL.md) · [三维与动作](3ecare-video/references/production.md) · [声音与交付](3ecare-video/references/timing-audio.md)

## 备选：在本机 Codex 或 Gemini CLI 中使用

**[下载本机工具包 ZIP](https://github.com/3ecare/3ecare-video-kit/releases/download/v1.1.0/3ecare-video-kit-v1.1.0.zip)**。如果只需要 ChatGPT 引导，可以跳过以下所有步骤。

1. 下载并解压，打开包含 `install.py` 的文件夹。先查看脚本和 [Skill](3ecare-video/SKILL.md)。
2. 在 Codex 桌面端或 Gemini CLI 中打开这个文件夹，粘贴下面这段话。如果对话工具无法访问本机文件，请用下方手动安装方法。
3. 安装后重新打开客户端，在自己的产品工作目录新建对话。不要把内部产品文件放进公开仓库。

> 请用简体中文回复。先阅读 README.md 和 install.py，检查这台电脑是否已安装同名 Skill，确认安装脚本只复制本工具包的十个文件。运行 install.py --check，确认无冲突后为当前用户安装 3ecare-video。核对安装结果，列出 Blender、Python、FFmpeg、FFprobe 的可用情况。已有不同版本就停下说明差异。不要安装其他软件、上传素材或开始渲染。

### 手动安装

把解压后的 **3ecare-video** 文件夹整体复制到用户主目录的 `.agents/skills/` 下。保留子目录，确认路径如下。已有同名文件夹时先比较内容，避免覆盖。

- Windows：`%USERPROFILE%\.agents\skills\3ecare-video\SKILL.md`
- macOS / Linux：`~/.agents/skills/3ecare-video/SKILL.md`

也可以在解压目录打开终端，用 Python 3.9 或更高版本运行这两条命令。Windows 若只有 Python 启动器，请把 `python` 换成 `py -3`，macOS/Linux 可用 `python3`。

```text
python install.py --check
python install.py
```

脚本仅复制十个 Skill 文件，不改系统设置，不联网，不覆盖已有文件。若 Blender 没有加入 PATH，请在应用安装目录找可执行文件。

[Codex](https://developers.openai.com/codex/skills/) 和 [Gemini CLI](https://geminicli.com/docs/cli/skills/) 均列出上述共享目录。Codex 可输入 `$3ecare-video`，Gemini CLI 可用 `/skills list` 检查是否已识别，再按名称提出请求。普通网页聊天可以参考说明，能否操作本机取决于所用客户端和权限。

## 给 AI 的第一条制作需求

> 请使用 3ecare-video，以简体中文回复。根据我提供的产品照片、尺寸和模型，先核对形状、接缝、颜色、Logo 和材质。规划一组适合后续制作短视频的多角度产品图，说明各个角度能看清哪些细节、还缺哪些资料，以及预计使用的工具和费用。先给方案，等我确认后再渲染。保留原件，不上传产品文件。

只做规划时无需安装渲染软件。请提供有权使用的实拍图、产品尺寸、材质说明，已有模型也可以单独提供。保密资料的处理须符合团队规定，使用在线助手前确认其数据设置。

## 可选的 Blender 空白工程

安装 [Blender](https://www.blender.org/download/) 后，在解压目录用命令行执行。若已安装但命令不可用，请把 `blender` 换成完整路径。用新的输出文件名。

```text
blender -b --factory-startup --disable-autoexec --offline-mode --python-exit-code 8 -P 3ecare-video/scripts/studio.py -- Studio.blend
```

用 Blender 打开生成的 `Studio.blend`。包含三盏灯、地面、四台相机和空的 Product 集合。脚本只建场景，不启动渲染。用 Blender 5.3.1 测过创建和重新打开。

1. 将自己的模型放到 Product 集合，沿 Z 轴立放，底部对齐地面，正面朝 −Y。场景按约 200 mm 高的物体布光，相机对准离地 100 mm 处。保持模型真实尺寸，按实际产品调整相机和灯光。
2. Front、ThreeQuarter、Side、Back 分别对应正面、斜侧、侧面、背面。默认正面，画幅为 2000 × 2000。用场景属性切换相机。
3. 核对轮廓、反射和裁切，再决定需要的输出角度。导入其他格式前确认格式支持，单独准备所需插件。

## 工具和范围

- [Python](https://www.python.org/downloads/) 用于安装和检查。两个检查脚本只用标准库。素材核对示例见[制作说明](3ecare-video/references/production.md)。
- [FFmpeg 和 FFprobe](https://ffmpeg.org/download.html) 用于视频检查。仅在有声与无旁白版本共用同一条视频流时使用双版本检查，详见[交付说明](3ecare-video/references/timing-audio.md)。
- 包内没有品牌产品模型、工厂 CAD、客户素材、旧广告创意、原片、声音样本、配音权重或第三方软件。不同产品的建模和接触动画需按实物另做。通用摄影棚没有预置产品或动画。
- 初次安装建议先做一次只读检查。不同客户端对 Skill 的调用方式和可用权限有差异。

## v1.1.0 · X-Bond 刷毛动作

[动作标准与使用示例](3ecare-video/references/brushing.md) · [计算和检查脚本](3ecare-video/scripts/brush_response.py)

新版本使用 V12 的局部受力、转向和回弹计算。每次依本机产品模型与牙模重新检查接触。包内不含实拍、产品模型或客户项目。只安装 Skill 不会让聊天窗口自动获得电脑权限。

已安装旧版的同事请先备份旧版，比较本地修改，再用新版替换同名 Skill，重新打开对话。安装器遇到不同版本会安全停止。使用本机工具前，先用 Blender 的 Python 运行 `scripts/brush_response.py --self-test`。脚本需要 NumPy。
