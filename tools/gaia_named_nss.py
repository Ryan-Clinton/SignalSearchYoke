"""Gaia DR4's non-single-star solutions for every star the docs name, so no orbit, acceleration or resolved companion is left unread.

    .venv-gaia\\Scripts\\python tools/gaia_named_nss.py           data/analysis/gaia_overlap/named_nss.json, and the table for the docs on stdout

The stars are every Gaia source id (17 to 19 digits) in docs/README.md, gaia-fades.md, gaia-everyone.md, next-work.md, telescope-targets.md and
status.md. For each, the rows of nss_two_body_orbit, nss_acceleration_astro, nss_non_linear_spectro, nss_multiple_orbits and nss_resolved_pair, with
the resolved neighbour's G from gaia_source. A star with none of these has none in DR4. This is a reading, not a test.
"""
import json
import re
from pathlib import Path

from gaia_ground import ask

ROOT = Path(__file__).resolve().parent.parent
DOCS = ["README.md", "gaia-fades.md", "gaia-everyone.md", "next-work.md", "telescope-targets.md", "status.md"]
OUT = ROOT / "data" / "analysis" / "gaia_overlap" / "named_nss.json"
TABLES = {"nss_two_body_orbit": "solution_type, period, period_error, eccentricity, inclination, significance, gof",
          "nss_acceleration_astro": "solution_type, significance, gof",
          "nss_non_linear_spectro": "solution_type",
          "nss_multiple_orbits": "solution_type, period, period2, significance",
          "nss_resolved_pair": "solution_type, source_id_secondary, separation, separation_au"}


def named():
    text = " ".join((ROOT / "docs" / d).read_text(encoding="utf-8") for d in DOCS)
    return sorted({x for x in re.findall(r"(?<!\d)\d{17,19}(?!\d)", text) if 10 ** 16 < int(x) < 7 * 10 ** 18}, key=int)


def n(x, form):
    """A number as form, or ? where DR4 leaves it empty."""
    return format(float(x), form) if x not in ("", None) else "?"


def words(table, r):
    if table == "nss_two_body_orbit":
        if r["solution_type"] == "EclipsingBinary":
            return f"eclipses {n(r['period'], '.4g')} d"
        e = f", e {n(r['eccentricity'], '.2f')}" if r["eccentricity"] else ""
        i = f", i {n(r['inclination'], '.0f')}°" if r["inclination"] else ""
        error = f" ± {n(r['period_error'], '.2f')}" if r["period_error"] else ""
        return f"{r['solution_type']} {n(r['period'], ',.2f')}{error} d{e}{i}, sig {n(r['significance'], '.1f')}"
    if table == "nss_acceleration_astro":
        return f"path {r['solution_type']}, sig {n(r['significance'], '.1f')}"
    if table == "nss_non_linear_spectro":
        return f"velocities {r['solution_type']}"
    if table == "nss_multiple_orbits":
        return f"{r['solution_type']} {n(r['period'], '.4g')} and {n(r['period2'], ',.1f')} d, sig {n(r['significance'], '.1f')}"
    return f"resolved neighbour {n(float(r['separation']) / 1000, '.2f')}\" ({n(r['separation_au'], ',.0f')} au), G {r.get('g_secondary', '?')}"


def main():
    ids = named()
    found = {}
    for table, columns in TABLES.items():
        for k in range(0, len(ids), 80):
            for r in ask(f"SELECT source_id, {columns} FROM gaiadr4.{table} WHERE source_id IN ({', '.join(ids[k:k + 80])})"):
                found.setdefault(r["source_id"], []).append((table, r))
    second = [r["source_id_secondary"] for v in found.values() for t, r in v if t == "nss_resolved_pair"]
    g = {r["source_id"]: f"{float(r['phot_g_mean_mag']):.1f}" for r in ask(f"SELECT source_id, phot_g_mean_mag FROM gaiadr4.gaia_source WHERE source_id IN ({', '.join(second)})")} if second else {}
    for v in found.values():
        for t, r in v:
            if t == "nss_resolved_pair":
                r["g_secondary"] = g.get(r["source_id_secondary"], "?")
    OUT.write_text(json.dumps({"stars_named": len(ids), "with_a_solution": len(found), "rows": found}, indent=1) + "\n", encoding="utf-8")
    print(f"{len(found)} of the {len(ids)} stars named have a solution in DR4's non-single-star tables.\n")
    print("| Star | Gaia DR4's solutions |\n|---|---|")
    for star in sorted(found, key=int):
        print(f"| {star} | " + "; ".join(words(t, r) for t, r in found[star]) + " |")


if __name__ == "__main__":
    main()
