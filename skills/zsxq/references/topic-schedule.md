# topic +schedule（定时发布主题）

对应操作：`topic +schedule`；MCP 调用见下方命令块。

创建或修改一条**定时发布任务**，让主题在未来指定时间自动发布到星球。指定任务 ID 时为修改已有任务（未提供的字段保持原值），不指定则创建新任务。

> [!CAUTION]
> 这是**写入操作** —— 任务到点会自动发布，内容对星球成员公开，且**发布时无需再次确认**。执行前必须向用户确认：
> 1. 目标星球（group_id 和星球名称）
> 2. 要发布的完整内容（修改任务时：要改动的字段）
> 3. 定时发布时间

> [!IMPORTANT]
> - 定时任务**每星球上限 10 个**（用 `topic +scheduled` 查看待执行数量）
> - 定时时间必须**晚于当前时间**且在**未来 14 天以内**（服务端窗口），时区为中国标准时间（+0800）
> - 定时发布仅支持 `talk` 普通主题；定时**回答**见 [topic-answer](topic-answer.md)

## 命令

<!-- cli-only:start -->

**CLI 通道：**

```bash
# 创建定时发布任务
zsxq-cli topic +schedule \
  --group-id 123456789 \
  --text "定时发布的内容" \
  --scheduled-time "2026-08-20 10:00"

# 带附件
zsxq-cli topic +schedule \
  --group-id 123456789 \
  --text "内容" \
  --files photo.jpg \
  --scheduled-time "2026-08-20T10:00:00"

# 修改已有任务（只改发布时间）
zsxq-cli topic +schedule \
  --group-id 123456789 \
  --job-id 888 \
  --scheduled-time "2026-08-21 09:00"
```

<!-- cli-only:end -->

**MCP 通道（`call_zsxq_api`）：**

创建定时任务：

```json
{"method": "POST", "path": "/v2/groups/123456789/scheduled_jobs", "body": {"req_data": {"topic": {"text": "定时发布的主题内容"}, "scheduled_time": "2026-09-20T10:00:00.000+0800"}}}
```

修改已有任务（先 `GET /v2/groups/{group_id}/scheduled_jobs` 找到该 job，未提供的字段按原值保留）：

```json
{"method": "PUT", "path": "/v2/groups/123456789/scheduled_jobs/777888999", "body": {"req_data": {"topic": {"text": "更新后的内容"}, "scheduled_time": "2026-09-21T10:00:00.000+0800"}}}
```

## 参数

| 参数 | 必填 | 说明 |
|------|------|------|
| `--group-id <id>` | **是** | 目标星球 ID |
| `--job-id <id>` | 否 | 定时任务 ID（从 `topic +scheduled` 获取）；提供时为修改模式 |
| `--text <text>` | 创建时**是** | 正文内容；修改模式省略则保留原内容 |
| `--files <paths>` | 否 | 附件路径，多个用逗号分隔；修改模式省略则保留原附件 |
| `--scheduled-time <time>` | 创建时**是** | 发布时间，UTC+8 毫秒格式，如 `2026-09-20T10:00:00.000+0800` |
| `--json` | 否 | 输出原始 JSON |

<!-- cli-only:start -->
CLI 通道还接受 `"2026-08-20 10:00"` / `"2026-08-20T10:00:00"` 这类人读格式，命令内部会转成 UTC+8 毫秒时间。
<!-- cli-only:end -->

### 通道映射

| CLI flag | HTTP 字段 |
|----------|-----------|
| `--group-id` | path `/v2/groups/{group_id}/scheduled_jobs` |
| `--job-id` | path（修改模式）`/v2/groups/{group_id}/scheduled_jobs/{job_id}` |
| `--text` | `req_data.topic.text` |
| `--files` | `req_data.topic.image_ids` / `req_data.topic.file_ids`（**附件上传仅 CLI 通道**，见 [endpoint-catalog](endpoint-catalog.md) 的「通道缺口」） |
| `--scheduled-time` | `req_data.scheduled_time`（UTC+8 毫秒格式，如 `2026-09-20T10:00:00.000+0800`；14 天窗口不变） |

## 输出

<!-- cli-only:start -->

成功后输出 `✓ Scheduled job saved` 及服务端返回的 JSON（`resp_data` 为空，**不含 job_id** —— 用 `topic +scheduled` 查看新任务的 job_id）；`--json` 模式仅输出 JSON。

<!-- cli-only:end -->

MCP 不返回 `job_id`，须用 `GET /v2/groups/{group_id}/scheduled_jobs` 查询。

## 推荐工作流

<!-- cli-only:start -->
**两通道步骤相同，仅调用形式不同**：查看任务用 CLI `topic +scheduled`。
<!-- cli-only:end -->
MCP 通道查看任务用 `GET /v2/groups/{group_id}/scheduled_jobs`；创建或修改用上方「## 命令」的调用块。

<!-- cli-only:start -->

```bash
# 第一步：保存 JSON 任务快照（修改含待覆盖字段）
zsxq-cli topic +scheduled --group-id 123456789 --json

# JSON 不含配额，另用默认表格读取配额
zsxq-cli topic +scheduled --group-id 123456789

# 第二步：把完整确认稿（内容 + 发布时间）交用户核对后执行
zsxq-cli topic +schedule \
  --group-id 123456789 \
  --text "确认后的内容" \
  --scheduled-time "2026-08-20 10:00"

# 第三步：用 JSON 回查并核对本次修改字段
zsxq-cli topic +scheduled --group-id 123456789 --json
```

<!-- cli-only:end -->

## 失败语义

发送前失败才不写入；明确拒绝可修正重试，其余中断按响应未知处理。写前记录匹配 `job_id`、近期主题 ID、请求/生效时间，修改另存待覆盖字段的结构化快照。响应未知按 [topic-scheduled](topic-scheduled.md) 回查：新建排除写前任务，新匹配仅作候选；修改核对原 `job_id` 与确认值，旧任务/原值不算成功。到点未命中按对应路径核对新对象与确认值；改期另核对原计划是否已发布并排除该来源。可见状态与请求结果分报，无法归因则未知、不重发。

## 错误说明

服务端返回的错误：

| 错误 | 原因 |
|------|------|
| 定时时间不晚于当前时间 | 服务端要求定时时间必须晚于当前时间，否则不能创建定时任务 |
| 定时时间超出 14 天 | 服务端窗口为未来 14 天以内，超出即被拒绝 |
| `code` / `msg`（服务端返回） | 服务端拒绝（如定时任务配额已满，每星球上限 10 个） |

<!-- cli-only:start -->

CLI 通道的本地参数校验提示：

| 错误 | 原因 |
|------|------|
| `请至少提供 --text 或 --files` | 创建模式没给内容 |
| `请提供 --scheduled-time（定时发布时间）` | 创建模式没给发布时间 |
| `修改时请至少提供 --scheduled-time、--text 或 --files 之一` | 修改模式三个都没给 |
| `无法解析时间 "..."，请使用 "2026-08-14 10:00" 或 "2026-08-14T10:00:00" 格式` | 时间格式不对 |
| `定时时间必须晚于当前时间（当前: ...）` | 时间已过（服务端会立即发布，CLI 拦截） |
| `定时时间必须在未来 14 天以内` | 超过服务端允许的 14 天窗口 |
| `未找到 job_id=... 的定时任务（可能已执行或不存在）` | 修改模式的任务 ID 不存在或已执行 |
| `定时回答任务暂不支持通过 +schedule 修改，请删除后重新创建（topic +answer --scheduled-time）` | 用 +schedule 修改了定时回答任务 |
| `API 错误(<code>): <msg>` | 服务端拒绝（如配额已满） |

<!-- cli-only:end -->

通用错误（401、参数缺失等）见 [auth-errors](auth-errors.md#常见错误处理)。

## 参考

- [topic-scheduled](topic-scheduled.md) — 查看待执行定时任务与配额
- [topic-unschedule](topic-unschedule.md) — 取消定时任务
- [topic-answer](topic-answer.md) — 定时回答
- [topic-create](topic-create.md) — 立即发布主题
- [SKILL.md](../SKILL.md) — 能力索引与安全规则
