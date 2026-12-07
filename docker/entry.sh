#!/usr/bin/env bash
# The container's one command (docs/reproducing-results.md, "In a container").
#
#   check      (the default) the evidence package of report $SSY_VERSION: taken from $SSY_PACKAGE_DIR if
#              it is there, else downloaded from Zenodo; its SHA-256 checked against
#              docs/zenodo/$SSY_VERSION/SHA256SUMS.txt; unpacked as the data folder $SSY_DATA;
#              then `tools/evidence.py check`.
#   blocks     the same, then tools/regress_step10.py: two of step 10's blocks read again from
#              Breakthrough Listen's archive (about 1 GB), measured, and compared field by field with
#              their records. Prints passed or FAILED and exits 0 or 1.
#   versions   the two environments' versions; turboSETI imported in its own.
#   anything else is run as given, in /opt/ssy with the core environment (python seti.py ...).
set -euo pipefail
cd /opt/ssy

versions() {
    python -c "import sys, numpy, h5py, hdf5plugin, requests; print('core: Python', sys.version.split()[0], \
'numpy', numpy.__version__, 'h5py', h5py.__version__, 'hdf5plugin', hdf5plugin.version, 'requests', requests.__version__)"
    "$SSY_TURBOSETI_PYTHON" -I -c "import sys, turbo_seti, setigen, blimpy, numpy; \
from importlib.metadata import version as v; print('turboSETI: Python', sys.version.split()[0], 'turbo_seti', \
v('turbo_seti'), 'setigen', v('setigen'), 'blimpy', v('blimpy'), 'numpy', numpy.__version__)"
    # seti.py's own test (the version the comparisons were made with), then its pins against what is installed
    python -c "import json, seti; seti.need_turboseti(); print(json.dumps([seti.TURBOSETI_VERSION, seti.TURBOSETI_PINS]))" \
    | "$SSY_TURBOSETI_PYTHON" -I -c "
import json, shlex, sys
from importlib.metadata import version
from packaging.requirements import Requirement
want, pins = json.loads(sys.stdin.read())
bad = [] if version('turbo_seti') == want else ['turbo_seti ' + version('turbo_seti')]
for p in shlex.split(pins):
    r = Requirement(p)
    if not r.specifier.contains(version(r.name), prereleases=True):
        bad.append(f'{r.name} {version(r.name)} (seti.py pins {r.specifier})')
if bad:
    sys.exit('turboSETI environment does not meet seti.py: ' + '; '.join(bad))
print('turboSETI', want, 'and seti.py pins met:', pins)
"
}

prepare() {
    local sums="docs/zenodo/$SSY_VERSION/SHA256SUMS.txt"
    [ -f "$sums" ] || { echo "no $sums: SSY_VERSION must be a folder of docs/zenodo" >&2; exit 2; }
    local zip want got record
    zip=$(grep -o 'ssy-evidence-[0-9a-f]*\.zip' "$sums" | head -1)
    want=$(grep " \*$zip\$" "$sums" | cut -d' ' -f1)
    ZIP="$SSY_PACKAGE_DIR/$zip"
    if [ ! -f "$ZIP" ]; then
        record=$(grep -o 'zenodo\.[0-9]*' "docs/zenodo/$SSY_VERSION/README.md" | head -1 | cut -d. -f2)
        echo "downloading $zip from Zenodo record $record (about 262 MB)"
        mkdir -p "$SSY_PACKAGE_DIR"
        curl -fsSL --retry 3 -o "$ZIP.part" "https://zenodo.org/records/$record/files/$zip?download=1"
        mv "$ZIP.part" "$ZIP"
    fi
    got=$(sha256sum "$ZIP" | cut -d' ' -f1)
    echo "$zip: SHA-256 listed $want, found $got"
    [ "$want" = "$got" ] || { echo "the package is not the one deposited; nothing unpacked" >&2; exit 1; }
    if [ "$(cat "$SSY_DATA/.unpacked-from" 2>/dev/null)" != "$got" ]; then
        echo "unpacking its data/ as $SSY_DATA"
        python -I - "$ZIP" "$SSY_DATA" <<'EOF'
import shutil, sys, zipfile
from pathlib import Path
zip_path, data = sys.argv[1], Path(sys.argv[2]).resolve()
with zipfile.ZipFile(zip_path) as z:
    for name in z.namelist():
        if not name.startswith("data/") or name.endswith("/"):
            continue
        target = (data / name.removeprefix("data/")).resolve()
        if data not in target.parents:
            sys.exit(f"refused: {name} is outside the data folder")
        target.parent.mkdir(parents=True, exist_ok=True)
        with z.open(name) as src, open(target, "wb") as dst:
            shutil.copyfileobj(src, dst)
EOF
        echo "$got" > "$SSY_DATA/.unpacked-from"
    fi
    python tools/evidence.py check "$ZIP"
}

case "${1:-check}" in
    versions) versions ;;
    check) prepare ;;
    blocks)
        prepare
        python -u tools/regress_step10.py
        if python -c "import json, sys; sys.exit(0 if json.load(open('$SSY_DATA/analysis/regress_step10.json'))['passed'] else 1)"; then
            echo "PASS: the blocks measured again are the same as their records"
        else
            echo "FAIL: see $SSY_DATA/analysis/regress_step10.json"; exit 1
        fi ;;
    *) exec "$@" ;;
esac
