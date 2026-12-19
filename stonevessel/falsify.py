"""Falsification controls for the template / centre-path results.

synth MESH OUT.stl [noise_um] [holes]:
    build a PERFECT solid of revolution from MESH's own median profile, at a
    similar mesh resolution, with random radial noise, a random tilt and shift
    in the scanner frame, and optionally missing patches. Run the template test on
    it: any centre drift, step or shape difference it reports is made by the method.
"""
import sys
import numpy as np
import trimesh
from .template import profiles


def synth(src, out, noise_um=10.0, holes=0, seed=0):
    rng = np.random.default_rng(seed)
    zs, P, ang = profiles(src)
    r = np.median(P, 0)
    # extend a little above and below so the body window is fully covered
    ext = 3.0
    zz = np.r_[zs[0] - ext, zs, zs[-1] + ext]
    rr = np.r_[r[0], r, r[-1]]
    n_th = int(2 * np.pi * r.max() / 0.3)
    nz = len(zz)
    th = np.linspace(0, 2 * np.pi, n_th, endpoint=False)
    R = rr[:, None] + rng.normal(0, noise_um * 1e-3, (nz, n_th))
    V = np.c_[(R * np.cos(th)).ravel(), (R * np.sin(th)).ravel(), np.repeat(zz, n_th)]
    F = []
    for i in range(nz - 1):
        a = i * n_th + np.arange(n_th); b = a + n_th
        a2 = i * n_th + (np.arange(n_th) + 1) % n_th; b2 = a2 + n_th
        F.append(np.c_[a, a2, b]); F.append(np.c_[a2, b2, b])
    F = np.vstack(F)
    if holes:
        cz = rng.uniform(zz[0], zz[-1], holes); ct = rng.uniform(0, 2 * np.pi, holes)
        fc = V[F].mean(1); fz = fc[:, 2]; ft = np.arctan2(fc[:, 1], fc[:, 0])
        keep = np.ones(len(F), bool)
        for z0, t0 in zip(cz, ct):
            dt = np.angle(np.exp(1j * (ft - t0)))
            keep &= ~((abs(fz - z0) < 4) & (abs(dt) < 0.15))
        F = F[keep]
    m = trimesh.Trimesh(V, F, process=False)
    # random pose in the scanner frame
    ax = rng.normal(size=3); ax /= np.linalg.norm(ax)
    T = trimesh.transformations.rotation_matrix(np.radians(rng.uniform(1, 5)), ax)
    T[:3, 3] = rng.normal(0, 2, 3)
    m.apply_transform(T)
    m.export(out)


def synth_masked(src, out, noise_um=20.0, seed=0, nth_bin=360, dz_bin=0.5):
    """Perfect copy with the REAL scan's own gaps: a synthetic face is kept only
    where the real outer surface has data in the same (angle, height) bin."""
    from .axis import find_axis, align_to_axis
    from .batch import guess_scale
    rng = np.random.default_rng(seed)
    zs, P, ang = profiles(src)
    r = np.median(P, 0)
    mesh = trimesh.load(src, force="mesh"); mesh.apply_scale(guess_scale(mesh))
    o, a = find_axis(mesh); m = align_to_axis(mesh, o, a)
    v = m.vertices; rho = np.hypot(v[:, 0], v[:, 1]); th = np.arctan2(v[:, 1], v[:, 0])
    rz = np.interp(v[:, 2], zs, r, left=np.nan, right=np.nan)
    outer = np.abs(rho - rz) < 2.0
    ti = ((th[outer] + np.pi) / (2 * np.pi) * nth_bin).astype(int) % nth_bin
    zi = np.floor((v[outer, 2] - zs[0]) / dz_bin).astype(int)
    nzb = int((zs[-1] - zs[0]) / dz_bin) + 1
    ok = (zi >= 0) & (zi < nzb)
    cov = np.zeros((nzb, nth_bin), bool); cov[zi[ok], ti[ok]] = True
    n_th = int(2 * np.pi * r.max() / 0.3); nz = len(zs)
    tt = np.linspace(0, 2 * np.pi, n_th, endpoint=False)
    R = r[:, None] + rng.normal(0, noise_um * 1e-3, (nz, n_th))
    V = np.c_[(R * np.cos(tt)).ravel(), (R * np.sin(tt)).ravel(), np.repeat(zs, n_th)]
    F = []
    for i in range(nz - 1):
        a_ = i * n_th + np.arange(n_th); b = a_ + n_th
        a2 = i * n_th + (np.arange(n_th) + 1) % n_th; b2 = a2 + n_th
        F.append(np.c_[a_, a2, b]); F.append(np.c_[a2, b2, b])
    F = np.vstack(F)
    fc = V[F].mean(1)
    fti = ((np.arctan2(fc[:, 1], fc[:, 0]) + np.pi) / (2 * np.pi) * nth_bin).astype(int) % nth_bin
    fzi = np.clip(np.floor((fc[:, 2] - zs[0]) / dz_bin).astype(int), 0, nzb - 1)
    F = F[cov[fzi, fti]]
    print(f"coverage {cov.mean():.2f}", flush=True)
    sm = trimesh.Trimesh(V, F, process=False)
    T = trimesh.transformations.rotation_matrix(np.radians(rng.uniform(1, 5)), rng.normal(size=3))
    sm.apply_transform(T); sm.export(out)


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "masked":
        synth_masked(a[2], a[3])
    elif a[1] == "synth":
        synth(a[2], a[3], float(a[4]) if len(a) > 4 else 10.0, int(a[5]) if len(a) > 5 else 0)

