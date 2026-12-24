import sys, numpy as np
sys.argv = [sys.argv[0], sys.argv[1], "dl/epoch", "6109325588241559296"]
src = open("scripts/pygaiafits_init.py").read().split("    init, _ =")[0]
exec(src.replace("for s in sys.argv[3:]:", "for s in sys.argv[3:4]:"))
t, s_, c_, W = d.dt.values, np.sin(d.Theta.values), np.cos(d.Theta.values), 1 / d.w_err.values
base = np.column_stack([s_, c_, d.ParallaxFactorAl.values, t * s_, t * c_])
c5 = np.linalg.lstsq(base * W[:, None], d.w.values * W, rcond=None)[0]
r = (d.w.values - base @ c5) * W
print("n", len(d), "chi2_5p", r @ r, "plx", c5[2], "max |w|", np.abs(d.w.values).max(), "n |r|>10:", (np.abs(r) > 10).sum())
