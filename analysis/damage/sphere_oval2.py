"""Reference sphere: is its small 2-per-turn shape a consistent oval (same direction slice to slice) or noise?
Also the strength of 2..6 lobes, and the oval expected from noise alone (same points, shuffled residuals)."""
import sys, numpy as np, trimesh
rng = np.random.default_rng(0)
for p in sys.argv[1:]:
    v = trimesh.load(p, force='mesh').vertices
    A = np.c_[2*v, np.ones(len(v))]; c = np.linalg.lstsq(A, (v**2).sum(1), rcond=None)[0]; w = v - c[:3]
    print(p.split('/')[-1])
    for ax in range(3):
        q = np.roll(w, -ax, 1); amps = {k: [] for k in range(2, 7)}; dirs = []; nz = []
        for z0 in np.linspace(-0.6, 0.6, 13) * np.linalg.norm(w, axis=1).mean():
            s = np.abs(q[:, 2] - z0) < 0.25
            if s.sum() < 200: continue
            th = np.arctan2(q[s, 1], q[s, 0]); rr = np.hypot(q[s, 0], q[s, 1])
            if len(np.unique((np.degrees(th) // 10).astype(int))) < 34: continue      # need full turn
            M = np.c_[[np.ones_like(th), np.cos(th), np.sin(th)] + [f(k*th) for k in range(2, 7) for f in (np.cos, np.sin)]].T
            k_ = np.linalg.lstsq(M, rr, rcond=None)[0]; res = rr - M @ k_
            for i, k in enumerate(range(2, 7)): amps[k].append(np.hypot(k_[3+2*i], k_[4+2*i]) * 1e3)
            dirs.append(np.degrees(np.arctan2(k_[4], k_[3]) / 2) % 180)
            rs = rr.copy(); f2 = M @ k_; rs = f2 + rng.permutation(res)          # same shape + scrambled noise
            nz.append(np.hypot(*np.linalg.lstsq(M, rr - f2 + rng.permutation(res) - (rr - f2), rcond=None)[0][3:5]) * 1e3)
        if not dirs: print(f"  axis {ax}: no full-turn slices"); continue
        d = np.radians(np.array(dirs) * 2); R = abs(np.mean(np.exp(1j * d)))
        print(f"  axis {ax}: {len(dirs)} full slices | lobes 2..6 median um: " + ' '.join(f"{k}:{np.median(amps[k]):4.1f}" for k in amps)
              + f" | oval direction consistency {R:.2f} (1 = same every slice) | oval from noise alone ~{np.median(nz):.1f} um")
