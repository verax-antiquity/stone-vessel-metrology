"""Old dict-style interface on top of the vld2-reader package (pip install vld2-reader).
Gives the keys the analysis scripts use: V N F I R S A text."""
import vld2


def load(path):
    d = vld2.load(path)
    return dict(V=d.vertices, N=d.normals, F=d.faces, I=d.intensities, R=d.radii, S=d.statuses,
                A=d.alignments[:6], text=d.xml)
