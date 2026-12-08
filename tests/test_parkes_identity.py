"""A Parkes cadence known as Parkes (docs/next-work.md, section 3, "What in the code is Green Bank's"): the
telescope from the file's name, never from telescope_id (Parkes headers say 6, Green Bank's, as often as 4);
check 5 and the elevation at Parkes' place; check 6's recurrence within one telescope; Green Bank's flux scale
and session report refused for a Parkes look. Each beside the Green Bank path, which must give exactly what it
gave before: the old code is copied here and compared."""
import math
import tempfile
import unittest
from pathlib import Path

import numpy as np

import synth  # noqa: F401  (paths and a throwaway data folder)

import check
import injection
import instrument
import reading
import seti
import store
import vetting
import yoke

# The development cadence (data/analysis/parkes_development.json), written here so the tests run without the data folder.
DEV = {"looks": [{"url": f"http://blpd8.ssl.berkeley.edu/dl/Parkes_57708_{s}_HIP27072_{k}_fine.h5"}
                 for s, k in ((67476, "S"), (67822, "R"), (68161, "S"), (68500, "R"), (68840, "S"), (69180, "R"))],
       "mjd": [57708.780960648146]}
PARKES_URLS = [lk["url"] for lk in DEV["looks"]]
GBT_URLS = [f"https://bldata.berkeley.edu/pipeline/AGBT17A_999_01/blc00_guppi_57872_{20000 + 300 * i}_"
            f"{'KIC8462852' if i % 2 == 0 else 'KIC8462852_OFF'}_{i:04d}.gpuspec.0000.h5" for i in range(6)]


# --- the code as it was, for the Green Bank comparisons --------------------------------------------------

def old_coarse_width(attrs, chunk_width):
    if "coarse_channel" in attrs:
        return int(attrs["coarse_channel"])
    if int(attrs.get("telescope_id", 0)) == 6:
        return int(round(seti.GBT_COARSE_MHZ / abs(float(attrs["foff"]))))
    return int(chunk_width)


def old_expected_drift(f_mhz, mjd, ra_hours, dec_deg):
    jd = mjd + 2400000.5
    d = jd - 2451545.0
    gmst = (18.697374558 + 24.06570982441908 * d) % 24
    lst = (gmst + vetting.GBT_LON / 15) % 24
    h = math.radians((lst - ra_hours) * 15)
    dec, ra = math.radians(dec_deg), math.radians(ra_hours * 15)
    f = f_mhz * 1e6
    rot = (-f * vetting.EARTH_OMEGA ** 2 * vetting.EARTH_R * math.cos(math.radians(vetting.GBT_LAT)) * math.cos(dec)
           * math.cos(h) / vetting.C)
    g = math.radians((357.528 + 0.9856003 * d) % 360)
    lam = math.radians((280.460 + 0.9856474 * d + 1.915 * math.sin(g) + 0.020 * math.sin(2 * g)) % 360)
    sun = np.array([math.cos(lam), math.cos(vetting.OBLIQUITY) * math.sin(lam),
                    math.sin(vetting.OBLIQUITY) * math.sin(lam)])
    to = np.array([math.cos(dec) * math.cos(ra), math.cos(dec) * math.sin(ra), math.sin(dec)])
    orb = f * vetting.SUN_PULL * float(sun @ to) / vetting.C
    return rot + orb, rot, orb


def old_elevation(mjd, ra_hours, dec_deg):
    gmst = (18.697374558 + 24.06570982441908 * (mjd + 2400000.5 - 2451545.0)) % 24
    h = math.radians(((gmst + vetting.GBT_LON / 15) % 24 - ra_hours) * 15)
    lat, dec = math.radians(vetting.GBT_LAT), math.radians(dec_deg)
    return math.degrees(math.asin(math.sin(lat) * math.sin(dec) + math.cos(lat) * math.cos(dec) * math.cos(h)))


def old_recurrence_files(db, session, on_positions=None):
    own = {f["file_id"]: f["cadence_position"] for f in store.cadence_rows(db, session)}
    archive = store.cadence_session(db, session)
    out = []
    for r in db.execute("SELECT file_id, tstart_mjd, target, session, cadence_position FROM files"):
        pos = own.get(r["file_id"])
        if pos is not None and (pos % 2 == 0 if on_positions is None else pos in on_positions):
            continue
        if pos is None and on_positions is not None and r["session"] == archive and r["cadence_position"] is None:
            continue
        out.append({"file_id": r["file_id"], "tstart_mjd": r["tstart_mjd"], "target": r["target"],
                    "session": r["session"]})
    return out


def _index(url, foff, tid, tstart=57708.78, ra="05:44:00", dec="-61:00:00"):
    return {"url": url, "etag": '"v1"', "size": 100, "shape": [16, 1, 64], "chunk_shape": [1, 1, 64],
            "attrs": {"tstart": tstart, "fch1": 3000.0, "foff": foff, "tsamp": 18.253611008, "nchans": 64,
                      "telescope_id": tid, "src_raj": ra, "src_dej": dec}}


def _fresh_store():
    return store.connect(Path(tempfile.mkdtemp(prefix="ssy-parkes-")) / "ssy.sqlite")


def _put(db, session, target, urls, foff, tid, tstart):
    ids = [store.upsert_file(db, _index(u, foff, tid, tstart + i * 0.004), session=session,
                             target=target if i % 2 == 0 else f"{target}_OFF", cadence_target=target, position=i,
                             is_on=i % 2 == 0) for i, u in enumerate(urls)]
    store.register_cadence(db, session, target, urls, ids)
    return ids


class Identity(unittest.TestCase):
    def test_telescope_from_the_name(self):
        for u in PARKES_URLS:
            self.assertEqual(reading.telescope(u), "Parkes")
        self.assertEqual(reading.telescope(r"C:\slices\Parkes_57708_67476_HIP27072_S_fine_3000-3003.h5"), "Parkes")
        for u in GBT_URLS + ["data/validation/Voyager1.single_coarse.fine_res.h5", "0.h5", ""]:
            self.assertEqual(reading.telescope(u), "GBT")
        self.assertEqual(reading.telescope("0.h5", "Parkes"), "Parkes")           # named by the caller
        self.assertEqual(reading.telescope(PARKES_URLS[0], "GBT"), "GBT")
        with self.assertRaises(yoke.Refusal):
            reading.telescope("0.h5", "Arecibo")

    def test_coarse_width(self):
        # Parkes, whatever its header says: the chunk width, where tools/parkes_dc.py found the DC spike
        for tid in (6, 4):
            a = {"telescope_id": tid, "foff": 2.7939677238464355e-06}
            self.assertEqual(seti.coarse_width(a, 1 << 20, "Parkes"), 1 << 20)
            self.assertEqual(seti.coarse_width(a, 64, "Parkes"), 64)
        self.assertEqual(seti.coarse_width({"telescope_id": 6, "foff": 2.79e-6, "coarse_channel": 128}, 64, "Parkes"),
                         128)                                                       # a saved slice's own record
        # Green Bank and anything unnamed: exactly the old rule
        cases = [{"telescope_id": 6, "foff": -2.835503418452676e-06}, {"telescope_id": 6, "foff": -2.7939677238464355e-06},
                 {"telescope_id": 6, "foff": -2.79e-6, "coarse_channel": 64}, {"telescope_id": 1, "foff": 1e-6},
                 {"telescope_id": 4, "foff": 2.79e-6}, {"foff": -2.79e-6}]
        for a in cases:
            for chunk in (16384, 1 << 20):
                for tel in (None, "GBT"):
                    self.assertEqual(seti.coarse_width(a, chunk, tel), old_coarse_width(a, chunk), (a, chunk, tel))

    def _file(self, folder, name, foff, tid=6):
        h5py = reading.h5()
        path = Path(folder) / name
        rng = np.random.default_rng(3)
        x = (100 + rng.normal(0, 1, (16, 1, 256))).astype(np.float32)
        x[:, 0, 32::64] += 500                                                      # a spike at each 64's middle
        with h5py.File(path, "w") as f:
            d = f.create_dataset("data", data=x, chunks=(1, 1, 64))
            for k, v in {"fch1": 3000.0, "foff": foff, "nchans": 256, "tsamp": 18.253611008, "tstart": 57708.78,
                         "telescope_id": tid, "source_name": "HIP27072"}.items():
                d.attrs[k] = v
        return path

    def test_read_and_save_a_slice(self):
        folder = tempfile.mkdtemp(prefix="ssy-parkes-")
        foff = 2.7939677238464355e-06
        p = self._file(folder, "Parkes_57708_67476_HIP27072_S_fine.h5", foff)       # says 6, is Parkes
        s = seti.read_slice(p, -1e12, 1e12)
        self.assertEqual((s["coarse_channel"], s["telescope"]), (64, "Parkes"))
        self.assertTrue(all(abs(s["spectra"][:, c].mean() - 100) < 2 for c in (32, 96, 160, 224)))  # blanked
        saved = seti.save(s, Path(folder) / "0.h5")                                # the name lost
        with reading.h5().File(saved, "r") as f:
            self.assertEqual((int(f["data"].attrs["telescope_id"]), str(f["data"].attrs["telescope"])), (4, "Parkes"))
        again = seti.read_slice(saved, -1e12, 1e12)
        self.assertEqual((again["telescope"], again["coarse_channel"]), ("Parkes", 64))

        # Green Bank: the slice and the saved header exactly as before (no telescope key, telescope_id 6)
        g = self._file(folder, "blc00_guppi_57872_20000_KIC8462852_0001.gpuspec.0000.h5", -foff)
        s = seti.read_slice(g, -1e12, 1e12)
        self.assertNotIn("telescope", s)
        self.assertEqual(s["coarse_channel"], old_coarse_width({"telescope_id": 6, "foff": -foff}, 64))
        self.assertEqual(sorted(s), sorted(["spectra", "fch1", "foff", "tsamp", "first_channel", "coarse_channel",
                                            "tstart", "target", "fetched_mb"]))
        saved = seti.save(s, Path(folder) / "1.h5")
        with reading.h5().File(saved, "r") as f:
            attrs = dict(f["data"].attrs)
        self.assertNotIn("telescope", attrs)
        self.assertEqual(int(attrs["telescope_id"]), 6)

    def test_cadence_files_given(self):
        db = _fresh_store()
        session, urls, scans = seti._cadence_files(db, "HIP27072", None, print,
                                                   (seti.parkes_session(PARKES_URLS), PARKES_URLS))
        self.assertEqual(session, "Parkes_57708_67476_HIP27072")
        self.assertEqual(urls, PARKES_URLS)
        self.assertEqual([s["target"] for s in scans], ["HIP27072", "HIP27072_R"] * 3)
        _, _, scans = seti._cadence_files(db, "KIC8462852", None, print, ("AGBT17A_999_01", GBT_URLS))
        self.assertEqual([s["target"] for s in scans], ["KIC8462852", "KIC8462852_OFF"] * 3)   # as before
        self.assertIsNone(seti._parkes_target("https://example.invalid/other.h5"))
        with self.assertRaises(yoke.Refusal):
            seti.parkes_session(GBT_URLS)
        db.close()


class Place(unittest.TestCase):
    GRID = [(f, mjd, ra, dec) for f in (1420.0, 2270.0, 3137.0) for mjd in (57708.78, 57872.3, 58819.83)
            for ra in (0.0, 5.74, 14.19, 19.4) for dec in (-61.0, -5.0, 44.8, 52.2)]

    def test_green_bank_drift_and_elevation_as_before(self):
        for f, mjd, ra, dec in self.GRID:
            self.assertEqual(vetting.expected_drift(f, mjd, ra, dec), old_expected_drift(f, mjd, ra, dec))
            self.assertEqual(vetting.expected_drift(f, mjd, ra, dec, "GBT"), old_expected_drift(f, mjd, ra, dec))
            self.assertEqual(instrument.elevation(mjd, ra, dec), old_elevation(mjd, ra, dec))

    def test_parkes_place(self):
        lat, lon, _ = vetting.SITES["Parkes"]
        self.assertAlmostEqual(lat, -32.99840639865134, places=5)        # astropy-data's sites.json, "parkes"
        self.assertAlmostEqual(lon, 148.2635100132104, places=5)
        mjd = DEV["mjd"][0]
        gmst = (18.697374558 + 24.06570982441908 * (mjd + 2400000.5 - 2451545.0)) % 24
        lst = (gmst + lon / 15) % 24
        # a star at Parkes' latitude crossing its meridian is overhead there; at Green Bank it is not
        self.assertAlmostEqual(instrument.elevation(mjd, lst, lat, "Parkes"), 90.0, places=6)
        self.assertLess(instrument.elevation(mjd, lst, lat), 30.0)
        # the rotation term: cos(latitude) x cos(hour angle) at Parkes' own place
        for f, mjd, ra, dec in self.GRID:
            gmst = (18.697374558 + 24.06570982441908 * (mjd + 2400000.5 - 2451545.0)) % 24
            h = math.radians((((gmst + lon / 15) % 24) - ra) * 15)
            rot = (-f * 1e6 * vetting.EARTH_OMEGA ** 2 * vetting.EARTH_R * math.cos(math.radians(lat))
                   * math.cos(math.radians(dec)) * math.cos(h) / vetting.C)
            total, got_rot, orb = vetting.expected_drift(f, mjd, ra, dec, "Parkes")
            self.assertAlmostEqual(got_rot, rot, places=12)
            self.assertEqual(orb, old_expected_drift(f, mjd, ra, dec)[2])          # the orbit is no one place's

    def test_check_5_at_parkes(self):
        looks = [vetting.LookInfo([], DEV["mjd"][0] + k * 0.004, k, 0.0102, 2.79) for k in range(6)]
        ev = {"frequency_mhz": 3137.0, "drift_hz_s": -0.3, "snr": 30.0, "looks": [], "matches": [None] * 6}
        star = {"name": "HIP27072", "ra_hours": 5.74, "dec_deg": -61.0}
        five = lambda target: next(c for c in vetting.vet(ev, looks, target, (), [])["checks"] if c["n"] == 5)  # noqa: E731
        pk = five(dict(star, telescope="Parkes"))
        self.assertEqual(pk["evidence"]["expected"],
                         round(vetting.expected_drift(3137.0, looks[0].tstart, 5.74, -61.0, "Parkes")[0], 4))
        self.assertEqual(pk["evidence"]["observatory"], "Parkes")
        gb = five(star)                                                             # as before: Green Bank's
        self.assertEqual(gb["evidence"], {"observed": -0.3, **{k: round(v, 4) for k, v in zip(
            ("expected", "rotation", "orbit"), old_expected_drift(3137.0, looks[0].tstart, 5.74, -61.0))},
            "difference": round(-0.3 - old_expected_drift(3137.0, looks[0].tstart, 5.74, -61.0)[0], 4)})
        self.assertNotEqual(pk["evidence"]["expected"], gb["evidence"]["expected"])


class Recurrence(unittest.TestCase):
    def test_one_telescope_each(self):
        db = _fresh_store()
        g_ids = _put(db, "AGBT17A_999_01", "KIC8462852", GBT_URLS, -2.79e-6, 6, 57872.3)
        g2 = [u.replace("AGBT17A_999_01", "AGBT17A_999_02").replace("_57872_", "_57873_") for u in GBT_URLS]
        _put(db, "AGBT17A_999_02", "KIC8462852", g2, -2.79e-6, 6, 57873.3)
        ids = lambda rows: sorted(r["file_id"] for r in rows)  # noqa: E731
        before = {on: ids(old_recurrence_files(db, "AGBT17A_999_01", on)) for on in (None, (1, 3, 5))}
        for on, want in before.items():                                            # Green Bank only: as before
            self.assertEqual(ids(check.recurrence_files(db, "AGBT17A_999_01", on)), want)
        p_ids = _put(db, "Parkes_57708_67476_HIP27072", "HIP27072", PARKES_URLS, 2.79e-6, 6, DEV["mjd"][0])
        for on, want in before.items():                                            # Parkes files added: unchanged
            self.assertEqual(ids(check.recurrence_files(db, "AGBT17A_999_01", on)), want)
        got = ids(check.recurrence_files(db, "Parkes_57708_67476_HIP27072"))
        self.assertEqual(got, sorted(p_ids[1::2]))                                 # its own OFF looks only
        self.assertFalse(set(got) & set(g_ids))
        self.assertNotIn("telescope", check.target_of(db, "AGBT17A_999_01"))
        self.assertEqual(check.target_of(db, "Parkes_57708_67476_HIP27072")["telescope"], "Parkes")
        db.close()

    def test_report_refused_for_parkes(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("report_root_parkes", str(yoke.ROOT / "report.py"))
        report = importlib.util.module_from_spec(spec)       # the root's report.py (tools/ has one too)
        spec.loader.exec_module(report)
        where = Path(tempfile.mkdtemp(prefix="ssy-parkes-")) / "ssy.sqlite"
        db = store.connect(where)
        _put(db, "Parkes_57708_67476_HIP27072", "HIP27072", PARKES_URLS, 2.79e-6, 6, DEV["mjd"][0])
        db.close()
        real = store.connect
        store.connect = lambda *a, **k: real(where)
        try:
            with self.assertRaises(yoke.Refusal) as e:
                report.build("HIP27072", "Parkes_57708_67476_HIP27072")
            self.assertIn("not available", e.exception.message)
        finally:
            store.connect = real


class Flux(unittest.TestCase):
    def test_no_green_bank_sefd_for_parkes(self):
        args = (15, 16, 2.7939677238464355, 18.253611008)
        before = 15 / math.sqrt(16) * injection.SEFD_JY / math.sqrt(2 * args[2] * args[3]) * args[2]
        self.assertEqual(injection.flux_jy_hz(*args), before)
        self.assertEqual(injection.flux_jy_hz(*args, telescope="GBT"), before)
        self.assertIsNone(injection.flux_jy_hz(*args, telescope="Parkes"))
        self.assertAlmostEqual(injection.flux_jy_hz(*args, sefd_jy=30.0, telescope="Parkes"), before * 3,
                               places=9)                                            # an SEFD given is used


class OverTheWeb(unittest.TestCase):
    """read_looks, with the archive replaced: a Parkes file whose header says 6 and one of Green Bank's."""

    def _index(self, url, foff, tid, chunk):
        return {"url": url, "shape": [16, 1, 256], "chunk_shape": [1, 1, chunk], "dtype": "float32", "filters": [],
                "chunks": [None] * (16 * -(-256 // chunk)),
                "attrs": {"fch1": 3000.0, "foff": foff, "nchans": 256, "tsamp": 18.253611008, "tstart": 57708.78,
                          "telescope_id": tid, "source_name": "X"}}

    def test_read_looks(self):
        foff = 2.7939677238464355e-06
        x = np.full((16, 256), 100.0, np.float32)
        x[:, 32::64] = 600.0
        idx = {PARKES_URLS[0]: self._index(PARKES_URLS[0], foff, 6, 64),
               GBT_URLS[0]: self._index(GBT_URLS[0], -foff, 6, 64)}
        real = reading.prepare, reading.read_many
        reading.prepare = lambda urls: [idx[u] for u in urls]
        reading.read_many = lambda want: ({u: x[:, a:b].copy() for u, (a, b) in want.items()},
                                          {u: 0 for u in want})
        try:
            got = seti.read_looks([PARKES_URLS[0], GBT_URLS[0]], -1e12, 1e12)
        finally:
            reading.prepare, reading.read_many = real
        pk, gb = got[PARKES_URLS[0]], got[GBT_URLS[0]]
        self.assertEqual((pk["coarse_channel"], pk["telescope"]), (64, "Parkes"))
        self.assertTrue(np.all(pk["spectra"] == 100.0))                            # every spike blanked
        self.assertNotIn("telescope", gb)                                           # Green Bank's: as before
        self.assertEqual(gb["coarse_channel"], old_coarse_width(idx[GBT_URLS[0]]["attrs"], 64))
        # the DC rules differ for Green Bank's header rule here (2^20 against chunks of 64), not for Parkes'
        self.assertFalse(seti.dc_rules_differ([idx[PARKES_URLS[0]]]))
        self.assertTrue(seti.dc_rules_differ([idx[GBT_URLS[0]]]))

    def test_tables_flux(self):
        rows = [{"where": "on", "position": 0, "bin": 0, "s_in": 15, "found_on_looks": 3, "label": "candidate",
                 "verdict": "unexplained, strong"}]
        args = (rows, 16, 2.7939677238464355, 18.253611008)
        gb, pk = injection.tables(*args), injection.tables(*args, telescope="Parkes")
        self.assertEqual(gb["by_cell"][0]["flux_jy_hz"], round(injection.flux_jy_hz(15, *args[1:]), 1))
        self.assertIsNone(pk["by_cell"][0]["flux_jy_hz"])
        self.assertEqual({k: v for k, v in gb["by_cell"][0].items() if k != "flux_jy_hz"},
                         {k: v for k, v in pk["by_cell"][0].items() if k != "flux_jy_hz"})
