"""Find rows of OpenOrbit_v2.4.fits (sorted by source_id) by HTTP range requests, without downloading the 5.2 GB file."""
import sys, json, io, requests, numpy as np
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits
URL = "https://caltech.app.box.com/index.php?rm=box_download_shared_file&shared_name=m90be6hpsjypknrwswkfvw2npiqfotc3&file_id=f_2663043674393"
S = requests.Session(); S.headers["User-Agent"] = "Mozilla/5.0"
def get(a, b):
    for _ in range(5):
        try:
            r = S.get(URL, headers={"Range": f"bytes={a}-{b-1}"}, timeout=120)
            if r.status_code == 206 and len(r.content) == b - a: return r.content
        except Exception: pass
    raise RuntimeError((a, b))
head = get(0, 400000)
hdr1_start = 2880
h = fits.Header.fromstring(head[hdr1_start:].split(b"END" + b" " * 77)[0].decode() + "END" + " " * 77)
cards = head[hdr1_start:].find(b"END" + b" " * 77)
hdr_len = ((cards + 80 + 2879) // 2880) * 2880
data0 = hdr1_start + hdr_len
W, N = h["NAXIS1"], h["NAXIS2"]
names = [h[f"TTYPE{i}"] for i in range(1, h["TFIELDS"] + 1)]
hh = h.copy(); hh["NAXIS2"] = 1
def decode(raw):
    buf = fits.PrimaryHDU().header.tostring().encode() + hh.tostring().encode() + raw + b"\0" * ((2880 - len(raw) % 2880) % 2880)
    with fits.open(io.BytesIO(buf)) as f:
        return f[1].data[0]
sid_col = names.index("source_id"); off = 0
# byte offset of source_id within a row
d1 = fits.BinTableHDU.from_columns(fits.ColDefs([fits.Column(name=h[f"TTYPE{i}"], format=h[f"TFORM{i}"]) for i in range(1, h["TFIELDS"] + 1)]), nrows=1)
off = d1.columns._recformats if False else None
dt = d1.data.dtype; off = dt.fields["source_id"][1]
def sid_at(i): return int(np.frombuffer(get(data0 + i * W + off, data0 + i * W + off + 8), ">i8")[0])
print("rows", N, "width", W, "data at", data0, file=sys.stderr)
K = 512
idx = np.linspace(0, N - 1, K).astype(int)
with ThreadPoolExecutor(6) as ex: coarse = list(ex.map(sid_at, idx))
def find(t):
    j = np.searchsorted(coarse, t)
    if j < K and coarse[j] == t: i = idx[j]
    else:
        if j == 0 or j == K: return t, None
        lo, hi = idx[j - 1], idx[j]
        i = None
        while hi - lo > 1:
            m = (lo + hi) // 2; s = sid_at(m)
            if s == t: i = m; break
            lo, hi = (m, hi) if s < t else (lo, m)
        if i is None: return t, None
    row = decode(get(data0 + i * W, data0 + (i + 1) * W))
    return t, {n: (row[n].tolist() if hasattr(row[n], "tolist") else row[n]) for n in names}
targets = sorted(int(x) for x in open(sys.argv[1]).read().split())
with ThreadPoolExecutor(6) as ex: res = dict(ex.map(find, targets))
def clean(v):
    if isinstance(v, (bytes, np.bytes_)): return v.decode().strip()
    if isinstance(v, float) and not np.isfinite(v): return None
    if isinstance(v, list): return None if len(v) > 20 else [clean(x) for x in v]
    return v
json.dump({str(k): ({n: clean(x) for n, x in v.items()} if v else None) for k, v in res.items()}, open(sys.argv[2], "w"), indent=0, default=str)
print(sum(v is not None for v in res.values()), "of", len(res), "found", file=sys.stderr)
