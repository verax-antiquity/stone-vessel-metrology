import sys, json, numpy as np
from stonevessel.template import profiles
f, out = sys.argv[1], sys.argv[2]
zs, P, ang = profiles(f, n_mer=120)
json.dump(dict(z=zs.tolist(), P=np.where(np.isnan(P), None, P).tolist(), ang=ang.tolist()), open(out, 'w'))
print(f, 'ok', flush=True)
