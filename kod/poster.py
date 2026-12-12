"""A3 poster — Python/matplotlib. Depo kökünden: python kod/poster.py → poster/oyun_yari_omru_poster_A3.pdf"""
import json, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
from matplotlib import font_manager as fm

for f in ['/usr/share/fonts/truetype/google-fonts/ofl/firasans/FiraSans-%s.ttf' % w for w in ['Regular', 'Medium', 'SemiBold', 'Bold']] + \
         ['/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf']:
    fm.fontManager.addfont(f)
plt.rcParams.update({'pdf.fonttype': 42, 'font.family': 'Fira Sans', 'image.interpolation': 'antialiased'})

PAPER, CARD, INK, MUT = '#F5F0E6', '#FFFFFF', '#1C1B33', '#55516A'
NAVY, H, C, AMB = '#1C1B33', '#7A3CE0', '#0F9D8F', '#F2A600'
DISP, MONO = 'Archivo Black', 'DejaVu Sans Mono'
st = json.load(open('cikti/stats.json'))

W, HH = 297, 420
fig = plt.figure(figsize=(W / 25.4, HH / 25.4))
bg = fig.add_axes([0, 0, 1, 1]); bg.set_xlim(0, W); bg.set_ylim(HH, 0); bg.axis('off')
bg.add_patch(Rectangle((0, 0), W, HH, color=PAPER, zorder=-10))

def txt(x, y, s, size, **kw):
    kw.setdefault('color', INK); kw.setdefault('va', 'top')
    return bg.text(x, y, s, fontsize=size, **kw)

def card(x, y, w, h, fc=CARD, ec='#DED5C4'):
    bg.add_patch(FancyBboxPatch((x + 1, y + 1.2), w, h, boxstyle='round,pad=0,rounding_size=3', fc='#E3D9C7', ec='none', zorder=0))
    bg.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=3', fc=fc, ec=ec, lw=1, zorder=1))

def badge(x, y, n, title, size=16):
    bg.add_patch(FancyBboxPatch((x, y), 15, 7.5, boxstyle='round,pad=0,rounding_size=1.4', fc=NAVY, ec='none', zorder=3))
    txt(x + 7.5, y + 3.9, f'LV{n}', 10, ha='center', va='center', color=AMB, fontweight='bold', family=MONO, zorder=4)
    txt(x + 18, y + 4.0, title, size, va='center', family=DISP, zorder=4)

def image(x, y, w, h, path):
    a = fig.add_axes([x / W, 1 - (y + h) / HH, w / W, h / HH]); a.axis('off')
    a.imshow(plt.imread(path), aspect='auto'); return a

HEART = ["0110110", "1111111", "1111111", "0111110", "0011100", "0001000"]
def heart(x, y, px, col, half=False):
    for r, row in enumerate(HEART):
        for c, v in enumerate(row):
            if v == '1':
                full = not half or c <= 3
                bg.add_patch(Rectangle((x + c * px, y + r * px), px, px, fc=col if full else 'none', ec=col, lw=.8, zorder=3))

tr = lambda v, d=1: f'{v:.{d}f}'.replace('.', ',')
N = st['n_h2'] + st['n_c2']; wk = {k: round(v * 4.35) for k, v in st['med_t'].items()}
y24 = st['med_y24']; lo24, hi24 = round(min(y24.values()) * 100), round(max(y24.values()) * 100)

# ---------------- BAŞLIK (0–46) ----------------
bg.add_patch(Rectangle((0, 0), W, 46, color=NAVY, zorder=1))
for i in range(0, W, 6): bg.add_patch(Rectangle((i, 46), 3, 3, color=NAVY, zorder=1))
txt(14, 7, 'ESOGÜ GİBTEK  ·  ISLP 2026–2027', 9.5, color=AMB, family=MONO, fontweight='bold', zorder=3)
t1 = txt(13, 12.5, 'Bir Oyunun ', 40, color='white', family=DISP, zorder=3)
fig.canvas.draw(); bb = t1.get_window_extent(); x2 = 13 + bb.width / fig.dpi * 25.4
txt(x2, 12.5, 'Yarı Ömrü', 40, color=AMB, family=DISP, zorder=3)
txt(14, 38.5, 'Oyuncular yeni çıkan bir oyunu ne kadar hızlı bırakıyor?', 17, color='#EDEBFA', va='center', fontweight='medium', zorder=3)
for i, half in enumerate([False, False, True]): heart(236 + i * 15, 10, 1.8, '#FF5C7A', half)
for i in range(10):
    bg.add_patch(Rectangle((236 + i * 4.3, 26), 3.6, 3.6, fc=AMB if i < 5 else 'none', ec=AMB if i < 5 else '#4a4975', lw=1.2, zorder=3))
txt(236, 33.5, 'OYUNCU %50', 8.5, color='#BDB9DA', family=MONO, fontweight='bold', zorder=3)

# ---------------- NE YAPTIK + ŞEMA (55–107) ----------------
card(13, 55, 166, 52)
badge(19, 59, 0, 'Ne yaptık?', size=15)
rows = [('VERİ', [f'SteamCharts’tan {N} PC oyunu (2015–2024), aylık ort. oyuncu.'], INK),
        ('SEÇİM', ['Ölçüt bazlı, rastgele değil: zirvede ≥ 10.000 oyuncu, ≥ 24 ay', 'veri; erken erişim ve geç PC portları hariç.'], INK),
        ('GRUP', [f'{st["n_h2"]} hikâye odaklı tek oyunculu oyun', f'{st["n_c2"]} çok oyunculu / live-service oyun ({st["n_free"]} ücretsiz)'], None),
        ('MODEL', ['Eğriler zirveye bölündü; üstel model + “taban”lı model.'], INK)]
y = 69
for tag, lines, col in rows:
    bg.add_patch(FancyBboxPatch((19, y), 15, 4.8, boxstyle='round,pad=0,rounding_size=1', fc=AMB, ec='none', zorder=3))
    txt(26.5, y + 2.5, tag, 7.8, ha='center', va='center', family=MONO, fontweight='bold', zorder=4)
    for j, ln in enumerate(lines):
        c = col or (H if j == 0 else C)
        txt(38, y - .1 + j * 4.7, ln, 10.8, color=c, fontweight='bold' if col is None else 'normal', zorder=4)
    y += 4.7 * len(lines) + 3
card(186, 55, 98, 52)
txt(191, 59, 'Yarı ömür nedir?', 12.5, family=DISP, zorder=4)
image(192, 65, 86, 40, 'grafikler/g0_sema.png')

# ---------------- LV1 (112–188) ----------------
card(13, 112, 271, 76)
badge(19, 116, 1, 'Oyuncular ilk ayda dağılıyor', size=15)
txt(19, 125.5, f'Kalın çizgiler grup medyanı: ilk ayda iki grup da %50’nin altına iniyor, sonra %{lo24}–{hi24} civarında düzleşiyor.', 10.5, color=MUT, zorder=4)
image(17, 130, 263, 57, 'grafikler/g1_oyuncu_egrileri.png')

# ---------------- LV2 + LV3 (193–257) ----------------
card(13, 193, 137, 64)
badge(19, 197, 2, 'Hikâye oyunları daha hızlı yarılanıyor', size=12)
image(17, 205.5, 129, 51, 'grafikler/g2_yari_omur_dagilimi.png')
card(157, 193, 127, 64)
badge(163, 197, 3, 'Ne etkiliyor?  Kanıt yok', size=12)
image(161, 205.5, 119, 51, 'grafikler/g3_regresyon.png')

# ---------------- LV4 (262–332) ----------------
card(13, 262, 271, 70)
badge(19, 266, 4, 'Dikkat çeken oyunlar: eğriyi ne büküyor?', size=15)
txt(19, 275.5, 'Yukarı büken: DLC, ücretsize geçiş, güncellemeler.  Aşağı çeken: kötü çıkış.', 11, color=INK, fontweight='semibold', zorder=4)
txt(278, 276.3, 'Olay ile sıçrama aynı ayda; nedensellik test edilmedi.', 8.8, color=MUT, ha='right', zorder=4)
image(17, 281, 263, 50, 'grafikler/g4_dikkat_ceken_oyunlar.png')

# ---------------- NE BULDUK (337–385) ----------------
bg.add_patch(FancyBboxPatch((13, 337), 271, 48, boxstyle='round,pad=0,rounding_size=3', fc=NAVY, ec='none', zorder=1))
heart(19, 340.8, 1.1, AMB)
txt(29.5, 340.3, 'Ne bulduk?', 14.5, family=DISP, color=AMB, zorder=3)
ans = [('S1', 'İlk ayda oyuncuların yaklaşık yarısı ya da fazlası gidiyor, sonra eğri düzleşiyor.'),
       ('S2', f'Tek sayı çoğu oyunda yeter (medyan R² = {tr(st["med_R2"],2)}); “taban” eklenince {tr(st["med_R2b"],2)}.'),
       ('S3', f'Evet: hikâye ~{wk["Hikaye"]} hafta, çok oyunculu ~{wk["Cok"]} hafta (p = {tr(st["p"],3)}).'),
       ('S4', 'Fiyat, ücretsiz olmak, zirve büyüklüğü: anlamlı etki yok.')]
for j, (q, a_) in enumerate(ans):
    yy = 350 + j * 8.4
    bg.add_patch(FancyBboxPatch((19, yy), 9, 6, boxstyle='round,pad=0,rounding_size=1', fc=AMB, ec='none', zorder=3))
    txt(23.5, yy + 3.1, q, 9.5, ha='center', va='center', family=MONO, fontweight='bold', zorder=4)
    txt(31, yy + 3.1, a_, 11.8, color='white', va='center', fontweight='medium', zorder=4)
tiles = [(f'~{wk["Hikaye"]} hafta', 'hikâye yarı ömrü', H), (f'~{wk["Cok"]} hafta', 'çok oyunculu yarı ömrü', C),
         (f'%{lo24}–{hi24}', '2 yıl sonra kalan', AMB)]
for i, (big, small, col) in enumerate(tiles):
    yy = 341 + i * 14.4
    bg.add_patch(FancyBboxPatch((205, yy), 73, 12.4, boxstyle='round,pad=0,rounding_size=2', fc='#2A2950', ec=col, lw=1.8, zorder=2))
    txt(209, yy + 6.3, big, 15, family=DISP, color='white', va='center', zorder=3)
    txt(274, yy + 6.3, small, 9.5, color='#CFCBE8', va='center', ha='right', zorder=3)

# ---------------- ALT BİLGİ (389–418) ----------------
cols = [(13, 'Sınırlılıklar', ['• Yalnızca Steam/PC; sadece aylık veri var.',
                               '• Popüler oyunlar; ölçütler adaylar görüldükten',
                               '  sonra belirlendi. Ücretsiz oyun az.',
                               f'• Tek üstel modelde {st["n_bad"]} oyunda uyum kötü; {st["n_inf"]} oyun',
                               '  yarıya inmedi ve regresyona girmedi.']),
        (110, 'Veri ve yöntem', ['SteamCharts (steamcharts.com), Kasım 2026’ya',
                                 'kadar aylık ort. oyuncu. Zirve = ilk 6 ayın',
                                 'en yüksek ayı. Mann–Whitney U, EKK (HC3).',
                                 f'Sağlamlık: bağımlı λ ile {st["n_lambda"]} oyunun tümü,',
                                 'yine anlamlı etken yok.']),
        (205, 'Yapay zekâ beyanı', ['Claude (Anthropic) kod ve poster',
                                    'tasarımında destek amaçlı kullanıldı.',
                                    'İstem: ekibin araştırma soruları ve',
                                    'analiz planı + “posteri hazırla”.'])]
for x, head, lines in cols:
    txt(x, 389.5, head, 10.5, fontweight='bold')
    for j, s_ in enumerate(lines): txt(x, 395 + j * 4.4, s_, 9.6, color='#3A3850')

if __name__ == '__main__':
    from overlap import check
    print(check(fig) or 'poster metinlerinde çakışma yok')
    fig.savefig('poster/oyun_yari_omru_poster_A3.pdf', dpi=400); fig.savefig('poster/onizleme.png', dpi=110)
