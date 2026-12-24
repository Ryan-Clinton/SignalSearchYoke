import sys, time, requests, pathlib
out = pathlib.Path(sys.argv[1])
for s in sys.argv[2:]:
    p = out / f"{s}_EA.vot"
    if p.exists() and p.stat().st_size > 1000:
        continue
    for wait in (10, 30, 60, None):
        try:
            r = requests.get("https://gea.esac.esa.int/data-server/data", params={"ID": f"Gaia DR4 {s}", "RETRIEVAL_TYPE": "EPOCH_ASTROMETRY", "LINKING_PARAMETER": "SOURCE_ID", "FORMAT": "votable"}, timeout=300)
            print(s, r.status_code, len(r.content), flush=True)
            if r.ok:
                p.write_bytes(r.content); break
        except Exception as e:
            print(s, type(e).__name__, flush=True)
        if wait is None: break
        time.sleep(wait)
