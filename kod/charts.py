"""Poster grafikleri — seaborn/matplotlib. Her grafik ayrı PNG (400 dpi) ve PDF olarak kaydedilir.
Boyutlar posterdeki yerlerine göre mm cinsinden ayarlı (1:1 basılır)."""
import json, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt, seaborn as sns
from matplotlib.ticker import FuncFormatter, NullLocator

MM = 1 / 25.4
H, C = '#7A3CE0', '#0F9D8F'
PAL = {'Hikâye odaklı': H, 'Çok oyunculu': C}
sns.set_theme(style='whitegrid', context='paper', font='DejaVu Sans',
              rc={'font.size': 10.5, 'axes.titlesize': 12, 'axes.labelsize': 11, 'xtick.labelsize': 10,
                  'ytick.labelsize': 10, 'legend.fontsize': 9.5, 'axes.titleweight': 'bold',
                  'axes.edgecolor': '#555555', 'axes.linewidth': .9, 'grid.color': '#dddddd', 'pdf.fonttype': 42})
pct = FuncFormatter(lambda v, _: f'%{v*100:.0f}')
tr = lambda s: s.replace('.', ',')

np.random.seed(0)  # stripplot jitter tekrarlanabilir olsun
g = pd.read_pickle('cikti/g.pkl'); st = json.load(open('cikti/stats.json'))
g['Grup'] = g.grup.map({'Hikaye': 'Hikâye odaklı', 'Cok': 'Çok oyunculu'})
T = np.arange(25)
Y = {k: np.array([[r[f'n{t}'] for t in T] for _, r in g[g.Grup == k].iterrows()]) for k in PAL}

def save(fig, name):
    fig.savefig(f'grafikler/{name}.png', dpi=400); fig.savefig(f'grafikler/{name}.pdf')

# ---------------- Grafik 1: normalleştirilmiş eğriler ----------------
def chart1(w=263, h=57):
    fig, ax = plt.subplots(figsize=(w * MM, h * MM), constrained_layout=True)
    for k, col in PAL.items():
        for y in Y[k]:
            ax.plot(T, np.minimum(y, 1.1), color=col, alpha=.22, lw=.8)
    for k, col in PAL.items():
        m = np.median(Y[k], 0)
        ax.plot(T, m, color=col, lw=3, marker='o', ms=3.5, label=f'{k} — medyan (n = {len(Y[k])})')
    ax.axhline(.5, color='black', ls='--', lw=1.2, label='Yarı (%50)')
    ax.plot([], [], color='gray', alpha=.5, lw=.8, label='Tek bir oyun')
    mc, mh = np.median(Y['Çok oyunculu'], 0), np.median(Y['Hikâye odaklı'], 0)
    ax.annotate(f'1. ay: %{mc[1]*100:.0f}', (1, mc[1]), (2.0, .66), color=C, fontsize=10.5, fontweight='bold',
                arrowprops=dict(arrowstyle='->', color=C, lw=1.2))
    ax.annotate(f'1. ay: %{mh[1]*100:.0f}', (1, mh[1]), (2.0, .34), color=H, fontsize=10.5, fontweight='bold',
                arrowprops=dict(arrowstyle='->', color=H, lw=1.2))
    ax.set(xlim=(0, 24), ylim=(0, 1.1), xticks=range(0, 25, 3),
           xlabel='Zirveden sonraki ay', ylabel='Aktif oyuncu / zirve',
           title='Zirveye göre aktif oyuncu oranı (aylık ortalama, %110 üstü kırpıldı)')
    ax.yaxis.set_major_formatter(pct)
    ax.legend(loc='upper right', frameon=True, framealpha=.95, ncol=2)
    save(fig, 'g1_oyuncu_egrileri'); return fig

# ---------------- Grafik 2: yarı ömür kutu + nokta ----------------
def chart2(w=129, h=51):
    fig, ax = plt.subplots(figsize=(w * MM, h * MM), constrained_layout=True)
    d = g[np.isfinite(g.yari_omur_ay)]
    order = list(PAL)
    sns.boxplot(data=d, x='Grup', y='yari_omur_ay', hue='Grup', order=order, palette=PAL, width=.45,
                showfliers=False, boxprops=dict(alpha=.35), legend=False, ax=ax, linewidth=1.2)
    sns.stripplot(data=d, x='Grup', y='yari_omur_ay', hue='Grup', order=order, palette=PAL, size=5.5,
                  jitter=.16, edgecolor='white', linewidth=.6, legend=False, ax=ax, zorder=3)
    inf = g[~np.isfinite(g.yari_omur_ay)]
    xs = 1 + np.linspace(-.12, .12, len(inf))
    ax.scatter(xs, [40] * len(inf), marker='^', s=45, color=C, edgecolor='black', lw=.6, zorder=4)
    ax.text(1, 20, f'24 ayda yarıya\ninmedi ({len(inf)} oyun)', ha='center', va='top', fontsize=9, color='#333333')
    ax.set_yscale('log'); ax.set_ylim(.3, 70)
    ax.set_yticks([.5, 1, 2, 5, 10, 40]); ax.set_yticklabels(['0,5', '1', '2', '5', '10', '∞'])
    ax.yaxis.set_minor_locator(NullLocator())
    for i, k in enumerate(order):
        m = np.median(g[g.Grup == k].yari_omur_ay)
        ax.text(i + .3, m, tr(f'medyan\n{m:.1f} ay'), va='center', fontsize=9.5, fontweight='bold', color=PAL[k])
    ax.set(xlabel='', ylabel='Yarı ömür (ay, log)')
    ax.set_title(tr(f'Mann–Whitney U = {st["U"]:.0f}, p = {st["p"]:.3f}, r = {abs(st["r"]):.2f}'), fontsize=10.5,
                 bbox=dict(boxstyle='round,pad=.3', fc='#fff6d8', ec='#c9a227'))
    ax.set_xlim(-.5, 1.75)
    save(fig, 'g2_yari_omur_dagilimi'); return fig

# ---------------- Grafik 3: regresyon katsayıları ----------------
def chart3(w=119, h=51):
    c, ci, pv = st['coef'], dict(zip(['Intercept', 'cok', 'ucretsiz', 'fiyat_usd', 'log_zirve'], st['ci'])), st['pv']
    rows = [('Çok oyunculu', 'cok', 1), ('Ücretsiz (F2P)', 'ucretsiz', 1), ('Fiyat +10 $', 'fiyat_usd', 10),
            ('Zirve oyuncu ×2', 'log_zirve', np.log(2))]
    e = lambda b, s: (np.exp(b * s) - 1) * 100
    fig, ax = plt.subplots(figsize=(w * MM, h * MM), constrained_layout=True)
    for i, (lab, k, s) in enumerate(rows):
        y = len(rows) - 1 - i; est = e(c[k], s); lo, hi = e(ci[k][0], s), e(ci[k][1], s)
        ax.errorbar(est, y, xerr=[[est - lo], [hi - est]], fmt='o', color='#2b2b44', ecolor='#6d6d8a',
                    elinewidth=2, capsize=4, ms=6)
    ax.axvline(0, color='#d62728', ls='--', lw=1.2)
    ax.set_yticks(range(len(rows))); ax.set_ylim(-.6, len(rows) - .4)
    ax.set_yticklabels([tr(f'{lab}  (p = {pv[k]:.2f})') for lab, k, _ in rows][::-1], fontsize=9.5)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: ('+' if v > 0 else '−' if v < 0 else '') + f'%{abs(v):.0f}'))
    ax.set(xlabel='Yarı ömürdeki değişim (%95 GA)', title=f'log(yarı ömür), n = {st["n"]}')
    ax.grid(axis='y', visible=False)
    save(fig, 'g3_regresyon'); return fig

# ---------------- Şema ----------------
def schema(w=86, h=40):
    fig, ax = plt.subplots(figsize=(w * MM, h * MM), constrained_layout=True)
    t = np.linspace(0, 6, 200); lam = np.log(2) / 1.5
    ax.plot(t, np.exp(-lam * t), color='#1C1B33', lw=2.2, label=r'$N(t)=N_0\,e^{-\lambda t}$')
    ax.plot([0, 1.5, 1.5], [.5, .5, 0], color='#c98a00', ls='--', lw=1.4)
    ax.scatter([1.5], [.5], color='#F2A600', ec='black', zorder=3, s=30)
    ax.annotate('yarı ömür:  $t_{1/2}=\\ln 2/\\lambda$', (1.5, .5), (2.3, .6), fontsize=9.5, va='center',
                arrowprops=dict(arrowstyle='->', lw=1, shrinkB=5))
    ax.set(xlim=(0, 6), ylim=(0, 1.08), xticks=[0, 1.5, 3, 4.5, 6], xlabel='Zaman', ylabel='Oyuncu / zirve')
    ax.set_xticklabels(['0', 't½', '', '', ''])
    ax.yaxis.set_major_formatter(pct); ax.set_yticks([0, .5, 1])
    ax.legend(loc='upper right', fontsize=9.5)
    save(fig, 'g0_sema'); return fig

# ---------------- Grafik 4: dikkat çeken oyunlar ----------------
CASES = [  # (oyun, olay ayı, (etiket, x, y, hizalama), alt açıklama, y üst sınırı)
    ('The Witcher 3: Wild Hunt', 13, ('DLC', 6, .95, 'left'), 'DLC: %10 → %43', 1.08),
    ('Lies of P', 21, ('DLC', 15, .98, 'right'), 'DLC: %12 → %76', 1.08),
    ('Cyberpunk 2077', 21, ('yama +\nanime', 11, .75, 'left'), 'Kötü çıkış,\n2. yılda toparlanma', 1.08),
    ('Payday 3', None, None, 'Kötü çıkış:\n2. ayda %4', 1.08),
    ('Naraka: Bladepoint', 22, ('F2P', 16.5, 1.55, 'right'), 'F2P’ye geçince\nzirvenin %145’i', 1.6),
    ('Rainbow Six Siege', None, None, 'Güncellemelerle\n2 yılda ×6,2', 6.8)]
def chart4(w=263, h=52):
    fig, axs = plt.subplots(1, 6, figsize=(w * MM, h * MM), constrained_layout=True); fig.get_layout_engine().set(w_pad=.06)
    for ax, (name, ev, evlab, note, top) in zip(axs, CASES):
        r = g[g.oyun == name].iloc[0]; y = np.array([r[f'n{t}'] for t in T]); col = PAL[r.Grup]
        ax.fill_between(T, y, color=col, alpha=.12, lw=0)
        ax.plot(T, y, color=col, lw=2, marker='o', ms=2.2)
        ax.axhline(.5, color='black', ls='--', lw=.9)
        if ev is not None:
            lab, tx, ty, ha = evlab
            ax.annotate(lab, (ev, y[ev]), (tx, ty), ha=ha, va='top', fontsize=9.5, fontweight='bold',
                        bbox=dict(boxstyle='round,pad=.2', fc='white', ec='none', alpha=.85),
                        arrowprops=dict(arrowstyle='->', lw=1, color='#333333', shrinkA=1, shrinkB=3))
        short = {'The Witcher 3: Wild Hunt': 'The Witcher 3', 'Naraka: Bladepoint': 'Naraka', 'Rainbow Six Siege': 'R6 Siege'}.get(name, name)
        ax.set_title(short, fontsize=11, color=col)
        ax.set(xlim=(0, 24), ylim=(0, top), xticks=[0, 12, 24])
        ax.set_xlabel(note, fontsize=10, linespacing=1.1)
        ax.yaxis.set_major_formatter(pct); ax.tick_params(labelsize=9, pad=1.5)
        ax.set_yticks([0, 2.5, 5] if top > 3 else [0, .6, 1.2] if top > 1.2 else [0, .4, .8])
    axs[0].set_ylabel('Oyuncu / zirve', fontsize=9.5)
    save(fig, 'g4_dikkat_ceken_oyunlar'); return fig

if __name__ == '__main__':
    from overlap import check
    for f in [chart1, chart2, chart3, schema, chart4]:
        fig = f(); print(f.__name__, check(fig) or 'çakışma yok')
