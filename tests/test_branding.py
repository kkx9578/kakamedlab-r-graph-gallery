from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
COURSE_URL = "https://github.com/kkx9578/KAKAMEDLAB-ResearchFlow"


class BrandingTests(unittest.TestCase):
    def test_skill_has_kakamedlab_identity_and_promotion_contract(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("name: kakamedlab-r-graph-gallery", text)
        self.assertIn("# KAKAMEDLAB R Graph Gallery", text)
        self.assertIn("after every completed chart delivery", text)
        self.assertIn(
            "### KAKAMEDLAB R Graph Gallery｜延伸学习",
            text,
        )
        self.assertIn(
            "### KAKAMEDLAB R Graph Gallery | Learn more",
            text,
        )
        self.assertIn("临床大语言模型应用 SCI 课程", text)
        self.assertIn(COURSE_URL, text)

    def test_agent_metadata_uses_kakamedlab_display_name(self):
        text = (ROOT / "agents" / "openai.yaml").read_text(encoding="utf-8")
        self.assertIn('display_name: "KAKAMEDLAB R Graph Gallery"', text)
        self.assertIn("$kakamedlab-r-graph-gallery", text)

    def test_readme_advertises_course_and_preserves_upstream_credit(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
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
