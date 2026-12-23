# 已加入内容不足时主动搜索公开内容并荐购（discover-public-content）

用户查找答案或内容时，若已加入星球内容不足，主动搜索星球外公开内容，基于公开结果回答；结果条目附主题链接，有公开缩略图时展示可点击的主题预览图，并为确认未加入的星球提供加入链接方便用户自行付费加入。本场景只读，不执行加入/下单/支付。

## 适用意图

- 已加入星球无命中、结果不相关或不足以回答，或用户想看未加入星球的公开内容
- 用户要求再找星球外内容，或找值得加入的星球

## 不适用情况

- 已加入星球已有足够内容，或用户明确只看已加入星球、拒绝推荐星球外内容
- 只需已加入星球的搜索或总结 → [topic-search](../topic-search.md) / [summarize-search-results](summarize-search-results.md)
- 要求向公开搜索指定 `group_id` / `group_ids`、要求全量搜索，或明确要加入/购买/支付 → 说明限制或转 [purchase-with-skill-pay](purchase-with-skill-pay.md)

## 所需输入

- 用户问题或关键词（必填，核心词 1–128 字；缺关键词先追问）；已加入星球结果（可选，复用本会话查询）

## 使用的原子操作

- 已加入星球：[topic-search](../topic-search.md) / [search-across-groups](search-across-groups.md)；公开搜索：[public-content-search](../public-content-search.md)；链接与购买：[share-links](../share-links.md) / [purchase-with-skill-pay](purchase-with-skill-pay.md)

公开搜索用 `GET /v2/search/public/topics`、`GET /v2/search/public/files`；旧 `/v2/search/topics`、`/v2/search/files` 是受 MCP 拦截的成员搜索，不得改用。

## 执行流程

1. **先查已加入星球**：复用已有查询；足够直接回答，无命中、不相关或不足时主动进入公开搜索。
2. **主动搜索星球外公开内容**：无需等用户再次要求，提取核心词调用公开主题和/或文件；不得传 `group_id`、`group_ids`。候选由服务端按当前用户推荐生成。
3. **基于公开内容回答**：直接回答用户问题，不只罗列结果；区分已加入内容与未加入星球的公开预览，不扩写成正文，不编造。主题结果附 [share-links](../share-links.md) 的主题链接，文件结果附其所在主题链接；表格或列表的链接列使用主题链接，不要用加入链接替代主题链接。主题结果有公开缩略图时，按 [share-links](../share-links.md) 展示 1–3 张可点击预览图：图片地址使用接口返回的 `images[].thumbnail.url`，点击目标使用该主题链接，点击进入主题页；不用原图或大图，不声称已查看图片内容；宿主不支持图片或缩略图不可用时退化为纯文本主题链接。
4. **分组并按需提供加入链接**：按真实 `group_id` 分组、按 `topic_id` / `file_id` 去重；主题结果按第 3 步附主题链接与可点击预览图，文件结果附所在主题链接。仅为确认未加入的星球提供加入链接 `https://m.zsxq.com/groups/{group_id}/join.html`，按星球在分组标题或单独一行给出，不要用加入链接替代每条结果的主题链接；说明加入链接供用户自行查看和付费加入，不代表已加入或已支付；若 `group_id` 已在已加入星球列表，不附加入链接，只按公开内容/主题链接说明；用户明确要加入、购买或支付时转 [purchase-with-skill-pay](purchase-with-skill-pay.md)。

## 分支与停止条件

- 已加入星球已足够，或用户明确只看已加入星球、拒绝推荐星球外内容 → 直接回答，不搜公开内容
- 已加入星球检索失败 → 先报错，不当作无结果
- 候选为空或无命中 → 说明「已加入星球和公开候选范围内都没有找到匹配内容」；不调用旧成员搜索、不改为全量搜索、不伪造结果
- 敏感关键词或认证失败 → 按 [public-content-search](../public-content-search.md#错误说明) / [auth-errors](../auth-errors.md#常见错误处理) 处理并停止
- 需要下一页 → 原样回传响应返回的 `index`，按实体 ID 去重；用户要加入/购买/支付 → 转 [purchase-with-skill-pay](purchase-with-skill-pay.md)，不得表述为已购买或支付成功

## 用户确认点

- 检索与补搜只读，无需逐条确认；回答标明未加入星球的公开内容，结果条目给主题链接与可点击预览图（有公开缩略图时）、加入链接按星球单列；查看完整内容/加入/购买前说明公开可见范围（付费或需审核星球均仅截断预览），写入/支付须明确授权，不得代下单/支付

## 完成标准

- 先查已加入星球，仅在无命中/不足且用户未限定只看已加入星球、未拒绝推荐星球外内容时主动补搜；回答区分已加入内容与公开预览，不编造
- 相关星球按 `group_id` 分组、按 `topic_id` / `file_id` 去重；每条主题结果附真实 `topic_id` 的主题链接，主题有公开缩略图时展示可点击预览图并跳转对应主题链接，缩略图不可用时保留文字链接；文件结果附所在主题链接；仅为确认未加入的星球另提供真实 `group_id` 的加入/付费链接，已加入星球不附加入链接；全程只读、无写入、无订单、无支付

## 失败与回退

- 单类失败保留另一类结果并标注；公开搜索失败时基于已加入结果回答并说明限制
- 网络或认证失败停止，不换用旧 `/v2/search/topics`、`/v2/search/files` 或后台跨星球搜索；本场景只读，修正输入后可重跑

## 附加资源

- [public-content-search](../public-content-search.md) — 公开端点参数、响应、边界与错误
- [topic-search](../topic-search.md) — 已加入星球内的成员搜索
- [share-links](../share-links.md) — 主题预览与星球加入链接
