"""Odd vs even lobing without fitting high lobe counts (the handle gaps make those fits unstable).
For each measured angle t, the opposite angle t+180 is also measured (both handle gaps are 180 deg apart).
  even part = (r(t) + r(t+180))/2 - mean  -> half the caliper width variation: ovals, 4-lobes ... (what calipers see)
  odd part  = (r(t) - r(t+180))/2 minus the off-centre term (k=1) -> 3, 5, 7 lobes (invisible to calipers)
Rolling / two-point support / centreless rounding leaves the odd part large compared with the even part
(constant-width shapes); a fixed spindle has no such preference. rms over angles, median over slices.
The scanner-noise share is the same for both parts; noise level = rms of slice-to-slice differences / 2."""
import json, sys, numpy as np
S = sys.argv[1]
print("scan                  slices  even (caliper) um  odd (3,5,7..) um  noise um   odd/even")
for n in sys.argv[2:]:
    try:
        d = json.load(open(f'{S}/oor/{n}.json')); a = np.array(d['ang']); P = np.array(d['P'], float)
    except Exception: print(f"{n:22s} missing"); continue
    if P.shape[0] != len(a): P = P.T
    deg = np.round(np.degrees(a)).astype(int) % 360; idx = {v: i for i, v in enumerate(deg)}
    pairs = [(i, idx[(v + 180) % 360]) for i, v in enumerate(deg) if (v + 180) % 360 in idx and v < 180]
    if len(pairs) < 10: print(f"{n:22s} too few opposite pairs ({len(pairs)})"); continue
    I, J = np.array(pairs).T; t = a[I]
    E = (P[I] + P[J]) / 2; E = E - E.mean(0)
    O = (P[I] - P[J]) / 2; X = np.c_[np.cos(t), np.sin(t)]; O = O - X @ np.linalg.lstsq(X, O, rcond=None)[0]
    e = np.median(E.std(0)) * 1e3; o = np.median(O.std(0)) * 1e3
    noise = np.median(np.abs(np.diff(P, axis=1))) / np.sqrt(2) * 1e3 / np.sqrt(2)
    print(f"{n:22s} {P.shape[1]:5d}   {e:10.0f}        {o:10.0f}        {noise:6.0f}    {o/e:5.2f}")
