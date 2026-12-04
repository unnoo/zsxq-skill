# group 创建专栏（底层 HTTP 接口）

在指定星球中创建新专栏。该能力未封装为 shortcut，需直接调用底层 HTTP 接口。

对应操作：`POST /v2/groups/<group_id>/columns`；MCP 调用见下方命令块。

> [!CAUTION]
> 创建专栏是**写入操作**，执行前必须向用户确认：
> 1. 目标星球（`group_id` + 名称）
> 2. 专栏名称（`name`）
> 3. 操作身份具备权限（星主、合伙人或管理员）

## 命令

<!-- cli-only:start -->

**CLI 通道：**

```bash
# 创建专栏
zsxq-cli api raw --method POST \
  --path /v2/groups/<group_id>/columns \
  --body '{"name":"专栏名称"}'

# 示例
zsxq-cli api raw --method POST \
  --path /v2/groups/888888888/columns \
  --body '{"name":"精华归档"}'
```

<!-- cli-only:end -->

**MCP 通道（`call_zsxq_api`）：**

```json
{"method": "POST", "path": "/v2/groups/123456789/columns", "body": {"req_data": {"name": "专栏名称"}}}
```

> **请求体**：MCP 通道不会自动包装，必须显式写成 `body.req_data`。

<!-- cli-only:start -->
> **请求体**：CLI 通道的 `api raw` 会自动包装 `req_data`，无需手写这一层。
<!-- cli-only:end -->

## 参数

| 参数 | 必填 | 说明 |
|------|------|------|
| `<group_id>` | **是** | 星球 ID（拼接到 URL 路径中，从 `group +list` 获取） |
| `name` | **是** | 专栏名称（请求体字段） |

### 通道映射

| CLI 形式 | HTTP 字段 |
|----------|-----------|
| `<group_id>`（路径） | path `/v2/groups/{group_id}/columns` |
| 请求体 `{"name":…}` | `body.req_data.name`（MCP 通道需显式包 `req_data`） |

## 输出

成功时返回新创建的专栏对象（含 `column_id`）：

```json
{
  "body": {
    "resp_data": {
      "column": {
        "column_id": 888888888001,
        "name": "精华归档",
        "cover_url": "https://file.zsxq.com/column_cover.png",
        "create_time": "2025-01-01T00:00:00.000+0800",
        "statistics": {
          "topics_count": 0
        }
      }
    },
    "succeeded": true
  },
  "status_code": 200,
  "success": true
}
```

`column` 对象字段：

| 字段 | 说明 |
|------|------|
| `column_id` | 专栏 ID，后续收录主题、浏览专栏内容时使用 |
| `name` | 专栏名称 |
| `statistics.topics_count` | 专栏内主题数（新创建为 0） |
| `create_time` | 专栏创建时间 |
| `cover_url` | 专栏默认封面图链接 |

MCP 通道恒为 `{success, status_code, body}` 信封，业务数据在 `body.resp_data.column`。

## 推荐工作流

各步骤的调用形式见上方「## 命令」的调用块。

<!-- cli-only:start -->

```bash
# 1. 确定目标星球
zsxq-cli group +list

# 2. 创建专栏
zsxq-cli api raw --method POST \
  --path /v2/groups/<group_id>/columns \
  --body '{"name":"专栏名称"}'

# 3. 验证创建结果（查专栏列表确认新专栏在列）
zsxq-cli api raw --method GET --path /v2/groups/<group_id>/columns
```

<!-- cli-only:end -->

## 失败语义

写前记录现有 `column_id` 与请求时间。明确拒绝才未创建，可修正重试；响应未知按 [group-columns](group-columns.md) 回查。同名新专栏仅作候选，不能证明本次创建；报告「找到同名专栏，但无法确认由本次创建」，不重发，继续使用先确认。

## 错误说明

| 错误 | 原因 |
|------|------|
| 无权限 / `code` 类权限错误 | 当前账户非星主 / 合伙人 / 管理员，无权创建专栏 |
| 专栏名重复 | 星球内专栏名需唯一，同名创建可能返回错误 |
| `429`「操作过于频繁，请稍后重试」 | 密集请求限流；只读退避重试，创建仅明确未执行才重试，未知按失败语义回查 |

通用错误（401、404 星球不存在、参数缺失等）见 [auth-errors](auth-errors.md#常见错误处理)。

## 参考

- [group-columns](group-columns.md) — 列出星球全部专栏
- [topic-attached-columns](topic-attached-columns.md) — 读取/设置主题所属专栏
- [批量收录主题到专栏](scenarios/archive-topics-to-column.md) — 组合本操作的场景
- [SKILL.md](../SKILL.md) — 能力索引与安全规则
