import requests, csv, io
def q(s):
    r = requests.post("https://tap.gams-triage.org/tap/sync", data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=s), timeout=600); r.raise_for_status()
    return list(csv.DictReader(io.StringIO(r.text)))
for name, cone in (("NEP<30deg", "=1"), ("elsewhere", "=0")):
    w = f"CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',270.0,66.56,30))" + cone
    rows = q(f"SELECT FLOOR(period) AS p, COUNT(*) AS n, SUM(CASE WHEN p_tr<0.1 THEN 1 ELSE 0 END) AS dark FROM gams_dr4.catalog_default WHERE {w} AND period BETWEEN 80 AND 120 AND nss_solution_type='Orbital' GROUP BY FLOOR(period) ORDER BY p")
    print(name, " ".join(f"{int(float(r['p']))}:{r['n']}/{r['dark']}" for r in rows))
