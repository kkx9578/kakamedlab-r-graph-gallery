import sys
import unittest
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

from search_gallery import load_aliases, search  # noqa: E402


RECORDS = [
    {
        "title": "Basic scatter plot",
        "path": "13-scatter-plot.Rmd",
        "packages": ["ggplot2"],
        "functions": ["geom_point", "ggplot"],
        "keywords": ["scatter", "point"],
        "source_url": "https://r-graph-gallery.com/13-scatter-plot.html",
    },
    {
        "title": "Marginal histogram for ggplot2",
        "path": "277-marginal-histogram-for-ggplot2.Rmd",
        "packages": ["ggExtra", "ggplot2"],
        "functions": ["geom_point", "ggplot"],
        "keywords": ["marginal", "histogram", "scatter"],
        "source_url": "https://r-graph-gallery.com/277-marginal-histogram-for-ggplot2.html",
    },
    {
        "title": "Basic ridgeline plot",
        "path": "294-basic-ridgeline-plot.Rmd",
        "packages": ["ggridges", "ggplot2"],
        "functions": ["geom_density_ridges", "ggplot"],
        "keywords": ["ridge", "ridgeline"],
        "source_url": "https://r-graph-gallery.com/294-basic-ridgeline-plot.html",
    },
]


class SearchGalleryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.aliases = load_aliases(SKILL_ROOT / "references" / "chart-terms-zh-en.json")

    def test_chinese_scatter_query_ranks_scatter_example(self):
        results = search(RECORDS, "散点图", self.aliases)
        self.assertEqual(results[0]["path"], "13-scatter-plot.Rmd")

    def test_chinese_ridgeline_query_ranks_ridgeline_example(self):
        results = search(RECORDS, "山脊图", self.aliases)
        self.assertEqual(results[0]["path"], "294-basic-ridgeline-plot.Rmd")

    def test_package_query_matches_package_field(self):
        results = search(RECORDS, "ggExtra", self.aliases)
        self.assertEqual(results[0]["path"], "277-marginal-histogram-for-ggplot2.Rmd")

    def test_limit_is_enforced(self):
        results = search(RECORDS, "ggplot2", self.aliases, limit=1)
        self.assertEqual(len(results), 1)


if __name__ == "__main__":
    unittest.main()
