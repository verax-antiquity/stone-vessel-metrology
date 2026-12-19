import sys, trimesh, numpy as np, fast_simplification as fs
src, out, tgt = sys.argv[1], sys.argv[2], 400000
m = trimesh.load(src)
if len(m.faces) > tgt * 1.1:
    v, f = fs.simplify(m.vertices.astype(np.float32), m.faces.astype(np.int32), target_reduction=1 - tgt / len(m.faces))
    m = trimesh.Trimesh(v, f, process=False)
m.export(out); print(out, len(m.faces), flush=True)
