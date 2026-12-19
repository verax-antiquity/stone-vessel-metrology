"""Shrink a huge binary STL by vertex clustering (cell size in mm), memory-light.
Every triangle corner snaps to its grid cell's mean point. Triangles that collapse are dropped.
With a cell at about the scanner's point spacing, shape errors are well under the cell size."""
import sys, numpy as np, trimesh
src, out, cell = sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 0.15
n = int(np.fromfile(src, np.uint32, 1, offset=80)[0])
dt = np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
T = np.memmap(src, dt, 'r', offset=84, shape=(n,))
lo = np.array([np.inf] * 3); CH = 2_000_000
for i in range(0, n, CH): lo = np.minimum(lo, T['v'][i:i+CH].reshape(-1, 3).min(0))
keys = np.empty((n, 3), np.int64)
for i in range(0, n, CH):
    q = np.floor((T['v'][i:i+CH].reshape(-1, 3) - lo) / cell).astype(np.int64)
    keys[i:i+CH] = ((q[:, 0] * 200003 + q[:, 1]) * 200003 + q[:, 2]).reshape(-1, 3)
u, inv = np.unique(keys.ravel(), return_inverse=True); del keys
S = np.zeros((len(u), 3)); C = np.zeros(len(u))
for i in range(0, n, CH):
    j = inv[i*3:(i+CH)*3]; v = T['v'][i:i+CH].reshape(-1, 3).astype(np.float64)
    np.add.at(S, j, v); np.add.at(C, j, 1)
V = S / C[:, None]; F = inv.reshape(-1, 3)
F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
F = F[np.unique(np.sort(F, 1), axis=0, return_index=True)[1]]
m = trimesh.Trimesh(V, F, process=False); m.remove_unreferenced_vertices()
m.export(out); print(f'{n} -> {len(m.faces)} triangles, cell {cell} mm')
