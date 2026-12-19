"""Run wallmap.py on a fake jar that is already on its true axis (skip frame(): its axis fit tilts
a featureless, perfectly symmetric jar, which no real jar is)."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import ANALYSIS, REPO
import sys, runpy, numpy as np, trimesh
sys.path.insert(0, REPO); import stonevessel.extra as E
E.frame = lambda p: (trimesh.load(p, process=False), np.array([]), None)
sys.argv = ['wallmap.py'] + sys.argv[1:]
runpy.run_path(ANALYSIS + '/machine/wallmap.py', run_name='__main__')
