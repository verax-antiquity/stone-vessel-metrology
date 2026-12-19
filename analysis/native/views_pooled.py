"""Pooled single-view residual test.
For each of the six raw depth views: sub-pixel registration to the fused mesh (offset, scale), linear depth
calibration, then per visible, camera-facing vertex: residual = view depth - fused depth (along the ray,
times the facing cosine = along the surface normal). Residuals from all six views are mapped to angle
around the jar axis and fitted per height band with k=0..2. If stitching had produced the oval, the raw
views would disagree with the fused mesh by an oval pattern of about the fused oval's size."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import ANALYSIS
import sys, numpy as np
sys.path.insert(0, ANALYSIS + '/native'); from vld2_compat import load; import views as Vw
from scipy.ndimage import map_coordinates
from scipy.optimize import minimize

def run(path, thr=0.5):
    d = load(path); Vm, Nm = d['V'], d['N']
    c, a, f1, f2 = Vw.axis_frame(Vm); X = Vm - c; TH = np.arctan2(X @ f2, X @ f1); HH = X @ a
    zlim = np.percentile(HH, [15, 65]); fo = Vw.oval(Vm, c, a, f1, f2, zlim)
    allth, allh, allr, allv = [], [], [], []; rms = []
    for j in range(6):
        D = Vw.depth(d['text'], j); Ai = np.linalg.inv(d['A'][j])
        P = np.c_[Vm, np.ones(len(Vm))] @ Ai; zc = -P[:, 2]; Nc = Nm @ Ai[:3, :3]
        ray = P[:, :3] / np.linalg.norm(P[:, :3], axis=1)[:, None]; cosang = -(Nc * ray).sum(1)
        u = (Vw.FX * P[:, 0] / zc + Vw.CX) * 0.5; v = (Vw.FY * P[:, 1] / zc + Vw.CY) * 0.5
        key = np.round(v).astype(int) * 2048 + np.round(u).astype(int); o = np.lexsort((zc, key))
        first = np.r_[True, np.diff(key[o]) != 0]; vis = np.zeros(len(Vm), bool); vis[o[first]] = True
        k = vis & (cosang > thr)
        def sample(p): return map_coordinates(D, [v[k] * p[2] + p[1] + (1 - p[2]) * 512, u[k] * p[2] + p[0] + (1 - p[2]) * 512], order=1)
        def f(p):
            val = sample(p); g = val < 65000; s, i = np.polyfit(val[g], zc[k][g], 1); r = zc[k][g] - (s * val[g] + i)
            return np.sqrt(np.mean(np.clip(r ** 2, 0, 1)))
        best = min((f([du, dv, 1.0]), du, dv) for du in np.arange(-2, 2.1, 0.5) for dv in np.arange(16, 22.1, 0.5))
        p = minimize(f, [best[1], best[2], 1.0], method='Nelder-Mead', options=dict(xatol=1e-3, fatol=1e-6, maxiter=600)).x
        val = sample(p); g = val < 65000; s, i = np.polyfit(val[g], zc[k][g], 1)
        r = ((s * val + i) - zc[k]) * cosang[k]          # + = view says surface is further from camera = inside the fused surface
        g &= np.abs(r - np.median(r[g])) < 0.6
        idx = np.nonzero(k)[0][g]; allth.append(TH[idx]); allh.append(HH[idx]); allr.append(-r[g]); allv.append(np.full(g.sum(), j))
        rms.append(np.std(r[g]) * 1e3)
    th, hh, rr, vv = map(np.concatenate, (allth, allh, allr, allv))
    out = []
    for z0 in np.arange(zlim[0], zlim[1], 2.0):
        b = np.abs(hh - z0) < 1.0
        if b.sum() < 300: continue
        ths = np.sort(th[b]); gap = np.max(np.diff(np.r_[ths, ths[0] + 2 * np.pi]))
        if b.sum() < 300 or np.degrees(gap) > 60: continue
        # per-view constant offsets + common k=1,2 pattern
        Vcols = np.stack([(vv[b] == j).astype(float) for j in range(6)], 1)
        B = np.c_[Vcols, np.cos(th[b]), np.sin(th[b]), np.cos(2 * th[b]), np.sin(2 * th[b])]
        cc, *_ = np.linalg.lstsq(B, rr[b], rcond=None)
        out.append((z0, np.hypot(cc[-2], cc[-1]) * 1e3, np.hypot(cc[-4], cc[-3]) * 1e3, b.sum()))
    out = np.array(out)
    name = path.split('/')[-1]
    print(f"{name}: fused oval {np.median(fo[:, 1]):.0f} um | per-pixel residual rms by view: " + ' '.join(f"{x:.0f}" for x in rms) + " um")
    if len(out):
        print(f"   raw views minus fused mesh, pooled round the jar ({len(out)} bands): 2-per-turn {np.median(out[:, 1]):.0f} um "
              f"(range {out[:, 1].min():.0f}-{out[:, 1].max():.0f}), 1-per-turn {np.median(out[:, 2]):.0f} um")
    else:
        print("   coverage too patchy for a pooled fit")

if __name__ == '__main__':
    for p in sys.argv[1:]: run(p)
