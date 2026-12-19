import sys, json, numpy as np
from stonevessel.template import profiles
from stonevessel.profile_study import handle_angles
f, out = sys.argv[1], sys.argv[2]
zs, P, ang = profiles(f)
json.dump(dict(z=zs.tolist(), P=np.nan_to_num(P).tolist(), ang=ang.tolist()), open(out, 'w'))
print(f, 'ok', flush=True)
