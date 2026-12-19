"""Synthetic test jars with known manufacturing processes.

Used to prove the analysis can tell processes apart BEFORE we trust it on real
scans. Each jar is a closed outer shell built on a (z, theta) grid.
"""
import numpy as np
import trimesh


def profile(z, H=150.0, R=60.0):
    """Bulbous body, flat-ish base, narrow neck, small lip."""
    t = z / H
    body = 0.35 + 0.65 * np.sin(np.pi * np.clip(t / 0.85, 0, 1)) ** 0.7
    neck = np.where(t > 0.85, 0.35 + 0.08 * ((t - 0.85) / 0.15) ** 2, body)
    return R * np.where(t > 0.85, neck, body)


def make_jar(process="lathe", n_index=24, tumble_deg=0.0, handles=True, noise=0.0,
             wobble=0.0, H=150.0, R=60.0, nz=300, nt=1440, seed=0, index_angles=None, texture=0.0):
    """process: 'lathe' (true circles) or 'indexed' (N flat vertical passes).

    tumble_deg: angular gaussian smoothing (abrasive rounding of facet edges).
    wobble: random per-height centre error of a hand-steadied lathe (mm).
    """
    rng = np.random.default_rng(seed)
    z = np.linspace(0, H, nz)
    th = np.linspace(0, 2 * np.pi, nt, endpoint=False)
    rz = profile(z, H, R)[:, None]
    if process == "indexed" and index_angles is not None:
        # hand-set, irregular rotation steps: each pass is a flat at its own angle,
        # cut to the same depth (template), so wider steps leave deeper corners
        ang = np.sort(np.asarray(index_angles) % (2 * np.pi))
        d = np.angle(np.exp(1j * (th[:, None] - ang[None, :])))
        near = np.argmin(np.abs(d), axis=1)
        half = np.pi / len(ang)
        r = rz * np.cos(half) / np.cos(d[np.arange(nt), near])[None, :]
    elif process == "indexed":
        step = 2 * np.pi / n_index
        k = np.round(th / step) * step
        r = rz * np.cos(np.pi / n_index) / np.cos(th - k)[None, :]
    else:
        r = np.repeat(rz, nt, axis=1)
    if wobble:
        ex, ey = np.cumsum(rng.normal(0, wobble, (2, nz)), axis=1) / np.sqrt(nz)
        r = r + ex[:, None] * np.cos(th) + ey[:, None] * np.sin(th)
    if handles:
        band = np.exp(-((z - 0.72 * H) / (0.05 * H)) ** 2)[:, None]
        for c in (0.0, np.pi):
            d = np.angle(np.exp(1j * (th - c)))
            r = r + 0.25 * R * band * np.exp(-(d / 0.12) ** 2)[None, :]
    if tumble_deg:
        s = np.deg2rad(tumble_deg) / (2 * np.pi / nt)
        k = np.fft.fftfreq(nt) * nt
        g = np.exp(-0.5 * (2 * np.pi * k / nt * s) ** 2)
        r = np.real(np.fft.ifft(np.fft.fft(r, axis=1) * g[None, :], axis=1))
    if texture:
        # random isotropic surface texture (~1 mm correlation) e.g. grinding grit
        t = rng.normal(0, 1, r.shape)
        kz = np.fft.fftfreq(nz, H / nz)[:, None]; kt = np.fft.fftfreq(nt, 2 * np.pi * R / nt)[None, :]
        t = np.real(np.fft.ifft2(np.fft.fft2(t) * np.exp(-0.5 * (kz ** 2 + kt ** 2) / 0.5 ** 2)))
        r = r + texture * t / t.std()
    if noise:
        r = r + rng.normal(0, noise, r.shape)
    X = r * np.cos(th)[None, :]
    Y = r * np.sin(th)[None, :]
    Zg = np.repeat(z[:, None], nt, axis=1)
    V = np.c_[X.ravel(), Y.ravel(), Zg.ravel()]
    idx = np.arange(nz * nt).reshape(nz, nt)
    a, b = idx[:-1], np.roll(idx[:-1], -1, axis=1)
    c, d = idx[1:], np.roll(idx[1:], -1, axis=1)
    F = np.r_[np.c_[a.ravel(), b.ravel(), d.ravel()], np.c_[a.ravel(), d.ravel(), c.ravel()]]
    bot, top = len(V), len(V) + 1
    V = np.r_[V, [[0, 0, 0], [0, 0, H]]]
    F = np.r_[F, np.c_[np.full(nt, bot), idx[0, 1:].tolist() + [idx[0, 0]], idx[0]],
              np.c_[np.full(nt, top), idx[-1], idx[-1, 1:].tolist() + [idx[-1, 0]]]]
    m = trimesh.Trimesh(V, F, process=True)
    m.fix_normals()
    return m
