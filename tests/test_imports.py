"""Every script parses; every module that needs nothing beyond
requirements.txt imports; seti.py answers --help."""
import os
import subprocess
import sys
import unittest

import synth  # noqa: F401  (paths and a temporary SSY_DATA)

ROOT = synth.ROOT

# Run only in another environment, or scripts that run on import: parsed, not imported.
ELSEWHERE = {
    "tools/bliss_curves.py": "BLISS's environment (pybliss, WSL)",
    "tools/bliss/backend_components.py": "BLISS's environment (pybliss)",
    "tools/bliss/flag_counts.py": "BLISS's environment (pybliss, through bliss_curves.py)",
    "tools/bliss/flag_patch_check.py": "BLISS's environment (pybliss, through flag_counts.py)",
    "tools/bliss/port_vs_bliss.py": "BLISS's environment (pybliss)",
    "tools/bliss/run_general.py": "BLISS's environment (pybliss, through bliss_curves.py)",
    "tools/turbo_curves.py": "turboSETI's environment",
    "tools/turbo_events.py": "turboSETI's environment",
    "tools/turbo_local.py": "turboSETI's environment",
    "tools/turbo_diag.py": "turboSETI's environment",
    "tools/setigen_frame.py": "turboSETI's environment (setigen)",
    "tools/setigen_plant.py": "setigen's own environment (docs/environments/setigen-windows.txt)",
    "tools/pickles_block.py": "turboSETI's environment, a script that runs on import",
    "tools/pickles_check.py": "turboSETI's environment, a script that runs on import",
    "tools/pickles_choices.py": "turboSETI's environment, a script that runs on import",
    "tools/parkes_false.py": "a script that takes its store from the command line on import",
    "tools/research_lead_onoff.py": "a script that takes its block from the command line on import",
    "tools/research_lead_peaks.py": "a script that takes its block from the command line on import",
    "tools/bliss_only.py": "a script that runs on import (reads data/)",
    "tools/gaia_everyone.py": "the Gaia environment (docs/environments/gaia-windows.txt)",
    "tools/gaia_pairs_strange.py": "the Gaia environment, through gaia_everyone.py",
    "tools/gaia_outer_orbits.py": "the Gaia environment, through gaia_everyone.py",
    "tools/gaia_period_release.py": "the Gaia environment, through gaia_everyone.py",
    "tools/gaia_f_star_tess.py": "the Gaia environment, through gaia_north.py",
    "tools/gaia_f_star_skymapper.py": "the Gaia environment, through gaia_ground.py",
    "tools/gaia_unlisted_catalogues.py": "the Gaia environment, through gaia_everyone.py",
    "tools/gaia_south_infrared.py": "the Gaia environment, through gaia_north.py",
    "tools/gaia_named_nss.py": "the Gaia environment, through gaia_ground.py",
    "tools/gaia_unlisted_release.py": "the Gaia environment, through gaia_north.py",
    "tools/gaia_unlisted_tess.py": "the Gaia environment, through gaia_north.py",
    "tools/gaia_unlisted_tess_near.py": "the Gaia environment, through gaia_north.py",
    "tools/gaia_unlisted_tess_own.py": "the Gaia environment, through gaia_north.py",
    "tools/gaia_long_periods_dr4.py": "the Gaia environment, through gaia_north.py",
    "tools/gaia_fade_orbit_conflicts.py": "the Gaia environment, through gaia_north.py",
    "tools/gaia_triples.py": "the Gaia environment, through gaia_north.py",
    "tools/gaia_fade_gas.py": "the Gaia environment, through gaia_widths.py",
    "tools/gaia_pairs_periods.py": "the Gaia environment, through gaia_triples.py",
    "tools/gaia_pairs_second.py": "the Gaia environment, through gaia_triples.py",
    "tools/gaia_pairs_timed.py": "the Gaia environment, through gaia_triples.py",
    "tools/gaia_pairs_environment.py": "the Gaia environment, through gaia_fades_environment.py",
    "tools/gaia_south_ground.py": "the ground environment, through gaia_eclipse.py",
    "tools/gaia_f_star_control.py": "the ground environment, through gaia_eclipse.py",
    "tools/gaia_third_eclipse.py": "the Gaia environment, through gaia_triples.py",
    "tools/gaia_third_reach.py": "the Gaia environment, through gaia_ground.py",
    "tools/gaia_third_ground.py": "the Gaia environment (ephemeris); look needs asassnV3 and pandas",
    "tools/gaia_one_eclipse.py": "the Gaia environment, through gaia_curves.py",
    "tools/gaia_fades_alone_tess.py": "the Gaia environment, through gaia_fades_confidence.py",
    "tools/gaia_tess_duplicates.py": "the Gaia environment, through gaia_north.py",
    "tools/gaia_signal_pixels.py": "the Gaia environment, through gaia_tess_pixels.py",
    "tools/gaia_unsupervised.py": "the Gaia environment",
    "tools/gaia_open_orbits.py": "the Gaia environment",
    "tools/gaia_elsewhere.py": "the Gaia environment",
    "tools/gaia_quadruples.py": "the Gaia environment",
    "tools/gaia_second_way.py": "the Gaia environment with light-curve and coniferest",
    "tools/gaia_guard.py": "the Gaia environment (docs/environments/gaia-windows.txt)",
    "tools/gaia_known_more.py": "the Gaia environment, through gaia_guard.py",
    "tools/gaia_s12_timing.py": "the Gaia environment, through gaia_rare.py",
    "tools/gaia_s10_timing.py": "the Gaia environment, through gaia_fades_confidence.py",
    "tools/gaia_two_sets.py": "the Gaia environment, through gaia_tess_pixels.py",
    "tools/gaia_two_sets_search.py": "the Gaia environment, through gaia_fades_period.py",
    "tools/gaia_faint_nights.py": "the Gaia environment, through gaia_fades_period.py",
    "tools/gaia_fades.py": "the Gaia environment (docs/environments/gaia-windows.txt)",
    "tools/gaia_inject.py": "the Gaia environment (docs/environments/gaia-windows.txt)",
    "tools/gaia_north.py": "the Gaia environment (docs/environments/gaia-windows.txt)",
    "tools/gaia_sb2_orbit.py": "the Gaia environment (docs/environments/gaia-windows.txt)",
    "tools/gaia_velocity.py": "the Gaia environment (docs/environments/gaia-windows.txt)",
    "tools/gaia_window.py": "the Gaia environment (through gaia_velocity.py)",
    "tools/gaia_second_lines.py": "the Gaia environment (through gaia_velocity.py)",
    "tools/gaia_fades_environment.py": "the Gaia environment (fsspec and pyarrow, for DR4's tables)",
    "tools/gaia_fades_scan.py": "the Gaia environment (fsspec and pyarrow, for DR4's tables)",
    "tools/gaia_scan_companions.py": "the Gaia environment (fsspec and pyarrow, for DR4's tables)",
    "tools/gaia_widths.py": "the Gaia environment (docs/environments/gaia-windows.txt)",
    "tools/quick_search.py": "numba (docs/environments/quick-windows.txt)",
    "tools/judge_worker.py": "Linux only (WSL, in its own namespaces: fork, resource)",
    "tools/explore_worker.py": "Linux only (WSL, in its own namespaces: fork, resource)",
}


def scripts():
    return sorted(p for pat in ("*.py", "tools/*.py", "tools/bliss/*.py") for p in ROOT.glob(pat))


class Imports(unittest.TestCase):
    def test_every_script_parses(self):
        for p in scripts():
            with self.subTest(p.relative_to(ROOT).as_posix()):
                compile(p.read_text(encoding="utf-8"), str(p), "exec")

    def test_modules_import(self):
        import importlib
        for p in scripts():
            rel = p.relative_to(ROOT).as_posix()
            if rel in ELSEWHERE:
                continue
            with self.subTest(rel):
                before = dict(os.environ)       # a script may set its store on import (tools/parkes_false.py)
                try:
                    importlib.import_module(p.stem)
                finally:
                    os.environ.clear()
                    os.environ.update(before)

    def test_seti_help(self):
        done = subprocess.run([sys.executable, str(ROOT / "seti.py"), "--help"], capture_output=True, text=True,
                              timeout=60, cwd=ROOT)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("find", done.stdout)


if __name__ == "__main__":
    unittest.main()
