"""Bir oyunun yarı ömrü — analiz kodu. Veri: steamcharts.com (aylık ort. eş zamanlı oyuncu)."""
import json, numpy as np, pandas as pd
from scipy.optimize import curve_fit
from scipy.stats import mannwhitneyu
import statsmodels.formula.api as smf

import os; os.makedirs('cikti', exist_ok=True)
W = 24  # zirveden sonraki ay sayısı (t = 0..24)
raw = json.load(open('veri/ham/raw_series.json'))
meta = pd.read_csv('veri/meta.csv', dtype={'appid': str})
scr = pd.read_csv('veri/screening.csv', dtype={'appid': str})
meta = meta.merge(scr[['appid', 'dahil']], on='appid')

def expmod(t, n0, lam): return n0 * np.exp(-lam * t)

games, long = [], []
for _, m in meta.iterrows():
    s = [r for r in raw[m.appid]['series'] if r[0] >= m.cikis_ay]
    for ym, avg, pk in s:
        long.append(dict(appid=m.appid, oyun=m.oyun, ay=ym, ort_oyuncu=avg, zirve_eszamanli=pk, orneklemde=m.dahil))
    if not m.dahil: continue
    i = max(range(min(6, len(s))), key=lambda k: s[k][1] or 0)   # çıkıştan sonraki ilk 6 ayın zirvesi
    peak = s[i][1]
    y = np.array([r[1] for r in s[i:i + W + 1]]) / peak
    t = np.arange(len(y))
    (n0, lam), _ = curve_fit(expmod, t, y, p0=(1, 0.2), bounds=([0, -1], [2, 5]))
    r2 = 1 - np.sum((y - expmod(t, n0, lam))**2) / np.sum((y - y.mean())**2)
    emp = next((k for k in t if y[k] < 0.5), np.nan)
    # iki aşamalı model: hızlı düşüş + kalıcı taban  N(t) = a·e^(−λt) + b
    try:
        (a2, l2, b2), _ = curve_fit(lambda t, a, l, b: a * np.exp(-l * t) + b, t, y, p0=(.9, 1, .1), bounds=([0, 0, 0], [2, 10, 3]))
        r2b = 1 - np.sum((y - (a2 * np.exp(-l2 * t) + b2))**2) / np.sum((y - y.mean())**2)
    except Exception:
        a2 = l2 = b2 = r2b = np.nan           # gözlenen: ilk kez %50'nin altına düştüğü ay
    games.append(dict(appid=m.appid, oyun=m.oyun, grup=m.grup, ucretsiz=m.ucretsiz, fiyat_usd=m.fiyat_usd,
                      cikis_ay=m.cikis_ay, zirve_ay=s[i][0], zirve_ort_oyuncu=round(peak),
                      lambda_=lam, yari_omur_ay=(np.log(2) / lam if lam > 0 else np.inf), R2=r2, gozlenen_yari_ay=emp, taban_b=b2, lambda2=l2, R2_iki_asama=r2b,
                      y12=y[12], y24=y[24], **{f'n{k}': y[k] for k in t}))
g = pd.DataFrame(games)
g['kotu_uyum'] = g.R2 < 0.5
g['yariya_inmedi'] = ~np.isfinite(g.yari_omur_ay)  # λ<=0: 24 ayda azalma yok
g.drop(columns=[f'n{k}' for k in range(W + 1)]).round(4).to_csv('veri/oyunlar_ozet.csv', index=False)
g.round(4).to_csv('veri/oyunlar_normallestirilmis.csv', index=False)
pd.DataFrame(long).to_csv('veri/aylik_seri_ham.csv', index=False)

print(g[['oyun', 'grup', 'ucretsiz', 'yari_omur_ay', 'R2', 'gozlenen_yari_ay', 'y24']].round(2).sort_values('yari_omur_ay').to_string())
print('\nBetimleyici (yarı ömür, ay):')
desc = g.groupby('grup').yari_omur_ay.quantile([0, .25, .5, .75, 1]).unstack().round(2); print(desc)
print(g.groupby('grup').yariya_inmedi.sum())
print('kötü uyum (R2<.5):', g[g.kotu_uyum].oyun.tolist())
from scipy.stats import mannwhitneyu as mw
print('y24 MWU:', mw(g[g.grup=='Hikaye'].y24, g[g.grup=='Cok'].y24))
print('gözlenen yarı MWU:', mw(g[g.grup=='Hikaye'].gozlenen_yari_ay.fillna(99), g[g.grup=='Cok'].gozlenen_yari_ay.fillna(99)))
print(g.groupby('grup')[['R2', 'y12', 'y24', 'gozlenen_yari_ay']].median().round(3))

h = g[g.grup == 'Hikaye'].yari_omur_ay; c = g[g.grup == 'Cok'].yari_omur_ay
U, p = mannwhitneyu(h, c, alternative='two-sided')
r_rb = 2 * U / (len(h) * len(c)) - 1   # rank-biserial: P(H>C) - P(H<C)
print(f'\nMann-Whitney U={U:.1f}, p={p:.4f}, n={len(h)},{len(c)}, rank-biserial r={r_rb:.3f}')
# Hodges–Lehmann median fark
hl = np.median([a - b for a in h for b in c])  # sonsuz değerler varsa medyan yine tanımlı; print('Hodges-Lehmann fark (H-C) ay:', round(hl, 2))
# Sağlamlık: R2>=0.5 olanlar
gg = g[~g.kotu_uyum]; U2, p2 = mannwhitneyu(gg[gg.grup == 'Hikaye'].yari_omur_ay, gg[gg.grup == 'Cok'].yari_omur_ay)
print('R2>=.5 olanlarla: n=', gg.grup.value_counts().to_dict(), 'p=', round(p2, 4))

g['log_t'] = np.log(g.yari_omur_ay); g['log_zirve'] = np.log(g.zirve_ort_oyuncu)
g['cok'] = (g.grup == 'Cok').astype(int)
mod = smf.ols('log_t ~ cok + ucretsiz + fiyat_usd + log_zirve', data=g[~g.yariya_inmedi]).fit(cov_type='HC3')
print(mod.summary())
# sağlamlık: bağımlı = λ (tüm oyunlar, yarıya inmeyenler dahil)
mod2 = smf.ols('lambda_ ~ cok + ucretsiz + fiyat_usd + log_zirve', data=g).fit(cov_type='HC3')
print(mod2.summary().tables[1])
print('İki aşamalı: medyan R2', g.groupby('grup').R2_iki_asama.median().round(3).to_dict(), 'tek:', g.groupby('grup').R2.median().round(3).to_dict())
print('Taban b medyan', g.groupby('grup').taban_b.median().round(3).to_dict())
Ub, pb = mannwhitneyu(g[g.grup=='Hikaye'].taban_b, g[g.grup=='Cok'].taban_b); print('taban MWU', Ub, round(pb,4))
Ub, pb = mannwhitneyu(g[g.grup=='Hikaye'].taban_b, g[g.grup=='Cok'].taban_b)
json.dump(dict(pv_lambda=mod2.pvalues.to_dict(), n_lambda=int(mod2.nobs), r2_lambda=mod2.rsquared,
               med_t={k: float(v) for k, v in g.groupby('grup').yari_omur_ay.median().items()},
               med_R2=float(g.R2.median()), med_R2b=float(g.R2_iki_asama.median()), n_bad=int(g.kotu_uyum.sum()),
               n_bad2=int((g.R2_iki_asama < .5).sum()), n_inf=int(g.yariya_inmedi.sum()), n_free=int(g.ucretsiz.sum()),
               med_b={k: float(v) for k, v in g.groupby('grup').taban_b.median().items()}, p_b=pb,
               med_y24={k: float(v) for k, v in g.groupby('grup').y24.median().items()},
               med_n1={k: float(v) for k, v in g.groupby('grup').n1.median().items()},
               kotu=g[g.kotu_uyum].oyun.tolist()) | dict(U=U, p=p, r=r_rb, hl=hl, n_h=len(h), n_c=len(c), p_robust=p2,
               coef=mod.params.to_dict(), ci=mod.conf_int().values.tolist(), pv=mod.pvalues.to_dict(),
               r2=mod.rsquared, n=int(mod.nobs), n_h2=int(len(h)), n_c2=int(len(c))), open('cikti/stats.json', 'w'), indent=1, default=float)
g.to_pickle('cikti/g.pkl')
