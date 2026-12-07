"""Where the DC spike sits in a Parkes file's coarse channels (docs/next-work.md, section 3): Green Bank's is at
channel per // 2 of each coarse channel of `per` channels, counted in file order, and seti.blank_dc blanks that
channel. Parkes' band runs upward (foff > 0); if its spike were at the mirror (per // 2 - 1), blank_dc would miss
it. From the development cadence's first look only (data/analysis/parkes_development.json), a few whole coarse
channels from the middle of the band: each one's time-averaged spectrum, and where its strongest narrow spike is
against the channels around it.

    python tools/parkes_dc.py [N]        N coarse channels (default 4); data/analysis/parkes_dc.json
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import reading  # noqa: E402
import yoke  # noqa: E402

PER = 1 << 20           # channels a coarse channel (2.9297 MHz at 2.79 Hz), as at Green Bank
NEAR = 64               # channels either side of per // 2 looked at


def spike(mean):
    """The strongest narrow excess in one coarse channel's mean spectrum, against the median of its 32 neighbours
    either side: (its channel, its excess over them in units of their spread), over the whole coarse channel and
    within NEAR of the middle."""
    def score(i):
        around = np.r_[mean[max(i - 32, 0):max(i - 1, 0)], mean[i + 2:i + 33]]
        med = np.median(around)
        spread = np.median(np.abs(around - med)) * 1.4826 or 1e-12
        return float((mean[i] - med) / spread)
    mid = PER // 2
    near = {i - mid: round(score(i), 1) for i in range(mid - NEAR, mid + NEAR)}
    best = max(near, key=near.get)
    ratio = mean[1:-1] / np.maximum((mean[:-2] + mean[2:]) / 2, 1e-12)
    top = int(np.argmax(ratio)) + 1
    return {"best_near_middle": {"offset_from_per_half": best, "excess": near[best]},
            "at_per_half": near[0], "at_per_half_less_1": near[-1],
            "strongest_in_whole_coarse_channel": {"offset_from_per_half": top - mid,
                                                  "ratio_to_neighbours": round(float(ratio[top - 1]), 2)}}


def main(n=4):
    dev = json.loads((yoke.DATA / "analysis" / "parkes_development.json").read_text(encoding="utf-8"))
    url = dev["looks"][0]["url"]
    ix = reading.chunk_index(url)
    a = ix["attrs"]
    nchans = int(ix["shape"][-1])
    coarse = nchans // PER
    start = coarse // 2 - n // 2
    out = {"url": url, "fch1": float(a["fch1"]), "foff": float(a["foff"]), "nchans": nchans,
           "chunk": list(ix["chunk_shape"]), "coarse_channels": coarse, "per": PER, "read": []}
    for c in range(start, start + n):
        got, moved = reading.read_many({url: (c * PER, (c + 1) * PER)})
        mean = got[url].mean(axis=0) if got[url].ndim == 2 else got[url].reshape(-1, PER).mean(axis=0)
        row = {"coarse_channel": c, "mhz": float(a["fch1"]) + (c * PER + PER // 2) * float(a["foff"]),
               "bytes": moved[url], **spike(np.asarray(mean, dtype=np.float64))}
        out["read"].append(row)
        print(json.dumps(row))
    yoke.write(yoke.DATA / "analysis" / "parkes_dc.json", out, indent=1, stamp=True)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
