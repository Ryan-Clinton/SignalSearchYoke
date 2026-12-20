"""Narrow peaks look by look at a lead's place (8-channel bins, x0040's grouping): python tools/research_lead_peaks.py BLOCK MHZ"""
import json, os, sys, numpy as np
blk, mhz = sys.argv[1], float(sys.argv[2])
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'discovery', 'blocks', blk)
b = json.load(open(f'{root}/block.json')); h0 = b['headers'][0]
on = np.array([h['target'] == h0['target'] for h in b['headers']])
c = int(round((mhz - h0['fch1']) / h0['foff']))
G, W = 8, 8192                                   # 1024 bins a window
peaks = []                                       # look x window: mean over spectra of the window's peak bin over its median
for j in range(6):
    a = np.load(f'{root}/look{j}.npy', mmap_mode='r')
    n = (a.shape[1] // W) * W
    x = np.asarray(a[:, :n], dtype=np.float64).reshape(16, n // G, G).sum(axis=2).reshape(16, n // W, W // G)
    x = x / np.median(x, axis=2, keepdims=True)
    peaks.append(x.max(axis=2).mean(axis=0))
P = np.array(peaks); k = c // W
d = P[on].mean(axis=0) - P[~on].mean(axis=0)
z = (d[k] - np.median(d)) / (1.4826 * np.median(np.abs(d - np.median(d))))
rank = int((d > d[k]).sum()) + 1
print(f'{blk} {mhz:.3f}: window {k} of {len(d)}; peak over median ' + ' '.join(f"{'ON' if o else 'off'} {v:.3f}" for o, v in zip(on, P[:, k])) +
      f'; ON-OFF {d[k]:+.4f}, z {z:.1f}, rank {rank} of {len(d)}')
