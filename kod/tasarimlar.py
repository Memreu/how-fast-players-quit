"""Aynı içerikle 3 alternatif poster tasarımı.  Depo kökünden:  python kod/tasarimlar.py
Çıktı: poster/alternatif/tasarim_A_arcade.pdf, tasarim_B_akademik.pdf, tasarim_C_infografik.pdf"""
import json, sys, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
from matplotlib import font_manager as fm

OFL = '/usr/share/fonts/truetype/google-fonts/ofl/'
for f in ['firasans/FiraSans-%s.ttf' % w for w in ['Regular', 'Medium', 'SemiBold', 'Bold', 'Italic', 'Black']] + \
         ['archivoblack/ArchivoBlack-Regular.ttf', 'anton/Anton-Regular.ttf'] + \
         ['crimsontext/CrimsonText-%s.ttf' % w for w in ['Regular', 'SemiBold', 'Bold', 'Italic', 'BoldItalic']] + \
         ['anonymouspro/AnonymousPro-%s.ttf' % w for w in ['Regular', 'Bold']]:
    fm.fontManager.addfont(OFL + f)
plt.rcParams.update({'pdf.fonttype': 42, 'font.family': 'Fira Sans'})

st = json.load(open('cikti/stats.json'))
tr = lambda v, d=1: f'{v:.{d}f}'.replace('.', ',')
N = st['n_h2'] + st['n_c2']
WK = {k: round(v * 4.35) for k, v in st['med_t'].items()}
Y24 = sorted(round(v * 100) for v in st['med_y24'].values())
H, C, AMB = '#7A3CE0', '#0F9D8F', '#F2A600'
G = {'sema': ('grafikler/g0_sema.png', 86, 40), 'g1': ('grafikler/g1_oyuncu_egrileri.png', 263, 57),
     'g2': ('grafikler/g2_yari_omur_dagilimi.png', 129, 51), 'g3': ('grafikler/g3_regresyon.png', 119, 51),
     'g4': ('grafikler/g4_dikkat_ceken_oyunlar.png', 263, 52)}

TXT = dict(
    title1='Bir Oyunun', title2='Yarı Ömrü',
    q='Oyuncular yeni çıkan bir oyunu ne kadar hızlı bırakıyor?',
    did=[('VERİ', f'SteamCharts’tan {N} PC oyunu (2015–2024), aylık ortalama oyuncu sayısı.'),
         ('SEÇİM', 'Ölçüt bazlı, rastgele değil: zirvede ≥ 10.000 oyuncu, ≥ 24 ay veri.'),
         ('GRUP', f'{st["n_h2"]} hikâye odaklı ve {st["n_c2"]} çok oyunculu oyun ({st["n_free"]} ücretsiz).'),
         ('MODEL', 'Her eğri kendi zirvesine bölündü, üstel azalma modeli oturtuldu.')],
    ans=[('S1', 'Nasıl azalıyor?', 'İlk ayda oyuncuların yaklaşık yarısı ya da fazlası gidiyor, sonra eğri düzleşiyor.'),
         ('S2', 'Tek sayı yeter mi?', f'Çoğu oyunda evet: medyan R² = {tr(st["med_R2"], 2)}; “taban” eklenince {tr(st["med_R2b"], 2)}.'),
         ('S3', 'Gruplar farklı mı?', f'Evet: hikâye ~{WK["Hikaye"]} hafta, çok oyunculu ~{WK["Cok"]} hafta (p = {tr(st["p"], 3)}).'),
         ('S4', 'Ne etkiliyor?', 'Fiyat, ücretsiz olmak ve zirve büyüklüğü için anlamlı etki yok.')],
    lim=['Yalnızca Steam/PC ve aylık veri.', 'Popüler oyunlar; ölçütler adaylar görüldükten sonra belirlendi.',
         f'Tek üstel modelde {st["n_bad"]} oyunda uyum kötü; {st["n_inf"]} oyun yarıya inmedi.'],
    src=['SteamCharts (steamcharts.com), Kasım 2026’ya kadar.', 'Mann–Whitney U; EKK regresyon (HC3);',
         f'sağlamlık: λ ile {st["n_lambda"]} oyunun tümü.'],
    ai=['Claude (Anthropic), kod ve poster tasarımında', 'destek amaçlı kullanıldı. İstem: ekibin araştırma',
        'soruları ve analiz planı + “posteri hazırla”.'],
    cases='Yukarı büken: DLC, ücretsize geçiş, güncellemeler.  Aşağı çeken: kötü çıkış.',
    caus='Olay ile sıçrama aynı ayda; nedensellik test edilmedi.')

W, HH = 297, 420

class Poster:
    def __init__(self, paper):
        self.fig = plt.figure(figsize=(W / 25.4, HH / 25.4))
        self.bg = self.fig.add_axes([0, 0, 1, 1]); self.bg.set_xlim(0, W); self.bg.set_ylim(HH, 0); self.bg.axis('off')
        self.rect(0, 0, W, HH, paper, z=-10)
    def t(self, x, y, s, size, color='#1C1B33', **kw):
        kw.setdefault('va', 'top'); kw.setdefault('zorder', 5)
        return self.bg.text(x, y, s, fontsize=size, color=color, **kw)
    def rect(self, x, y, w, h, fc, ec='none', lw=0, r=0, z=1):
        if r: self.bg.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f'round,pad=0,rounding_size={r}', fc=fc, ec=ec, lw=lw, zorder=z))
        else: self.bg.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec, lw=lw, zorder=z))
    def line(self, x0, y0, x1, y1, color, lw=1, z=2, **kw):
        self.bg.plot([x0, x1], [y0, y1], color=color, lw=lw, zorder=z, solid_capstyle='butt', **kw)
    def img(self, key, x, y):
        p, w, h = G[key]
        a = self.fig.add_axes([x / W, 1 - (y + h) / HH, w / W, h / HH]); a.axis('off')
        a.imshow(plt.imread(p), aspect='auto'); return w, h
    def width(self, artist):
        self.fig.canvas.draw(); return artist.get_window_extent().width / self.fig.dpi * 25.4
    def save(self, name):
        sys.path.insert(0, 'kod'); from overlap import check
        print(name, check(self.fig) or 'çakışma yok')
        self.fig.savefig(f'poster/alternatif/{name}.pdf', dpi=400); plt.close(self.fig)


# ============================ A · ARCADE (koyu) ============================
def arcade():
    BG, PANEL, NEON, PINK, TXT_ = '#0E0E24', '#FFFFFF', '#FFC531', '#FF4F9A', '#E8E6FF'
    P = Poster(BG); MONO = 'Anonymous Pro'
    for x in range(0, W, 5):  # piksel ızgara
        P.line(x, 0, x, HH, '#17173A', .35, z=-9)
    for y in range(0, HH, 5):
        P.line(0, y, W, y, '#17173A', .35, z=-9)
    P.t(14, 10, '> ESOGÜ GİBTEK · ISLP 2026–2027', 10, NEON, family=MONO, fontweight='bold')
    a = P.t(13, 17, TXT['title1'] + ' ', 44, 'white', family='Archivo Black')
    P.t(13 + P.width(a), 17, TXT['title2'], 44, PINK, family='Archivo Black')
    P.t(14, 39, TXT['q'], 17, TXT_, fontweight='medium')
    # can barı
    P.t(214, 12, 'HP', 11, NEON, family=MONO, fontweight='bold')
    P.rect(222, 11.5, 61, 6.5, 'none', ec=NEON, lw=1.4)
    P.rect(223.5, 13, 29, 3.5, PINK)
    P.t(283, 21, 'zirveden sonra 1 ay', 9, TXT_, family=MONO, ha='right')

    def stage(x, y, w, h, n, title, col):
        P.rect(x, y, w, h, '#16163A', ec=col, lw=1.6, r=2.5)
        P.rect(x + 5, y - 3.6, 24, 7.2, col, r=1.2, z=3)
        P.t(x + 17, y + .1, f'STAGE {n}', 9.5, BG, family=MONO, fontweight='bold', ha='center', va='center')
        P.t(x + 32, y + .1, title, 12.5, 'white', family='Archivo Black', va='center',
            bbox=dict(boxstyle='square,pad=.25', fc=BG, ec='none'))

    def panel(key, x, y):
        _, w, h = G[key]; P.rect(x - 1.5, y - 1.5, w + 3, h + 3, PANEL, r=1.5, z=2); P.img(key, x, y)

    # Ne yaptık + şema
    stage(13, 54, 168, 50, 0, 'Ne yaptık?', NEON)
    for i, (k, v) in enumerate(TXT['did']):
        P.t(19, 61.5 + i * 10, f'[{k}]', 10, NEON, family=MONO, fontweight='bold')
        P.t(42, 61.3 + i * 10, v, 10.6, TXT_)
    stage(188, 54, 96, 50, '?', 'Yarı ömür', NEON)
    panel('sema', 193, 60.5)
    # Stage 1
    stage(13, 112, 271, 70, 1, 'Oyuncular ilk ayda dağılıyor', C)
    panel('g1', 17, 120)
    # Stage 2-3
    stage(13, 190, 137, 64, 2, 'Hikâye oyunları daha hızlı yarılanıyor', H)
    panel('g2', 17, 198)
    stage(157, 190, 127, 64, 3, 'Ne etkiliyor? Kanıt yok', '#8E88A6')
    panel('g3', 161, 198)
    # Stage 4
    stage(13, 262, 271, 72, 4, 'Bonus: eğriyi ne büküyor?', PINK)
    P.t(19, 267.5, TXT['cases'], 10.5, 'white', fontweight='semibold')
    panel('g4', 17, 276)
    P.t(278, 267.8, TXT['caus'], 8.8, '#A9A6CC', ha='right')
    # High score
    P.rect(13, 342, 271, 46, '#1E1E4A', ec=NEON, lw=2, r=2.5)
    P.t(148.5, 345.5, '*** HIGH SCORE · NE BULDUK? ***', 13, NEON, family=MONO, fontweight='bold', ha='center')
    for i, (q, h_, a_) in enumerate(TXT['ans']):
        y = 354 + i * 8
        P.t(19, y, q, 11, NEON, family=MONO, fontweight='bold')
        P.t(29, y, a_, 11.2, 'white', fontweight='medium')
    for i, (big, lab, col) in enumerate([(f'{WK["Hikaye"]} HAFTA', 'hikâye', H), (f'{WK["Cok"]} HAFTA', 'çok oyunculu', C)]):
        P.rect(236, 353 + i * 16, 42, 13.5, BG, ec=col, lw=1.6, r=1.5, z=3)
        P.t(240, 355.3 + i * 16, big, 13, 'white', family='Archivo Black')
        P.t(274, 361.5 + i * 16, lab, 8.5, '#C9C6EE', ha='right')
    # alt bilgi
    for x, head, lines in [(13, 'SINIRLILIKLAR', TXT['lim']), (113, 'VERİ VE YÖNTEM', TXT['src']), (203, 'YAPAY ZEKÂ BEYANI', TXT['ai'])]:
        P.t(x, 393, head, 9.8, NEON, family=MONO, fontweight='bold')
        for j, s in enumerate(lines): P.t(x, 398.5 + j * 4.4, s, 9, '#C9C6EE')
    P.save('tasarim_A_arcade')


# ============================ B · AKADEMİK (beyaz, serif) ============================
def akademik():
    INK, MUT, RULE = '#111111', '#555555', '#111111'
    P = Poster('#FFFFFF'); SERIF = 'Crimson Text'
    P.line(13, 12, 284, 12, RULE, 2.2)
    P.t(13, 15, 'ESOGÜ GİBTEK  ·  ISLP 2026–2027  ·  İSTATİSTİK POSTER PROJESİ', 9.5, MUT, fontweight='medium')
    P.t(12, 20, f'{TXT["title1"]} {TXT["title2"]}', 54, INK, family=SERIF, fontweight='bold')
    P.t(13, 44.5, TXT['q'], 19, INK, family=SERIF, style='italic')
    P.line(13, 54, 284, 54, RULE, .8)

    def head(x, y, n, s, w):
        P.t(x, y, f'{n}', 13, H if n in '13' else C if n in '2' else INK, family=SERIF, fontweight='bold')
        P.t(x + 6, y, s, 13, INK, family=SERIF, fontweight='bold')
        P.line(x, y + 7, x + w, y + 7, '#BBBBBB', .6)

    head(13, 58, '§', 'Yöntem', 170)
    for i, (k, v) in enumerate(TXT['did']):
        P.t(13, 68 + i * 9.4, k.capitalize(), 10.5, INK, fontweight='bold')
        P.t(31, 68 + i * 9.4, v, 10.3, INK)
    head(192, 58, '§', 'Yarı ömür nedir?', 92)
    P.img('sema', 196, 66)
    # bulgu metinleri bir alt satıra sığmadığı için ayrı kutu
    P.rect(13, 107, 271, 36, '#F6F4EE', z=0)
    P.t(19, 111, 'Özet', 15, INK, family=SERIF, fontweight='bold')
    for i, (q, h_, a_) in enumerate(TXT['ans']):
        P.t(19, 120 + i * 5.6, f'{q}.', 11, INK, fontweight='bold')
        P.t(28, 120 + i * 5.6, a_, 11, INK)
    # şema sağa
    # Şekiller
    head(13, 148, '1', 'Zirveye göre aktif oyuncu oranı', 271)
    P.img('g1', 17, 157)
    head(13, 218, '2', 'Gruplara göre yarı ömür', 133)
    P.img('g2', 13, 227)
    head(152, 218, '3', 'Etkenler (regresyon)', 132)
    P.img('g3', 159, 227)
    head(13, 284, '4', 'Dikkat çeken oyunlar', 271)
    P.t(70, 284.3, '— ' + TXT['cases'], 10.5, MUT, family=SERIF, style='italic')
    P.img('g4', 17, 293)
    P.t(280, 346.5, TXT['caus'], 8.8, MUT, ha='right', style='italic')
    P.line(13, 353, 284, 353, RULE, .8)
    P.t(13, 357, 'Kısaca', 15, INK, family=SERIF, fontweight='bold')
    P.t(13, 366, 'Hikâye odaklı oyunlar', 11, INK, family=SERIF, style='italic')
    P.t(13, 371.5, 'yaklaşık iki kat hızlı', 11, INK, family=SERIF, style='italic')
    P.t(13, 377, 'yarılanıyor.', 11, INK, family=SERIF, style='italic')
    for i, (big, lab, col) in enumerate([(f'~{WK["Hikaye"]} hafta', ('hikâye odaklı oyunların', 'medyan yarı ömrü'), H),
                                         (f'~{WK["Cok"]} hafta', ('çok oyunculu oyunların', 'medyan yarı ömrü'), C),
                                         (f'%{Y24[0]}–{Y24[1]}', ('zirvedeki oyuncuların', '2 yıl sonra kalan kısmı'), INK)]):
        x = 70 + i * 72
        P.line(x - 4, 357, x - 4, 388, '#BBBBBB', .6)
        P.t(x, 356, big, 30, col, family=SERIF, fontweight='bold')
        P.t(x, 374, lab[0], 9.5, MUT); P.t(x, 378.5, lab[1], 9.5, MUT)
    # alt bilgi
    P.line(13, 397, 284, 397, RULE, .8)
    for x, head_, lines in [(13, 'Sınırlılıklar', TXT['lim']), (113, 'Veri ve yöntem', TXT['src']), (203, 'Yapay zekâ beyanı', TXT['ai'])]:
        P.t(x, 399.5, head_, 10, INK, fontweight='bold')
        for j, s in enumerate(lines): P.t(x, 404.5 + j * 4.2, s, 8.8, MUT)
    P.save('tasarim_B_akademik')


# ============================ C · İNFOGRAFİK (büyük sayılar) ============================
def infografik():
    NAVY, INK, CREAM = '#1C1B33', '#1C1B33', '#FFF9EC'
    P = Poster(CREAM); DISP = 'Anton'
    P.rect(0, 0, W, 46, AMB)
    P.t(13, 7, 'ESOGÜ GİBTEK · ISLP 2026–2027', 10, NAVY, fontweight='bold')
    P.t(12, 11, 'BİR OYUNUN YARI ÖMRÜ', 50, NAVY, family=DISP)
    P.t(13, 37.5, TXT['q'], 15.5, NAVY, fontweight='semibold')
    # kahraman sayılar
    hero = [(f'{WK["Hikaye"]} HAFTA', 'hikâye odaklı oyunların\nmedyan yarı ömrü', H),
            (f'{WK["Cok"]} HAFTA', 'çok oyunculu oyunların\nmedyan yarı ömrü', C),
            (f'%{Y24[0]}–{Y24[1]}', 'zirvedeki oyuncuların\n2 yıl sonra kalan kısmı', NAVY)]
    for i, (big, lab, col) in enumerate(hero):
        x = 13 + i * 91
        P.rect(x, 52, 89, 34, col)
        P.t(x + 5, 54, big, 38, 'white', family=DISP)
        P.t(x + 5, 75.5, lab, 9.8, 'white', fontweight='medium', linespacing=1.15)
    # Ne yaptık şeridi + S2 (şema)
    P.rect(13, 92, 175, 50, 'white', ec='#E9DFC9', lw=1)
    P.t(18, 96, 'NE YAPTIK?', 15, NAVY, family=DISP)
    for i, (k, v) in enumerate(TXT['did']):
        P.rect(18, 105.5 + i * 9, 3, 5, AMB)
        P.t(24, 105.4 + i * 9, v, 10.4, INK)
    P.rect(194, 92, 90, 50, 'white', ec='#E9DFC9', lw=1)
    P.img('sema', 196, 101.5)
    P.t(199, 94.5, 'YARI ÖMÜR = ZİRVEDEN YARIYA', 11, NAVY, family=DISP)

    def qhead(y, q, title, answer, col):
        P.rect(13, y, 18, 9, col)
        P.t(22, y + 4.6, q, 15, 'white', family=DISP, ha='center', va='center')
        P.t(34, y + 4.8, title.upper(), 14, NAVY, family=DISP, va='center')
        return P.t(34 + 0, y + 4.8, '', 1)

    def qrow(y, q, title, answer, col, x=13, w=271):
        P.rect(x, y, 16, 8.5, col)
        P.t(x + 8, y + 4.4, q, 14, 'white', family=DISP, ha='center', va='center')
        a = P.t(x + 19, y + 4.6, title.replace('i', 'İ').upper(), 13.5, NAVY, family=DISP, va='center')
        P.t(x + 19 + P.width(a) + 3, y + 4.6, answer, 10.5, INK, va='center', fontweight='medium')

    A = {q: (h_, a_) for q, h_, a_ in TXT['ans']}
    qrow(148, 'S1', A['S1'][0], A['S1'][1], NAVY)
    P.img('g1', 17, 159)
    qrow(222, 'S3', A['S3'][0], f'hikâye ~{WK["Hikaye"]}, çok oyunculu ~{WK["Cok"]} hafta', H, 13, 137)
    P.img('g2', 17, 233)
    qrow(222, 'S4', A['S4'][0], 'anlamlı etken yok', '#8E88A6', 157, 127)
    P.img('g3', 161, 233)
    qrow(291, '!', 'Eğriyi ne büküyor?', TXT['cases'], PINK := '#E8457B')
    P.img('g4', 17, 302)
    P.t(280, 355.5, TXT['caus'], 8.8, '#6A6680', ha='right')
    # S2 + sonuç şeridi
    P.rect(13, 362, 271, 24, NAVY)
    P.t(19, 365.5, 'S2  TEK SAYI YETER Mİ?', 13, AMB, family=DISP)
    P.t(19, 374.5, f'Çoğu oyunda evet (medyan R² = {tr(st["med_R2"], 2)}).', 10.8, 'white', fontweight='medium')
    P.t(19, 379.5, f'Sabit bir “taban” eklenince {tr(st["med_R2b"], 2)}.', 10.8, 'white', fontweight='medium')
    P.t(150, 365.5, 'SONUÇ', 13, AMB, family=DISP)
    P.t(150, 374.5, 'Oyunlar ilk ayda yarılanıyor; hikâye oyunları', 10.8, 'white', fontweight='medium')
    P.t(150, 379.5, f'daha hızlı (p = {tr(st["p"], 3)}). Fiyat ve F2P etkisiz.', 10.8, 'white', fontweight='medium')
    for x, head_, lines in [(13, 'SINIRLILIKLAR', TXT['lim']), (113, 'VERİ VE YÖNTEM', TXT['src']), (203, 'YAPAY ZEKÂ BEYANI', TXT['ai'])]:
        P.t(x, 392, head_, 11, NAVY, family=DISP)
        for j, s in enumerate(lines): P.t(x, 398.5 + j * 4.4, s, 9, '#3A3850')
    P.save('tasarim_C_infografik')


if __name__ == '__main__':
    arcade(); akademik(); infografik()
