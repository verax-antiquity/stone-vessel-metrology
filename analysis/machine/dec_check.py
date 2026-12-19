"""Fidelity of a decimated mesh: sample 20000 triangle centroids of the original STL (memory-mapped),
then measure their distance to the decimated surface."""
import sys, numpy as np, trimesh
src, dec = sys.argv[1], sys.argv[2]
n = int(np.fromfile(src, np.uint32, 1, offset=80)[0])
dt = np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
T = np.memmap(src, dt, 'r', offset=84, shape=(n,))
idx = np.sort(np.random.default_rng(0).choice(n, 20000, replace=False)); P = T['v'][idx].mean(1).astype(float)
m = trimesh.load(dec); _, d, _ = trimesh.proximity.closest_point(m, P)
print(f"{src.split('/')[-1]}: distance to decimated mesh median {np.median(d)*1e3:.1f} um, 99% {np.percentile(d,99)*1e3:.1f} um, max {d.max()*1e3:.0f} um")
