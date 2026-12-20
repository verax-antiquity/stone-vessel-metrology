"""How much could tumble polishing change the body profile, judged from the rim-edge rounding it left?
Model: free abrasion ~ curve-shortening flow; a bend dtheta at an edge diffuses into a round of radius
r = sqrt(4 pi beta t) / dtheta, so the polishing amount is beta*t = (r dtheta)^2 / (4 pi).
The same polishing blurs a curvature jump on the body over ~sqrt(2 beta t) and shifts the body
radius by ~beta t * curvature. Edge data: findings_profile.md (vase_a = Vase = PV001)."""
import numpy as np
print(f"{'edge':10s} {'beta*t mm2':>10s} {'blur width mm':>13s} {'radius shift um (R=76 mm)':>26s}")
for r, deg, lab in [(1.03, 75, 'rim outer'), (1.28, 66, 'rim inner'), (2.41, 37, 'base edge')]:
    bt = (r * np.radians(deg)) ** 2 / (4 * np.pi)
    print(f"{lab:10s} {bt:10.3f} {np.sqrt(2*bt):13.2f} {bt/76*1e3:26.1f}")
