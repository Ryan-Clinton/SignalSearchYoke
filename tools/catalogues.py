"""The one way to the catalogue services: every route there is, tried in turn, and which one answered.

CDS's Strasbourg servers have been degraded since a security incident on 7 December 2026; its root page (https://cds.unistra.fr/) lists
the copies that run elsewhere, and these are all of them (NAOJ and China-VO answer only over http). Gaia DR3 (I/355) is on Harvard's and
IDIA's copies of VizieR, not on every one. Gaia's own archive (ESA) answers 503 for hours at a time; Potsdam's copy (gaia.aip.de) has DR3
and DR4, and GAVO's (Heidelberg) has DR3 only, its `gaia.dr3lite` holding places, motions, parallax, the three magnitudes and RUWE.

    vizier(params)        the reply text of the first copy of VizieR that answers with the query done, and that copy
    simbad_coo(place, r)  SIMBAD's objects within r arcseconds, from the first copy that answers
    gaia(query, dr3=None) rows of an ADQL query: DR4 from ESA or Potsdam; with `dr3`, the same question of DR3 (ESA, Potsdam, GAVO) if no DR4 copy answers
    tried()               every route asked so far this run and what each said, for a record

    python tools/catalogues.py wait-gaia [HOURS]   returns once a copy of DR4 answers (asked every 5 minutes, under the job runner's 10 minutes of silence; at most HOURS, 12 by
                                                   default), so a job queued after it starts when the archive is back

`Unanswered` is raised only when every route has been asked, each after the waits given, and carries the list: "down" or "not answering"
is never written without it (docs/stellar-workflow.md).
"""
import csv
import io
import os
import re
import time

import requests

VIZIER = ("https://vizier.cds.unistra.fr", "https://vizier.cfa.harvard.edu", "https://vizier.idia.ac.za", "http://vizier.china-vo.org",
          "http://vizier.nao.ac.jp")
SIMBAD = ("https://simbad.cds.unistra.fr", "https://simbad.cfa.harvard.edu", "https://simbad.idia.ac.za")
GAIA_DR4 = (("ESA", "https://gea.esac.esa.int/tap-server/tap/sync", "gaiadr4.gaia_source"),
            ("Potsdam", "https://gaia.aip.de/tap/sync", "gaiadr4.gaia_source"))
GAIA_DR3 = (("ESA", "https://gea.esac.esa.int/tap-server/tap/sync", "gaiadr3.gaia_source"),
            ("Potsdam", "https://gaia.aip.de/tap/sync", "gaiadr3.gaia_source"),
            ("GAVO", "https://dc.zah.uni-heidelberg.de/tap/sync", "gaia.dr3lite"))
WAITS = (20, 60, 180, 600)      # seconds between rounds of every route
GAIA_WAITS = tuple(int(w) for w in os.environ["SSY_GAIA_WAITS"].split(",")) if os.environ.get("SSY_GAIA_WAITS") else WAITS
# the same for gaia() when no waits are given; a long unattended step may set it longer, through SSY_GAIA_WAITS so that its worker
# processes, which import this afresh, wait as long (before 31 December 2026 they kept WAITS and gave up after a quarter of an hour)
LOG = []                        # (service, route, what it said)
ANSWERED = {}                   # service: the route that last answered


class Unanswered(RuntimeError):
    def __init__(self, service, log):
        self.service, self.log = service, log
        super().__init__(f"{service}: no route answered; tried " + "; ".join(f"{r} {w}" for r, w in log))


def failed(text):
    """Whether a VizieR reply says the query did not go through, though the page came back (a copy without the table says so too)."""
    return bool(re.search(r"QUERY_STATUS\s*=\s*\"?(ERROR|OVERFLOW)", text, re.I) or re.search(r"^#\+\+\+|^#\*\*\*", text, re.M)
                or re.search(r"^#INFO\s+Error", text, re.M | re.I))


def _note(service, route, said):
    LOG.append((service, route, said))
    return route, said


def _rounds(service, attempt, waits):
    """attempt() -> result or None, appending to `log`; asked each round until one answers, waiting between rounds."""
    log = []
    for wait in (*waits, None):
        got = attempt(log)
        if got is not None:
            return got
        if wait is None:
            raise Unanswered(service, log)
        print(f"  {service}: no route answered ({'; '.join(f'{r} {w}' for r, w in log[-4:])}); every route asked again in {wait} s", flush=True)
        time.sleep(wait)


def vizier(params, timeout=(20, 120), check=None, waits=WAITS):
    """(text, route): the asu-tsv reply of the first copy that answers with the query done (and `check(text)` true, if given)."""
    def attempt(log):
        for server in VIZIER:
            try:
                r = requests.get(f"{server}/viz-bin/asu-tsv", params=params, timeout=timeout)
            except requests.RequestException as e:
                log.append(_note("VizieR", server, type(e).__name__))
                continue
            if r.ok and "#" in r.text[:2000] and not failed(r.text) and (check is None or check(r.text)):
                _note("VizieR", server, "answered")
                ANSWERED["VizieR"] = server
                return r.text, server
            log.append(_note("VizieR", server, f"{r.status_code}" + (" (query not done there)" if r.ok else "")))
        return None
    return _rounds("VizieR", attempt, waits)


def simbad_coo(place, radius, timeout=(20, 120), waits=WAITS):
    """([objects as SIMBAD's ASCII lines give them], route) within `radius` arcseconds; [] where a copy answers that there is none."""
    def attempt(log):
        for server in SIMBAD:
            try:
                r = requests.get(f"{server}/simbad/sim-coo", params={"Coord": f"{place[0]:.6f} {place[1]:+.6f}", "CooFrame": "ICRS", "Radius": radius,
                                                                     "Radius.unit": "arcsec", "output.format": "ASCII"}, timeout=timeout)
            except requests.RequestException as e:
                log.append(_note("SIMBAD", server, type(e).__name__))
                continue
            rows = [" ".join(x.split("---")[:2]).strip() for x in r.text.splitlines() if x.startswith("Object ")] if r.ok else []
            if rows or (r.ok and "No astronomical object found" in r.text):
                _note("SIMBAD", server, "answered")
                ANSWERED["SIMBAD"] = server
                return rows, server
            log.append(_note("SIMBAD", server, f"{r.status_code}"))
        return None
    return _rounds("SIMBAD", attempt, waits)


def _tap(service, routes, query, timeout, waits):
    def attempt(log):
        for name, url, table in routes:
            q = query.replace("{gaia_source}", table)
            try:
                r = requests.post(url, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, timeout=timeout)
            except requests.RequestException as e:
                log.append(_note(service, name, type(e).__name__))
                continue
            if r.ok and not r.text.lstrip().startswith("<"):
                _note(service, name, "answered")
                ANSWERED[service] = name
                return list(csv.DictReader(io.StringIO(r.text))), name
            log.append(_note(service, name, f"{r.status_code}"))
        return None
    return _rounds(service, attempt, waits)


def gaia(query, dr3=None, timeout=120, waits=None):
    """(rows, route): `query` (its table written {gaia_source}) of DR4 at ESA or Potsdam. With `dr3`, a query needing only DR3 (places,
    neighbours, magnitudes), each round asks it of DR3 at ESA, Potsdam and GAVO once no DR4 copy has answered; the route says which."""
    waits = GAIA_WAITS if waits is None else waits
    if dr3 is None:
        return _tap("Gaia DR4", GAIA_DR4, query, timeout, waits)
    for wait in (*waits, None):
        try:
            return _tap("Gaia DR4", GAIA_DR4, query, timeout, ())
        except Unanswered:
            pass
        try:
            rows, name = _tap("Gaia DR3", GAIA_DR3, dr3, timeout, ())
            return rows, f"{name} (DR3)"
        except Unanswered as e:
            if wait is None:
                raise Unanswered("Gaia DR4 and DR3", [x[1:] for x in LOG if x[0].startswith("Gaia")][-10:]) from e
        print(f"  Gaia: no copy of DR4 or DR3 answered; every route asked again in {wait} s", flush=True)
        time.sleep(wait)


def tried():
    """{service: [[route, what it said], ...]} of this run, for a record."""
    out = {}
    for service, route, said in LOG:
        out.setdefault(service, []).append([route, said])
    return out


def wait_gaia(hours=12.0):
    """Asks a one-row DR4 query every 5 minutes until a copy answers; fails after `hours`."""
    end = time.time() + hours * 3600
    while True:
        try:
            _, name = _tap("Gaia DR4", GAIA_DR4, "SELECT TOP 1 source_id FROM {gaia_source}", 60, ())
            print(f"Gaia DR4 answers ({name})", flush=True)
            return
        except Unanswered:
            if time.time() > end:
                raise
            print(f"  Gaia DR4: no copy answers ({LOG[-1][1]} {LOG[-1][2]}); asked again in 300 s", flush=True)
            time.sleep(300)


if __name__ == "__main__":
    import sys
    if sys.argv[1:2] == ["wait-gaia"]:
        wait_gaia(float(sys.argv[2]) if len(sys.argv) > 2 else 12.0)
    else:
        print(__doc__)
