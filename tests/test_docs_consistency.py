"""The maintained docs agree with the code, with each other and with what exists (docs/audits.md 19,
docs/architecture.md): versions, publication states, links, named tools."""
import importlib.util
import re
from pathlib import Path
import unittest

import synth  # noqa: F401  (paths and a throwaway data folder)
import vetting
import yoke


def _report_version():
    spec = importlib.util.spec_from_file_location("report_tool", str(yoke.ROOT / "tools" / "report.py"))
    text = spec.origin and Path(spec.origin).read_text(encoding="utf-8")
    return re.search(r'^VERSION = "([^"]+)"', text, re.M).group(1)


class Readme(unittest.TestCase):
    def setUp(self):
        self.text = (yoke.ROOT / "README.md").read_text(encoding="utf-8")

    def test_report_version(self):
        self.assertIn(f"(version {_report_version()};", self.text)

    def test_checks_version(self):
        self.assertIn(f"checks version {vetting.VERSION.split()[0]}", self.text)

    def test_sessions(self):
        self.assertNotIn("both sessions", self.text)

    def test_bliss_named_as_the_report_names_it(self):
        self.assertNotIn("BLISS as published", self.text)


ROOT = yoke.ROOT
# The documents kept current (docs/architecture.md, "Which document says what"); records are left as written.
MAINTAINED = ["README.md", "CLAUDE.md", "CONTRIBUTING.md", "docs/architecture.md", "docs/next-work.md", "docs/publishing.md",
              "docs/stellar-workflow.md", "docs/telescope-targets.md", "docs/reproducing-results.md"]
LINK = re.compile(r"\]\(([^)\s]+)\)")


def _text(name):
    return (ROOT / name).read_text(encoding="utf-8")


def _constant(path, name):
    return re.search(rf"^{name} = (.+)$", _text(path), re.M).group(1)


class Maintained(unittest.TestCase):
    def test_links_resolve(self):
        broken = []
        for name in MAINTAINED:
            for target in LINK.findall(_text(name)):
                if re.match(r"[a-z]+:", target) or target.startswith("#"):
                    continue
                path = (ROOT / name).parent / target.split("#")[0].replace("%20", " ")
                if not path.exists():
                    broken.append(f"{name}: {target}")
        self.assertEqual(broken, [])

    def test_named_tools_exist(self):
        missing = [f"{name}: {tool}" for name in MAINTAINED for tool in set(re.findall(r"\btools/([a-z_0-9]+\.py)", _text(name)))
                   if not (ROOT / "tools" / tool).exists()]
        self.assertEqual(missing, [])

    def test_every_stellar_tool_is_on_the_map(self):
        text = _text("docs/stellar-workflow.md")
        absent = [p.name for p in sorted((ROOT / "tools").glob("gaia_*.py")) if p.stem not in text]
        self.assertEqual(absent, [], "add each to docs/stellar-workflow.md")

    def test_every_doc_is_on_the_map(self):
        text = _text("docs/architecture.md") + _text("README.md")
        absent = [p.name for p in sorted((ROOT / "docs").glob("*.md")) if p.name not in text]
        self.assertEqual(absent, [], "add each to the table in docs/architecture.md")

    def test_handover_is_marked_historical(self):
        self.assertIn("**Historical.**", _text("HANDOVER.md")[:400])


class Publications(unittest.TestCase):
    """docs/publishing.md's table is the authority; the README and CITATION.cff follow it."""

    def setUp(self):
        self.table = [line for line in _text("docs/publishing.md").splitlines() if line.startswith("| ") and "doi" in line.lower()]

    def test_the_eclipse_report_version_is_in_the_table(self):
        version = _constant("tools/eclipse_report.py", "VERSION").strip('"')
        self.assertTrue(any(f"| {version} |" in line and "Four eclipsing" in line for line in self.table))

    def test_every_doi_cited_is_published_in_the_table(self):
        for doi in re.findall(r'value: "(10\.5281/zenodo\.\d+)"', _text("CITATION.cff")) + re.findall(r"doi:(10\.5281/zenodo\.\d+)", _text("README.md")):
            rows = [line for line in self.table if doi in line]
            self.assertTrue(rows and all(f"published, doi:{doi}" in line for line in rows), doi)

    def test_readme_names_the_live_eclipse_version(self):
        live = [line.split("|")[2].strip() for line in self.table if "Four eclipsing" in line and "| live" in line]
        self.assertEqual(len(live), 1)
        self.assertIn(f"version {live[0]} on the site", _text("README.md"))

    def test_no_report_said_both_posted_and_not(self):
        self.assertNotIn("Nothing is on the site or Zenodo yet", _text("docs/publishing.md"))


class Observing(unittest.TestCase):
    def test_no_blanket_precision_claim(self):
        self.assertNotIn("to about 2% a night", _text("docs/telescope-targets.md"))

    def test_a_good_night_is_not_called_a_baseline_by_itself(self):
        self.assertNotIn("first night of usual brightness 20 December 2026, good", _text("docs/telescope-targets.md"))


if __name__ == "__main__":
    unittest.main()
