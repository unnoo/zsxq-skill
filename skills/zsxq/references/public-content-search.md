# 公开主题与文件搜索（public-content-search）

面向已登录用户的公开内容发现：在当前用户推荐候选中按关键词搜索主题摘要或文件元数据。接口不开放匿名访问，也不能指定任意星球。

## 命令

<!-- cli-only:start -->

**CLI 通道：**

```bash
zsxq-cli api raw --method GET --path /v2/search/public/topics --query '{"keyword":"示例关键词","index":0,"count":10,"scope":"all","order_by":"default"}'

zsxq-cli api raw --method GET --path /v2/search/public/files --query '{"keyword":"示例关键词","index":0,"count":10,"order_by":"default"}'
```

<!-- cli-only:end -->

**MCP 通道（`call_zsxq_api`）：**

```json
{"method": "GET", "path": "/v2/search/public/topics", "query": {"keyword": "示例关键词", "index": 0, "count": 10, "scope": "all", "order_by": "default"}}
```

```json
{"method": "GET", "path": "/v2/search/public/files", "query": {"keyword": "示例关键词", "index": 0, "count": 10, "order_by": "default"}}
```

## 参数

| 参数 | 必填 | 说明 |
|------|------|------|
| `keyword` | **是** | 搜索关键词；去掉首尾空白后 1–128 字，支持 UTF-8；主题搜索按公开字段命中：免费且无需审核的星球匹配完整公开文本（`public_content`），付费、需审核或策略未知的星球只匹配公开预览文本（`public_preview_content`，正文最多 60 字、回答最多 30 字），不匹配完整正文、附件文本或向量；响应仅返回公开摘要/标题；文件搜索仅按文件名命中 |
| `index` | 否 | 翻页索引，非负整数；第一页为 `0`，下一页使用上次响应返回的 `index`；请原样回传，不要自行加 1 或推算 |
| `count` | 否 | 本页请求条数，范围 `1–30`；实际返回可能因公开条件或有效性过滤而少于请求数 |
| `scope` | 否 | 仅主题搜索支持：`all`（默认）、`group_owner`（星主）、`digests`（精华） |
| `order_by` | 否 | `default`（默认综合排序）或 `time`（按时间从新到旧） |

### 通道映射

| 调用形式 | HTTP / 工具字段 |
|----------|-----------------|
| `path` | `/v2/search/public/topics` 或 `/v2/search/public/files` |
| `query` JSON | 同名 query 参数：`keyword`、`index`、`count`、主题另含 `scope`、`order_by`，文件另含 `order_by` |
| `shape` / `fields` | 底层接口工具的顶层裁剪参数，不放入 `query` |

禁止传入 `group_id`、`group_ids` 或任何候选星球参数；携带时接口直接返回参数错误，不会扩大搜索范围。

## 输出

业务数据在 `body.resp_data`，外层包含 `index`、`topics` 或 `files`、`intercepted_count`、`highlight_words`；命中现有风险关键词规则时可按需返回可选 `risk_keyword_type`。

- `index`：下一页索引（不是当前页序号）；请原样回传，不要自行加 1 或推算
- `topics` / `files`：公开结果数组；空结果返回空数组，不返回错误
- `intercepted_count`：本次分页中因有效性、公开条件或重复而被过滤的数量；只作合计数，不推断具体原因
- `highlight_words`：只包含用户输入关键词，不包含正文高亮片段

主题结果保留 `topic_id`、`topic_uid`、`group_id`、`group`、`type`、`create_time`、`tags`（推荐标签，无标签为空数组）以及 `talk` / `question` / `task` / `solution` 的公开摘要和缩略图。付费或需要审批的星球只返回摘要；图片只返回缩略图，不返回原图；语音和文件不会因本接口获得额外访问权限。响应不包含 `result.texts` 或 ES 正文高亮片段。

文件结果只包含 `file_id`、`name`、`type`、`size`、`create_time`、`topic_id` 和所属公开 `group`。不返回下载地址、签名 URL、下载凭证、文件正文或主题标题，也不返回主题正文。

## 说明

- **仅已登录用户可用**；未登录按认证规则拒绝，不提供匿名搜索。
- 候选集合由服务端按当前用户重新生成：最多读取 50 个推荐星球和 200 条推荐主题，按 `group_id` 合并去重，最终最多 500 个星球。推荐星球优先，调用方不能指定或扩充候选。
- 服务端仅保留状态正常、非高风险、非锁定、非试运营、允许加入、允许搜索、允许分享、允许预览且允许推荐的星球；`search_limit` 不存在或为 `0` 时允许被搜索，为 `1` 或 `2` 时拒绝。除 `search_limit` 外，任一公开条件字段缺失或无法确认时按不满足处理。
- 每次请求重新计算候选和公开条件，不读取或写入结果缓存；候选为空时直接返回空数组，不调用 ES，也不退化为全量搜索。
- 主题和文件分别按 `topic_id` / `file_id` 去重；同一星球允许返回多条主题或文件。翻页时始终使用响应返回的 `index`，并按实体 ID 去重。
- 主题检索只匹配公开索引字段：免费且无需审核的星球匹配完整公开文本；付费、需要审批或策略未知的星球只匹配与响应摘要同口径的公开预览文本（正文最多 60 字、回答最多 30 字）。不匹配完整正文、附件文本或向量；响应只返回公开摘要，不返回正文、原图或正文高亮片段。
- 文件搜索只覆盖文件名，仅用于判断是否值得进一步了解，不提供下载能力。
- 已加入星球搜索无结果或不足以回答用户问题时，按 [discover-public-content](scenarios/discover-public-content.md) 主动补充搜索公开内容，基于公开摘要回答并提供星球加入链接。
- 旧 `/v2/search/topics`、`/v2/search/files` 是成员搜索路径且受 MCP 拦截，不得用于公开内容发现，也不得尝试绕过拦截。
- 本接口只读，不加入星球、不创建订单、不执行支付；需要加入或购买时交给对应场景并取得用户明确授权。

## 错误说明

| 症状 | 处理 |
|------|------|
| 关键词为空或超过 128 字 | 按参数错误处理，修正关键词后重试一次 |
| `count` 不在 1–30 或 `index` 不是非负整数 | 按参数错误处理，修正分页参数 |
| `scope`、`order_by` 不是允许值 | 按参数错误处理，使用文档列出的枚举 |
| 携带 `group_id` / `group_ids` | 删除候选参数；公开搜索不接受调用方指定星球 |
| 未登录或认证失败 | 说明需要登录，按 [auth-errors](auth-errors.md#常见错误处理) 处理，不提供匿名替代 |
| 返回空数组 | 属于合法结果（候选为空或关键词无命中）；不得改搜全量星球或换用旧成员搜索路径 |
| 命中敏感关键词 | 沿用现有敏感词处理与可选 `risk_keyword_type`，不绕过风险校验 |

通用错误（401、参数缺失等）见 [auth-errors](auth-errors.md#常见错误处理)。

## 参考

- [share-links](share-links.md) — 用真实 `group_id` / `topic_id` 拼接主题预览与星球链接
- [discover-public-content](scenarios/discover-public-content.md) — 已加入内容不足时的公开内容补充搜索、回答与加入链接
- [topic-search](topic-search.md) — 已加入星球内的成员搜索
- [SKILL.md](../SKILL.md) — 能力索引与安全规则
