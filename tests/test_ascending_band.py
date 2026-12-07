"""A band that runs upward (positive foff, as Breakthrough Listen's Parkes files
have) searched, judged and planted the same as one that runs downward (Green
Bank's, negative foff): a synthetic cadence and its mirror, the channel axis
reversed and fch1 set to the old lowest channel's frequency, so every channel
keeps its physical frequency. The same signals (same MHz, same Hz/s) are
planted in both through the project's own planting, and the search, the
cadence test, matched.where and the recovery matching must give the same
signals at the same frequencies and drifts with the same labels.

Every sign was handled the same before 7 December 2026 but one:
searching.Plane measured each box width's noise on lines of positive k (falling
in frequency at Green Bank, rising where foff > 0), so a hit's S/N and a fast
signal's chosen drift differed a little, and a label on a threshold could flip.
It now measures on lines falling in frequency either way, and the upward band's
results are the downward band's exactly. Offline, about half a minute."""
import synth  # noqa: F401  (first: the tests' own data folder)

import unittest

import numpy as np

import injection
import matched
import onoff
import searching

# (x0 in the downward cadence's channels at the first look's start, drift Hz/s, S_in, where)
TONES = [(3000.3, 0.31, 40, "on"), (5000.7, -0.27, 40, "on"), (7000.2, 1.73, 60, "on"),
         (10500.6, -2.4, 80, "on"), (11500.4, 0.12, 40, "all"), (13500.5, -0.9, 50, "all")]


def mirror(cad):
    """The same looks with the band running upward: channels reversed, foff
    positive, fch1 the lowest frequency; each channel's frequency kept."""
    out = []
    for c in cad:
        s = c["s"]
        n_f = c["raw"].shape[1]
        raw = np.ascontiguousarray(c["raw"][:, ::-1])
        s2 = dict(s, spectra=raw, fch1=s["fch1"] + (n_f - 1) * s["foff"], foff=-s["foff"])
        out.append({"s": s2, "raw": raw, "spectra": raw, "sigma": np.ascontiguousarray(c["sigma"][::-1])})
    return out


def tones(n_f, up):
    return [{"x0": (n_f - 1 - x0) if up else x0, "drift": d, "s_in": s_in, "where": w, "bin": 0,
             "position": "middle"} for x0, d, s_in, w in TONES]


def run(cad, up):
    ts = tones(cad[0]["raw"].shape[1], up)
    out, events, looks = injection.trial(cad, ts, keep_looks=True)
    searched = [(lk.hits, lk.flat, True) for lk in looks]
    planted = [dict(c, spectra=lk.planted) for c, lk in zip(cad, looks)]
    jl, je, order = matched.our_events(planted, searched, matched.TRUE, 10, [{} for _ in range(6)])
    kept = matched._our_kept(jl, je, order)
    return ts, out, events, looks, kept


def judged(cad):
    """synth.judging_cadence's looks (thresholds straddled: a third ON look and an
    OFF echo seen only along the track) searched and judged with the true ON looks."""
    looks, events, _ = matched.our_events(cad, matched.our_search(cad), matched.TRUE, 10, [{} for _ in range(6)])
    return looks, events


def at_start(e, looks):
    """An event at the first look's start: its strongest hit, which gives its
    frequency, may be in another look when the S/N differ a little."""
    dt = (looks[e["seed_position"]].tstart - looks[0].tstart) * 86400
    return dict(e, frequency_mhz=e["frequency_mhz"] - e["drift_hz_s"] * dt / 1e6)


class _Both:
    """The downward cadence and its upward mirror, the same signals planted."""

    @classmethod
    def setUpClass(cls):
        down = synth.cadence(seed=3)
        cls.down, cls.up = down, mirror(down)
        cls.width_mhz = abs(down[0]["s"]["foff"])
        cls.d = _RUNS.get("down") or _RUNS.setdefault("down", run(cls.down, False))
        # The judging cadence planted downward and mirrored (planting and mirroring commute: the trial's
        # planting above is the project's own in both directions).
        jdown = synth.judging_cadence(5)
        cls.jd = _RUNS.get("jdown") or _RUNS.setdefault("jdown", judged(jdown))
        cls.u = run(cls.up, True)
        cls.ju = judged(mirror(jdown))

    def near(self, a, b):
        """Two hits or events the same signal: within a channel and 1e-4 Hz/s when the
        searches are each other's mirror; else within the search's own matching (its window
        and box in channels, three drift steps or 10%)."""
        step = self.d[3][0].step
        df = abs(a["frequency_mhz"] - b["frequency_mhz"]) / self.width_mhz
        dd = abs(a["drift_hz_s"] - b["drift_hz_s"])
        if self.MIRRORED_NOISE_LINES:
            return df <= 1 and dd <= 1e-4
        box = max(a.get("box_channels", 1), b.get("box_channels", 1))
        return df <= searching.WINDOW_CHANNELS + box and dd <= max(3 * step, 0.1 * abs(a["drift_hz_s"]))

    def pair(self, xs, ys):
        left = list(ys)
        out = []
        for x in xs:
            y = next((y for y in left if self.near(x, y)), None)
            self.assertIsNotNone(y, f"no counterpart for {x['frequency_mhz']:.6f} MHz {x['drift_hz_s']:+.4f} Hz/s")
            left.remove(y)
            out.append((x, y))
        self.assertEqual(left, [], "left over in the mirror")
        return out

    def test_the_mirror_keeps_each_channels_frequency(self):
        a, b = self.down[0]["s"], self.up[0]["s"]
        self.assertLess(a["foff"], 0)
        self.assertGreater(b["foff"], 0)
        n_f = a["spectra"].shape[1]
        for i in (0, 1, 777, n_f - 1):
            self.assertAlmostEqual(a["fch1"] + i * a["foff"], b["fch1"] + (n_f - 1 - i) * b["foff"], places=9)
            self.assertEqual(a["spectra"][3, i], b["spectra"][3, n_f - 1 - i])

    def test_a_drift_is_the_same_channels_either_way(self):
        lk_d, lk_u = self.d[3][0], self.u[3][0]
        for drift in (-3.1, -0.4, 0.0, 0.25, 2.2):
            self.assertAlmostEqual(lk_d.k(drift), -lk_u.k(drift))
            self.assertEqual(lk_d.box(lk_d.k(drift)), lk_u.box(lk_u.k(drift)))
        self.assertEqual(lk_d.width_hz, lk_u.width_hz)
        self.assertGreater(searching.MAX_DRIFT, 2.4)

    def test_the_search_finds_the_same_hits(self):
        for lk_d, lk_u in zip(self.d[3], self.u[3]):
            cut = [h for h in lk_d.hits if not h["shadow"]]
            self.assertGreater(len(cut), 0)
            for a, b in self.pair(cut, [h for h in lk_u.hits if not h["shadow"]]):
                self.assertEqual(a["drift_hz_s"] > 0, b["drift_hz_s"] > 0)
                if self.MIRRORED_NOISE_LINES:
                    self.assertEqual(a["drift_hz_s"], b["drift_hz_s"])
                    self.assertEqual(a["box_channels"], b["box_channels"])
                    self.assertAlmostEqual(a["snr"], b["snr"], delta=0.2)
                    self.assertAlmostEqual(a["end_frequency_mhz"], b["end_frequency_mhz"], delta=self.width_mhz)

    def test_the_planted_signals_are_found_where_planted(self):
        """In each ON look of both, a hit at the cut where the signal is, by the search's own matching."""
        s0 = self.down[0]["s"]
        for lk in self.d[3] + self.u[3]:
            if not lk.on:
                continue
            dt = (lk.tstart - self.d[3][0].tstart) * 86400
            for x0, drift, _, _ in TONES:
                f = s0["fch1"] + x0 * s0["foff"] + drift * dt / 1e6
                got = [h for h in lk.hits if not h["shadow"]
                       and abs(h["frequency_mhz"] - f) / self.width_mhz <= searching.WINDOW_CHANNELS + h["box_channels"]
                       and abs(h["drift_hz_s"] - drift) <= max(3 * lk.step, 0.1 * abs(drift))]
                self.assertTrue(got, f"{f:.6f} MHz {drift:+} Hz/s not found in look {lk.position} (foff {lk.foff:+.3g})")

    def test_the_cadence_test_gives_the_same_events_and_labels(self):
        ev_d = [at_start(e, self.d[3]) for e in self.d[2]]
        ev_u = [at_start(e, self.u[3]) for e in self.u[2]]
        self.assertEqual(len(ev_d), len(ev_u))
        for a, b in self.pair(ev_d, ev_u):
            for k in ("label", "in_on", "in_off"):
                self.assertEqual(a[k], b[k], f"{k} at {a['frequency_mhz']:.6f} MHz")
            self.assertEqual([m is None for m in a["matches"]], [m is None for m in b["matches"]])
            if self.MIRRORED_NOISE_LINES:
                self.assertEqual(a["drift_hz_s"], b["drift_hz_s"])
                self.assertEqual(a["drift_flag"], b["drift_flag"])
                for x, y in ((a["off_snr_max"], b["off_snr_max"]), (a["on_snr_min"], b["on_snr_min"])):
                    self.assertAlmostEqual(x, y, delta=0.2)
        self.assertEqual({e["label"] for e in ev_d}, {"candidate", "interference"})

    def test_each_planted_signals_journey_is_the_same(self):
        for a, b in zip(self.d[1], self.u[1]):
            self.assertEqual(a["drift"], b["drift"])
            for k in ("found_on_looks", "label", "any_candidate") + (("drift_flag",) if self.MIRRORED_NOISE_LINES
                                                                       else ()):
                self.assertEqual(a[k], b[k], k)
            self.assertEqual(a["found_on_looks"], 3)
            self.assertEqual(a["label"], "candidate" if a["where"] == "on" else "interference")

    def test_where_gives_the_same_frequency(self):
        n_f = self.down[0]["raw"].shape[1]
        for td, tu in zip(self.d[0], self.u[0]):
            for j in range(6):
                for mid in (False, True):
                    xd, fd = matched.where(self.down, td, j, mid)
                    xu, fu = matched.where(self.up, tu, j, mid)
                    self.assertAlmostEqual(fd, fu, places=9)
                    self.assertAlmostEqual(xu, n_f - 1 - xd, places=6)

    def test_recovery_matching_gives_the_same_answer(self):
        self.assertEqual(len(self.d[4]), len(self.u[4]))
        recovered = 0
        for td, tu in zip(self.d[0], self.u[0]):
            t_fd = {j: matched.where(self.down, td, j)[1] for j in matched.TRUE}
            t_fu = {j: matched.where(self.up, tu, j)[1] for j in matched.TRUE}
            for j in matched.TRUE:
                self.assertAlmostEqual(t_fd[j], t_fu[j], places=9)
            sd = matched._status(t_fd, td["drift"], self.d[4], [])
            su = matched._status(t_fu, tu["drift"], self.u[4], [])
            recovered += sd["three_looks"] == "recovered"
            # As searched, a fast signal's measured drift can differ by a few steps between the two (its box
            # width's noise is measured on other lines), and Margot et al.'s 0.05 Hz/s may then fall between.
            if self.MIRRORED_NOISE_LINES or abs(td["drift"]) < 1:
                for name, _, _ in matched.RECOVERY:
                    self.assertEqual(sd[name], su[name], name)
                self.assertEqual(sd["members"], su["members"])
                self.assertAlmostEqual(sd["nearest"]["df_hz"], su["nearest"]["df_hz"], delta=self.width_mhz * 1e6)
                self.assertAlmostEqual(sd["nearest"]["dd_hz_s"], su["nearest"]["dd_hz_s"], delta=1e-4)
        self.assertGreaterEqual(recovered, 3)


    def test_tracks_measured_where_no_hit_the_same(self):
        """The judging cadence: each event's label, and in every look without a hit the track measured
        there (its S/N, start in MHz, drift in Hz/s), and the OFF looks' fixed-frequency track."""
        (ld, ed), (lu, eu) = self.jd, self.ju
        step = ld[0].step
        tracked, flipped = 0, 0
        for a, b in self.pair([at_start(e, ld) for e in ed], [at_start(e, lu) for e in eu]):
            if a["label"] != b["label"]:
                # As searched, a label may differ only at a threshold: the OFF evidence on the side calling
                # it interference a shadow hit (S/N 5 to 10) or a track within 1 of OFF_MAX.
                self.assertFalse(self.MIRRORED_NOISE_LINES)
                x = a if a["label"] == "interference" else b
                offs = [lk for lk in x["looks"] if not lk["on"]]
                self.assertTrue(all((lk.get("hit_snr") or 0) < searching.SNR_MIN for lk in offs))
                self.assertLess(x["off_snr_max"], onoff.OFF_MAX + 1)
                flipped += 1
                continue
            for k in ("in_on", "in_off"):
                self.assertEqual(a[k], b[k], k)
            for p, (x, y) in enumerate(zip(a["looks"], b["looks"])):
                if self.MIRRORED_NOISE_LINES:
                    self.assertEqual(x.get("found"), y.get("found"))
                if x.get("found") or y.get("found"):
                    continue
                tracked += 1
                fx = ld[p].fch1 + x["track_channel"] * ld[p].foff
                fy = lu[p].fch1 + y["track_channel"] * lu[p].foff
                if self.MIRRORED_NOISE_LINES:
                    self.assertAlmostEqual(fx, fy, delta=self.width_mhz)
                    self.assertEqual(x["track_drift_hz_s"], y["track_drift_hz_s"])
                    self.assertAlmostEqual(x["track_snr"], y["track_snr"], delta=0.3)
                    if "track_snr_fixed" in x:
                        self.assertAlmostEqual(x["track_snr_fixed"], y["track_snr_fixed"], delta=0.3)
                elif x["track_snr"] >= 5 and a["seed_position"] == b["seed_position"]:
                    # A track seen, not noise, projected from the same look: the same place and drift.
                    self.assertAlmostEqual(fx, fy, delta=(searching.WINDOW_CHANNELS + 1) * self.width_mhz)
                    self.assertAlmostEqual(x["track_drift_hz_s"], y["track_drift_hz_s"], delta=3 * step)
            if self.MIRRORED_NOISE_LINES:
                for k in ("label", "seed_position", "drift_flag"):
                    self.assertEqual(a[k], b[k], k)
                self.assertAlmostEqual(a["off_snr_max"], b["off_snr_max"], delta=0.3)
                self.assertAlmostEqual(a["on_snr_min"], b["on_snr_min"], delta=0.3)
        self.assertGreater(tracked, 5)
        self.assertLessEqual(flipped, 1)
        # A kept candidate's track in an ON look without a hit (matched._our_kept's MHz from the track's
        # channel): the same place and drift either way.
        tracks_d = [t for ev in matched._our_kept(ld, ed, list(range(6))) for t in ev["tracks"]]
        tracks_u = [t for ev in matched._our_kept(lu, eu, list(range(6))) for t in ev["tracks"]]
        self.assertTrue(tracks_d)
        self.assertEqual(len(tracks_d), len(tracks_u))
        reach = 1 if self.MIRRORED_NOISE_LINES else searching.WINDOW_CHANNELS + 1
        for t in tracks_d:
            self.assertTrue(any(u[0] == t[0] and abs(u[1] - t[1]) <= reach * self.width_mhz
                                and abs(u[2] - t[2]) <= (1e-4 if self.MIRRORED_NOISE_LINES else 3 * step)
                                for u in tracks_u), t)
        # The ON look seen only along its track (S/N about 5.5): as in the downward band, so in the upward one.
        for ev in (ed, eu):
            self.assertTrue(any(not lk.get("found") and lk["on"] and (lk.get("track_snr") or 0) >= 5
                                for e in ev for lk in e["looks"]))
            self.assertIn("interference", {e["label"] for e in ev})
            self.assertIn("candidate", {e["label"] for e in ev})


_RUNS = {}


class Mirrored(_Both, unittest.TestCase):
    """The upward band's results are the downward band's exactly (within a
    channel; S/N within 0.2, the band's shape being joined at block centres half
    a channel off the middle)."""
    MIRRORED_NOISE_LINES = True


if __name__ == "__main__":
    unittest.main()
