import json, sys
oo = {k: v for k, v in json.load(open('dl/openorbit_named.json')).items() if v}
nn = json.load(open(sys.argv[1]))['rows']
allids = open('dl/all_named_ids.txt').read().split()
def astro(s):
    return [r for t, r in nn.get(s, []) if t == 'nss_two_body_orbit' and r.get('solution_type', '').startswith(('Orbital', 'AstroSpectro'))]
def kinds(s):
    return sorted({(r.get('solution_type') or t) for t, r in nn.get(s, [])})
agree = []; disagree = []; missing = []; new = []
for s in allids:
    a = astro(s); o = oo.get(s)
    if a and o:
        Pg = float(a[0]['period']); Po = o['period_days']; sg = float(a[0]['period_error'] or 0); so = o['sigma_period_days'] or 0
        z = abs(Pg - Po) / max((sg**2 + so**2) ** 0.5, 1e-9)
        (agree if z < 3 or abs(Pg/Po-1) < 0.02 else disagree).append((s, a[0]['solution_type'], Pg, sg, Po, so, o['flag_bits'], o['a0_mas'], o['mass_function_msun'], o['jack_frac']))
    elif a and not o:
        missing.append((s, a[0]['solution_type'], float(a[0]['period']), float(a[0]['significance'])))
    elif o and not a:
        new.append((s, kinds(s), o['period_days'], o['sigma_period_days'], o['eccentricity'], o['a0_mas'], o['sigma_a0_mas'], o['flag_bits'], o['mass_function_msun'], o['phot_g_mean_mag'], o['reduced_chi2_orbit'], o.get('lp_P_16'), o.get('lp_P_84')))
print('named', len(allids), 'with DR4 astrometric orbit', sum(1 for s in allids if astro(s)), 'in OpenOrbit', len(oo))
print('\nAGREE', len(agree))
print('\nDISAGREE', len(disagree))
for x in disagree: print(' ', x)
print('\nDR4 orbit, not in OpenOrbit', len(missing))
for x in sorted(missing, key=lambda x: x[3]): print(' ', x)
print('\nOpenOrbit orbit, no DR4 astrometric orbit', len(new))
for x in new: print(' ', [round(v, 3) if isinstance(v, float) else v for v in x])
for s in ('2228172687493835392', '6109325588241559296', '1972169512563266560', '1635836292952239104', '2254761318192990592'):
    o = oo.get(s); print('\n', s, {k: o[k] for k in ('period_days','sigma_period_days','eccentricity','a0_mas','sigma_a0_mas','parallax_corrected_mas','mass_function_msun','flag_bits','jack_frac','scan_angle_delta_bic','gap','runner_up_period','reduced_chi2_orbit','bh_search','ecl_lat')} if o else None)
