import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import official_skill as og


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def config_for(root: Path, **official_overrides) -> dict:
    official = {
        "output": "dist/official/zsxq",
        "name": "zsxq",
        "description": "测试描述",
        "exclude": ["scripts/**"],
        "limits": {
            "body_bytes": 32768,
            "resource_bytes": 16384,
            "resource_count": 50,
            "total_bytes": 262144,
            "description_bytes": 1024,
        },
        "residualForbidden": ["zsxq-cli", "scripts/", "npm ", "npx ", "node "],
    }
    official.update(official_overrides)
    return {"_root": str(root), "source": "skills/zsxq", "official": official}


SKILL = """---
name: zsxq
description: "长描述"
metadata:
  version: "3.2.0"
  channels: "cli / mcp"
  cliHelp: "zsxq-cli --help"
---

# zsxq
"""


class ConfigTest(unittest.TestCase):
    def test_repo_official_limits_match_budget(self):
        path = Path(__file__).resolve().parent.parent / "skill-package.json"
        config = og.load_config(path)
        limits = config["official"]["limits"]
        self.assertEqual(limits.resource_count, 100)
        self.assertEqual(limits.total_bytes, 524288)

    def test_public_content_search_docs_are_in_official_bundle(self):
        root = Path(__file__).resolve().parent.parent
        config = og.load_config(root / "skill-package.json")
        report = og.build(config, check_only=True)
        self.assertIn("references/public-content-search.md", report.files)
        self.assertIn("references/scenarios/discover-public-content.md", report.files)
        self.assertIn("references/scenarios/answer-product-docs.md", report.files)
        self.assertIn(
            "references/scenarios/answer-product-docs/answer-policy.md",
            report.files,
        )
        self.assertIn(
            "references/scenarios/answer-product-docs/doc-index.md",
            report.files,
        )
        self.assertNotIn(
            "references/scenarios/answer-product-docs.md",
            config["official"]["exclude"],
        )
        self.assertNotIn(
            "references/scenarios/answer-product-docs/**",
            config["official"]["exclude"],
        )

        reference = (root / "skills/zsxq/references/public-content-search.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("content.char_ngram", reference)
        self.assertIn("xmq_api", reference)
        self.assertIn("group_id", reference)
        self.assertIn("原样回传", reference)
        self.assertIn("60 字", reference)
        self.assertIn("| `count` | **是** |", reference)
        self.assertIn("`count` 缺失/不在 1–30", reference)
        self.assertIn("用户未限定只看已加入星球、未拒绝推荐星球外内容", reference)
        self.assertNotIn("或拒绝星球外推荐", reference)
        self.assertIn("主题通常按 `content`（IK）和 `content.char_ngram` 匹配", reference)
        self.assertIn("特定单候选可能叠加 KNN", reference)
        self.assertNotIn(
            "主题匹配 `content`（IK）和 `content.char_ngram`", reference
        )
        self.assertIn(
            "付费或需审核星球的星球外可见结果（无论是否已加入）按正文最多 60 字、回答最多 30 字截断",
            reference,
        )
        self.assertIn("其中未加入的只保留关键词出现在访客预览中的主题", reference)
        self.assertIn("所有未加入星球的结果均脱敏 URL", reference)
        self.assertIn("免费免审核星球返回完整可见文本", reference)
        self.assertIn("结果条目附主题链接", reference)
        self.assertNotIn(
            "未加入星球另只保留关键词出现在公开预览中的主题并脱敏 URL", reference
        )
        self.assertIn(
            "`tags`（推荐理由标签，空数组表示无推荐标签）", reference
        )
        self.assertIn("`images[].thumbnail.url`", reference)
        self.assertIn("展示可点击主题预览图", reference)
        self.assertNotIn("`tags`（空数组表示无标签）", reference)
        self.assertIn("`talk` / `question` / `task` / `solution` / `answer`", reference)
        self.assertNotIn("public_content", reference)
        self.assertNotIn("public_preview_content", reference)
        self.assertNotIn("沿用现有主题内容索引", reference)
        self.assertNotIn("因未公开正文命中", reference)

        scenario = (
            root / "skills/zsxq/references/scenarios/discover-public-content.md"
        ).read_text(encoding="utf-8")
        self.assertIn("原样回传响应返回的 `index`", scenario)
        self.assertIn("已加入星球", scenario)
        self.assertIn("主动搜索星球外内容", scenario)
        self.assertIn("基于星球外内容回答", scenario)
        self.assertIn("https://m.zsxq.com/groups/{group_id}/join.html", scenario)
        self.assertIn("付费加入", scenario)
        self.assertIn("仅为确认未加入的星球提供加入链接", scenario)
        self.assertIn("不附加入链接", scenario)
        self.assertIn("用户未限定只看已加入星球、未拒绝推荐星球外内容", scenario)
        self.assertNotIn("或拒绝星球外推荐", scenario)
        self.assertNotIn("拒绝星球外推荐", scenario)
        self.assertIn("要求向星球外搜索指定 `group_id` / `group_ids`", scenario)
        self.assertIn("无需等用户再次要求", scenario)
        self.assertIn("表格或列表的链接列使用主题链接", scenario)
        self.assertIn("不要用加入链接替代主题链接", scenario)
        self.assertIn("图片地址使用接口返回的 `images[].thumbnail.url`", scenario)
        self.assertIn("点击目标使用该主题链接", scenario)
        self.assertIn("宿主不支持图片或缩略图不可用时退化为纯文本主题链接", scenario)

        skill = (root / "skills/zsxq/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("无命中、结果不相关或不足以回答", skill)

        topic_search = (
            root / "skills/zsxq/references/topic-search.md"
        ).read_text(encoding="utf-8")
        self.assertIn("无命中、结果不相关或不足以回答", topic_search)

        search_across = (
            root / "skills/zsxq/references/scenarios/search-across-groups.md"
        ).read_text(encoding="utf-8")
        self.assertIn("结果不相关", search_across)

        share_links = (
            root / "skills/zsxq/references/share-links.md"
        ).read_text(encoding="utf-8")
        self.assertIn("https://m.zsxq.com/groups/{group_id}/join.html", share_links)
        self.assertIn("在保留主题链接的同时提供加入/付费页", share_links)
        self.assertIn(
            "[![主题预览](https://<thumbnail-url>)](https://wx.zsxq.com/group/{group_id}/topic/{topic_id})",
            share_links,
        )
        self.assertIn("将 `https://<thumbnail-url>` 替换为星球外搜索响应返回的 `images[].thumbnail.url`", share_links)
        self.assertIn("点击图片进入主题页", share_links)

    def test_high_level_routing_leaves_join_links_to_scenario(self):
        root = Path(__file__).resolve().parent.parent
        routing_files = [
            "skills/zsxq/SKILL.md",
            "skills/zsxq/references/topic-search.md",
            "skills/zsxq/references/scenarios/search-across-groups.md",
            "skills/zsxq/references/scenarios/summarize-search-results.md",
        ]
        for rel in routing_files:
            text = (root / rel).read_text(encoding="utf-8")
            self.assertIn("discover-public-content", text, rel)
            self.assertNotIn("并附星球加入链接", text, rel)
            self.assertNotIn("并给加入链接", text, rel)

    def test_exclude_directory_glob(self):
        self.assertTrue(og.is_excluded("scripts/scenarios/x.js", ["scripts/**"]))
        self.assertTrue(og.is_excluded("references/scenarios/a/b.md",
                                       ["references/scenarios/a/**"]))
        self.assertFalse(og.is_excluded("references/a.md",
                                        ["references/scenarios/a/**"]))

    def test_collect_files_separates_excluded(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write(root / "skills/zsxq/SKILL.md", SKILL)
            write(root / "skills/zsxq/references/a.md", "# a\n")
            write(root / "skills/zsxq/scripts/x.js", "x")
            included, excluded = og.collect_files(
                root, root / "skills/zsxq", ["scripts/**"])
            self.assertEqual(included, ["SKILL.md", "references/a.md"])
            self.assertEqual(excluded, ["scripts/x.js"])

    def test_validate_sizes_rejects_oversize_resource(self):
        limits = og.Limits(32768, 16, 50, 262144, 1024)
        with self.assertRaises(og.BuildError):
            og.validate_sizes({"SKILL.md": "x", "a.md": "y" * 17}, limits)

    def test_validate_sizes_rejects_too_many_resources(self):
        limits = og.Limits(32768, 16, 1, 262144, 1024)
        with self.assertRaises(og.BuildError):
            og.validate_sizes({"SKILL.md": "x", "a.md": "y", "b.md": "z"}, limits)


class NamingTest(unittest.TestCase):
    def test_load_config_requires_output_basename_equal_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "skill-package.json"
            path.write_text(json.dumps(config_for(root), ensure_ascii=False),
                            encoding="utf-8")
            self.assertEqual(
                og.load_config(path)["official"]["output"], "dist/official/zsxq")
            path.write_text(
                json.dumps(config_for(root, output="dist/official/zsxq-official"),
                           ensure_ascii=False), encoding="utf-8")
            with self.assertRaises(og.BuildError):
                og.load_config(path)

    def test_build_rejects_frontmatter_name_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write(root / "skills/zsxq/SKILL.md",
                  SKILL.replace("name: zsxq", "name: zsxq-legacy"))
            with self.assertRaises(og.BuildError):
                og.build(config_for(root))


class BuildTest(unittest.TestCase):
    def test_build_writes_only_markdown_and_skips_excluded(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write(root / "skills/zsxq/SKILL.md", SKILL)
            write(root / "skills/zsxq/references/a.md", "# a\n")
            write(root / "skills/zsxq/scripts/x.js", "x")
            report = og.build(config_for(root))
            out = root / "dist/official/zsxq"
            self.assertTrue((out / "SKILL.md").exists())
            self.assertTrue((out / "references/a.md").exists())
            self.assertFalse((out / "scripts").exists())
            self.assertEqual(report.files["references/a.md"], 4)
            self.assertTrue((root / "dist/official/report.json").exists())

    def test_build_rejects_non_markdown_outside_exclude(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write(root / "skills/zsxq/SKILL.md", SKILL)
            write(root / "skills/zsxq/logo.png", "x")
            with self.assertRaises(og.BuildError):
                og.build(config_for(root))


class CliRegionTest(unittest.TestCase):
    def test_strip_removes_only_marked_region(self):
        text = "A\n<!-- cli-only:start -->\nCLI\n<!-- cli-only:end -->\nB\n"
        self.assertEqual(og.strip_cli_regions(text).strip(), "A\nB")

    def test_strip_rejects_unclosed_region(self):
        with self.assertRaises(og.BuildError):
            og.strip_cli_regions("<!-- cli-only:start -->\nCLI\n")

    def test_strip_rejects_unpaired_end(self):
        with self.assertRaises(og.BuildError):
            og.strip_cli_regions("X\n<!-- cli-only:end -->\n")


class FrontmatterTest(unittest.TestCase):
    def test_sanitize_replaces_description_and_removes_cli_help(self):
        text = og.sanitize_frontmatter(SKILL, "官方描述")
        self.assertIn('description: "官方描述"', text)
        self.assertNotIn("cliHelp", text)
        self.assertIn('channels: "mcp（call_zsxq_api）"', text)
        self.assertIn('version: "3.2.0"', text)

    def test_sanitize_requires_description(self):
        broken = "---\nname: zsxq\n---\n\n# x\n"
        with self.assertRaises(og.BuildError):
            og.sanitize_frontmatter(broken, "官方描述")


DUAL_PARAMS = """## 参数

| 参数 | 必填 | 说明 |
|------|------|------|
| `--group-id <id>` | **是** | 星球 ID |
| `--json` | 否 | 输出 JSON |
| `--files <paths>` | 否 | 附件 |
| `--ai` / `--ai-mode` | 否 | AI 声明 |

### 通道映射

| CLI flag | HTTP 字段 |
|----------|-----------|
| `--group-id` | path `/v2/groups/{group_id}/topics` |
| `--files` | 仅 CLI 通道（附件上传缺口） |
| `--ai` / `--ai-mode` | `req_data.creation_statement` |
"""

RAW_PARAMS = """## 参数

| 参数 | 必填 | 说明 |
|------|------|------|
| `<group_id>` | **是** | 星球 ID |
| `scope` | 否 | 范围 |
| `count` | **是** | 数量 |

### 通道映射

| CLI 形式 | HTTP 字段 |
|----------|-----------|
| `<group_id>`（路径） | path `/v2/groups/{group_id}/checkins` |
| `--query` JSON | 同名 query 参数 |
"""

ESCAPED_PIPE_PARAMS = """## 参数

| 参数 | 必填 | 说明 |
|------|------|------|
| `--topic-id <id>` | **是** | 主题 ID |
| `--digested true\\|false` | 否 | 是否设为精华（`true` 设置 / `false` 取消）；不传则保持现状 |
| `--sticky true\\|false` | 否 | 是否置顶（`true` 置顶 / `false` 取消）；不传则保持现状 |

### 通道映射

| CLI flag | HTTP 字段 |
|----------|-----------|
| `--topic-id` | path `/v2/topics/{topic_id}` |
| `--digested true\\|false` | `req_data.digested` |
| `--sticky true\\|false` | `req_data.sticky` |
"""

NON_FIELD_PARAMS = """## 参数

| 参数 | 必填 | 说明 |
|------|------|------|
| `--limit <n>` | 否 | 最多返回数量 |

### 通道映射

| CLI flag | HTTP 字段 |
|----------|-----------|
| `--limit` | 不上送（由工具在本地校验与截断） |
"""

DUP_FIELD_PARAMS = """## 参数

| 参数 | 必填 | 说明 |
|------|------|------|
| `--ai` | 否 | 声明 AI 生成 |
| `--ai-mode <mode>` | 否 | 声明模式：`aigc` / `none` |

### 通道映射

| CLI flag | HTTP 字段 |
|----------|-----------|
| `--ai` / `--ai-mode` | `req_data.creation_statement` |
"""


class ParamMergeTest(unittest.TestCase):
    def test_cli_flags_merge_to_fields_and_cli_only_rows_drop(self):
        merged = og.merge_official_params(DUAL_PARAMS, "topic.md")
        self.assertIn("path `/v2/groups/{group_id}/topics`", merged)
        self.assertIn("`req_data.creation_statement`", merged)
        self.assertNotIn("--json", merged)
        self.assertNotIn("--files", merged)
        self.assertNotIn("### 通道映射", merged)
        self.assertIn("| 字段 / 位置 | 必填 | 说明 |", merged)

    def test_raw_http_params_are_preserved(self):
        merged = og.merge_official_params(RAW_PARAMS, "checkins.md")
        self.assertIn("| `<group_id>` | **是** |", merged)
        self.assertIn("| `scope` | 否 |", merged)
        self.assertNotIn("--query", merged)
        self.assertNotIn("### 通道映射", merged)

    def test_unmapped_flag_fails(self):
        text = DUAL_PARAMS.replace(
            "| `--group-id` | path `/v2/groups/{group_id}/topics` |\n", "")
        with self.assertRaises(og.BuildError):
            og.merge_official_params(text, "topic.md")

    def test_missing_mapping_requires_mcp_only_marker(self):
        text = DUAL_PARAMS.split("### 通道映射")[0]
        with self.assertRaises(og.BuildError):
            og.merge_official_params(text, "topic.md")
        marked = "<!-- params:mcp-only -->\n\n" + text
        self.assertEqual(og.merge_official_params(marked, "topic.md"), marked)

    def test_mapping_only_field_is_appended(self):
        text = RAW_PARAMS.replace(
            "| `--query` JSON | 同名 query 参数 |",
            "| `--query` JSON | 同名 query 参数 |\n| `--scope` | `query.scope` |",
        )
        merged = og.merge_official_params(text, "checkins.md")
        self.assertIn("`query.scope`", merged)

    def test_escaped_pipe_keeps_cells_and_fields(self):
        merged = og.merge_official_params(ESCAPED_PIPE_PARAMS, "topic-set.md")
        self.assertIn("| `req_data.digested` | 否 | 是否设为精华", merged)
        self.assertIn("| `req_data.sticky` | 否 | 是否置顶", merged)
        self.assertNotIn("`false` | false`", merged)
        rows = [line for line in merged.split("\n")
                if line.startswith("|") and not line.startswith("|---")
                and not line.startswith("| 字段 / 位置")]
        self.assertEqual(len(rows), 3)
        for row in rows:
            self.assertEqual(len(og._split_row(row)), 3, row)

    def test_non_field_mapping_drops_row(self):
        merged = og.merge_official_params(NON_FIELD_PARAMS, "group-list.md")
        self.assertNotIn("不上送", merged)
        self.assertIn("该操作无额外 MCP 参数", merged)

    def test_duplicate_field_rows_merge_into_one(self):
        merged = og.merge_official_params(DUP_FIELD_PARAMS, "topic.md")
        hits = [line for line in merged.split("\n")
                if line.startswith("| `req_data.creation_statement`")]
        self.assertEqual(len(hits), 1)
        self.assertIn("声明 AI 生成", hits[0])
        self.assertIn("声明模式：`aigc` / `none`", hits[0])

    def test_merged_table_keeps_blank_line_before_next_heading(self):
        text = RAW_PARAMS + "\n## 输出\n\n正文\n"
        merged = og.merge_official_params(text, "checkins.md")
        self.assertIn("\n\n## 输出", merged)

    def test_shape_check_rejects_wrong_column_count(self):
        with self.assertRaises(og.BuildError):
            og._check_shape([["a", "b"]], "x.md")
        og._check_shape([["a", "b", "c"]], "x.md")


class LinkAndResidualTest(unittest.TestCase):
    def test_prune_drops_row_when_all_links_excluded(self):
        texts = {
            "SKILL.md": "| 场景 | 入口 |\n|---|---|\n"
                        "| 视频 | [x](video.md) |\n"
                        "| 巡场 | [y](patrol.md) |\n"
        }
        out, dropped = og.prune_table_rows(texts, {"video.md"})
        self.assertNotIn("video.md", out["SKILL.md"])
        self.assertIn("patrol.md", out["SKILL.md"])
        self.assertEqual(len(dropped), 1)

    def test_prune_rejects_mixed_row(self):
        texts = {"SKILL.md": "| [x](video.md) [y](patrol.md) |\n"}
        with self.assertRaises(og.BuildError):
            og.prune_table_rows(texts, {"video.md"})

    def test_prune_rejects_non_table_excluded_link(self):
        texts = {"SKILL.md": "见 [x](video.md)\n"}
        with self.assertRaises(og.BuildError):
            og.prune_table_rows(texts, {"video.md"})

    def test_check_links_rejects_dead_link(self):
        with self.assertRaises(og.BuildError):
            og.check_links({"SKILL.md": "[x](missing.md)"})

    def test_check_links_accepts_anchor_and_http(self):
        og.check_links({"SKILL.md": "[x](#a) [y](https://example.com)"})

    def test_check_residual_rejects_cli_tokens_and_flags(self):
        texts = {"SKILL.md": "run zsxq-cli topic +create --group-id 1\n"}
        with self.assertRaises(og.BuildError):
            og.check_residual(texts, ["zsxq-cli"])


if __name__ == "__main__":
    unittest.main()
