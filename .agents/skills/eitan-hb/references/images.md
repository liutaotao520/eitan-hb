# 参考图与图片生成

执行工具为引擎的 `tools/generate_assets.py`，由 Skill helper 的 `generate` 命令调用。本地服务地址、模型与凭据通过引擎配置管理。当前使用沧元算力 Seedream 5.5，完整模型ID为 `doubao-seedream-5-5-261028`。

## 读取参考

一张图可以同时包含品牌、空间和构图信息。查看原图后，记录哪些元素需要遵循，以及哪些内容属于创作补全。多张图逐一说明角色，例如参考1提供品牌配色，参考2提供空间材质与光线。空间关系与真实尺寸以已确认资料为依据。

将用户原图保存在引擎 `data/briefs/<项目标识>/references`，记录原始来源、用途与SHA-256。正式图片输出保存在 `assets/images`。上传展示素材可用 `cli upload <绝对图片路径>`，返回的URL用于项目页面。输入图片可从C盘只读获取，项目保存、缓存、生成图片和导出位于D盘。

用于展示的Logo先使用用户提供的原始标志。只有品牌拼图时，从图中提取候选并对照原图核验边缘、比例和文字，保留来源与处理记录。

## 请求数据

请求JSON保存到引擎 `data/briefs/<项目标识>/image-requests.json`。顶层 `reference_images` 为全部图片默认的参考路径列表，每个 `images` 项可以用自己的 `reference_images` 覆盖。省略时继承顶层，空数组表示该项纯文生图。每项支持1至10张参考图，按提示词中描述的顺序排列。

```json
{
  "project": "hearth-paw",
  "size": "1536x1024",
  "quality": "auto",
  "reference_images": ["D:/Projects/hearth-paw/references/space.png"],
  "images": [
    {
      "id": "hero",
      "filename": "hearth-paw-hero.png",
      "prompt": "以参考1的石材拱券、深色木梁、黑色铁艺与暖色壁炉光线为依据，制作宠物友好咖啡空间的横向概念图。保留一致的材质语言与温暖氛围，画面为标题预留留白。"
    }
  ]
}
```

两张参考时，将第二条绝对图片路径加入 `reference_images`，并在提示词中解释每张图片的用途。请求中的 `model` 省略时使用当前设置，显式填写时与本地保存的模型ID保持一致。

先用 helper `generate -- --request <请求JSON> --dry-run` 校验。实际生成用相同命令去掉 `--dry-run`。helper 的 `--task` 放在 `generate` 前。请求文件位于引擎项目内部，源参考图片可以位于其他可读取目录。

## 服务与结果核验

生图前读取本机 `/api/image-provider` 的公开状态。地址为 `https://ai.cangyuansuanli.cn`，缺少Key时请用户在本地 `/settings/images` 输入。Key由Windows DPAPI加密保存，代理使用公开配置与检查结果。

参考图片经验证后作为 `image` 数据URL发送到 `/v1/images/generations`。生成清单位于 `assets/image2-projects/<项目标识>.json`，记录参考来源、图片SHA-256和尺寸，及实际请求的服务、模型、提示词、输出参数和响应模型。缓存复用同时核对参考图哈希，替换参考图后重新判断结果。

支持 `1536x1024` 等符合模型限制的像素尺寸，以及1K、1.5K、2K、auto。每次生成一张PNG，使用b64_json、watermark=false和服务默认画质。下载前的响应由引擎加密缓存，下载中断使用同一响应恢复。pending响应或损坏缓存需要核对状态，保留请求次数与恢复记录。

查看实际图片，核对空间、构图、材质、品牌与参考角色。生成结果在清单中标记成功后，再将实际素材URL填入项目。未生成成功的图片保留待完成状态，交付说明与实际输出一致。

2026-11-15核对的参数来源见 [沧元算力模型参数](https://ai.cangyuansuanli.cn/api/pricing) 和 [Seedream 5.5 官方文档](https://console.volcengine.com/ark/region%3Acn-beijing/docs/seedream-5-5)。
