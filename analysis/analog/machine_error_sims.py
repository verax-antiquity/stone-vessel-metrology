"""Error budgets for simple machines versus the UnchartedX spec.
Spec (from our data): oval 11-38 um (median 14); profile residual to 5-6 arcs ~16-20 um; scanner floor 6-15 um.
A) Vertical milling with indexed rotation (user's hypothesis): N stops per turn, random index error s_deg,
   tool reach error per pass e_um. Output: facet depth, oval (2-lobe) amplitude p-p, total out-of-round.
B) Radius bar: pivot play p, bar length L. Each height gets K abrasive strokes; the surface is cut to the
   deepest reach (envelope). Output: profile error p-p and rms after removing a best arc.
C) Template follower: template drawn with error t, scaled by ratio m to the part; follower tip radius
   rho rounds off any concave feature tighter than rho.
D) Lathe on worn-in bushing: see lap_sim.txt (grit-limited, 9-27 um)."""
import numpy as np
rng = np.random.default_rng(1); M = 3600; th = np.linspace(0, 2*np.pi, M, endpoint=False)

def harm(r):
    c = np.fft.rfft(r) / M * 2
    X = np.c_[np.ones(M), np.cos(th), np.sin(th)]; res = r - X @ np.linalg.lstsq(X, r, rcond=None)[0]
    return 2*abs(c[2])*1e3, np.ptp(res)*1e3   # oval p-p um, oor p-p um

def indexed(R, N, s_deg, e_um, flat=True, trials=20):
    out = []
    for _ in range(trials):
        ang = np.arange(N)*2*np.pi/N + np.radians(rng.normal(0, s_deg, N))
        d = R - rng.normal(0, e_um/1e3, N)          # distance of each flat cut from axis
        # flat cut at angle a, distance d: r(th) = min over cuts of d/cos(th-a) (where cos>0)
        c = np.cos(th[None, :] - ang[:, None]); rr = np.where(c > 0.2, d[:, None]/np.where(c>0.2,c,1), 1e9)
        out.append(harm(rr.min(0)))
    return np.median(out, 0)

print("A) Indexed vertical milling, R = 50 mm (flat-faced cut each stop)")
print(f"{'stops N':>8s} {'index err deg':>13s} {'reach err um':>12s} | {'facet um':>8s} {'oval p-p':>8s} {'oor p-p':>8s}")
for N, s, e in [(24,0,0),(72,0,0),(150,0,0),(360,0,0),(360,0.05,0),(360,0.2,0),(360,0,5),(360,0,20),(720,0.05,5)]:
    o, t = indexed(50, N, s, e); fac = 50e3*(1-np.cos(np.pi/N))
    print(f"{N:8d} {s:13.2f} {e:12.0f} | {fac:8.1f} {o:8.1f} {t:8.1f}")

print("\nB) Radius bar, arc of radius L swept over 60 mm of height, K strokes per station")
def bar(L, p_um, K, n=400):
    z = np.linspace(-30, 30, n); prof = []
    for zi in z:
        dl = p_um/1e3*np.sqrt(rng.random(K)); ph = rng.uniform(0, 2*np.pi, K)
        reach = np.sqrt(np.maximum((L + dl*np.cos(ph))**2 - (zi - dl*np.sin(ph))**2, 0))
        prof.append(reach.max())                       # abrasive takes the deepest reach
    prof = np.array(prof); ideal = np.sqrt(L**2 - z**2)
    d = prof - ideal; d -= np.polyval(np.polyfit(z, d, 2), z)   # best re-fit (radius/centre shift)
    return np.ptp(d)*1e3, d.std()*1e3
print(f"{'L mm':>6s} {'play um':>8s} {'strokes':>8s} | {'p-p um':>7s} {'rms um':>7s}")
for L, p, K in [(80,50,1),(80,50,10),(80,50,100),(80,200,10),(80,200,100),(300,200,100)]:
    a, b = bar(L, p, K); print(f"{L:6d} {p:8d} {K:8d} | {a:7.1f} {b:7.1f}")

print("\nC) Template follower: part error = template error / scale; tip rounds tight concave corners")
for t, m in [(100,1),(100,5),(500,10),(50,1)]:
    print(f"  template err {t:4d} um, reduction x{m:<3d} -> part err {t/m:6.1f} um")
for rho in (1, 3, 10):
    print(f"  tip radius {rho:2d} mm: concave curves tighter than R={rho} mm cannot be formed (neck/rim inner corners)")
