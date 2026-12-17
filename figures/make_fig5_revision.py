import numpy as np, pandas as pd, matplotlib, shutil, os
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from global_land_mask import globe
A = 'results/'; O = 'figures/'
os.makedirs(O, exist_ok=True)
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 8, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.linewidth': 0.6, 'xtick.major.width': 0.6, 'ytick.major.width': 0.6, 'legend.frameon': False})
INK, MUTED, GRID = '#1f1f1f', '#6b6b6b', '#e6e6e6'
CU, CT, CX, CL = '#C2571A', '#1B7A55', '#B8860B', '#6B6B6B'
def panel(ax, s, x=-0.14): ax.text(x, 1.04, s, transform=ax.transAxes, fontsize=10, fontweight='bold', va='bottom')

r8 = pd.read_csv('results/REV_R8_projeksiyon.csv'); r8 = r8[r8.donem == 2071]

h2 = pd.read_csv(A + 'H2_sabit_boyut_gcm_ortalama.csv'); h2 = h2[h2.donem == '2071–2100']
i4 = pd.read_csv(A + 'I4_projeksiyon_belirsizlik.csv'); i4 = i4[i4.donem == 2071]
MOD = [('Karma model', 'Linear mixed model', CL, 'v'), ('XGBoost', 'XGBoost', CX, 'D'), ('U+S', 'U+S', CU, 'o'), ('U+S (T, M, day length)', 'U$_{TM}$+S (inputs of T+S)', CU, 'o_'), ('T_D+S', 'T$_D$+S (with VPD)', '#5BA37E', '^'), ('T+S', 'T+S', CT, 's')]
j1 = pd.read_csv(A + 'J1_projeksiyon_vpd_kuvvet.csv'); j1 = j1[j1.donem == 2071]
SS = [('ssp126', 'SSP1-2.6'), ('ssp245', 'SSP2-4.5'), ('ssp585', 'SSP5-8.5')]
fig = plt.figure(figsize=(7.2, 6.5))
ax = fig.add_axes([0.12, 0.62, 0.37, 0.33])
for j, (m, lb, c, mk) in enumerate(MOD):
    for i, (s, sl) in enumerate(SS):
        x = i + (j - 2.5) * 0.13; bos = mk.endswith('_'); mk_ = mk.rstrip('_')
        if m.startswith('U+S ('):
            q = r8[(r8.ssp == s) & (r8.normaller == 'sabit') & (r8.model == m)].iloc[0]; med, lo, hi = q.medyan_degisim_yuzde, q.alt5, q.ust95
        else:
            src = j1 if m == 'T_D+S' else h2
            r = src[(src.ssp == s) & (src.normaller == 'sabit') & (src.model == m)].iloc[0]; med = r.medyan_degisim_yuzde
            q = (j1 if m == 'T_D+S' else i4); q = q[(q.ssp == s) & (q.normaller == 'sabit') & (q.model == m)]
            lo, hi = (q.alt5.iloc[0], q.ust95.iloc[0]) if len(q) else (r.gcm_arasi_min, r.gcm_arasi_max)
        ax.errorbar(x, med, yerr=[[med - lo], [hi - med]], fmt='none', ecolor=c, elinewidth=1.3, capsize=2.2, capthick=1.0)
        ax.scatter(x, med, facecolor='white' if bos else c, color=c, marker=mk_, s=26, zorder=3, edgecolor=c if bos else 'white', lw=1.0 if bos else 0.5, label=lb if i == 0 else None)
ax.axhline(0, color=MUTED, lw=0.6); ax.set_xticks(range(3)); ax.set_xticklabels([s[1] for s in SS]); ax.set_ylim(-56, 12); ax.set_yticks(range(-50, 11, 10))
ax.set_ylabel('Median change in growth,\n2071–2100 vs 1985–2014 (%)'); ax.grid(axis='y', color=GRID, lw=0.5)
ax.legend(fontsize=5.8, loc='lower left', ncol=2, handletextpad=0.1, columnspacing=0.6, borderaxespad=0.1); ax.text(-0.2, 1.04, 'a', transform=ax.transAxes, fontsize=10, fontweight='bold')
ax = fig.add_axes([0.60, 0.62, 0.27, 0.33])
for j, (m, lb, c, mk) in enumerate([x for x in MOD if not x[0].startswith('U+S (')]):
    src = j1 if m == 'T_D+S' else h2
    a = src[(src.ssp == 'ssp585') & (src.normaller == 'sabit') & (src.model == m)].iloc[0]; bb = src[(src.ssp == 'ssp585') & (src.normaller == 'guncel') & (src.model == m)].iloc[0]
    ax.plot([0, 1], [a.medyan_degisim_yuzde, bb.medyan_degisim_yuzde], color=c, marker=mk, lw=1.4, ms=5, mec='white', mew=0.5)
    ax.text(1.08, bb.medyan_degisim_yuzde + (-1.8 if m == 'T_D+S' else (0.6 if m == 'XGBoost' else 0)), lb.replace('Linear mixed model', 'LMM').replace(' (with VPD)', ''), va='center', fontsize=6.8, color=INK)
ax.axhline(0, color=MUTED, lw=0.6); ax.set_xticks([0, 1]); ax.set_xticklabels(['Site normals\nfixed', 'Site normals\nupdated']); ax.set_xlim(-0.3, 1.35)
ax.set_ylabel('Median change, SSP5-8.5, 2071–2100 (%)'); ax.grid(axis='y', color=GRID, lw=0.5); ax.text(-0.42, 1.04, 'b', transform=ax.transAxes, fontsize=10, fontweight='bold')
hm = pd.read_csv(A + 'H4_harita_ssp585_2071.csv')
lon = np.linspace(-180, 180, 1080); lat = np.linspace(-60, 85, 435); LO, LA = np.meshgrid(lon, lat); land = np.where(globe.is_land(LA, LO), 1, np.nan)
cm = matplotlib.colormaps['BrBG']
for k, (col, ttl, pl) in enumerate([('teori_ortam', 'Theory-constrained network (T+S)', 'c'), ('serbest_ortam', 'Unconstrained network (U+S)', 'd')]):
    ax = fig.add_axes([0.02 + 0.49 * k, 0.11, 0.47, 0.40])
    ax.imshow(land, extent=[-180, 180, -60, 85], origin='lower', cmap=matplotlib.colors.ListedColormap(['#ececea']), aspect='auto')
    v = 100 * (np.exp(hm[col]) - 1)
    sc = ax.scatter(hm.lon, hm.lat, c=np.clip(v, -40, 40), cmap=cm, vmin=-40, vmax=40, s=3, lw=0)
    ax.set_xlim(-170, 180); ax.set_ylim(-56, 75); ax.set_xticks([]); ax.set_yticks([])
    for s_ in ax.spines.values(): s_.set_visible(False)
    ax.set_title(ttl, fontsize=7.5, loc='left'); ax.text(0.0, 1.08, pl, transform=ax.transAxes, fontsize=10, fontweight='bold')
    ax.text(0.99, 0.02, f'growth falls at {100 * (v < 0).mean():.0f}% of sites', transform=ax.transAxes, ha='right', fontsize=6.5, color=MUTED)
cax = fig.add_axes([0.3, 0.075, 0.4, 0.014]); cb = fig.colorbar(sc, cax=cax, orientation='horizontal'); cb.set_label('Change in growth at fixed size, SSP5-8.5, 2071–2100, mean of 5 GCMs (%)', fontsize=7); cb.ax.tick_params(labelsize=6.5)
fig.savefig(O + 'Figure_5.png', dpi=300); fig.savefig(O + 'Figure_5.pdf'); plt.close(fig)

