# 精华与标签整理（curate-digest-and-tags）

初筛星球主题，精读候选后建议加精/打标签；**先给确认清单，确认后才写入**。

## 适用意图

- 「帮我把「星球名」最近的主题整理一下，该加精的加精、该打标签的打标签」
- 「看看最近哪些帖子值得设为精华」
- 「把优质内容沉淀成星球资产 / 整理精华和标签」
- 星主想定期归拢优质内容与分类

## 不适用情况

- 已有一批明确的主题、只想批量打标签而不做加精判断 → [batch-tag-topics](batch-tag-topics.md)
- 只想看某个标签下有哪些主题 → [group-hashtags](../group-hashtags.md)（配合 `get_hashtag_topics`）
- 按关键词找特定内容 → [topic-search](../topic-search.md)
- 非星主账户：可产出建议清单，但加精/改标签的执行需要相应权限（见[完成标准](#完成标准)）

## 所需输入

- **星球名称或 `group_id`**（必填）：名称先定位
- 检查数量或日期窗口均可选：无日期默认最近 20；有日期仅在用户指定数量时限量；单页上限 30，更多翻页
- 加精候选数量（可选，默认 5–8；指定 1 条则只选 1 条）
- 权限：设精华需**星主**；打标签需**主题作者或星主**

## 使用的原子操作

| 操作 | reference | 在本场景中的作用 |
|------|-----------|-----------------|
| `group +topics` | [../group-topics.md](../group-topics.md) | 按数量或日期窗口拉主题并初筛；`digested` 可先剔除已精华项 |
| `group-checkins` | [../group-checkins.md](../group-checkins.md) | 指定打卡任务时定位 ID 并读任务主题 |
| `topic +detail` | [../topic-detail.md](../topic-detail.md) | 对候选拉完整正文判断是否值得加精；打标签前读该主题**现有标签** |
| `group +hashtags` | [../group-hashtags.md](../group-hashtags.md) | 按需查现有词表并复用 |
| `set_topic_digested` | [../topic-digest.md](../topic-digest.md) | 写入：将主题设为精华（星主权限） |
| `set_topic_tags` | [../topic-tags.md](../topic-tags.md) | 写入：设置标签（`titles` 为完整标签集合，**覆盖而非追加**） |

## 执行流程

### 第一步：定位星球

已给日期先校验，倒置/未开始则停，不查星球。名称按 [group-list](../group-list.md) 完整列表消歧，多命中确认，不取首个。

### 第二步：拉主题做初筛（只读）

普通主题用 `group +topics`；打卡按 [compose-operations-report](compose-operations-report.md) 第 2 步确认范围，明确 ID 直读，按名称消歧，同名/未读全先确认，不拿普通帖代替。无日期取最近 N（默认 20），首读前固定截点，各流首个 `end_time` 相同；有日期才校验窗口/时区/截点并分页去重，仅指定 N 时限量，否则读全。多任务按 `create_time` 全局倒序归并去重：先读各首页，按各流最大项归并、页尽续页；取满 N 且各流下一项均旧于第 N 条即停，否则续读并披露缺口。N 与推荐数分开。初筛：

- **A 类（加精候选，默认 5–8 条）**：有价值、可沉淀的主题；先剔除 `digested=true` 的已精华项。
- **B 类（打标签候选）**：内容主题明确、适合归类的主题。

> 列表不含标签；B 类仅为预判，是否缺标签须 detail 确认。

### 第三步：查现有标签（只读）

仅需要标签建议时用 `group +hashtags`（MCP：`GET /v2/groups/<id>/hashtags`）读现有标签并优先复用；无标签需求时跳过 B 类和标签查询。建议请求直接交付，只有用户表达加精/打标签执行意图才请求写入确认。

### 第四步：拉详情、生成建议清单（只读）

- **A 类**逐条 detail：读全文判断加精价值，并复核 `digested`。
- **需打标签项**：detail 读内联现有标签并并入最终集合；`set_topic_tags` 覆盖式，不漏旧标签。
- 产出**确认清单**（表格）：主题标题 | `topic_id` | 建议操作（加精 / 打标签 / 两者） | 建议的完整标签集合 | 原因说明。

### 第五步：用户确认后执行（写入）

确认后逐项执行；按 `topic_id` + 动作分别记录发送状态和结果，发下一项前先记上一项结果：

- 加精 → `set_topic_digested`（`digested: true`），见 [topic-digest](../topic-digest.md)
- 打标签 → `set_topic_tags`（`titles` 传**完整标签集合**，含需保留的旧标签），见 [topic-tags](../topic-tags.md)

## 分支与停止条件

- 按所选普通/打卡范围的结果判空；仅报实际窗口/样本无候选，未读全标缺口，不称全星球无主题
- A 类不足按实际，过多先缩小范围
- 拉详情发现某 A 类主题**已是精华** → 从加精清单剔除并标注
- 预判的 B 类拉详情后发现**已有合理标签** → 从打标签清单剔除
- 当前账户非星主/无权限 → 见[完成标准](#完成标准)；执行时的权限错误见 [topic-digest](../topic-digest.md#错误说明) / [topic-tags](../topic-tags.md#错误说明)
- 限流：只读退避重试；写入仅明确未执行重试，未知只回查
- 用户只要建议清单、暂不执行 → 第四步结束

## 用户确认点

1. 星球定位有歧义时：确认目标 `group`
2. **写入前**：展示清单（标题/操作/完整标签/原因），取得明确同意
3. **打标签**确认 `titles` 为覆盖式完整集合并保留旧标签（见 [topic-tags](../topic-tags.md) 的 `> [!CAUTION]`）
4. **加精**特别确认：设为精华会进入星球精华列表（见 [topic-digest](../topic-digest.md) 的 `> [!CAUTION]`）

## 完成标准

- 已确认加精项 `digested=true`；标签为确认的完整集合
- 未确认主题不动
- 回执列加精、标签、跳过及未知项和原因
- 无权限账户只交建议清单，执行需有权限账户

## 失败与回退

- 加精/打标签逐条独立，失败互不影响（见 [topic-digest](../topic-digest.md#失败语义) / [topic-tags](../topic-tags.md#失败语义)）
- 打标签重跑传**完整集合**，不叠加或重复
- 续跑仅处理未发送或明确拒绝项，未知只回查；重读标签并按确认增删重建，变化再确认

## 附加资源

- 纯批量打标签（不做加精判断的批量整理）：[batch-tag-topics](batch-tag-topics.md)
- 设置/取消精华：[topic-digest](../topic-digest.md)
- 设置主题标签：[topic-tags](../topic-tags.md)
- 浏览星球主题：[group-topics](../group-topics.md)
- 查看星球标签：[group-hashtags](../group-hashtags.md)
- 主题详情：[topic-detail](../topic-detail.md)
- 认证与常见错误：[auth-errors](../auth-errors.md)
