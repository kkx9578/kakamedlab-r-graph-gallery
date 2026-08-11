# KAKAMEDLAB R Graph Gallery

由卡卡的Med大模型实验室打造的 R 绘图 Skill

[![卡卡的Med大模型实验室课程学习入口与长期支持](https://raw.githubusercontent.com/kkx9578/KAKAMEDLAB-ResearchFlow/main/assets/kakamedlab-course-support.jpg)](https://github.com/kkx9578/KAKAMEDLAB-ResearchFlow)

> **课程学习与长期支持 / Course learning and long-term support:** 立即访问 [临床大语言模型应用 SCI 课程](https://github.com/kkx9578/KAKAMEDLAB-ResearchFlow)，获取课程学习入口与长期支持。 Start learning with the [Clinical Large Language Model Application SCI Course](https://github.com/kkx9578/KAKAMEDLAB-ResearchFlow) for course access and long-term support.

> **Attribution first:** this is an unofficial community project. The R Graph Gallery website, examples, source code, images, and other vendored materials were created by **Holtz Yan (Yan Holtz) and the upstream contributors**, not by this repository's maintainer. The original project is [holtzy/R-graph-gallery](https://github.com/holtzy/R-graph-gallery) and the official website is [r-graph-gallery.com](https://r-graph-gallery.com/).

[中文](#中文说明) · [English](#english)

## 中文说明

这是一个供 Codex 使用的本地 Skill，把 R Graph Gallery 变成可离线检索、可复用、可验证渲染的 R 绘图库。仓库包含完整的上游快照，适合希望下载一次后离线使用的人。

### 这个仓库包含什么

- 我们新增的 Skill 包装：`SKILL.md`、中英文检索词表、索引/同步脚本和测试。
- R Graph Gallery 的完整离线快照：`assets/R-graph-gallery/`。
- 1,192 条可检索的绘图源码记录，可用中文或英文描述搜索。
- 固定的上游版本与 Windows 文件名兼容映射，记录在 `references/upstream.json`。

当前快照来自上游提交 [`84cbf412151d527d4359ec72de1bbfd95d101711`](https://github.com/holtzy/R-graph-gallery/commit/84cbf412151d527d4359ec72de1bbfd95d101711)，共导出 5,810 个路径。完整工作区约 1.06 GB，因此首次克隆会比较慢。

### 版权和归属

- `assets/R-graph-gallery/` 中的内容来自 R Graph Gallery，上游许可证原文保存在 [`assets/R-graph-gallery/LICENSE`](assets/R-graph-gallery/LICENSE)。
- 上游许可证写明：`Copyright (c) 2015-2017 Holtz Yan`，采用 MIT License。
- 上游快照内部包含的其他第三方库、字体或素材继续受各自的许可证和声明约束。
- 顶层 [`LICENSE`](LICENSE) **只覆盖我们新增的 Skill 包装、索引工具和测试**，不会改变上游内容的作者或所有权。
- 更完整的边界说明见 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)。

请不要把本仓库描述成 R Graph Gallery 的原创作者，也不要删除上游许可证或来源链接。

### 安装

克隆到 Codex 的本地 skills 目录：

```powershell
git clone https://github.com/kkx9578/kakamedlab-r-graph-gallery.git "$env:USERPROFILE\.codex\skills\kakamedlab-r-graph-gallery"
```

重新启动 Codex 后，可以直接提出类似请求：

```text
用 R Graph Gallery 找一个带边缘分布的散点图，改成我的数据并渲染。
```

也可以直接检索：

```powershell
python scripts\search_gallery.py "边缘分布 散点图" --limit 5 --json
```

更新完整上游快照：

```powershell
python scripts\sync_upstream.py --skill-root .
```

更新操作会重新生成索引；日常使用不需要联网。

## English

This repository packages the R Graph Gallery as an unofficial Codex skill with a full offline snapshot, bilingual search, deterministic source lookup, update tooling, and tests.

The gallery itself is the work of Holtz Yan (Yan Holtz) and upstream contributors. This repository only authors the skill wrapper and supporting tooling. The vendored snapshot is pinned to upstream commit [`84cbf412151d527d4359ec72de1bbfd95d101711`](https://github.com/holtzy/R-graph-gallery/commit/84cbf412151d527d4359ec72de1bbfd95d101711). See [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) for the exact attribution and license boundary.

### Requirements

- Python 3 for local search, indexing, synchronization, and tests.
- R plus the packages required by a selected gallery example when rendering that example.
- Codex for automatic Skill discovery; the search scripts can also be used independently.

### Validation

```powershell
python -m unittest discover -s tests -v
Rscript tests\smoke_render.R "$env:TEMP\r-graph-gallery-smoke.png"
```

## Project status

This is an independent, unofficial distribution and is not affiliated with or endorsed by the R Graph Gallery project. Issues about this Skill wrapper belong here; questions about upstream examples should be checked against the [official repository](https://github.com/holtzy/R-graph-gallery) first.
