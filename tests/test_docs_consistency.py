"""The maintained docs agree with the code, with each other and with what exists (docs/audits.md 19,
docs/architecture.md): versions, publication states, links, named tools."""
import importlib.util
import os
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

    def test_every_doc_is_utf8(self):
        bad = []
        for p in sorted((ROOT / "docs").glob("*.md")) + [ROOT / "README.md"]:
            try:
                p.read_bytes().decode("utf-8")
            except UnicodeDecodeError as e:
                bad.append(f"{p.name}: byte {e.start}")
        self.assertEqual(bad, [])

    def test_handover_is_marked_historical(self):
        self.assertIn("**Historical.**", _text("HANDOVER.md")[:400])


def _pipeline_rows():
    """[(step, command cell, reads cell, writes cell)] of docs/stellar-workflow.md's pipeline table."""
    section = _text("docs/stellar-workflow.md").split("## The stars that faded")[1].split("\n## ")[0]
    rows = []
    for line in section.splitlines():
        if re.match(r"\| \d+ \|", line):
            step, _, command, reads, writes = [c.strip() for c in line.strip().strip("|").split("|")]
            rows.append((step, command, reads, writes))
    return rows


class Workflow(unittest.TestCase):
    """docs/stellar-workflow.md against the tools themselves: what each step runs and writes, as the code has it."""

    def test_every_step_writes_what_the_table_says(self):
        wrong = []
        for step, command, _, writes in _pipeline_rows():
            tools = set(re.findall(r"([a-z_0-9]+\.py)", command))
            source = "".join((ROOT / "tools" / t).read_text(encoding="utf-8") for t in tools)
            wrong += [f"step {step}: {w}" for w in re.findall(r"([a-z_0-9]+)\.json", writes) if w not in source]
        self.assertEqual(wrong, [], "a record the table says a step writes is not in the code of the tools it names")

    def test_every_subcommand_of_a_step_is_named(self):
        """A tool whose usage has stages (gaia_inject.py sample, check, run) has each named in the table, so none is left out."""
        rows = {}
        for _, command, _, _ in _pipeline_rows():
            for tool in set(re.findall(r"([a-z_0-9]+\.py)", command)):
                rows[tool] = rows.get(tool, "") + command
        missing = []
        for tool, commands in sorted(rows.items()):
            usage = (ROOT / "tools" / tool).read_text(encoding="utf-8").split('"""')[1]
            for sub in sorted(set(re.findall(rf"python tools/{re.escape(tool)} ([a-z][a-z_]+)\b", usage))):
                if not re.search(rf"`{sub}\b|{re.escape(tool)} {sub}\b", commands):
                    missing.append(f"{tool} {sub}")
        self.assertEqual(missing, [])

    def test_the_steps_that_keep_answers_are_the_ones_forgetting_reaches(self):
        spec = importlib.util.spec_from_file_location("gaia_forget", ROOT / "tools" / "gaia_forget.py")
        forget = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(forget)
        kept = forget.KEPT
        section = _text("docs/stellar-workflow.md").split("## Running steps again")[1].split("\n## ")[0]
        for record in kept:
            writer = [step for step, _, _, writes in _pipeline_rows() if record in writes]
            self.assertTrue(writer, f"{record} is written by no step of the table")
        for tool in ("gaia_fades_period.py", "gaia_fades_dips.py", "gaia_fades_events.py", "gaia_fades_single.py", "gaia_fades_ground.py"):
            self.assertIn(tool, section)


class Publications(unittest.TestCase):
    """docs/publishing.md's table is the authority; the README and CITATION.cff follow it."""

    def setUp(self):
        self.table = [line for line in _text("docs/publishing.md").splitlines() if line.startswith("| ") and "doi" in line.lower()]

    def test_the_eclipse_report_version_is_in_the_table(self):
        version = _constant("tools/eclipse_report.py", "VERSION").strip('"')
        self.assertTrue(any(f"| {version} |" in line and "Four eclipsing" in line for line in self.table))

    def test_every_doi_cited_is_published_in_the_table(self):
        for doi in re.findall(r'(?:value|doi): "(10\.5281/zenodo\.\d+)"', _text("CITATION.cff")) + re.findall(r"doi:(10\.5281/zenodo\.\d+)", _text("README.md")):
            rows = [line for line in self.table if doi in line]
            self.assertTrue(rows and all(f"published, doi:{doi}" in line for line in rows), doi)

    def test_readme_names_the_live_eclipse_version(self):
        live = [line.split("|")[2].strip() for line in self.table if "Four eclipsing" in line and "| live" in line]
        self.assertEqual(len(live), 1)
        self.assertIn(f"version {live[0]} on the site", _text("README.md"))

    @unittest.skipUnless(os.environ.get("SSY_ONLINE"), "asks doi.org: set SSY_ONLINE=1")
    def test_every_doi_marked_published_resolves(self):
        import urllib.request
        for doi in sorted(set(re.findall(r"published, doi:(10\.5281/zenodo\.\d+)", "\n".join(self.table)))):
            request = urllib.request.Request(f"https://doi.org/{doi}", method="HEAD")
            opener = urllib.request.build_opener(type("NoRedirect", (urllib.request.HTTPRedirectHandler,), {"redirect_request": lambda *a: None}))
            try:
                code = opener.open(request, timeout=30).status
            except urllib.error.HTTPError as e:
                code = e.code
            self.assertIn(code, (301, 302, 303), f"{doi} does not resolve ({code})")

    def test_a_published_versions_text_is_the_published_one(self):
        """The text the table links for a published version carries that version's DOI, so a draft is not kept as the record."""
        for line in self.table:
            cells = [c.strip() for c in line.split("|")]
            doi = re.search(r"published, doi:(10\.5281/zenodo\.\d+)", cells[5])
            link = re.search(r"\]\(([^)]+\.md)\)", cells[3])
            if doi and link:
                self.assertNotIn("drafts/", link.group(1), line)
                self.assertIn(f'doi = "{doi.group(1)}"', _text(f"docs/{link.group(1)}"), link.group(1))

    def test_citation_names_each_published_reports_latest_version(self):
        cff = _text("CITATION.cff")
        self.assertNotIn("preferred-citation", cff, "GitHub would cite one report for the whole repository")
        for title in {line.split("|")[1].strip() for line in self.table if "published, doi:" in line}:
            versions = [line.split("|")[2].strip() for line in self.table if line.split("|")[1].strip() == title and "published, doi:" in line]
            latest = max(versions, key=lambda v: tuple(map(int, v.split("."))))
            self.assertIn(f'version: "{latest}"', cff[cff.index(title[:40]):][:600], title)

    def test_no_report_said_both_posted_and_not(self):
        self.assertNotIn("Nothing is on the site or Zenodo yet", _text("docs/publishing.md"))


class Discoverable(unittest.TestCase):
    def test_the_indexs_section_links_land(self):
        """Each link of docs/README.md to a section names a heading there, as GitHub spells its anchor."""
        def slug(heading):
            return re.sub(r"[^\w\- ]", "", heading.strip().lower()).replace(" ", "-")
        links = re.findall(r"\]\(([^)#:]+\.md)#([^)]+)\)", _text("docs/README.md"))
        self.assertGreater(len(links), 10)
        for path, anchor in links:
            heads = {slug(line.lstrip("#")) for line in _text(f"docs/{path}").splitlines() if line.startswith("#")}
            self.assertIn(anchor, heads, f"{path}#{anchor}")

    def test_the_licence_is_the_mit_text_alone(self):
        """GitHub names a licence only when LICENSE is its text alone: the BLISS files are named in THIRD_PARTY_NOTICES.md."""
        text = _text("LICENSE").strip()
        self.assertTrue(text.startswith("MIT License"))
        self.assertTrue(text.endswith("OTHER DEALINGS IN THE\nSOFTWARE."), text[-80:])

    def test_the_bliss_files_named_are_the_ones_there(self):
        notices = _text("THIRD_PARTY_NOTICES.md")
        named = sorted(set(re.findall(r"(\w+\.(?:py|patch))", notices[notices.index("## BLISS"):notices.index("```")])) - {"event_search.cpp"})
        for name in named:
            self.assertTrue((ROOT / "tools" / "bliss" / name).exists(), name)
        words = {2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six"}
        self.assertIn(f"{words[len(named)]} files in this repository are derived from BLISS", notices)
        self.assertIn(f"{words[len(named)]} files in `tools/bliss/`", _text("README.md"))

    def test_every_document_is_in_the_index(self):
        index = _text("docs/README.md")
        for doc in sorted((ROOT / "docs").glob("*.md")):
            if doc.name != "README.md":
                self.assertIn(f"]({doc.name})", index, f"{doc.name} is not in docs/README.md")


class Observing(unittest.TestCase):
    def test_no_blanket_precision_claim(self):
        self.assertNotIn("to about 2% a night", _text("docs/telescope-targets.md"))

    def test_a_good_night_is_not_called_a_baseline_by_itself(self):
        self.assertNotIn("first night of usual brightness 20 December 2026, good", _text("docs/telescope-targets.md"))


if __name__ == "__main__":
    unittest.main()
