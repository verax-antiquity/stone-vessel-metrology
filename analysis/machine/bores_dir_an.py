"""Inner vs outer oval direction per jar, and raw-frame direction clustering across jars."""
import json, glob, sys, numpy as np
D = {}
for f in sys.argv[1:]: D.update(json.load(open(f)))
print("jar                    n  oval_o  oval_i  |dir diff| med  frac<30deg  (chance 33%)  consist_o consist_i")
allo = []
for n, rows in sorted(D.items()):
    rows = [r for r in rows if r['oval_o'] > 20 and r['oval_i'] > 20]
    if len(rows) < 5: continue
    do = np.array([r['dir_o'] for r in rows]); di = np.array([r['dir_i'] for r in rows])
    dd = np.abs((di - do + 90) % 180 - 90)
    co = abs(np.mean(np.exp(2j*np.radians(do)))); ci = abs(np.mean(np.exp(2j*np.radians(di))))
    mo = np.degrees(np.angle(np.mean(np.exp(2j*np.radians(do)))))/2 % 180; allo.append((n, mo, co))
    print(f"{n:22s} {len(rows):3d} {np.median([r['oval_o'] for r in rows]):6.0f} {np.median([r['oval_i'] for r in rows]):6.0f}   {np.median(dd):5.0f}        {np.mean(dd<30)*100:4.0f}%              {co:.2f}      {ci:.2f}")
a = np.array([x[1] for x in allo if x[2] > 0.5])
print(f"\nraw-frame outer oval direction across {len(a)} jars with steady direction: clustering {abs(np.mean(np.exp(2j*np.radians(a)))):.2f} (random ~{1/np.sqrt(len(a)):.2f})")
