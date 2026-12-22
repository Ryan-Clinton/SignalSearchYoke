"""The README's stellar quick start: the published eclipse report worked out again from its Zenodo deposit alone.

It downloads every file of a version's Zenodo record (version 1.1 by default, about 20 MB), unpacks the source zip
deposited with it (the code at the commit the report was made from), and runs that code's `eclipse_report.py check`
on the files: their checksums against SHA256SUMS.txt, then every period, depth, timing and prediction worked out again
from measurements.csv, gaia.json and the TESS light curves, and compared with results.json. Where they are not all
the same, each that differs is written to differences.json in the folder, with how far it moved in its own errors
(`eclipse_report.differences`). Versions 1.0 and 1.1 come out the same only on the computer that made them (S16 of
docs/next-work.md). `--draft` works out the drafted next version instead: this checkout's code on the latest record's
measurements, against its results committed in docs/reports, holding each number to what another computer may move it.
Needs requirements-stellar.txt. Reads Zenodo, so it is not part of the offline tests: run it by hand, or from GitHub's
Actions tab (the `quick start` workflow).

    python tests/integration_eclipse_reproduce.py [--version 1.1 | --draft] [--into FOLDER]
"""
import argparse
import hashlib
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORDS = {"1.0": "25430223", "1.1": "25485507", "1.2": "25539040"}        # docs/publishing.md
DRAFT, FROM = "1.2", "1.1"                              # a draft, made with `make --from` an earlier record's files: the same measurements
# each record's SHA256SUMS.txt, by its own SHA-256, as read when the record was published: the files are held to it before anything is worked out
SUMS = {"1.0": "51242ecf79eaf60e1cd0a8d31989e49d6e63beaeda5acd67614f28c86d088158", "1.1": "56d6901d5e29b67508f50a8ed477172f434587d7d8d6b063f0c81959c69abb5e",
        "1.2": "72183abc3aad0725ca1a1efafe0fd7fb5b90f1b06a0da961246b2054c5a861ed"}



WAITS = (30, 90, 270)            # seconds before asking Zenodo again: it answers 502 to 504 now and then when busy


def fetched(url):
    """The bytes at a URL, asked again after each wait while the server is busy or does not answer."""
    for wait in (*WAITS, None):
        try:
            with urllib.request.urlopen(url, timeout=300) as r:
                return r.read()
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as e:
            if wait is None or (isinstance(e, urllib.error.HTTPError) and e.code not in (429, 500, 502, 503, 504)):
                raise
            print(f"{url}: {e}; asked again in {wait} s", flush=True)
            time.sleep(wait)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--version", default="1.2", choices=sorted(RECORDS))
    p.add_argument("--into", type=Path, help="where to download and unpack (default data/reproduce/eclipse-VERSION)")
    p.add_argument("--draft", action="store_true", help=f"version {DRAFT}, drafted: this checkout's code on version {FROM}'s measurements")
    a = p.parse_args()
    if a.draft:
        a.version = FROM
    here = (a.into or ROOT / "data" / "reproduce" / f"eclipse-{a.version}").resolve()
    package = here / "package"
    package.mkdir(parents=True, exist_ok=True)
    start = time.time()
    record = json.loads(fetched(f"https://zenodo.org/api/records/{RECORDS[a.version]}"))
    if record["metadata"]["version"] != a.version:
        sys.exit(f"Zenodo's record {RECORDS[a.version]} is version {record['metadata']['version']}, not {a.version}")
    for f in record["files"]:
        out = package / f["key"]
        if not out.exists() or out.stat().st_size != f["size"]:
            out.write_bytes(fetched(f["links"]["self"]))
        kind, want = f["checksum"].split(":")
        if hashlib.new(kind, out.read_bytes()).hexdigest() != want:
            sys.exit(f"{out} is not the file Zenodo holds ({f['checksum']})")
    print(f"{len(record['files'])} files of doi:{record['doi']} in {package}, each Zenodo's by its checksum, {time.time() - start:.0f} s")
    listed(package, a.version)
    if a.draft:
        draft(package, here)
    source = next(package.glob("SignalSearchYoke-source-*.zip"))
    with zipfile.ZipFile(source) as z:
        z.extractall(here)
        code = here / z.namelist()[0].split("/")[0]          # 1.0's zip unpacks to SignalSearchYoke-COMMIT, 1.1's to its own name
    start = time.time()
    r = subprocess.run([sys.executable, "tools/eclipse_report.py", "check", str(package)], cwd=code, capture_output=True, text=True)
    print((r.stdout + r.stderr).strip())
    print(f"check with the code of {source.stem}: exit {r.returncode}, {time.time() - start:.0f} s")
    if r.returncode:
        differences(code, package, here)
        if "--elsewhere" in (code / "tools" / "eclipse_report.py").read_text(encoding="utf-8"):     # from version 1.2
            r = subprocess.run([sys.executable, "tools/eclipse_report.py", "check", str(package), "--elsewhere"], cwd=code, capture_output=True, text=True)
            print((r.stdout + r.stderr).strip())
            print(f"check --elsewhere, each number held to what another computer may move it: exit {r.returncode}")
    sys.exit(r.returncode)


def listed(package, version):
    """Refuses the record's files unless its SHA256SUMS.txt is the one published and every file is as it lists."""
    sums = package / "SHA256SUMS.txt"
    if hashlib.sha256(sums.read_bytes()).hexdigest() != SUMS[version]:
        sys.exit(f"{sums} is not version {version}'s published SHA256SUMS.txt")
    for line in sums.read_text(encoding="utf-8").splitlines():
        h, name = line.split("  ")
        if hashlib.sha256((package / name).read_bytes()).hexdigest() != h:
            sys.exit(f"{package / name} is not the file of version {version}'s SHA256SUMS.txt")
    print(f"every file of version {version} as its published SHA256SUMS.txt lists it")


def draft(package, here):
    """Version DRAFT worked out with this checkout's code from the package's measurements, against its committed results: refused unless those
    results were made from the same frozen files and with this checkout's code (tools/ and the environments unchanged since their commit)."""
    start, worked = time.time(), here / f"worked-{DRAFT}.json"
    results = json.loads((ROOT / "docs" / "reports" / f"four-eclipsing-pairs-{DRAFT}-results.json").read_text(encoding="utf-8"))
    for name, h in results.get("frozen_sha256", {}).items():
        if hashlib.sha256((package / name).read_bytes()).hexdigest() != h:
            sys.exit(f"version {DRAFT}'s results record another {name} than version {FROM}'s")
    if not results.get("frozen_sha256"):
        sys.exit(f"version {DRAFT}'s results do not record the files they were made from")
    same = subprocess.run(["git", "diff", "--quiet", results["commit"], "HEAD", "--", "tools", "docs/environments"], cwd=ROOT)
    if same.returncode:
        sys.exit(f"this checkout's tools/ is not that of commit {results['commit']}, which version {DRAFT}'s results name")
    print(f"version {DRAFT}'s results: made from version {FROM}'s files, with this checkout's code (commit {results['commit']})")
    subprocess.run([sys.executable, "tools/eclipse_report.py", "worked", str(package), str(worked)], cwd=ROOT, check=True)
    r = subprocess.run([sys.executable, "tools/eclipse_report.py", "compare", str(ROOT / "docs" / "reports" / f"four-eclipsing-pairs-{DRAFT}-results.json"), str(worked),
                        "--elsewhere", "--out", str(here / f"differences-{DRAFT}.json")], cwd=ROOT, capture_output=True, text=True)
    print((r.stdout + r.stderr).strip())
    print(f"version {DRAFT}, drafted, worked out with this checkout's code: exit {r.returncode}, {time.time() - start:.0f} s; "
          f"every number not the same is in {here / f'differences-{DRAFT}.json'}")
    sys.exit(r.returncode)


DIFFER = """
import json, sys
from pathlib import Path
sys.path.insert(0, "tools")
import eclipse_report as e
folder = Path(sys.argv[1])
got = json.loads(json.dumps(e.numbers(folder)))
Path(sys.argv[2]).write_text(json.dumps(got), encoding="utf-8")
kept = json.loads((folder / "results.json").read_text(encoding="utf-8"))
def walk(a, b, at):
    if isinstance(a, dict):
        for k in a:
            walk(a[k], b.get(k) if isinstance(b, dict) else None, f"{at}.{k}")
    elif isinstance(a, list):
        if not isinstance(b, list) or len(a) != len(b):
            print(f"{at}: length {len(a)} against {None if not isinstance(b, list) else len(b)}")
        else:
            for i, (x, y) in enumerate(zip(a, b)):
                walk(x, y, f"{at}[{i}]")
    elif not e.same(a, b):
        print(f"{at}: published {a!r}, worked out {b!r}")
for k in got:
    walk(kept[k], got[k], k)
"""


def differences(code, package, here):
    """Which numbers came out differently, each with the published value beside it; and all of them, with how far each moved in its own errors,
    in differences.json, by this checkout's eclipse_report."""
    worked = here / "worked.json"
    r = subprocess.run([sys.executable, "-c", DIFFER, str(package), str(worked)], cwd=code, capture_output=True, text=True)
    lines = [x for x in r.stdout.splitlines() if x.strip()]
    print(f"{len(lines)} numbers differ:")
    print("\n".join(lines[:60]))
    subprocess.run([sys.executable, "tools/eclipse_report.py", "compare", str(package / "results.json"), str(worked), "--elsewhere", "--out", str(here / "differences.json")],
                   cwd=ROOT, capture_output=True, text=True)
    print(f"each, with how far it moved in its own errors: {here / 'differences.json'}")


if __name__ == "__main__":
    main()
