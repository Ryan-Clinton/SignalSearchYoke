"""Gaia DR3 basics for the 81 dippers, one TAP query (ESA, then Potsdam)."""
import csv, io, json, sys, requests
rows = list(csv.DictReader(open(sys.argv[1])))
ids = ",".join(r["source_id"] for r in rows)
q = ("SELECT g.source_id, g.ra, g.dec, g.phot_g_mean_mag, g.bp_rp, g.phot_g_n_obs, g.ruwe, g.ipd_frac_multi_peak, g.ipd_gof_harmonic_amplitude, "
     "g.phot_variable_flag, v.best_class_name FROM gaiadr3.gaia_source AS g LEFT JOIN gaiadr3.vari_classifier_result AS v ON v.source_id=g.source_id "
     f"WHERE g.source_id IN ({ids})")
for url in ("https://gea.esac.esa.int/tap-server/tap/sync", "https://gaia.aip.de/tap/sync"):
    try:
        r = requests.post(url, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, timeout=120)
        if r.ok and r.text.startswith("source_id"):
            open(sys.argv[2], "w").write(r.text); print(url, len(r.text.splitlines()) - 1); break
        print(url, r.status_code, r.text[:300])
    except Exception as e:
        print(url, e)
