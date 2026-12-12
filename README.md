# Bir Oyunun Yarı Ömrü

**Oyuncular yeni çıkan bir oyunu ne kadar hızlı bırakıyor?**

ESOGÜ GİBTEK İstatistik Poster Projesi (ISLP 2026–2027 Uluslararası İstatistik Okuryazarlığı Poster Yarışması) için hazırlanan posterin verisi, analiz kodu ve grafikleri.

![Poster önizleme](poster/onizleme.png)

## Araştırma soruları

1. Çıkıştan sonra aktif oyuncu sayısı zaman içinde nasıl azalıyor?
2. Bu azalma her oyun için tek bir sayıyla (yarı ömür: oyuncu sayısının zirveden yarıya inme süresi) özetlenebilir mi?
3. Hikâye odaklı tek oyunculu oyunlar ile çok oyunculu / live-service oyunların yarı ömürleri farklı mı?
4. Ücretsiz olmak (F2P), fiyat ve zirve oyuncu sayısı yarı ömrü etkiliyor mu?

## Bulgular

| Soru | Cevap |
|---|---|
| S1 | İlk ayda oyuncuların yaklaşık yarısı ya da fazlası gidiyor, sonra eğri düzleşiyor. 24. ayda zirvenin %7–10'u kalıyor. |
| S2 | Tek üstel model çoğu oyunda yeterli (medyan R² = 0,83). Sabit bir “taban” eklenince (N(t) = a·e^(−λt) + b) medyan R² = 0,97. |
| S3 | Evet. Medyan yarı ömür: hikâye odaklı ~3 hafta (0,7 ay), çok oyunculu ~6 hafta (1,3 ay). Mann–Whitney U = 86, p = 0,017, r = 0,47. |
| S4 | Fiyat, ücretsiz olmak ve zirve büyüklüğü için anlamlı etki yok (log(yarı ömür) regresyonu n = 31; sağlamlık: λ regresyonu n = 36). |

Dikkat çeken oyunlarda eğrideki sıçramalar bilinen olaylarla aynı aya denk geliyor: The Witcher 3 ve Lies of P'de DLC, Naraka'da ücretsize geçiş, Cyberpunk 2077'de 1.6 yaması ve Edgerunners. Bu eşleşmeler betimseldir, nedensellik test edilmedi.

## Veri

- **Kaynak:** [SteamCharts](https://steamcharts.com), oyun başına aylık ortalama eş zamanlı oyuncu sayısı (Kasım 2026'ya kadar, 11.12.2026'da indirildi).
- **Örneklem (ölçüt bazlı, rastgele değil):** Steam çıkışı 2015–2024, çıkıştan sonraki ilk 6 aydaki zirve ≥ 10.000 aylık ortalama oyuncu, zirveden sonra ≥ 24 ay veri. Erken erişimle çıkanlar, başka platformdan 1 yıldan geç gelen PC portları ve kapanan oyunlar hariç. 68 adaydan 36 oyun: 18 hikâye odaklı, 18 çok oyunculu (7 ücretsiz).
- **Fiyat:** Steam çıkış fiyatı (USD), elle girildi.

| Dosya | İçerik |
|---|---|
| `veri/meta.csv` | Tüm adaylar: oyun, grup, ücretsiz mi, fiyat, çıkış ayı, çıkış türü |
| `veri/screening.csv` | Seçim ölçütleri ve hangi oyunun örnekleme girdiği |
| `veri/aylik_seri_ham.csv` | Tüm adayların aylık ortalama ve zirve oyuncu serileri |
| `veri/oyunlar_ozet.csv` | Örneklemdeki 36 oyun: yarı ömür, λ, R², taban, 24. aydaki oran |
| `veri/oyunlar_normallestirilmis.csv` | Zirveye bölünmüş seriler (t = 0…24) |
| `veri/ham/raw_series.json` | SteamCharts tablolarının ayrıştırılmış ham hâli |

## Yöntem

1. Her oyunun serisi çıkıştan sonraki ilk 6 ayın zirvesine bölündü; zaman ekseni “zirveden sonraki ay” olarak hizalandı (t = 0…24).
2. N(t) = N₀·e^(−λt) doğrusal olmayan en küçük kareler ile oturtuldu; t½ = ln 2 / λ. λ ≤ 0 ise oyun “24 ayda yarıya inmedi” sayıldı.
3. Grup karşılaştırması: Mann–Whitney U, etki büyüklüğü rank-biserial r.
4. Regresyon: log(t½) ~ grup + ücretsiz + fiyat + log(zirve), EKK, HC3 sağlam standart hatalar.

## Çalıştırma

Depo kökünden:

```bash
pip install -r requirements.txt
python kod/parse.py --indir   # SteamCharts sayfalarını indirir (veri hazırsa bu adım atlanabilir)
python kod/screen.py          # seçim ölçütleri → veri/screening.csv
python kod/analysis.py        # modeller ve testler → veri/*.csv, cikti/stats.json
python kod/charts.py          # grafikler → grafikler/
python kod/poster.py          # A3 poster → poster/oyun_yari_omru_poster_A3.pdf
python kod/tasarimlar.py      # 3 alternatif tasarım → poster/alternatif/
```

`veri/ham/raw_series.json` depoda olduğu için `parse.py` adımı atlanırsa analiz aynı veriyle birebir tekrarlanır. SteamCharts'tan yeniden indirmek, sonraki aylar eklendiği için seriyi uzatır.

## Sınırlılıklar

- Yalnızca Steam/PC verisi; konsol oyuncuları yok. Sadece aylık veri var, 1 aydan kısa yarı ömürler kaba ölçülüyor.
- Seçim yanlılığı: yalnızca popüler oyunlar. Ölçütler adaylar görüldükten sonra belirlendi. Ücretsiz oyun sayısı az.
- Güncellemeler, indirimler ve ücretsize geçişler eğride sıçrama yaratıyor; tek üstel modelde 7 oyunda uyum kötü (R² < 0,5).
- Yarıya inmeyen 5 oyun log(yarı ömür) regresyonuna girmedi; bu yüzden λ ile sağlamlık analizi de yapıldı.

## Yapay zekâ beyanı

Claude (Anthropic), veri çekme ve analiz kodunun yazımında ve poster tasarımında destek amaçlı kullanıldı. İstem: ekibin araştırma soruları ve analiz planı + “posteri hazırla”.
