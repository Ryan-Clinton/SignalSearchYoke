"""The README's stellar quick start: the published eclipse report worked out again from its Zenodo deposit alone.

It downloads every file of a version's Zenodo record (version 1.1 by default, about 20 MB), unpacks the source zip
deposited with it (the code at the commit the report was made from), and runs that code's `eclipse_report.py check`
on the files: their checksums against SHA256SUMS.txt, then every period, depth, timing and prediction worked out again
from measurements.csv, gaia.json and the TESS light curves, and compared with results.json. Needs
requirements-stellar.txt. Reads Zenodo, so it is not part of the offline tests: run it by hand, or from GitHub's
Actions tab (the `quick start` workflow).

    python tests/integration_eclipse_reproduce.py [--version 1.1] [--into FOLDER]
"""
import argparse
import json
import subprocess
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORDS = {"1.0": "25430223", "1.1": "25485507"}        # docs/publishing.md


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--version", default="1.1", choices=sorted(RECORDS))
    p.add_argument("--into", type=Path, help="where to download and unpack (default data/reproduce/eclipse-VERSION)")
    a = p.parse_args()
    here = (a.into or ROOT / "data" / "reproduce" / f"eclipse-{a.version}").resolve()
    package = here / "package"
    package.mkdir(parents=True, exist_ok=True)
    start = time.time()
    with urllib.request.urlopen(f"https://zenodo.org/api/records/{RECORDS[a.version]}") as r:
        record = json.load(r)
    if record["metadata"]["version"] != a.version:
        sys.exit(f"Zenodo's record {RECORDS[a.version]} is version {record['metadata']['version']}, not {a.version}")
    for f in record["files"]:
        out = package / f["key"]
        if not out.exists() or out.stat().st_size != f["size"]:
            urllib.request.urlretrieve(f["links"]["self"], out)
    print(f"{len(record['files'])} files of doi:{record['doi']} in {package}, {time.time() - start:.0f} s")
    source = next(package.glob("SignalSearchYoke-source-*.zip"))
    with zipfile.ZipFile(source) as z:
        z.extractall(here)
        code = here / z.namelist()[0].split("/")[0]          # 1.0's zip unpacks to SignalSearchYoke-COMMIT, 1.1's to its own name
    start = time.time()
    r = subprocess.run([sys.executable, "tools/eclipse_report.py", "check", str(package)], cwd=code, capture_output=True, text=True)
    print((r.stdout + r.stderr).strip())
    print(f"check with the code of {source.stem}: exit {r.returncode}, {time.time() - start:.0f} s")
    sys.exit(r.returncode)


if __name__ == "__main__":
    main()
