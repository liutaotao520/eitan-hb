# 项目资料

项目使用 UTF-8 JSON 保存。服务接口使用 `revision` 控制并发更新，每次保存前先读取当前版本。

| 字段 | 含义 |
|---|---|
| id | 服务生成的项目 ID，编辑时保持原值 |
| title / subtitle | 项目名称与副标题 |
| scene | interior、exterior、culture、spa、hotel、exhibition |
| style | forest、paper、charcoal，作为品牌覆盖前的基础主题 |
| brand | 可选品牌对象，保存名称、Logo、色彩与字体 |
| client / location / area | 有依据的客户、地点、面积信息，缺失时保存为空字符串并在业主成品中省略 |
| brief | 项目简介和汇报目的 |
| revision | 当前保存版本，PUT 时回传 |
| slides | 按展示顺序排列的页面数组 |
| film | 可选独立镜头脚本；mode 为 ai_video 或 image_motion，shots 保存镜头，详见[镜头与动态背景](motion.md) |
| audio | 视频配乐开关 |
| created_at / updated_at | 服务记录的时间 |

每个 slide 包含稳定的 id、title、kicker、body、image、notes、duration、focus。layout 为 auto、cover、full 或 split，缺省 auto 时沿用既有页面顺序的布局规则。duration 以秒计。focus 的 x 和 y 为图片重点区域的百分比坐标，通常使用 50、50。页面的 notes 用于随成品提供的设计讲解，采用面向业主的完整文案。来源、核实事项和制作过程按 [制作与验收](workflow.md) 保存到独立内部资料。

图片先通过上传接口加入本地素材库，或选用 `/api/assets` 返回的 URL，再把 URL 写入 image。使用服务返回的图片路径，避免拼接未经验证的本地路径。

slide可增加video，使用已保存的 `/assets/videos/*.mp4`。网页进入该页时静音循环播放，离开时暂停，image提供封面与PDF、PPTX中的静态画面。独立HTML会内嵌视频，文件大小随视频素材增加。宣传片的镜头顺序和时长由film单独配置。选择 film.mode=image_motion 时，每个镜头提供image，film.shots与slides均不保留活动video引用，避免网页汇报继续请求视频；源视频文件可保留在资料中。


## 白板页面字段

仅为用户要求编排的白板图文版 PPTX 填写 `slides[].whiteboard`。页面继续保存原有的 `title`、`body`、`image`、`notes` 等字段，供现有版和网页使用。`whiteboard.layout` 设置该页在白板图文版中的用途。

| layout | 页面用途 | 细节图上限 |
|---|---|---:|
| `cover` | 概念封面 | 0 |
| `hero` | 空间主图 | 0 |
| `story` | 图文说明 | 1 |
| `collage` | 细节拼排，与主图合计最多三张 | 2 |
| `materials` | 材料观感和局部说明 | 3 |
| `closing` | 方案收束 | 1 |

`whiteboard` 可提供 `eyebrow`（引题）、`display_title`（白板显示标题）、`subtitle`、`caption`（主图图注）、`footer`、`signature`（收束短句）以及 `details`（细节数组）。按页面实际需要填写。每个细节可提供 `image`、`title`、`body`、`label`，其中 `image` 留空时采用页面主图。细节图使用已上传的项目素材路径。可用 `crop` 指定图像内局部，需要完整填写左上角坐标 `x`、`y` 和范围 `width`、`height`，各值使用 0 到 1 的相对比例。宽高至少为 0.001，裁切范围须落在图像内。

`whiteboard.image` 可指定当前白板页的主图，默认为原页面主图。设置 `whiteboard.fit` 为 `contain` 可完整呈现取景范围，为 `cover` 可填满图框。`whiteboard.crop` 可按上面的坐标规则指定取景范围，例如裁掉图稿的空白边。全景照片用 `whiteboard.focus` 设置 `x`、`y`（0 至 100）可单独调整此版式的构图。图纸、标识和带说明的图稿宜保留有效内容。省略 `whiteboard` 时，导出按已有页面和素材自动选取白板版式，保持项目顺序和页数。材料、尺寸和构造说明以用户提供或已核实的资料为准，只有效果图时说明可见观感。

## 品牌字段

brand可省略，已有项目按原主题展示。brand.name为品牌名称，brand.logo使用上传后的本地素材URL。brand.palette按需包含paper、ink、accent、muted、panel，各值使用#RRGGBB，省略字段从style继承。heading_font和body_font支持Noto Sans SC、Cormorant Garamond、Microsoft YaHei。

```json
{
  "brand": {
    "name": "岩炉毛孩乐园",
    "logo": "",
    "palette": {
      "paper": "#F4EAD9",
      "ink": "#2B2622",
      "accent": "#E8872B",
      "muted": "#8B6B56",
      "panel": "#D9C3A0"
    },
    "heading_font": "Cormorant Garamond",
    "body_font": "Noto Sans SC"
  }
}
```

颜色与名称以用户实际品牌资料为准，示例值用于说明数据结构。需要展示Logo时将logo填入实际上传素材URL。现有版 PPTX 沿用当前项目保存的主题与品牌色板。

## 本地 API

| 操作 | 接口 |
|---|---|
| 状态 | GET /api/status |
| 项目列表 | GET /api/projects |
| 读取项目 | GET /api/projects/{id} |
| 新建项目 | POST /api/projects，提交 title 与 scene |
| 保存项目 | PUT /api/projects/{id}，提交完整项目及 revision |
| 复制项目 | POST /api/projects/{id}/duplicate |
| 导入项目副本 | POST /api/projects/import，提交完整项目 JSON |
| 素材库 | GET /api/assets |
| 上传素材 | POST /api/uploads，提交 filename 与 base64 编码的 data |
| 创建导出任务 | POST /api/projects/{id}/export，提交 format 与 revision。PPTX 可选 pptx_layout |
| 查询任务 | GET /api/jobs/{id} |
| 导出记录 | GET /api/exports?project={id} |
| 汇报预览 | GET /present/{id} |

导出 `format` 支持 `html`、`mp4`、`pptx`、`pdf`。`pptx_layout` 是 PPTX 导出请求的选项，`classic` 为现有版和省略时的默认值，`whiteboard` 为白板图文版。页面字段 `slide.layout` 仍记录单页的构图。任务状态包含 queued、running、completed、broke。完成后的 files 数组给出 name 和 url。导出失败以具体任务状态为准。

## CLI 示例

在项目根目录的普通终端中运行，任务 ID 按当次工作命名。

```powershell
& '.\.venv\Scripts\python.exe' -B -s -X utf8 '.\tools\report_cli.py' list
& '.\.venv\Scripts\python.exe' -B -s -X utf8 '.\tools\report_cli.py' get sample-interior
& '.\.venv\Scripts\python.exe' -B -s -X utf8 '.\tools\report_cli.py' create --title '庭院住宅汇报' --scene interior
& '.\.venv\Scripts\python.exe' -B -s -X utf8 '.\tools\report_cli.py' edit sample-interior --set 'title=庭院住宅' --set 'slides.0.duration=5'
& '.\.venv\Scripts\python.exe' -B -s -X utf8 '.\tools\report_cli.py' export sample-interior --format mp4 --wait
```

运行维护脚本和临时分析时，遵循根目录 project-policy 的 run 流程。CLI 的 save 会保存完整项目 JSON，import 会创建独立副本。图片文件需要一并备份。
