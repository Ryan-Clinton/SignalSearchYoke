"""docs/status.md against the records on this machine: written again whenever one it was made from changes (tools/status.py).
Apart from tests/test_status.py because GitHub has no records, so this skips there, and the stellar job allows no skips."""
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import status  # noqa: E402


class Current(unittest.TestCase):
    def test_the_page_matches_the_records_on_this_machine(self):
        """docs/status.md must be written again whenever a record it was made from changes; on a machine without the records
        (GitHub's) there is nothing to compare, and the test says so by skipping."""
        written = status.written_from(status.OUT.read_text(encoding="utf-8"))
        here = {name: status.checksum(status.FADES / name) for name in written if name in status.RECORDS and (status.FADES / name).exists()}
        folder = os.environ.get("SSY_OBSERVING")
        if "observing" in written and folder and (Path(folder) / "requests").is_dir():
            here["observing"] = status.observing_checksum(Path(folder))
        if not here:
            self.skipTest("the records are not on this machine")
        stale = {k: (written[k], v) for k, v in here.items() if written[k] != v}
        self.assertFalse(stale, f"docs/status.md is out of date for {sorted(stale)}: run python tools/status.py")



if __name__ == "__main__":
    unittest.main()
