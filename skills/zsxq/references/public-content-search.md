# 星球外主题与文件搜索（public-content-search）

面向已登录用户：按推荐候选星球搜索星球外主题或文件元数据，不开放匿名。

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
| `keyword` | **是** | 去首尾空白后 1–128 字；命中边界见下 |
| `index` | 否 | 首页为 `0`；下一页原样回传响应 `index`，勿自行加 1 或推算 |
| `count` | **是** | 每页 `1–30`；实际可能因可见性条件/有效性过滤少于请求数 |
| `scope` | 否 | 仅主题：`all`（默认）/ `group_owner` / `digests` |
| `order_by` | 否 | `default`（默认）/ `time`（从新到旧） |

### 通道映射

| 调用形式 | HTTP / 工具字段 |
|----------|-----------------|
| `path` | `/v2/search/public/topics` 或 `/v2/search/public/files` |
| `query` JSON | 同名参数（各自字段） |
| `shape` / `fields` | `call_zsxq_api` 顶层裁剪参数，不放入 `query` |

禁止传 `group_id` / `group_ids` 等候选星球参数，携带即参数错误。

## 命中与可见性边界

- **主题与文件**：主题通常按 `content`（IK）和 `content.char_ngram` 匹配（特定单候选可能叠加 KNN），不检索附件文本；文件按 `name` / `name.char_ngram` 匹配，仅元数据，无下载地址/正文；图片仅缩略图。
- **可见性过滤（`xmq_api`）**：命中后 `xmq_api` 复核可见性与参与状态。付费或需审核星球的星球外可见结果（无论是否已加入）按正文最多 60 字、回答最多 30 字截断；其中未加入的只保留关键词出现在访客预览中的主题。所有未加入星球的结果均脱敏 URL；免费免审核星球返回完整可见文本。

## 输出

`body.resp_data` 含 `index`、`topics` 或 `files`、`intercepted_count`、`highlight_words`，风险词可带 `risk_keyword_type`；空结果返回空数组。

- **主题**：`topic_id`、`topic_uid`、`group_id`、`group`、`type`、`create_time`、`tags`（推荐理由标签，空数组表示无推荐标签）、可选 `title`、`digested` / `sticky` / `anonymous` 及 `talk` / `question` / `task` / `solution` / `answer` 星球外可见内容与缩略图（`images[].thumbnail.url` / `width` / `height`）；不含原图、`result.texts` 或 ES 高亮。
- **文件**：`file_id`、`name`、`type`、`size`、`create_time`、`topic_id`、`group_id`、`group`；无下载地址、凭证、文件正文或主题内容。
- `index` 原样回传；`intercepted_count` 为重复/无效/可见性条件过滤计数（不含预览未命中跳过项）；`highlight_words` 仅含用户关键词。

## 说明

- 候选实时重算、去重（最多 500 个），不可指定/扩充；空候选返回空数组，不调 ES、不退化全量。
- 主题/文件分别按 `topic_id` / `file_id` 去重，同星球允许多条；翻页按实体 ID 去重。
- 已加入无结果或不足，且用户未限定只看已加入星球、未拒绝推荐星球外内容时，按 [discover-public-content](scenarios/discover-public-content.md) 补搜；结果条目附主题链接，有访客预览缩略图时按 [share-links](share-links.md) 展示可点击主题预览图，仅对确认未加入星球另附加入链接。
- 旧 `/v2/search/topics`、`/v2/search/files` 是受 MCP 拦截的成员搜索，不得改用或绕过；本接口只读，不加入、不下单、不支付。

## 错误说明

| 症状 | 处理 |
|------|------|
| 参数错误（`keyword` 为空/超 128 字、`count` 缺失/不在 1–30、`index` 非非负整数、`scope`/`order_by` 非法、携带 `group_id`/`group_ids`） | 修正一次，不循环重试；不接受指定星球 |
| 未登录或认证失败 | 按 [auth-errors](auth-errors.md#常见错误处理) 处理，不提供匿名替代 |
| 空数组或命中敏感关键词 | 空数组为合法结果，不改搜全量或旧成员搜索；敏感词沿用现有处理与可选 `risk_keyword_type`，不绕过 |

通用错误（401、参数缺失等）见 [auth-errors](auth-errors.md#常见错误处理)。

## 参考

- [share-links](share-links.md) — 主题与星球链接
- [topic-search](topic-search.md) — 已加入星球内搜索
