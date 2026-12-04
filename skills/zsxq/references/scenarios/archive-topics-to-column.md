# 批量收录主题到专栏（archive-topics-to-column）

把最新 N 条主题收录进专栏。**归属全量替换：先读现有、并入目标、整表回设，避免踢出其他专栏。确认目标与清单后逐条执行，写入间隔约 2 秒。**

## 适用意图

- 「把星球「XXX」最新的 20 条主题收录进专栏「YYY」」
- 「把最近这批活动帖归档到某个专栏」
- 「定期把优质新内容收录进常设专栏」

## 不适用情况

- 只收录单条主题 → 直接用 [topic-attached-columns](../topic-attached-columns.md) 原子操作，无需场景
- 从专栏移除主题、调整专栏内主题顺序 → 不属于本场景
- 目标星球尚未开通任何专栏且用户**拒绝创建** → 专栏为空时本场景会询问用户是否创建，用户拒绝则停止

## 所需输入

- 星球名称或 `group_id`
- 数量 N（收录最新的 N 条主题）
- 目标专栏名称（或直接给 `column_id`）

## 使用的原子操作

| 操作 | reference | 在本场景中的作用 |
|------|-----------|-----------------|
| 搜索星球 / 列出星球 | [group-list](../group-list.md)（或 `search_groups`） | 由星球名拿到 `group_id` |
| 浏览星球主题 | [group-topics](../group-topics.md) | 取最新 N 条主题的 `topic_id` |
| 专栏列表 | [group-columns](../group-columns.md) | 按专栏名找到 `column_id`，并看现有主题数 |
| 创建专栏 | [group-column-create](../group-column-create.md) | 专栏为空或找不到目标专栏时，按用户确认创建新专栏 |
| 读取 / 设置主题所属专栏 | [topic-attached-columns](../topic-attached-columns.md) | 逐条以「读现有→并入→整表回设」把主题并入目标专栏 |

## 执行流程

### 第一步：确定星球，拿到 group_id

按星球名搜索（`search_groups`）或 `group +list`（见 [group-list](../group-list.md)）。名称命中多个相似星球时，列出候选（`group_id` + 名称）让用户确认，不要默认取第一个。

### 第二步：取最新 N 条主题的 topic_id

用 `group +topics`（MCP：`GET /v2/groups/<id>/topics`，query `count`；见 [group-topics](../group-topics.md)），按时间倒序收集每条的 `topic_id` 与标题。单次最多返回 30 条，N > 30 时取本页最后一条的 `create_time` 作为下一页的 `end_time` 翻页累积到 N 条。

### 第三步：确定目标专栏（含创建）

**3a. 拉取专栏列表**：MCP `GET /v2/groups/<group_id>/columns`（见 [group-columns](../group-columns.md)）。

**3b. 专栏列表为空**（`columns[]` 为空数组）：

告知用户「该星球暂无专栏」。询问：

> 是否需要创建一个新专栏？提供专栏名称即可，创建后继续收录流程。

- 用户提供名称 → 按 [group-column-create](../group-column-create.md) 创建（MCP：`POST /v2/groups/<group_id>/columns`，body `{"req_data":{"name":"…"}}`），拿到返回的 `column_id`（`topics_count` 为 0），跳至第四步
- 用户拒绝 → 停止（见「分支与停止条件」）

**3c. 专栏列表非空但找不到目标**：

遍历 `columns[]` 用 `name` 匹配用户指定的专栏名。匹配不到时：

> 未找到专栏「XXX」。是否需要创建？

- 用户同意 → 创建后继续
- 用户拒绝 → 停止

**3d. 命中多个同名专栏**：列出候选（`column_id` + `name` + `topics_count`）让用户确认唯一目标。

**3e. 正常命中**：取 `column_id`，记下 `statistics.topics_count`。

### 第四步：展示清单，等待确认

汇总给用户：目标专栏（名称 + `column_id`）、待收录的 N 条主题清单（`topic_id` + 标题）、以及容量预估「现有 `topics_count` + N 是否超过 100」。**这里是写入前的停止点，未获明确同意前不执行任何收录。**

### 第五步：逐条「读-并-回设」并报告

用户确认后逐条按 [topic-attached-columns](../topic-attached-columns.md)「读现有 → 并入去重 → 整表回设」；写入间隔约 2 秒。发送前记录该主题已开始，逐条报告成功、部分成功、明确拒绝/失败或未知，不把未知算作失败。

> 切勿直接 `POST '{"column_ids":[<目标>]}'` —— 那会把主题从其它专栏移除。必须并入现有集合后整表回设。

## 分支与停止条件

- **主题为空**：`group +topics` 没返回任何主题 → 报告「无可收录主题」，结束
- **星球名命中多个**：列出候选让用户选定唯一星球
- **专栏列表为空**：询问用户是否创建新专栏。同意 → 创建后继续收录；拒绝 → 停止
- **专栏找不到**：列出已有专栏供参考，询问用户是选择已有专栏、创建新专栏还是放弃
- **专栏名命中多个**：列出候选让用户选定唯一目标
- **N > 30**：`group +topics` 需翻页累积，凑够 N 条再进入收录
- **容量超限**：预估超每栏 100 条先请用户减量或换栏；上限错误按下方失败语义处理
- **限流**：只读退避重试；写入仅明确未执行才重试，未知只回查，保持请求间隔

## 用户确认点

1. **批量收录前**（第四步）：列出目标专栏（名称 + `column_id`）与完整待收录主题清单（`topic_id` + 标题），取得明确同意后才开始写入
2. **创建专栏前**（第三步 3b/3c）：专栏为空或找不到时，向用户确认是否创建及专栏名称，取得同意后才调用创建接口
3. 若第一步命中多个星球、或第三步命中多个同名专栏：先确认唯一目标，再继续

## 完成标准

- 每条均标为成功、部分成功、明确拒绝/失败、未知或未尝试
- 成功项已读回实际归属确认；不能仅凭 `topics_count` 增量归因本次
- 汇总列各项 `topic_id`、结果及原因；部分成功列实际变更，未知项单列且未重发

## 失败与回退

- 各条独立；明确未执行项可修正重试，响应未知按原 `topic_id` 重读归属、单列未知，不重发
- 上限错误停止后续并重读，分别报告当前归属与本次结果；仅可归因本次的变更才报部分成功，明确无变更报失败，回查失败或无法归因则未知，未发送项标未尝试
- 已在目标专栏时整表不变；续跑只处理未发送或明确未执行项，先重读归属并按确认意图重建，变化重新确认
- 无整体事务，不能把所有中断项当作未收录

## 附加资源

- [topic-attached-columns](../topic-attached-columns.md) — 读取/设置主题所属专栏的原子操作（含 CAUTION / 替换语义 / 100 条上限）
- [group-columns](../group-columns.md) — 专栏列表与按名找 `column_id`
- [group-column-create](../group-column-create.md) — 创建新专栏
- [group-topics](../group-topics.md) — 取最新主题的 `topic_id`
- [group-list](../group-list.md) — 获取 `group_id`
- [curate-digest-and-tags](curate-digest-and-tags.md) — 精华归档可与本场景搭配
- [auth-errors](../auth-errors.md) — 认证与常见错误
