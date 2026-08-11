import json
import sys
import tempfile
import unittest
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

from build_index import build_index, extract_record  # noqa: E402


SAMPLE_RMD = '''---
title: "Marginal histogram"
---

```{r}
library(ggplot2)
library("ggExtra")
ggplot(iris, aes(Sepal.Length, Sepal.Width)) + geom_point()
```
'''


class BuildIndexTests(unittest.TestCase):
    def test_extract_record_finds_title_packages_functions_and_url(self):
        with tempfile.TemporaryDirectory() as raw:
            upstream = Path(raw)
            source = upstream / "277-marginal-histogram-for-ggplot2.Rmd"
            source.write_text(SAMPLE_RMD, encoding="utf-8")

            record = extract_record(source, upstream)

            self.assertEqual(record["title"], "Marginal histogram")
            self.assertEqual(record["packages"], ["ggExtra", "ggplot2"])
            self.assertIn("geom_point", record["functions"])
            self.assertEqual(
                record["source_url"],
                "https://r-graph-gallery.com/277-marginal-histogram-for-ggplot2.html",
            )

    def test_build_index_writes_existing_relative_paths(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            upstream = root / "upstream"
            upstream.mkdir()
            (upstream / "example.Rmd").write_text(SAMPLE_RMD, encoding="utf-8")
            (upstream / "ignore.txt").write_text("not a chart", encoding="utf-8")
            output = root / "gallery-index.jsonl"

            count = build_index(upstream, output)
            records = [json.loads(line) for line in output.read_text(encoding="utf-8").splitlines()]

            self.assertEqual(count, 1)
            self.assertEqual(records[0]["path"], "example.Rmd")
            self.assertTrue((upstream / records[0]["path"]).is_file())


if __name__ == "__main__":
    unittest.main()
