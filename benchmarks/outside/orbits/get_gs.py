import sys, json, csv, io, time, requests
cols = "source_id, ra, dec, phot_g_mean_mag, bp_rp, parallax, parallax_error, tentative_parallax_bias, pmra, pmdec, radial_velocity, radial_velocity_error, rv_used_in_astrometry, ruwe, ipd_frac_multi_peak, ipd_frac_odd_win, ipd_gof_harmonic_amplitude, visibility_periods_used"
q = f"SELECT {cols} FROM gaiadr4.gaia_source WHERE source_id IN ({','.join(sys.argv[2:])})"
for url in ("https://gea.esac.esa.int/tap-server/tap/sync", "https://gaia.aip.de/tap/sync"):
    try:
        r = requests.post(url, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), timeout=120); r.raise_for_status()
        rows = list(csv.DictReader(io.StringIO(r.text))); break
    except Exception as e:
        print(url, e)
json.dump(rows, open(sys.argv[1], "w"), indent=1); print(len(rows), url)
