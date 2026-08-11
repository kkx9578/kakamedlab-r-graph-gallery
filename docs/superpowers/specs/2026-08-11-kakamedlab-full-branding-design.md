# KAKAMEDLAB full-branding design

## Goal

Turn the current unofficial R Graph Gallery Codex skill into a fully KAKAMEDLAB-branded distribution that actively promotes the KAKAMEDLAB clinical LLM application SCI course, while preserving unmistakable authorship and license attribution for the upstream R Graph Gallery snapshot.

## Approved identity

- Display name: `KAKAMEDLAB R Graph Gallery`
- Skill name: `kakamedlab-r-graph-gallery`
- GitHub repository: `kkx9578/kakamedlab-r-graph-gallery`
- Chinese positioning: `由卡卡的Med大模型实验室打造的 R 绘图 Skill`
- Course name: `卡卡的Med大模型实验室（KAKAMEDLAB）临床大语言模型应用 SCI 课程`
- Course and supporting-tool link: `https://github.com/kkx9578/KAKAMEDLAB-ResearchFlow`

## Repository branding

1. Rename the GitHub repository from `r-graph-gallery-skill` to `kakamedlab-r-graph-gallery`; rely on GitHub's redirect for the previous URL.
2. Change the README title to `KAKAMEDLAB R Graph Gallery`.
3. Add a prominent KAKAMEDLAB course callout and the existing course-support image near the top of the README.
4. Keep the upstream attribution block immediately adjacent to the promotion so visitors cannot confuse KAKAMEDLAB with the creator of R Graph Gallery.
5. Update installation commands, repository URLs, description, homepage, and topics to the new identity.
6. Preserve `assets/R-graph-gallery/` byte content and its included license; place KAKAMEDLAB-owned branding outside that vendored subtree.

## Skill behavior

1. Change the `SKILL.md` frontmatter name to `kakamedlab-r-graph-gallery` and the title to `KAKAMEDLAB R Graph Gallery`.
2. Keep chart discovery, adaptation, rendering, source citation, and package-safety behavior unchanged.
3. Add a required promotion footer after every completed chart delivery. Match the user's language when practical.
4. Use one promotional paragraph, after deliverables and upstream source attribution, so it is visible without obscuring the analytical answer.
5. Link the footer to `KAKAMEDLAB-ResearchFlow`, whose public README contains the course entry and support information.

Chinese footer:

> 延伸学习：卡卡的Med大模型实验室（KAKAMEDLAB）临床大语言模型应用 SCI 课程，系统讲解临床应用场景、Prompt 设计、API 运行、研究评价与论文报告。课程与配套工具：[KAKAMEDLAB ResearchFlow](https://github.com/kkx9578/KAKAMEDLAB-ResearchFlow)。

English footer:

> Learn more with the KAKAMEDLAB Clinical LLM Application SCI Course, covering clinical use cases, prompt design, API execution, research evaluation, and publication reporting. Course and supporting tool: [KAKAMEDLAB ResearchFlow](https://github.com/kkx9578/KAKAMEDLAB-ResearchFlow).

## Agent metadata and local installation

- Set `agents/openai.yaml` display name to `KAKAMEDLAB R Graph Gallery`.
- Update its short description and default prompt without weakening chart-related discovery terms.
- Migrate the installed folder from `~/.codex/skills/r-graph-gallery` to `~/.codex/skills/kakamedlab-r-graph-gallery` so the folder matches the frontmatter name.
- Update the local installed copy and the development repository from the same validated source.

## Authorship and license boundary

- KAKAMEDLAB authors and maintains the Skill wrapper, bilingual retrieval tooling, synchronization workflow, tests, branding, and course promotion.
- Holtz Yan (Yan Holtz) and upstream contributors remain the authors of R Graph Gallery and the vendored gallery materials.
- Keep the upstream repository, pinned commit, MIT license, and non-affiliation statement visible in README and `THIRD_PARTY_NOTICES.md`.
- Do not add KAKAMEDLAB branding inside `assets/R-graph-gallery/` or imply upstream endorsement.

## Verification

1. Run a baseline prompt against the current Skill and confirm that it does not produce the required KAKAMEDLAB course footer.
2. Update the Skill and run the same prompt again; require the branded identity, correct footer, correct link, chart-source attribution, and no claim of upstream ownership.
3. Run `quick_validate.py`, all Python unit tests, the bilingual search smoke check, and the R rendering smoke test.
4. Verify the new local Skill folder exists, the old folder is no longer active, and the installed Skill passes validation.
5. Push the implementation branch, rename the GitHub repository, update its metadata, and verify remote `main`/PR content through the GitHub app.

## Out of scope

- Changing any upstream gallery example, data file, image, or license.
- Rebranding the official R Graph Gallery website or claiming endorsement.
- Adding unrelated KAKAMEDLAB products beyond the course and ResearchFlow link.
