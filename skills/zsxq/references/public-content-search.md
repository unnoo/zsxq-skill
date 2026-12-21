# 公开主题与文件搜索（public-content-search）

面向已登录用户：在服务端按当前用户推荐生成的候选星球中搜索公开主题或文件元数据；不开放匿名，不能指定任意星球。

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
| `keyword` | **是** | 去掉首尾空白后 1–128 字；命中边界见下 |
| `index` | 否 | 下一页索引；第一页为 `0`，下一页原样回传响应 `index`，勿自行加 1 或推算 |
| `count` | **是** | 每页 `1–30`；实际可能因公开条件或有效性过滤而少于请求数 |
| `scope` | 否 | 仅主题：`all`（默认）/ `group_owner` / `digests` |
| `order_by` | 否 | `default`（默认）/ `time`（从新到旧） |

### 通道映射

| 调用形式 | HTTP / 工具字段 |
|----------|-----------------|
| `path` | `/v2/search/public/topics` 或 `/v2/search/public/files` |
| `query` JSON | 同名参数：`keyword`、`index`、`count`，主题另含 `scope`、`order_by`，文件另含 `order_by` |
| `shape` / `fields` | `call_zsxq_api` 顶层裁剪参数，不放入 `query` |

禁止传 `group_id` / `group_ids` 或任何候选星球参数；携带时直接返回参数错误。

## 命中与公开边界

- **主题与文件**：`search_service` 复用现有主题索引，匹配 `content`（IK）和 `content.char_ngram`（候选过滤后若仅剩 1 个向量白名单星球且关键词不少于 2 字，可能叠加 KNN 条件）；不检索附件文本。文件按 `name` / `name.char_ngram` 匹配，仅返回元数据，不提供下载地址或正文；主题图片仅缩略图。
- **公开过滤（`xmq_api`）**：ES 命中后由 `xmq_api` 复核可见性与参与者状态。未加入且付费或需审核的星球只保留关键词出现在公开预览中的主题，正文最多 60 字、回答最多 30 字，URL 脱敏；免费免审核星球可返回完整可见文本（未加入 URL 仍脱敏），不因付费或审核获得额外权限。

## 输出

`body.resp_data` 含 `index`、`topics` 或 `files`、`intercepted_count`、`highlight_words`，风险关键词可能带 `risk_keyword_type`；空结果返回空数组。

- **主题**：`topic_id`、`topic_uid`、`group_id`、`group`、`type`、`create_time`、`tags`（空数组表示无标签）、可选 `title` 及 `talk` / `question` / `task` / `solution` 公开内容与缩略图；不含原图、`result.texts` 或 ES 高亮。
- **文件**：`file_id`、`name`、`type`、`size`、`create_time`、`topic_id`、`group_id`、`group`；不含下载地址、凭证、文件正文或主题内容。
- `index` 原样回传；`intercepted_count` 是重复/无效/公开条件过滤计数（不含预览未命中跳过项）；`highlight_words` 仅含用户关键词。

## 说明

- 仅登录用户可用；候选每次按当前用户重算、不缓存并去重（最多 500 个），调用方不能指定或扩充；空候选直接返回空数组，不调用 ES、不退化为全量搜索。
- 主题/文件分别按 `topic_id` / `file_id` 去重，同一星球允许多条；翻页按实体 ID 去重。
- 已加入星球无结果或不足，且用户未限定只看已加入星球或拒绝星球外推荐时，按 [discover-public-content](scenarios/discover-public-content.md) 补搜并附加入链接。
- 旧 `/v2/search/topics`、`/v2/search/files` 是受 MCP 拦截的成员搜索，不得改用或绕过；本接口只读，不加入、不下单、不支付。

## 错误说明

| 症状 | 处理 |
|------|------|
| 参数错误（`keyword` 为空/超 128 字、`count` 缺失/不在 1–30、`index` 非非负整数、`scope`/`order_by` 非法、携带 `group_id`/`group_ids`） | 修正一次，不循环重试；公开搜索不接受指定星球 |
| 未登录或认证失败 | 按 [auth-errors](auth-errors.md#常见错误处理) 处理，不提供匿名替代 |
| 空数组或命中敏感关键词 | 空数组为合法结果，不改搜全量或旧成员搜索；敏感词沿用现有处理与可选 `risk_keyword_type`，不绕过 |

通用错误（401、参数缺失等）见 [auth-errors](auth-errors.md#常见错误处理)。

## 参考

- [share-links](share-links.md) — 主题预览与星球加入链接
- [topic-search](topic-search.md) — 已加入星球内的成员搜索
