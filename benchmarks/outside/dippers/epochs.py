"""DR4 epoch photometry of chosen dippers (DR3 id assumed = DR4 id; checked by position later), kept as json per star."""
import csv, json, sys, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import pyarrow.compute as pc
from gaia_curves import bulk_folders, blocks
COLS = ["g_obs_time", "g_mag", "g_n_obs", "g_flux_over_error", "bp_mag", "rp_mag"]
out = Path(sys.argv[2]); out.mkdir(exist_ok=True)
ids = [int(x) for x in sys.argv[3].split(",")]
folders = bulk_folders()
def one(i):
    p = out / f"{i}.json"
    if p.exists(): return
    t0, rows = time.time(), []
    for t in blocks(i, folders, COLS):
        t = t.filter(pc.equal(t["source_id"], i))
        rows += [list(r) for r in zip(*(t[c].to_pylist() for c in COLS))]
    p.write_text(json.dumps(sorted(rows, key=lambda r: (r[0] is None, r[0] or 0))))
    print(i, len(rows), round(time.time() - t0, 1), flush=True)
with ThreadPoolExecutor(int(sys.argv[4]) if len(sys.argv) > 4 else 1) as pool:
    list(pool.map(one, ids))
