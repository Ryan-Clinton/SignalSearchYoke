"""ON against OFF and gain drift at a lead's place: python tools/research_lead_onoff.py BLOCK MHZ"""
import json, os, sys, numpy as np
blk, mhz = sys.argv[1], float(sys.argv[2])
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'discovery', 'blocks', blk)
b = json.load(open(f'{root}/block.json'))
h0 = b['headers'][0]
on = [h['target'] == h0['target'] for h in b['headers']]
L = [np.load(f'{root}/look{j}.npy', mmap_mode='r') for j in range(6)]
n = L[0].shape[1]
c = int(round((mhz - h0['fch1']) / h0['foff']))
W = 2048                                   # window, channels (x0040 bins 8 channels, cells 128 bins = 1024)
print(blk, f'{mhz:.3f} MHz', 'channel', c, f'of {n} ({100*c/n:.0f}%)', 'on', on)
means = np.array([np.asarray(l, dtype=np.float64).mean(axis=0) for l in L])   # 6 x n
ref = means.mean(axis=0)
def win_power(lo):                          # each look's mean in the window over the six-look mean
    return (means[:, lo:lo+W] / ref[lo:lo+W]).mean(axis=1)
starts = np.arange(0, n - W, W)
onoff = np.array([win_power(s)[on].mean() / win_power(s)[[not o for o in on]].mean() - 1 for s in starts])
k = min(range(len(starts)), key=lambda i: abs(starts[i] + W/2 - c))
x = np.arange(len(starts)); fit = np.polyval(np.polyfit(x, onoff, 1), x); res = onoff - fit
z = lambda v, i: (v[i] - np.median(v)) / (1.4826 * np.median(np.abs(v - np.median(v))))
print(f'ON-OFF excess at the place {100*onoff[k]:.3f}%  z raw {z(onoff,k):.1f}  z with a line removed {z(res,k):.1f}  (block median {100*np.median(onoff):.3f}%)')
print('look by look, window mean / six-look mean:', ' '.join(f"{'ON' if o else 'off'} {v:.4f}" for o, v in zip(on, win_power(starts[k]))))
# gain drift: the place's per-spectrum level against a band mid-block, within each look
mid = n // 2 - W // 2
cs = []
for j, l in enumerate(L):
    a = np.asarray(l[:, starts[k]:starts[k]+W], dtype=np.float64).mean(axis=1)
    m = np.asarray(l[:, mid:mid+W], dtype=np.float64).mean(axis=1)
    a, m = a / a.mean(), m / m.mean()
    cs.append(np.corrcoef(a, m)[0, 1])
    print(f'  look{j} {"ON " if on[j] else "off"} place swing {100*(a.max()-a.min()):.2f}%  mid swing {100*(m.max()-m.min()):.2f}%  corr {cs[-1]:.2f}  ratio swing {100*np.ptp(a/m):.2f}%')
