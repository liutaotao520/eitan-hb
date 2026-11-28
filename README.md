# eitan-hb · 设计师汇报工作台

把一组空间照片、效果图和设计说明，做成客户可以直接打开的动态网页。现场讲方案可以用可编辑的 PowerPoint，会后可以发 PDF，也可以把同一组镜头导出为带配乐的 MP4。WorkBuddy 和 Codex 共用同一个本地引擎。

**新电脑首次安装**请下载这个 435 MB 的 Windows x64 完整包。里面包含本地引擎、运行环境、WorkBuddy 和 Codex 两个安装入口，以及中文安装说明。[下载完整离线安装包（ZIP）](https://github.com/liutaotao520/eitan-hb/releases/download/v2026.11.27/eitan-hb-setup-windows-x64-20261127.zip) · [查看发行说明](https://github.com/liutaotao520/eitan-hb/releases/tag/v2026.11.27)

**已经装好 eitan-hb 引擎**的电脑可以直接下载对应的技能包：[WorkBuddy 技能 ZIP](https://raw.githubusercontent.com/liutaotao520/eitan-hb/main/skills/eitan-hb-skill-workbuddy.zip) · [Codex 技能 ZIP](https://raw.githubusercontent.com/liutaotao520/eitan-hb/main/skills/eitan-hb-skill-codex.zip)。两个小包各约 0.95 MB，均需配合本机引擎使用。

如果下载的是 `eitan-hb-main.zip`，先解压。`skills` 文件夹里有这两个可导入的 ZIP，`.agents/skills/eitan-hb` 里有 `SKILL.md` 和调用引擎的 Python 脚本。完整离线运行环境随上面的 435 MB 整合包提供。

![《木影炉光》的网页开场，餐厅照片铺满屏幕，项目标题位于左下角，右上角是汇报菜单](screenshots/oak-ember-showcase.jpg)

## 一次汇报，两种排版

下面是《木影炉光》真实导出的同一页。现有版让壁炉照片占据左半幅，右侧用项目色板讲解设计。白板图文版把标题与局部小图放在左侧，让主图和图注沿同一条线对齐。两种版式都可以导出 PDF 和可编辑 PPTX。

| 现有版 | 白板图文版 |
| --- | --- |
| ![现有版第 5 页，左侧是炉火，右侧是设计说明](screenshots/oak-ember-classic.jpg) | ![白板图文版第 5 页，左侧是标题和局部图，右侧是炉火主图与图注](screenshots/oak-ember-whiteboard.jpg) |

## 客户怎样看

打开 `index.html` 后，网页会按镜头顺序播放。点右上角菜单，就能打开逐页汇报，或下载自己需要的 PDF、PPTX 和已导出的同版本 MP4。要给客户离线观看，把 `report-offline.zip` 发给对方，完整解压后打开其中的 `index.html` 即可。

![网页右上角展开的「汇报与文件」菜单，提供逐页汇报、两种 PDF、两种 PPTX 和宣传片](screenshots/oak-ember-downloads.jpg)

## 在新电脑上安装

1. 准备好 WorkBuddy 或 Codex。将完整安装包 `eitan-hb-setup-windows-x64-20261127.zip` 整包解压到 Windows x64 电脑的 D 盘，例如 `D:\Installers`。
2. 打开解压后的 `eitan-hb-windows-x64` 文件夹，按下表双击入口。默认安装到 `D:\Programs\eitan-hb`。两个客户端都用时，安装一次就够了。
3. 安装完成后，在客户端打开**实际安装目录**作为工作区，新建对话，附上图片和设计说明。

| 使用哪个客户端 | 双击哪个文件 | 如何调用 |
| --- | --- | --- |
| WorkBuddy | `setup-workbuddy.cmd` | 在任务里选择 `eitan-hb`，或输入「用 eitan-hb」。如果技能列表里还没显示，可在技能管理中导入包内的 `eitan-hb-skill-workbuddy.zip`。 |
| Codex | `setup-codex.cmd` | 在安装目录新建对话，输入 `$eitan-hb`。 |

**已有旧版时**，在解压目录打开终端，用 `--target` 指定新的空目录，例如 `.\setup-workbuddy.cmd --target "D:\Programs\eitan-hb-20261127"`。详细步骤见包内的 `安装说明.html`。

## 可以这样开口

> 用 eitan-hb，把我附上的客厅和餐厅效果图做成一份设计汇报。先讲两个空间的关系，再讲壁炉和材料。用现有图片做运镜，先导出带配乐的 MP4，再生成动态网页。网页菜单里要能下载现有版、白板图文版的 PDF 和可编辑 PPTX。完成后给我网页入口和离线分享包的位置。

想先跑通流程，可以把「我附上的客厅和餐厅效果图」换成「内置的室内示例图」。使用已有图片做运镜和导出时，图片与视频生成服务都无需配置。需要 AI 生成新素材时，可在本机单独配置对应服务。

## 在哪里找到文件

- **安装验收成品**位于引擎安装目录的 `exports\installation-check\<任务ID>\`。正式项目的成品位置可在 Studio 的导出任务里查看。
- **本地工作台**可通过安装目录里的 `start.cmd` 启动，浏览器打开 `http://127.0.0.1:8766`。用完后运行 `stop.cmd`。
- **离线验收**中，WorkBuddy 和 Codex 两个安装入口分别通过了 24 项检查，包括实际导出两套图文文件、动态网页和带音轨的 1080p 短片。
