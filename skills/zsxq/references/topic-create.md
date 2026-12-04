# topic +create（发布主题）

对应操作：`topic +create`；MCP 调用见下方命令块。

在指定星球内发布一条新主题（帖子）。

> [!IMPORTANT]
> - 支持 `talk`（普通帖子，默认）与 `q&a`（提问）两种类型；`task`、`solution` 类型暂不支持通过本操作创建。
> - 投票仅支持 `talk` 类型，不能与提问（`q&a`）同用。
> - 关联打卡任务仅支持 `talk` 类型，不能与提问（`q&a`）同用；`checkin_id` 从 [group-checkins](group-checkins.md) 查询。
> - 提问不能问自己；在配置了**提问费用**的星球（星主设置了最低提问金额）会创建失败 —— 本操作无法传提问金额参数，实测返回 `code 80105/80106`。

> [!CAUTION]
> 这是**公开写入操作** —— 发布后对星球成员可见。执行前必须向用户确认：
> 1. 目标星球（group_id 和星球名称）
> 2. 发布的内容与类型（普通帖子，可选投票或关联打卡任务 / 提问）
> 3. 投票主题：投票标题与全部选项；提问主题：向谁提问（对方 user_id）、是否匿名；关联打卡任务时：目标任务的名称与 checkin_id
> 4. 是否声明 AI 生成（AI 声明模式）
> 5. 排版或改写后须确认**完整稿**（标题、正文、标签、附件路径或宿主返回的 `image_ids` / `file_ids`），用户明确说“确认发布”才执行

## 命令

<!-- cli-only:start -->

**CLI 通道：**

```bash
# 发布一条主题
zsxq-cli topic +create \
  --group-id 123456789 \
  --text "示例主题正文内容"

# 带附件（图片/文件，逗号分隔）
zsxq-cli topic +create \
  --group-id 123456789 \
  --text "示例内容" \
  --files photo.jpg,report.pdf

# 声明内容为 AI 生成（等同 --ai-mode aigc）
zsxq-cli topic +create --group-id 123456789 --text "AI 生成的内容" --ai

# AI 声明模式：aigc / personal_perspective / none
zsxq-cli topic +create --group-id 123456789 --text "内容" --ai-mode personal_perspective

# 第一步：建票并保存响应中的真实 vote.uid
zsxq-cli api raw --method POST --path /v3/votes \
  --body '{"title":"你支持哪个方案？","options":[{"title":"方案A"},{"title":"方案B"},{"title":"方案C"}]}'
```

仅建票明确成功且已保存真实 `vote.uid` 后才执行第二步；失败或未知均不发帖。第二步以完整确认请求为底稿，只补入 `vote_uid`，标题、附件 ID、Markdown、AI 声明、打卡等保持确认值。极简示例仅适用于无其他字段的纯文本帖：

```bash
# 第二步：用已保存的真实 UID 和完整确认稿发帖
zsxq-cli api raw --method POST --path /v2/groups/123456789/topics \
  --body '{"type":"talk","text":"大家来投票","vote_uid":"已保存的真实UID"}'

# 本地附件投票帖保留封装命令
zsxq-cli topic +create \
  --group-id 123456789 \
  --text "大家来投票" \
  --files photo.jpg \
  --vote-title "你支持哪个方案？" \
  --vote-options "方案A,方案B,方案C"

# 关联打卡任务（仅 talk，需 zsxq-cli ≥ 0.5.1；checkin_id 从 group-checkins 查询）
zsxq-cli topic +create \
  --group-id 123456789 \
  --text "今日打卡" \
  --checkin-id 88888

# 向指定成员提问（q&a 主题）
zsxq-cli topic +create \
  --group-id 123456789 \
  --ask 77777 \
  --text "请问这个问题怎么解决？"

# 匿名提问
zsxq-cli topic +create --group-id 123456789 --ask 77777 --text "问题内容" --anonymous

# 正文按 markdown 渲染
zsxq-cli topic +create --group-id 123456789 --text "# 标题" --markdown

# 读取本地 .md 文件作为正文（按 markdown 发布，非附件上传）
zsxq-cli topic +create --group-id 123456789 --markdown-file article.md
```

<!-- cli-only:end -->

**MCP 通道（`call_zsxq_api`）：**

发布普通帖子（`talk`）：

```json
{"method": "POST", "path": "/v2/groups/123456789/topics", "body": {"req_data": {"type": "talk", "text": "示例主题正文内容"}}}
```

发布提问（`q&a` 类型）：

```json
{"method": "POST", "path": "/v2/groups/123456789/topics", "body": {"req_data": {"type": "q&a", "text": "请问这个问题怎么解决？", "questionee_id": "77777"}}}
```

关联打卡任务（`talk` 类型；`checkin_id` 为数字）：

```json
{"method": "POST", "path": "/v2/groups/123456789/topics", "body": {"req_data": {"type": "talk", "text": "今日打卡", "checkin_id": 88888}}}
```

带投票的帖子需两步 —— 先创建投票：

```json
{"method": "POST", "path": "/v3/votes", "body": {"req_data": {"title": "你支持哪个方案？", "options": [{"title": "方案A"}, {"title": "方案B"}]}}}
```

取响应中的 `vote.uid` 作为发帖 `req_data.vote_uid`。

## 参数

| 参数 | 必填 | 说明 |
|------|------|------|
| `--group-id <id>` | **是** | 目标星球 ID（从 `group +list` 获取） |
| `--text <text>` | 否* | 主题正文内容，支持 `\n` 换行（提问时必填） |
| `--title <text>`（隐藏参数） | 否 | 主题标题（可选）；`q&a` 主题不传 |
| `--files <paths>` | 否 | 附件路径，多个用逗号分隔（图片/文件）；提问主题不支持 |
| `--ai` / `--ai-mode <mode>` | 否 | AI 声明：取值 `aigc`（AI 生成）/ `personal_perspective`（个人观点）/ `none`（不声明）；简写开关等同 `aigc` |
| `--ask <user_id>` | 否 | 向指定成员提问，创建 `q&a` 主题；值为对方 user_id |
| `--anonymous` | 否 | 匿名提问（仅提问主题可用） |
| `--vote-title <title>` | 否 | 投票标题；提供时内联创建投票并关联主题（仅 talk，与提问互斥） |
| `--vote-options <list>` | 否 | 投票选项，逗号分隔、至少 2 个（选项内不能含逗号）；须与投票标题同时提供 |
| `--checkin-id <id>` | 否 | 关联打卡任务（仅 talk，与提问互斥）；任务 ID 从 [group-checkins](group-checkins.md) 查询 |
| `--markdown` | 否 | 正文按 markdown 渲染 |
| `--markdown-file <path>` | 否 | 读取本地 .md 文件作为正文发布（按 markdown，非附件上传）；与正文文本参数互斥 |
| `--json` | 否 | 输出原始 JSON（含新建 topic_id） |

\* 正文与投票标题至少提供其一；附件能力见 [endpoint-catalog](endpoint-catalog.md) 的「通道缺口」。

<!-- cli-only:start -->
CLI 通道下附件（`--files`）也可作为唯一内容来源。
<!-- cli-only:end -->

### 通道映射

| CLI flag | HTTP 字段 |
|----------|-----------|
| `--group-id` | path `/v2/groups/{group_id}/topics` |
| `--text` | `req_data.text` |
| `--title`（hidden） | `req_data.title` |
| `--markdown` | `req_data.text_type: "markdown"` |
| `--markdown-file` | 无对应字段 —— MCP 通道由 agent 自读文件内容作为 `req_data.text` 传入 |
| `--ai` / `--ai-mode` | `req_data.creation_statement` |
| `--ask` | `type: "q&a"` + `req_data.questionee_id` |
| `--anonymous` | `req_data.anonymous: true` |
| `--vote-title` / `--vote-options` | 先 `POST /v3/votes` 再带 `vote_uid` |
| `--checkin-id` | `req_data.checkin_id`（数字） |
| `--files` | **仅 CLI 通道**（附件上传缺口，见 [endpoint-catalog](endpoint-catalog.md) 的「通道缺口」） |

## 输出

<!-- cli-only:start -->
快捷命令成功后输出：

```
✓ Topic created
{
  "success": true,
  "topic": {
    "topic_id": "111222333444",
    "create_time": "2026-08-13T19:20:50.565+0800",
    "text": "示例主题正文内容",
    "title": "示例主题标题"
  }
}
```

`api raw` 无此提示行；命令成功后直接返回业务数据，新 ID 取 `topic.topic_id`。
<!-- cli-only:end -->

MCP 新 ID 为 `body.resp_data.topic.topic_id`：

```json
{"body": {"resp_data": {"topic": {"topic_id": "111222333444"}}}}
```

响应/详情核对状态、markdown、标签、打卡 `checkin_id`；两步投票核对预存 UID，封装投票核对标题和选项。

<!-- cli-only:start -->
CLI 校验用 `topic +detail`。
<!-- cli-only:end -->

## 推荐工作流

<!-- cli-only:start -->
下面每一步同时给出 CLI 通道的命令形式：bash 命令。
<!-- cli-only:end -->

**① 明确主题类型与目标**

确认类型、目标和星球（见 IMPORTANT）：`talk`（默认）/ 投票 / `q&a`：

<!-- cli-only:start -->

```bash
zsxq-cli group +list
```

<!-- cli-only:end -->

```json
{"method": "GET", "path": "/v2/groups"}
```

**② 准备正文（排版 / 标签 / 附件）**

按参数表整理，不臆造参数：

- **排版**：标题、分段、换行写入正文（`\n`；MCP 为 `req_data.text`）；标题简洁、结尾引导互动。“只排版，不改写”时保留观点与立场，仅调格式。
- **话题标签**：以 `<e type="hashtag" .../>` 内嵌正文（见 [topic-detail](topic-detail.md)）；建议先读 [星球现有标签](group-hashtags.md)，避免重复。
- **图片 / 文件**：MCP 不能上传附件；须由用户或宿主上传后传入 `image_ids` / `file_ids`，否则只能纯文本（见 [endpoint-catalog](endpoint-catalog.md)「通道缺口」）。@成员等富文本内嵌正文；能力以参数表为准。

<!-- cli-only:start -->
- **图片 / 文件**：附件上传仅 CLI 通道支持，用 `--files` 直接传本地路径。
<!-- cli-only:end -->

**③ 确认完整稿**

展示**完整确认稿**（标题、正文、标签、目标星球及附件；投票帖另含投票标题和全部选项），用户明确说“确认发布”才执行；默认不直接发帖。

**④ 发布**

确认后按上方命令发布：

<!-- cli-only:start -->

CLI 通道：

普通帖：

```bash
zsxq-cli topic +create --group-id <id> --text "确认后的正文"
```

投票帖已有全部附件 ID 时，先单独建票，保存 `vote.uid` 和完整发帖请求，再按失败语义只发一次帖：

```bash
zsxq-cli api raw --method POST --path /v3/votes \
  --body '{"title":"确认标题","options":[{"title":"选项A"},{"title":"选项B"}]}'
```

本地附件投票帖互斥使用封装命令，执行前不单独建票：

```bash
zsxq-cli topic +create --group-id <id> --text "确认后的正文" \
  --files photo.jpg --vote-title "确认标题" --vote-options "选项A,选项B"
```

<!-- cli-only:end -->

MCP（提问用 `type:"q&a"` + `questionee_id`；投票恢复在原确认请求 `req_data` 填入已保存的 `vote_uid`，其余字段不变，不能完整还原则停止）：

```json
{"method": "POST", "path": "/v2/groups/<group_id>/topics", "body": {"req_data": {"type": "talk", "text": "确认后的正文"}}}
```

**⑤ 发布后校验（可选）**

按返回 `topic_id` 拉 detail，按上方输出规则核对正文、标签和投票（见 [topic-detail](topic-detail.md)）：

<!-- cli-only:start -->

```bash
zsxq-cli topic +detail --topic-id <新建的 topic_id>
```

<!-- cli-only:end -->

```json
{"method": "GET", "path": "/v2/topics/<新建的 topic_id>/info"}
```

## 失败语义

写前记录近期 `topic_id`、请求时间；打卡帖另存目标[任务主题](group-checkins.md#打卡任务主题) ID。明确拒绝才未发布，可修正重试；响应未知按原列表回查，detail 核对作者、时间、标题、正文、附件、`checkin_id` 等确认字段；两步投票另核预存 UID。新匹配仅作候选，无请求关联凭据则本次未知、不重发。建票与发帖分记响应：发帖未发则主题未发布，建票仅响应不明才未知；仅发帖未发送/明确拒绝时可复用已有 `vote.uid` 重试，响应未知先回查；疑似建票但无 UID 时停止恢复、保持未知，不重跑建票。

<!-- cli-only:start -->
CLI 复用现有投票时，仅可还原完整确认请求（含附件 ID）才重放，否则停止；仅将投票替换为已有 `vote.uid`，保留标题、附件、格式、AI 声明、打卡等：

```bash
zsxq-cli api raw --method POST --path /v2/groups/<group_id>/topics \
  --body '{"type":"talk","text":"确认正文","vote_uid":"已有UID"}'
```
<!-- cli-only:end -->

## 错误说明

服务端返回的错误：

| 错误 | 原因 |
|------|------|
| `投票至少需要 2 个选项` / `投票选项不能为空` | 选项不足 2 个或含空项 |
| `问答内容不能超过 1000 字符` | 提问内容超长 |
| `code 80105`（MCP 通道看 `body.succeeded` / `body.code`） | 向自己提问（提问对象传了自己的 user_id） |
| `code 80106`（MCP 通道看 `body.succeeded` / `body.code`） | 服务端拒绝创建提问（实测于配置提问费用的星球；本操作无法传提问金额） |

<!-- cli-only:start -->
CLI 通道下 `80105` / `80106` 显示为 `MCP tool error`。
<!-- cli-only:end -->

<!-- cli-only:start -->

CLI 通道的本地参数校验提示：

| 错误 | 原因 |
|------|------|
| `--ai 和 --ai-mode 不能同时使用` | 两个 AI 声明参数同传 |
| `--ai-mode 取值必须是 aigc、personal_perspective 或 none` | `--ai-mode` 值非法 |
| `投票仅支持普通主题（talk），不能与 --ask 问答主题同时使用` | 投票与提问同用 |
| `--vote-title 和 --vote-options 必须同时提供` | 投票只给了标题或只给了选项 |
| `--anonymous 仅支持与 --ask 一起使用` | 没指定提问对象却要求匿名 |
| `问答主题不支持上传附件，请仅提供 --text` | 提问带了 `--files` |
| `问答主题必须提供 --text` | 提问没写内容 |
| `主题内容不能为空，请提供 --text、--files 或 --vote-title` | 内容、附件、投票全部为空 |
| `--text 和 --markdown-file 不能同时使用` | 两种正文来源同传 |
| `读取 markdown 文件失败: ...` | .md 文件读取失败 |

<!-- cli-only:end -->

通用错误（401、参数缺失、星球无权限发帖等）见 [auth-errors](auth-errors.md#常见错误处理)。

## 参考

- [group-checkins](group-checkins.md) — 查询打卡任务、获取 checkin_id
- [topic-reply](topic-reply.md) — 对已发主题评论
- [group-list](group-list.md) — 获取 group_id
- [SKILL.md](../SKILL.md) — 能力索引与安全规则
