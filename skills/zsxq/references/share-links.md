# 分享链接拼接

当用户需要分享星球或主题链接时，使用以下模板拼接。输出时同时提供电脑端和手机端。

## 主题链接

- 电脑端：`https://wx.zsxq.com/group/{group_id}/topic/{topic_id}`
- 手机端：`https://wx.zsxq.com/mweb/views/topicdetail/topicdetail.html?topic_id={topic_id}&group_id={group_id}`

有访客预览缩略图时，可将缩略图作为主题链接的点击预览：

```markdown
[![主题预览](https://<thumbnail-url>)](https://wx.zsxq.com/group/{group_id}/topic/{topic_id})
```

将 `https://<thumbnail-url>` 替换为星球外搜索响应返回的 `images[].thumbnail.url`；点击图片进入主题页，只使用访客预览缩略图，不用 `original` / `large`；宿主不支持图片或缩略图不可用时只保留文字主题链接。

## 星球链接

- 加入/付费页（荐购优先）：`https://m.zsxq.com/groups/{group_id}/join.html`
- 电脑端：`https://wx.zsxq.com/group/{group_id}`
- 手机端：`https://wx.zsxq.com/mweb/views/topic/topic.html?group_id={group_id}`

## 说明

- `group_id` / `topic_id` 均为纯数字，不确定时先用 [group-list](group-list.md) / [topic-search](topic-search.md) 查询确认
- 星球外内容补搜或荐购时，结果条目优先给主题链接，有访客预览缩略图时用可点击预览图承载主题链接；未加入星球的加入/付费页按星球单独给出，不要用加入链接替代主题链接
- 推荐用户了解或付费加入未加入星球时，在保留主题链接的同时提供加入/付费页；链接只供用户自行查看和支付，不代表用户已加入或已支付
- 笔记（Note）暂无稳定的分享链接拼接模板：`note +create` / `note +detail` 只返回 `note_id`、`text`、`create_time`，没有 URL 字段。不要凭 `note_id` 臆造链接；如用户需要笔记分享地址，让其在客户端「分享」处获取

## 参考

- [group-list](group-list.md) — 获取 group_id
- [topic-detail](topic-detail.md) — 获取主题信息
- [public-content-search](public-content-search.md) — 星球外内容补充搜索与荐购
