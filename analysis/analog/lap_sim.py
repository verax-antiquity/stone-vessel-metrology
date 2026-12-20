"""Lapping a rotating part round with no precise reference.
Part: radius r(theta) on 720 points, starts out of round (oval + 3- and 5-lobe errors, 0.5 mm peak-to-valley).
Each stroke: the part sits at a random turn; the spindle is pushed sideways by random bearing play e (any
direction); a rigid lap spanning `span` degrees touches the highest point in its span and grinds everything
within `grit` of that point, taking off at most `cut` per stroke. Out-of-round = peak-to-valley of r after
removing the best-fit circle (centre offset), in um. Question: how round does it get, and what sets the limit?"""
import numpy as np, sys
N = 720; th = np.linspace(0, 2 * np.pi, N, endpoint=False)

def oor(r):
    X = np.c_[np.ones(N), np.cos(th), np.sin(th)]; c = np.linalg.lstsq(X, r, rcond=None)[0]
    return np.ptp(r - X @ c) * 1e3

def run(play, grit, span=60, cut=0.002, strokes=40000, seed=0):
    rng = np.random.default_rng(seed)
    r = 40 + 0.15 * np.cos(2 * th) + 0.06 * np.cos(3 * th + 1) + 0.04 * np.cos(5 * th + 2)
    w = int(N * span / 360); hist = []
    for k in range(strokes):
        i0 = rng.integers(N); idx = (i0 + np.arange(w)) % N
        e = play * np.sqrt(rng.random()); ph = rng.uniform(0, 2 * np.pi)
        reff = r[idx] + e * np.cos(th[idx] - ph)          # where the surface really is during this stroke
        top = reff.max(); excess = reff - (top - grit)
        r[idx] -= np.clip(excess, 0, cut) * (excess > 0)
        if k % 2000 == 0: hist.append(oor(r))
    return oor(r), hist

if __name__ == '__main__':
    print(f"start out-of-round: {oor(40 + 0.15*np.cos(2*th) + 0.06*np.cos(3*th+1) + 0.04*np.cos(5*th+2)):.0f} um")
    print(f"{'bearing play um':>15s} {'grit um':>8s} {'lap span':>8s} | {'final out-of-round um':>22s}")
    for play in (0, 20, 50, 100):
        for grit in (5, 20, 50):
            f, h = run(play / 1e3, grit / 1e3)
            print(f"{play:15d} {grit:8d} {60:8d} | {f:22.1f}", flush=True)
    for span in (20, 120):
        f, h = run(0.05, 0.02, span=span); print(f"{50:15d} {20:8d} {span:8d} | {f:22.1f}", flush=True)
