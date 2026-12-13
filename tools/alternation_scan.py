"""How often does a window score as high as HIP17147-078 near 1254.48 MHz on a spectrum-to-spectrum repeat?

My own check of a lead of x0024 (the repeating-key flicker band), not the engine's detector. For every cached block,
every 16384-channel window and every look: sum channels in 16s, divide by the time mean, remove the per-spectrum
median of each 256-bin block, each bin's mean and linear trend; then the period contrast
D(p) = R(p) - (R(p-1) + R(p+1)) / 2 of the summed normalised time autocorrelation, p = 2..8.
A split of the six looks into three "ON" and three "OFF" scores min over its ON looks minus max(0, max over its OFF).
The true split is looks 0, 2, 4; the other 19 splits of 3 of 6 are the null. Writes one JSON line per block.

Usage: alternation_scan.py OUT.jsonl [BLOCK ...]  (default: every cached block)
"""
import itertools, json, pathlib, sys
import numpy as np

BLOCKS = pathlib.Path(__file__).resolve().parent.parent / "data" / "discovery" / "blocks"
W = 16384
SPLITS = [s for s in itertools.combinations(range(6), 3)]


def contrasts(x):
    nt = x.shape[0]
    x = x.reshape(nt, -1, 16).sum(2)
    m = x.mean(0)
    m[m == 0] = 1
    x = x / m - 1
    g = x.reshape(nt, -1, 256)
    x = (g - np.median(g, 2, keepdims=True)).reshape(nt, -1)
    t = np.arange(nt) - (nt - 1) / 2
    x = x - x.mean(0)
    x = x - np.outer(t, (t @ x) / (t @ t))
    d = (x * x).sum(0)
    d[d == 0] = 1
    R = np.array([((x[:-L] * x[L:]).sum(0) / d).sum() for L in range(1, 10)])
    return np.array([R[p - 1] - (R[p - 2] + R[p]) / 2 for p in range(2, 9)])


def block(path):
    h = json.loads((path / "block.json").read_text())["headers"][0]
    looks = [np.load(path / f"look{i}.npy", mmap_mode="r") for i in range(6)]
    n = min(l.shape[1] for l in looks)
    starts = list(range(0, n - W + 1, W))
    D = np.array([[contrasts(np.array(l[:, a:a + W], dtype="f8")) for l in looks] for a in starts])  # win, look, p
    out = {}
    for s in SPLITS:
        on = list(s)
        off = [i for i in range(6) if i not in s]
        sc = D[:, on, :].min(1) - np.maximum(0, D[:, off, :].max(1))
        j, p = np.unravel_index(sc.argmax(), sc.shape)
        out["".join(map(str, s))] = [round(float(sc[j, p]), 2), round(h["fch1"] + h["foff"] * (starts[j] + W / 2), 4), int(p + 2)]
    return {"block": path.name, "windows": len(starts), "best": out}


if __name__ == "__main__":
    dest = pathlib.Path(sys.argv[1])
    names = sys.argv[2:] or sorted(p.name for p in BLOCKS.iterdir() if (p / "look5.npy").exists())
    done = set()
    if dest.exists():
        done = {json.loads(l)["block"] for l in dest.read_text().splitlines() if l.strip()}
    for k, name in enumerate(names):
        if name in done:
            continue
        r = block(BLOCKS / name)
        with dest.open("a") as f:
            f.write(json.dumps(r) + "\n")
        print(f"{k + 1}/{len(names)} {name} true {r['best']['024'][0]}", flush=True)
