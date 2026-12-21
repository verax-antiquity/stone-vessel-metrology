"""Figures for paper 4. Numbers copied from the result files named in the paper."""
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, numpy as np
plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False})
INK, A1, A2, GR = '#1f2937', '#2563eb', '#d97706', '#9ca3af'
# Fig 1 roundness ladder (section 4)
st = ['M1', 'M2', 'M3', 'M4', 'M5']; ov = [392, 149, 33, 26, 16]; oor = [930, 378, 129, 37, 25]
f, a = plt.subplots(figsize=(6.4, 3.8))
a.axhspan(11, 38, color=A1, alpha=.12); a.text(-0.1, 14, 'UnchartedX oval 11-38 µm', ha='left', va='center', color=A1, fontsize=8)
a.axhline(285, color=A2, ls='--', lw=1); a.text(4.1, 300, 'Petrie median oval 285 µm', ha='right', va='bottom', color=A2, fontsize=8)
a.plot(st, ov, 'o-', color=A1, label='oval'); a.plot(st, oor, 's-', color=INK, label='out-of-round')
a.set_yscale('log'); a.set_ylabel('µm (log scale)'); a.set_xlabel('ladder step (M5: 8-24 / 20-31 µm, mid shown)')
a.legend(frameon=False, loc='lower left', bbox_to_anchor=(0, .2)); a.set_title('Fig. 1  Roundness ladder (simulated)', loc='left', fontsize=10)
f.tight_layout(); f.savefig('fig1_roundness_ladder.png', dpi=200)
# Fig 5 fingerprints (section 5.7)
lab = ['smooth generator', 'CNC G01 1 mm', 'CNC G01 2 mm', 'CNC scallop 0.5 mm', 'hand facets + sand', 'UnchartedX PV001*', 'UnchartedX Vase-5*', 'modern CNC (41)', 'handmade (36)', 'Petrie (49)']
rip = [1.9, 3.0, 4.4, 2.8, 13.2, 2.8, 2.7, 3.5, 9.7, 8.4]; per = [7, 19, 117, 255, 78, 20, 25, 27, 33, 40]
col = [GR]*5 + [A1]*2 + [INK]*3
f, (a, b) = plt.subplots(1, 2, figsize=(7.6, 3.9), sharey=True); y = np.arange(len(lab))[::-1]
a.barh(y, rip, color=col); a.set_yticks(y, lab); a.set_xlabel('ripple, µm rms'); a.axvline(3.5, color=GR, lw=.6, ls=':')
b.barh(y, per, color=col); b.set_xscale('log'); b.set_xlabel('regular-period strength (noise 5-10)'); b.axvspan(5, 10, color=GR, alpha=.15, zorder=0)
f.suptitle('Fig. 5  Method fingerprints: controls (grey), UnchartedX clean scans (blue, *lip and base cropped), scan groups', x=.01, ha='left', fontsize=9)
f.tight_layout(); f.savefig('fig5_fingerprints.png', dpi=200)
# Fig 6 loss chain (sections 5.4a)
m = ['P4 discs', 'P5 batten', 'P6b arc knobs']; re_ = [0.028, 0.025, 0.029]; ro = [0.101, 0.094, 0.101]
f, a = plt.subplots(figsize=(6.0, 3.4)); x = np.arange(3)
a.bar(x - .18, re_, .34, color=A1, label='realistic losses'); a.bar(x + .18, ro, .34, color=GR, label='rough losses')
a.axhline(0.03, color=A2, ls='--', lw=1); a.text(2.5, 0.032, 'PV001 scan 0.03 mm', ha='right', color=A2, fontsize=8)
a.set_xticks(x, m); a.set_ylabel('bumps round the jar, mm (median)'); a.legend(frameon=False, loc='upper left')
a.set_title('Fig. 6  Full loss chain, settings to stone', loc='left', fontsize=10); f.tight_layout(); f.savefig('fig6_loss_chain.png', dpi=200)
