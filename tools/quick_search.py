"""The project's search with the same answers to the last bit, sooner where a band is crowded.

After each signal it blanks, searching.py sums every drift again round its track, a few thousand small steps of Python a
signal and up to 2,000 signals a beam. Here those sums, the first pass and the width of each signal are compiled. searching.py is
left as it is: its fingerprint is fixed in config/step10.json. numba compiles, and lets several beams
run at once too (docs/environments/quick-windows.txt: the core's own numpy, and numba). `switch_on()` before searching uses this in its place;
tests/test_quick_search.py holds the two to each other.
"""
import numba
import numpy as np

import searching

PIECE = 8192                    # line starts summed at a time, so that they stay in the processor's cache


@numba.njit(nogil=True, cache=True, error_model="numpy")
def resum(src, ks, widths, shifts, group, med, spread, margin, lo, scrunch, best, best_k):
    """The best of every drift's sums at each line start, added up in searching.py's order and precision (float32)."""
    n_t, n = src.shape[0], len(best)
    region = n + 2 * margin
    box, total, built = src[:, :region].copy(), np.empty(n, np.float32), 1
    for i in range(len(ks)):
        k, w = ks[i], widths[i]
        while built < w:
            for t in range(n_t):
                row, more = box[t], src[t, built:built + region]
                for j in range(region):
                    row[j] += more[j]
            built += 1
        back = w - 1 if k < 0 else 0
        total[:] = 0
        for t in range(n_t):
            a = margin + shifts[i, t] - back
            row = box[t, a:a + n]
            for j in range(n):
                total[j] += row[j]
        m, s = med[group[i]], spread[group[i]]
        for j in range(n):
            snr = np.float32(np.float32(total[j] - m[j]) / s[j])
            if snr > best[j] and not (scrunch and w > 1 and (lo + j) % w):
                best[j], best_k[j] = snr, k


@numba.njit(nogil=True, cache=True)
def run_of(row, at, width, level):
    """(first, last) of the lit channels joined to the lit ones among the `width` from `at`, or (-1, -1) if none is lit."""
    first = last = -1
    for c in range(at, min(at + width, len(row))):
        if row[c] > level:
            first = c if first < 0 else first
            last = c
    if first < 0:
        return -1, -1
    while first > 0 and row[first - 1] > level:
        first -= 1
    while last < len(row) - 1 and row[last + 1] > level:
        last += 1
    return first, last


class Plane(searching.Plane):
    def __init__(self, *a, **more):
        super().__init__(*a, **more)
        wide = np.array([self.width[k] for k in self.ks])
        narrow = np.argsort(wide, kind="stable")                  # narrowest boxes first, as they are built up
        self.q_widths, self.q_ks = wide[narrow], np.array(self.ks)[narrow]
        self.q_shifts = np.array([self.shifts[int(k)] for k in self.q_ks])
        self.q_groups = sorted({self._group(int(k)) for k in self.q_ks})
        self.q_group = np.array([self.q_groups.index(self._group(int(k))) for k in self.q_ks])

    def summed(self, lo, hi):
        """The best sum and its drift for the line starts [lo, hi), by the noise already measured."""
        block = np.arange(lo, hi) // searching.BLOCK
        med, spread = (np.stack([self.norm[g][x][block] for g in self.q_groups]) for x in (0, 1))
        best, best_k = np.full(hi - lo, -np.inf, np.float32), np.zeros(hi - lo, np.int32)
        resum(self.padded[:, lo:hi + 2 * self.margin + self.wmax], self.q_ks, self.q_widths, self.q_shifts, self.q_group, med, spread,
              self.margin, lo, self.method == "scrunch", best, best_k)
        return best, best_k

    def search(self, lo=0, hi=None, measure=True):
        hi = self.n_pad if hi is None else hi
        if not measure:
            return self.summed(lo, hi)
        for a in range(0, self.n_pad, searching.TILE):
            b = min(a + searching.TILE, self.n_pad)
            region = b - a + 2 * self.margin
            src, total = self.padded[:, a:a + region + self.wmax], np.empty(b - a, np.float32)
            box = src[:, :region].copy()
            for w in range(1, self.wmax + 1):
                if w > 1:
                    box += src[:, w - 1:w - 1 + region]
                for group in self.q_groups:
                    if group[0] == w:
                        self._measure(group, a, b, box, total)
        for (w, zero), (_, spread) in self.norm.items():
            if not zero:
                self.ratio[w] = float(np.median(spread[:-(-self.n_f // searching.BLOCK)])) / np.sqrt(self.n_t * w)
        parts = [self.summed(a, min(a + PIECE, hi)) for a in range(lo, hi, PIECE)]
        return np.concatenate([x for x, _ in parts]), np.concatenate([k for _, k in parts])

    def lit(self, channel, k, reach=50000):
        w, level, out = self.width[k], np.float32(searching.WIDE_LEVEL), []
        back = w - 1 if k < 0 else 0
        for t, s in enumerate(self.shifts[k]):
            a = self.margin + channel + s - back
            start = max(0, a - reach)
            first, last = run_of(self.padded[t, start:a + w + reach], a - start, w, level)
            out.append(None if first < 0 else (first + start - self.margin, last + start - self.margin))
        return out


def switch_on():
    searching.Plane = Plane
