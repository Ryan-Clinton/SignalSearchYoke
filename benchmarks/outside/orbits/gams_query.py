import json, csv, io, sys, requests
d = json.load(open(sys.argv[1]))
ids = sorted(d['rows'])
cols = "source_id,nss_solution_type,period,eccentricity,significance,parallax_corrected,m1,amrf,sigma_amrf,q_min,p_ms,p_tr,status,phot_g_mean_mag,m1_flag,q_nss41_orbit_cuts"
out = []
for k in range(0, len(ids), 60):
    q = f"SELECT {cols} FROM gams_dr4.catalog_default WHERE source_id IN ({','.join(ids[k:k+60])})"
    r = requests.post("https://tap.gams-triage.org/tap/sync", data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), timeout=180)
    r.raise_for_status()
    out += list(csv.DictReader(io.StringIO(r.text)))
json.dump(out, open(sys.argv[2], 'w'), indent=0)
print(len(ids), "asked;", len(out), "in GAMS")
