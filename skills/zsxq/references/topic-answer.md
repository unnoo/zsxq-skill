# topic +answer（回答提问）

对应操作：`topic +answer`；MCP 调用见下方命令块。

对 `q&a` 类型的主题发布**官方回答**。仅适用于问答类主题，且每个问题只能回答一次。

> [!CAUTION]
> 这是**公开写入操作**，且**每个问题只能回答一次**，回答后无法修改。执行前必须向用户确认：
> 1. 目标主题（topic_id）及其问题内容
> 2. 回答的完整内容
> 3. 若为定时回答：发布时间（到点自动发布，无需再确认）与是否静默（仅提醒提问者）

> [!IMPORTANT]
> `+answer` 与 `+reply` 的区别：
> - `+answer`：发布"官方回答"，附加在问题下方，标记为已回答（`q&a` 专用，只能用一次）
> - `+reply`：发表普通评论，适用于所有类型主题，可发多条

> [!IMPORTANT]
> 定时回答：
> - 时间必须**晚于当前时间**且在**未来 14 天以内**；任务同样占用星球定时任务配额（每星球上限 10，见 [topic-scheduled](topic-scheduled.md)）
> - 定时回答任务到点自动发布，可用 `topic +unschedule` 取消；不支持经 `topic +schedule` 修改

## 命令

<!-- cli-only:start -->

**CLI 通道：**

```bash
# 回答一个提问
zsxq-cli topic +answer \
  --topic-id 111222333466 \
  --text "示例回答内容"

# JSON 格式输出
zsxq-cli topic +answer \
  --topic-id 111222333466 \
  --text "示例回答内容" \
  --json

# 带附件的回答
zsxq-cli topic +answer \
  --topic-id 111222333466 \
  --text "示例回答内容" \
  --files diagram.png

# 定时回答（到点自动发布）
zsxq-cli topic +answer \
  --topic-id 111222333466 \
  --text "定时回答内容" \
  --scheduled-time "2026-08-14 12:00"

# 定时静默回答（仅提醒提问者）
zsxq-cli topic +answer \
  --topic-id 111222333466 \
  --text "定时回答内容" \
  --scheduled-time "2026-08-14 12:00" \
  --silenced
```

<!-- cli-only:end -->

**MCP 通道（`call_zsxq_api`）：**

立即回答：

```json
{"method": "POST", "path": "/v2/topics/111222333444/answer", "body": {"req_data": {"text": "回答内容", "image_ids": []}}}
```

定时回答（`group_id` 先由主题详情 `GET /v2/topics/{topic_id}/info` 读取；目标主题必须是 `q&a`）：

```json
{"method": "POST", "path": "/v2/groups/123456789/scheduled_jobs", "body": {"req_data": {"answer": {"topic_id": "111222333444", "text": "回答内容", "silenced": false}, "scheduled_time": "2026-09-20T10:00:00.000+0800"}}}
```

## 参数

| 参数 | 必填 | 说明 |
|------|------|------|
| `--topic-id <id>` | **是** | 主题 ID（必须是 `q&a` 类型） |
| `--text <text>` | **是** | 回答正文 |
| `--files <paths>` | 否 | 附件路径；**不支持文件，仅图片**，且仅支持 1 张 |
| `--scheduled-time <time>` | 否 | 定时发布时间，UTC+8 毫秒格式，如 `2026-09-20T10:00:00.000+0800`；不传则立即回答 |
| `--silenced` | 否 | 静默回答：仅提醒提问者（仅与定时发布同用） |
| `--json` | 否 | 输出原始 JSON |

<!-- cli-only:start -->
CLI 通道还接受 `"2026-08-14 12:00"` / `"2026-08-14T12:00:00"` 这类人读格式，命令内部会转成 UTC+8 毫秒时间。
<!-- cli-only:end -->

### 通道映射

| CLI flag | HTTP 字段 |
|----------|-----------|
| `--topic-id` | path `/v2/topics/{topic_id}/answer`（立即回答）；`req_data.answer.topic_id`（定时回答） |
| `--text` | `req_data.text`（立即）；`req_data.answer.text`（定时） |
| `--files`（仅 1 张图片） | **仅 CLI 通道**（附件上传缺口，见 [endpoint-catalog](endpoint-catalog.md) 的「通道缺口」） |
| `--scheduled-time` | `req_data.scheduled_time`（UTC+8 毫秒格式，如 `2026-09-20T10:00:00.000+0800`；14 天窗口限制不变） |
| `--silenced` | `req_data.answer.silenced` |

## 推荐工作流

先确认主题类型，再发布。

<!-- cli-only:start -->
**两通道步骤相同，仅调用形式不同**：查主题类型用 CLI 通道的 `topic +detail`。
<!-- cli-only:end -->
MCP 通道查主题类型用 `GET /v2/topics/{topic_id}/info`（看 `type` 是否为 `q&a`）；发布回答用上方「## 命令」的调用块（无法上传附件；需带图时只能带入用户已上传的 `image_ids`，最多 1 个）。

<!-- cli-only:start -->

```bash
# 第一步：确认目标主题是 q&a 类型并核对问题内容
zsxq-cli topic +detail --topic-id 111222333466 --json
# 查看返回 JSON 中的 "type" 是否为 "q&a"

# 第二步：确认无误后发布回答
zsxq-cli topic +answer \
  --topic-id 111222333466 \
  --text "示例回答内容"
```

如果不知道有哪些待回答的提问，先列一下：

```bash
# 自己发起的未回答提问
zsxq-cli api call get_self_question_topics --params '{"topic_filter":"unanswered","count":20}'

# 别人向我发起的未回答提问
zsxq-cli api call get_self_answer_topics --params '{"topic_filter":"unanswered","count":20}'
```

<!-- cli-only:end -->

MCP 通道对应调用：

```json
{"method": "GET", "path": "/v2/users/self/topics/questions", "query": {"filter": "unanswered", "count": 20}}
```

```json
{"method": "GET", "path": "/v2/users/self/topics/answers", "query": {"filter": "unanswered", "count": 20}}
```

> 两个查询都支持在 `query` 里传 `filter: "answered"` 查看已回答记录。

<!-- cli-only:start -->

> CLI 通道对应 `get_self_question_topics` / `get_self_answer_topics` 的 `topic_filter:"answered"`。

<!-- cli-only:end -->

## 失败语义

明确拒绝才未写入：不消耗每题一次额度或创建定时任务，可修正重试。响应未知时：立即回答按 `answered` 分页找 `topic_id`，再以 [topic-detail](topic-detail.md) 的回答字段核对正文、图片和确认稿，图片不可读仍未知；匹配只证明当前可见，不能归因本次。定时回答写前记录匹配任务 `job_id`、时间、静默快照；按 [topic-scheduled](topic-scheduled.md) 回查，新任务仅作候选并核对确认稿，旧任务仍在/消失均不归因本次。到点未命中时，即使回答符合确认稿也只报当前可见，本次未知。未确认前不重发。

## 错误说明

服务端返回的错误：

| 错误 | 原因 |
|------|------|
| `问题已回答` | 该主题已有官方回答 —— 每题只能回答一次 |
| `topic is not q&a` | 主题类型不是提问；普通主题请改用评论（[topic-reply](topic-reply.md)） |
| 回答仅支持 1 张图片 | 服务端限制：回答最多 1 张图片（`image_ids` 最多 1 个，不接受文件）；MCP 通道无法上传附件，只能带入用户已上传的 id |

<!-- cli-only:start -->

CLI 通道的本地参数校验提示：

| 错误 | 原因 |
|------|------|
| `回答仅支持上传 1 张图片` | 附件传了多张图片（逗号分隔） |
| `回答仅支持上传图片，不支持文件: <path>` | 附件传了非图片文件（如 PDF） |
| `--silenced 仅支持与 --scheduled-time 一起使用` | 立即回答却要求静默 |
| `定时回答仅支持问答主题（当前: <type>），普通主题请使用 topic +reply 或 topic +schedule` | 定时回答只用于 `q&a` |
| `无法解析时间 "..."，请使用 "2026-08-14 10:00" 或 "2026-08-14T10:00:00" 格式` | 时间格式不对 |
| `定时时间必须晚于当前时间（当前: ...）` / `定时时间必须在未来 14 天以内` | 时间超出允许窗口 |

<!-- cli-only:end -->

通用错误（401、参数缺失、主题不存在等）见 [auth-errors](auth-errors.md#常见错误处理)。

## 参考

- [topic-reply](topic-reply.md) — 发表普通评论（适用于所有类型）
- [topic-detail](topic-detail.md) — 查看主题详情和类型
- [topic-schedule](topic-schedule.md) — 定时发布主题
- [topic-unschedule](topic-unschedule.md) — 取消定时回答任务
- [SKILL.md](../SKILL.md) — 能力索引与安全规则
