# note +edit（编辑笔记）

对应操作：`note +edit`；MCP 调用见下方命令块。

编辑已有笔记的内容。未修改的字段自动保留。

> [!CAUTION]
> 这是**写入操作** —— 编辑后内容立即更新，原内容不可恢复。执行前必须向用户确认：
> 1. 目标笔记（note_id）及其当前内容
> 2. 修改后的内容（含附件变更，如有）

> [!IMPORTANT]
> 只能编辑自己创建的笔记，无法编辑他人的笔记。

## 命令

<!-- cli-only:start -->

**CLI 通道：**

```bash
# 修改笔记内容
zsxq-cli note +edit --note-id 444555666777 --text "新的笔记内容"

# JSON 格式输出
zsxq-cli note +edit --note-id 444555666777 --text "新的笔记内容" --json
```

<!-- cli-only:end -->

**MCP 通道（`call_zsxq_api`）：**

先读当前笔记（`image_ids` 无变动且当前为空时，第二步不发送该字段）：

```json
{"method": "GET", "path": "/v2/notes/555666777"}
```

再写入新内容：

```json
{"method": "PUT", "path": "/v2/notes/555666777", "body": {"req_data": {"text": "新内容"}}}
```

## 参数

| 参数 | 必填 | 说明 |
|------|------|------|
| `--note-id <id>` | **是** | 笔记 ID（从 `note +list` 获取） |
| `--text <text>` | 否 | 新内容（不传则保留原内容） |
| `--files <paths>` | 否 | 新附件，多个用逗号分隔（仅图片，替换原有附件） |
| `--clear-files` | 否 | 清除所有附件 |
| `--json` | 否 | 输出原始 JSON |

### 通道映射

| CLI flag | HTTP 字段 |
|----------|-----------|
| `--note-id` | path `/v2/notes/{note_id}`（GET 读当前值、PUT 写入同一路径） |
| `--text` | `req_data.text` |
| `--files` | `req_data.image_ids`（整体替换；**图片上传仅 CLI 通道**） |
| `--clear-files` | `req_data.image_ids: []`（置空） |
| `--json` | 无对应字段 —— MCP 通道恒为 `{success, status_code, body}` 信封，无格式开关 |

MCP 的 `image_ids` 先 `GET /v2/notes/{note_id}` 读当前值并原样回传，避免误清附件；当前为空且不改附件时不发送。

## 推荐工作流

先读当前内容确认，再写入。

<!-- cli-only:start -->

```bash
# 第一步：确认当前笔记内容
zsxq-cli note +detail --note-id 444555666777

# 第二步：确认无误后执行编辑
zsxq-cli note +edit --note-id 444555666777 --text "新的笔记内容"
```

<!-- cli-only:end -->

MCP 通道：

```json
{"method": "GET", "path": "/v2/notes/555666777"}
```

```json
{"method": "PUT", "path": "/v2/notes/555666777", "body": {"req_data": {"text": "新的笔记内容"}}}
```

## 失败语义

明确拒绝才未修改，可修正重试；响应未知用 [note-detail](note-detail.md) 读当前内容，仅报可见状态，无法归因本次则未知、不重发。

## 错误说明

通用错误（401、参数缺失、笔记不存在、403 无权限编辑他人笔记等）见 [auth-errors](auth-errors.md#常见错误处理)。

## 参考

- [note-detail](note-detail.md) — 编辑前查看笔记内容
- [note-create](note-create.md) — 创建笔记
- [SKILL.md](../SKILL.md) — 能力索引与安全规则
