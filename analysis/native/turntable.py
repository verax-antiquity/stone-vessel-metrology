"""Stage-step check from the stored view alignments: relative rotation between successive views
(angle and axis). A clean turntable gives equal steps about one fixed axis."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import ANALYSIS
import sys, numpy as np
sys.path.insert(0, ANALYSIS + '/native'); from vld2_compat import load
from scipy.spatial.transform import Rotation as Rot
for p in sys.argv[1:]:
    d = load(p); A = d['A']; R = [a[:3, :3].T for a in A]   # row-vector -> column convention
    print(p.split('/')[-1], f"{len(A)} views")
    axes = []; pts = []
    for i in range(len(R)):
        Q = R[(i + 1) % len(R)] @ R[i].T; rv = Rot.from_matrix(Q).as_rotvec(); ang = np.degrees(np.linalg.norm(rv))
        ax = rv / np.linalg.norm(rv); axes.append(ax if ax[np.argmax(abs(ax))] > 0 else -ax)
        print(f"   view {i}->{(i+1)%len(R)}: step {ang:8.3f} deg  axis {np.round(axes[-1], 4)}")
    axes = np.array(axes); m = axes.mean(0); m /= np.linalg.norm(m)
    print(f"   axis scatter between steps: {np.degrees(np.arccos(np.clip(axes @ m, -1, 1))).round(3)} deg")


def centre_check(p):
    """Each relative step (Q, q) of a true turntable satisfies q = (I - Q) c + h*axis with c a point on the
    fixed axis and h = 0. Fit c (and h per step) by least squares; residuals = how far each view sits off a
    perfect turntable (um). Also the implied radial error at the jar wall."""
    d = load(p); A = d['A']
    R = [a[:3, :3].T for a in A]; T = [a[3, :3] for a in A]
    rows, rhs, steps = [], [], []
    for i in range(len(A)):
        j = (i + 1) % len(A)
        Q = R[j] @ R[i].T; q = T[j] - Q @ T[i]
        rows.append(np.eye(3) - Q); rhs.append(q); steps.append((Q, q))
    axs = [Rot.from_matrix(Q).as_rotvec() for Q, q in steps]; ax = np.mean([v / np.linalg.norm(v) for v in axs], 0); ax /= np.linalg.norm(ax)
    M = np.vstack(rows + [ax[None, :] * 10]); b = np.concatenate(rhs + [np.zeros(1)])   # pin c to the axis point nearest the origin
    c, *_ = np.linalg.lstsq(M, b, rcond=None)
    res = (b[:-1] - M[:-1] @ c).reshape(-1, 3) * 1e3
    print(f"{p.split('/')[-1]}: axis point {np.round(c, 3)} mm; per-step translation misfit (um): " +
          ' '.join(f"{np.linalg.norm(r):.0f}" for r in res) + f"; of which along axis: " + ' '.join(f"{r @ ax:+.0f}" for r in res))
    return res

if __name__ == '__main__' and True:
    print()
    for p in sys.argv[1:]: centre_check(p)
