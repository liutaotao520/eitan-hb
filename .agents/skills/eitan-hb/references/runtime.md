# 安装与运行

Skill 指令、脚本和参考资料随技能包分发。Python依赖、图片生成、浏览器、视频和导出引擎保存在用户配置的 D 盘项目目录。首次配置后，后续任务复用同一引擎。两种动态模式都需要本地引擎与渲染依赖；仅导入Skill ZIP不能替代引擎安装。

技能包同时包含 `assets/audio/music-uke-only.m4a` 及来源哈希，作为用户认可的简洁配乐参考。完整引擎保留其 `.agents/skills/eitan-hb/assets/audio` 目录；迁移时随引擎一起恢复，不引用其他应用的会话临时目录。该音频不是额外的API服务或运行依赖。

## 引擎定位

`scripts/eitan_hb.py` 从自身位置读取配置，工作目录可以位于其他项目。引擎配置优先级为命令行 `--engine-root`、环境变量 `EITAN_HB_ROOT`、Skill内 `runtime.json`，再查找 Skill 父目录、`D:/Programs/eitan-hb` 和原开发目录。显式参数或环境变量无效时报错；旧配置失效时可回退发现。

整合安装 ZIP 包含一套引擎、WorkBuddy 和 Codex 各自的技能 ZIP、安装入口和安装说明。将整包解压到 D 盘后，WorkBuddy 使用 `setup-workbuddy.cmd`，Codex 使用 `setup-codex.cmd`。默认安装到 `D:/Programs/eitan-hb`，也可用 `--target "D:/DesignTools/eitan-hb"` 自定义。安装器使用随包 Python 和离线依赖建立 `.venv`，实际导出四种格式，并绑定目标目录内的 `.agents/skills/eitan-hb` 和 `.workbuddy/skills/eitan-hb`。同一台电脑的两个宿主可以共用该引擎目录。WorkBuddy 用户级技能目录在 D 盘时可用 `--workbuddy-skills-dir` 指定，也可通过技能管理导入 `eitan-hb-skill-workbuddy.zip`。独立技能 ZIP 的 `runtime.json` 初始为空，自定义安装位置按实际引擎路径绑定。详细步骤见引擎 `docs/portable-install.md` 或包内 `安装说明.html`。

自定义路径用安装包的 `--skill-dir <D盘已安装技能目录>` 一起绑定，或用随引擎 Python 执行 `<Skill目录>/scripts/eitan_hb.py --engine-root <实际D盘引擎目录> bind`。只更新当前 D 盘 Skill 的配置；不自行写入 C 盘。宿主位于 C 盘时可传参数或设 `EITAN_HB_ROOT`。`doctor` 检查真实 Python 依赖版本、Node、FFmpeg 和浏览器启动，`status: passed` 才继续。新电脑仍未安装引擎时，给出配套引擎安装步骤，不反复修改路径或要求 API Key。

图片运镜 image_motion 可使用已有图片完成动态网页和本地MP4导出，无需沧元API或Key。使用 `doctor --mode image_motion` 跳过额外的图片服务状态查询，不要求服务Key；服务未配置不阻塞本路线。只有选择真实视频且需要新生成片源，或另行要求生图时，才检查对应服务设置。不要把缺少图片服务凭据误判为本地导出依赖损坏。

## 调用命令

下面使用默认安装位置的随包 Python；自定义位置换成 `<引擎目录>/runtime/python/python.exe`。`<Skill目录>` 替换为实际安装目录，`<引擎目录>` 使用 doctor 返回的 engine_root。Python参数保持 `-B -s -X utf8`。命令示例中的任务ID换成当前任务，项目内正式草稿与成果写入D盘。

```powershell
& 'D:\Programs\eitan-hb\runtime\python\python.exe' -B -s -X utf8 '<Skill目录>\scripts\eitan_hb.py' doctor
& 'D:\Programs\eitan-hb\runtime\python\python.exe' -B -s -X utf8 '<Skill目录>\scripts\eitan_hb.py' doctor --mode image_motion
& 'D:\Programs\eitan-hb\runtime\python\python.exe' -B -s -X utf8 '<Skill目录>\scripts\eitan_hb.py' --task project-20261115 cli list
& 'D:\Programs\eitan-hb\runtime\python\python.exe' -B -s -X utf8 '<Skill目录>\scripts\eitan_hb.py' --task project-20261115 cli get <项目ID>
& 'D:\Programs\eitan-hb\runtime\python\python.exe' -B -s -X utf8 '<Skill目录>\scripts\eitan_hb.py' --task project-20261115 cli motion-mode <项目ID> --mode image_motion
& 'D:\Programs\eitan-hb\runtime\python\python.exe' -B -s -X utf8 '<Skill目录>\scripts\eitan_hb.py' --task project-20261115 cli import '<引擎目录>\data\briefs\project\project.json'
& 'D:\Programs\eitan-hb\runtime\python\python.exe' -B -s -X utf8 '<Skill目录>\scripts\eitan_hb.py' --task project-20261115 cli export <项目ID> --format html --wait
& 'D:\Programs\eitan-hb\runtime\python\python.exe' -B -s -X utf8 '<Skill目录>\scripts\eitan_hb.py' --task project-20261115 generate -- --request '<引擎目录>\data\briefs\project\image-requests.json'
```

`cli` 自动检查并启动本机服务，再调用引擎的 `tools/report_cli.py`。客户端支持 status、list、get、create、edit、import、upload、save、export、job、motion-mode，准确参数可用 `cli --help` 或 `cli -- --help` 查看，帮助文本保存在返回JSON的 `help` 字段。

`cli motion-mode <项目ID> --mode image_motion` 或 `--mode ai_video` 会创建新项目副本并返回其ID，原项目保留。图片运镜转换清除活动视频引用并为原视频镜头重新设置图片运镜；没有film时由图片页面建立镜头。该命令只调整本地项目，不生成或下载视频。随后读取返回的新项目，检查镜头构图，再编辑和导出。

`generate` 调用引擎的 `tools/generate_assets.py`，默认沿用本地图片服务的模型配置。校验请求使用 `--dry-run`，参数说明用 `generate --help` 查看。

视频任务恢复资料中的 `provider-private.json` 使用当前Windows用户的DPAPI加密。迁移电脑可复用已下载MP4，换Windows账户后，任务私有响应需由原账户恢复。

`start` 和 `stop` 通过引擎的独立管理脚本执行。关闭Codex后的实际运行状态以引擎验收记录为准，尚未完成该实测时标为“独立运行尚未验证”。

客户浏览器访问的是独立静态网站，发布文件可由普通静态托管提供，无需访问本地引擎或持有生成服务Key。制作引擎的安装、启动与停止流程继续保留；站点迁移不会代替本地运行环境安装。已有WorkBuddy账号可优先使用资料库ZIP转网页与分享发布；无需为此先开通独立云账号。客户发布流程见 [制作与验收](workflow.md)，WorkBuddy与独立国内云的条件及验证见引擎 `docs/client-site-china.md`。发布配额和公网访问以实际账号与测试为准。

## 导出与入口生成

用 `cli export <项目ID> --format pptx --pptx-layout whiteboard --wait` 导出白板图文版。现有版使用 `--pptx-layout classic`，也可以省略该参数。需要两版时分别执行，下载到不同目录。`--pptx-layout` 仅适用于 `--format pptx`。

用 `cli export <项目ID> --format pdf --pdf-layout whiteboard --wait` 导出白板图文版 PDF。现有版使用 `--pdf-layout classic`，也可以省略该参数。

`cli export <项目ID> --format html --wait` 交付自动循环的全屏入口 `index.html`、逐页汇报 `report.html`、两版 PPTX、两版 PDF 和 `report-offline.zip`。有同版本的宣传片时，首页菜单也提供 MP4。离线交付时先解压 `report-offline.zip`，打开其中的 `index.html`。同目录的展示媒体随包转移。

每次指定 `--download-dir` 时选择新的空目录，保留已导出的文件。需要在首页菜单中下载 MP4 时，先等待同项目同版本的 `mp4` 导出完成，再运行 `html` 导出，中途保持项目版本一致。从结果目录打开 `index.html`，逐页查看则打开 `report.html`。

维护已有静态交付目录时，可用 `tools/build_immersive.py` 单独重建入口。使用项目 policy 包装，确保 `project.json`、`report.html` 和已准备的交付文件位于同一目录：

```bash
python -B -s -X utf8 tools/project_policy.py run . --task <任务ID> -- tools/build_immersive.py \
  --project <交付目录>/project.json \
  --output <交付目录>/index.html \
  --audio <技能目录>/assets/audio/music-uke-only.m4a
```

入口页构建会按需重新编码配乐并生成 webp 派生图：`showcase-assets/`、`showcase-cache/`、`showcase-manifest.json` 与 `index.html` 需一并发布，缺一个入口就是空白页。

## 导入到宿主

Codex 项目级技能目录为目标项目的 `.agents/skills/eitan-hb`。WorkBuddy 的用户级目录是用户数据目录下的 `skills`（本机为 `D:\Programs\WorkBuddy-Data\skills\eitan-hb`；旧版兼容路径 `~/.workbuddy/skills/eitan-hb`），项目级为 `.workbuddy/skills/eitan-hb`。`.codebuddy/skills` 只作为 CodeBuddy 宿主的副本保留。也可在 WorkBuddy 技能板块上传引擎 `exports/skills/` 下的 ZIP（包内以 `eitan-hb/` 开头）。

用户级发现位置取决于宿主配置。遵循用户的磁盘与安装授权，按实际宿主完成安装。每个宿主在新会话中选中 `eitan-hb` 后，先执行doctor，再验证一次真实制作与导出。
