"""Every star the docs name, held against two independent fits of DR4's epoch astrometry (S21).

    .venv-gaia\\Scripts\\python tools/gaia_open_orbits.py       data/analysis/gaia_overlap/open_orbits.json, and a table on stdout
    .venv-gaia\\Scripts\\python tools/gaia_open_orbits.py get   the whole catalogue to data/catalogues/openorbit/ (5.2 GB), for S25's
                                                          comparison over the whole population; resumes where a break left it

- **OpenOrbit** (arXiv:2612.30798; 4.14 million orbits fitted afresh with gaiamock's DR4 module: a jackknife, a scan-angle test, a runner-up
  period): its catalogue, OpenOrbit_v2.4.fits (5.2 GB, sorted by source_id), is read row by row by HTTP range requests, never whole.
- **GAMS** (arXiv:2612.15890; 4,237,595 DR4 systems weighed for a luminous or a dark companion), read from its TAP service.
- Against DR4's own solutions as gaia_named_nss.py keeps them (named_nss.json): which orbits agree, which DR4 has that OpenOrbit lacks,
  which OpenOrbit has that DR4 does not.
- **Near the ecliptic poles:** within 30 degrees of the north ecliptic pole DR4's orbits pile up at 98 to 100 days with almost none at 93
  to 97, and far more of them look dark; an orbit of 89 to 100 days at ecliptic latitude beyond 60 degrees is marked as one Gaia's
  scanning may make.

A reading, not a test.
"""
import csv
import io
import json
import sys
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import requests

from gaia_named_nss import OUT as NSS
from gaia_named_nss import named

OUT = NSS.parent / "open_orbits.json"
BOX = "https://caltech.app.box.com/index.php?rm=box_download_shared_file&shared_name=m90be6hpsjypknrwswkfvw2npiqfotc3&file_id=f_2663043674393"
GAMS = "https://tap.gams-triage.org/tap/sync"
KEEP = ["sample", "flag", "bh_search", "bh_solid", "period_days", "sigma_period_days", "eccentricity", "a0_over_error", "mass_function_msun",
        "jack_frac", "scan_angle_pass", "runner_up_period", "long_period_flag", "ecl_lat", "phot_g_mean_mag"]
GAMS_COLUMNS = "source_id, nss_solution_type, period, significance, m1, q_min, p_ms, p_tr, status"
POLE, SHORT, LONG = 60.0, 89.0, 100.0
AGREE = 3.0                     # periods within 3 of their joint errors are one orbit
session = requests.Session()


def piece(a, b):
    for _ in range(6):
        try:
            r = session.get(BOX, headers={"Range": f"bytes={a}-{b - 1}"}, timeout=120)
            if r.status_code == 206 and len(r.content) == b - a:
                return r.content
        except requests.RequestException:
            pass
    raise SystemExit(f"OpenOrbit's file did not answer for bytes {a} to {b}")


class OpenOrbit:
    """The FITS table's layout from its header, then any row by its number."""

    def __init__(self):
        from astropy.io import fits
        head = piece(0, 400_000)
        end = head.find(b"END" + b" " * 77, 2880)
        self.header = fits.Header.fromstring(head[2880:end + 80].decode())
        self.start = 2880 + ((end - 2880 + 80 + 2879) // 2880) * 2880
        self.width, self.rows = self.header["NAXIS1"], self.header["NAXIS2"]
        columns = fits.ColDefs([fits.Column(name=self.header[f"TTYPE{i}"], format=self.header[f"TFORM{i}"]) for i in range(1, self.header["TFIELDS"] + 1)])
        self.dtype = fits.BinTableHDU.from_columns(columns, nrows=1).data.dtype.newbyteorder(">")
        self.offset = self.dtype.fields["source_id"][1]
        self.logical = {self.header[f"TTYPE{i}"] for i in range(1, self.header["TFIELDS"] + 1) if self.header[f"TFORM{i}"].endswith("L")}
        self.marks = np.linspace(0, self.rows - 1, 512).astype(int)
        with ThreadPoolExecutor(6) as pool:
            self.ids = list(pool.map(self.id_at, self.marks))

    def id_at(self, i):
        at = self.start + i * self.width + self.offset
        return int(np.frombuffer(piece(at, at + 8), ">i8")[0])

    def row(self, i):
        raw = piece(self.start + i * self.width, self.start + (i + 1) * self.width)
        r = np.frombuffer(raw, dtype=self.dtype)[0]
        return {k: (chr(r[k]) == "T") if k in self.logical else clean(r[k]) for k in KEEP if k in self.dtype.names}     # FITS logicals are the bytes T and F

    def find(self, source_id):
        j = int(np.searchsorted(self.ids, source_id))
        if j < len(self.ids) and self.ids[j] == source_id:
            return self.row(self.marks[j])
        if j in (0, len(self.ids)):
            return None
        lo, hi = self.marks[j - 1], self.marks[j]
        while hi - lo > 1:
            mid = (lo + hi) // 2
            s = self.id_at(mid)
            if s == source_id:
                return self.row(mid)
            lo, hi = (mid, hi) if s < source_id else (lo, mid)
        return None


def clean(v):
    if isinstance(v, (bytes, np.bytes_)):
        return v.decode().strip()
    if isinstance(v, np.ndarray):
        return None
    v = v.item() if hasattr(v, "item") else v
    return None if isinstance(v, float) and not np.isfinite(v) else v


def gams(ids):
    out = {}
    for k in range(0, len(ids), 60):
        q = f"SELECT {GAMS_COLUMNS} FROM gams_dr4.catalog_default WHERE source_id IN ({','.join(ids[k:k + 60])})"
        r = requests.post(GAMS, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, timeout=180)
        r.raise_for_status()
        out.update({x["source_id"]: x for x in csv.DictReader(io.StringIO(r.text))})
    return out


def dr4_orbit(rows):
    """(period, its error) of DR4's astrometric orbit for a star (rows as named_nss.json keeps them: [table, row] pairs), or (None, None)."""
    return next(((float(r["period"]), float(r["period_error"] or 0)) for t, r in rows if t == "nss_two_body_orbit" and r.get("period")
                 and ("Orbital" in r["solution_type"] or r["solution_type"] == "AstroSpectroSB1")), (None, None))


def ecliptic_latitudes(ids):
    """{source_id: ecliptic latitude} from Gaia DR4's positions, for the stars OpenOrbit does not give one."""
    from astropy import units
    from astropy.coordinates import BarycentricTrueEcliptic, SkyCoord

    from gaia_ground import ask
    out = {}
    for k in range(0, len(ids), 200):
        for r in ask(f"SELECT source_id, ra, dec FROM gaiadr4.gaia_source WHERE source_id IN ({', '.join(ids[k:k + 200])})"):
            c = SkyCoord(float(r["ra"]) * units.deg, float(r["dec"]) * units.deg).transform_to(BarycentricTrueEcliptic())
            out[r["source_id"]] = float(c.lat.deg)
    return out


SIZE = 5_214_430_080            # OpenOrbit_v2.4.fits, bytes
WHOLE = Path(__file__).resolve().parent.parent / "data" / "catalogues" / "openorbit" / "OpenOrbit_v2.4.fits"


def get(tries=40):
    """The whole catalogue, read in one stream from where the copy held ends; after a break, again in a minute."""
    WHOLE.parent.mkdir(parents=True, exist_ok=True)
    for _ in range(tries):
        have = WHOLE.stat().st_size if WHOLE.exists() else 0
        if have >= SIZE:
            break
        try:
            with session.get(BOX, headers={"Range": f"bytes={have}-"}, stream=True, timeout=(30, 300)) as r:
                r.raise_for_status()
                with WHOLE.open("ab") as f:
                    last = time.time()
                    for chunk in r.iter_content(1 << 22):
                        f.write(chunk)
                        if time.time() - last > 60:
                            print(f"{f.tell() / 1e9:.2f} of {SIZE / 1e9:.2f} GB", flush=True)
                            last = time.time()
        except requests.RequestException as e:
            print(f"a break at {WHOLE.stat().st_size / 1e9:.2f} GB ({type(e).__name__}); again in 60 s", flush=True)
            time.sleep(60)
    size = WHOLE.stat().st_size
    print(f"{size} bytes" + ("" if size == SIZE else f", not the {SIZE} expected"))
    if size != SIZE:
        sys.exit(1)


def main():
    ids = named()
    nss = json.loads(NSS.read_text(encoding="utf-8"))["rows"]
    table = OpenOrbit()
    with ThreadPoolExecutor(6) as pool:
        oo = dict(zip(ids, pool.map(lambda s: table.find(int(s)), ids)))
    gm = gams(ids)
    lacking = [s for s in ids if not (oo[s] or {}).get("ecl_lat") and SHORT <= (dr4_orbit(nss.get(s, []))[0] or 0) <= LONG]
    latitude = ecliptic_latitudes(lacking) if lacking else {}
    stars, count = {}, {"named": len(ids), "in OpenOrbit": 0, "in GAMS": len(gm), "DR4 orbits": 0, "both, periods agree": 0,
                        "both, periods differ": 0, "DR4 only": 0, "OpenOrbit only": 0, "near a pole, 89 to 100 days": 0}
    for s in ids:
        (mine, error), theirs = dr4_orbit(nss.get(s, [])), oo[s]
        p = theirs and theirs.get("period_days")
        count["in OpenOrbit"] += bool(theirs)
        count["DR4 orbits"] += mine is not None
        if mine and p:
            joint = (error ** 2 + (theirs.get("sigma_period_days") or 0) ** 2) ** 0.5
            count["both, periods agree" if abs(p - mine) <= AGREE * max(joint, 1e-6) else "both, periods differ"] += 1
        elif mine:
            count["DR4 only"] += 1
        elif p:
            count["OpenOrbit only"] += 1
        period = mine or p
        lat = (theirs or {}).get("ecl_lat") or latitude.get(s)
        pole = bool(period and lat is not None and SHORT <= period <= LONG and abs(lat) >= POLE)
        count["near a pole, 89 to 100 days"] += pole
        if mine or theirs or s in gm:
            stars[s] = {"DR4 period": mine, "OpenOrbit": theirs, "GAMS": gm.get(s), "near a pole": pole}
    OUT.write_text(json.dumps({"count": count, "stars": stars}, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(count, indent=1))
    print("| Star | DR4 period (d) | OpenOrbit period (d) | a0/error | mass function (Suns) | OpenOrbit flag, black hole | GAMS status | near a pole |")
    print("|---|---|---|---|---|---|---|---|")
    for s, v in stars.items():
        o, g = v["OpenOrbit"] or {}, v["GAMS"] or {}
        if v["DR4 period"] is None and not o.get("period_days"):
            continue
        print(f"| {s} | {v['DR4 period'] or ''} | {o.get('period_days') or ''} | {o.get('a0_over_error') or ''} | {o.get('mass_function_msun') or ''} | "
              f"{o.get('flag', '')}{', ' + str(o['bh_solid']) if o.get('bh_solid') else ''} | {g.get('status', '')} | {'yes' if v['near a pole'] else ''} |")


if __name__ == "__main__":
    get() if sys.argv[1:] == ["get"] else main()
