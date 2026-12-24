import sys, numpy as np
from astropy.io.votable import parse
s = sys.argv[2]
t = parse(f"{sys.argv[1]}/{s}_EA.vot").get_first_table().to_table()
T=[];Y=[];E=[];P=[];F=[];C=[]
for r in t:
    k = np.asarray(np.ma.filled(r["used_by_agis_al"], False), bool)
    n=len(k)
    T+=list((np.asarray(r["obs_time_tcb"], float)[k]/86400e9+55197.0-57936.375)/365.25); Y+=list(np.asarray(r["centroid_pos_al"], float)[k]); E+=list(np.asarray(r["centroid_pos_error_al"], float)[k])
    P+=list(np.radians(np.asarray(r["scan_pos_angle"], float)[k])); F+=[float(r["parallax_factor_al"])]*int(k.sum()); C+=list(np.arange(n)[k])
T,Y,E,P,F,C=map(np.array,(T,Y,E,P,F,C))
X=np.c_[np.sin(P),np.cos(P),F,T*np.sin(P),T*np.cos(P)]
b=np.linalg.lstsq(X/E[:,None],Y/E,rcond=None)[0]; r=(Y-X@b)/E
print("per-CCD n",len(Y),"plx %.3f"%b[2],"chi2/dof %.1f"%(r@r/(len(Y)-5)))
for c in range(10):
    m=C==c
    if m.any(): print(c, m.sum(), "median resid %.2f mas"%np.median((Y-X@b)[m]), "median |resid|/err %.1f"%np.median(np.abs(r[m])))
