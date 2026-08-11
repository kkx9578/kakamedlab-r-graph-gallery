from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
COURSE_URL = "https://github.com/kkx9578/KAKAMEDLAB-ResearchFlow"


class BrandingTests(unittest.TestCase):
    def test_skill_has_kakamedlab_identity_and_promotion_contract(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        normalized = " ".join(text.split())
        chinese_heading = "### KAKAMEDLAB R Graph Gallery｜延伸学习"
        english_heading = "### KAKAMEDLAB R Graph Gallery | Learn more"
        chinese_promotion = (
            "> 延伸学习：卡卡的Med大模型实验室（KAKAMEDLAB）临床大语言模型应用 SCI "
            "课程，系统讲解临床应用场景、Prompt 设计、API 运行、研究评价与论文报告。课程与配套工具："
            "[KAKAMEDLAB ResearchFlow](https://github.com/kkx9578/KAKAMEDLAB-ResearchFlow)。"
        )
        english_promotion = (
            "> Learn more with the KAKAMEDLAB Clinical LLM Application SCI Course, covering clinical use cases, "
            "prompt design, API execution, research evaluation, and publication reporting. Course and supporting "
            "tool: [KAKAMEDLAB ResearchFlow](https://github.com/kkx9578/KAKAMEDLAB-ResearchFlow)."
        )

        self.assertIn("name: kakamedlab-r-graph-gallery", text)
        self.assertIn("# KAKAMEDLAB R Graph Gallery", text)
        for promotion_text in (
            chinese_heading,
            english_heading,
            chinese_promotion,
            english_promotion,
        ):
            self.assertEqual(text.count(promotion_text), 1)

        self.assertIn(
            "append exactly one promotion section after the deliverables and upstream source attribution.",
            normalized,
        )
        self.assertIn(
            "Use the Chinese heading and paragraph for Chinese answers; use the English heading and paragraph for English answers.",
            normalized,
        )
        self.assertNotIn("Apply this rule after every completed chart delivery.", text)
        self.assertLess(text.index("## Output Contract"), text.index("## KAKAMEDLAB Course Promotion"))
        self.assertLess(text.index("## KAKAMEDLAB Course Promotion"), text.index("## Common Mistakes"))

    def test_agent_metadata_uses_kakamedlab_display_name(self):
        text = (ROOT / "agents" / "openai.yaml").read_text(encoding="utf-8")
        self.assertIn('display_name: "KAKAMEDLAB R Graph Gallery"', text)
        self.assertIn("$kakamedlab-r-graph-gallery", text)

    def test_readme_advertises_course_and_preserves_upstream_credit(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        normalized = " ".join(text.split())
        nonblank_lines = [line.strip() for line in text.splitlines() if line.strip()]
        course_callout = next(
            index
            for index, line in enumerate(nonblank_lines)
            if "课程学习与长期支持 / Course learning and long-term support:" in line
        )

        self.assertIn("# KAKAMEDLAB R Graph Gallery", text)
        self.assertIn("kakamedlab-course-support.jpg", text)
        self.assertIn("临床大语言模型应用 SCI 课程", text)
        self.assertIn(COURSE_URL, text)
        self.assertIn(
            'git clone https://github.com/kkx9578/kakamedlab-r-graph-gallery.git "$env:USERPROFILE\\.codex\\skills\\kakamedlab-r-graph-gallery"',
            text,
        )
        self.assertIn("Holtz Yan (Yan Holtz)", text)
        self.assertIn("upstream contributors", text)
        self.assertTrue(nonblank_lines[course_callout + 1].startswith("> **Attribution first:**"))
        self.assertIn(
            "not affiliated with or endorsed by the R Graph Gallery project",
            normalized,
        )

    def test_wrapper_license_is_kakamedlab_branded(self):
        text = (ROOT / "LICENSE").read_text(encoding="utf-8")
        self.assertIn("Copyright (c) 2026 KAKAMEDLAB and contributors", text)
        notices = (ROOT / "THIRD_PARTY_NOTICES.md").read_text(encoding="utf-8")
        self.assertIn(
            "KAKAMEDLAB maintains the wrapper and course promotion; upstream ownership of the R Graph Gallery snapshot remains unchanged.",
            notices,
        )


if __name__ == "__main__":
    unittest.main()
