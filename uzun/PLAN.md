# Haftalık uzun video: plan (4 Ara 2026)

Emre: "Shorts'u haftada 1 uzun video ile destekleyelim."

## Format: "Haftanın 5 sorusu"
Her cumartesi, o hafta yayınlanan 5 Short'un yatay (1920x1080) derlemesi, her birine Short'ta sığmayan bir "derin" kısım eklenerek. Hedef süre 6-9 dk (u01 önizlemesi: 5,6 dk; derin kısımlar uzatılarak 8 dk üstüne çıkılabilir, YouTube ara reklamı 8 dk üstünde açılıyor).

| Bölüm | Süre | İçerik |
|---|---|---|
| Giriş | ~15 sn | İlk cümle şok durum/rakam ("3 saniyen var"), sonra oyun kuralı: "Her durumda cevaptan önce sen karar ver, puanını tut." Arka plan ilk kareden hareketli. |
| Soru 1-5 | ~1:20 her biri | Bölüm kartı ("SORU 2" + konu), Short'un soru-cevap kısmı (kendi sesi, CEVAP damgası), sonra derin kısım: yanlış inanış nereden çıktı, gerçek bir olay, adım adım ne yapılır (numaralı liste), köşede kaynak. |
| Kapanış | ~10 sn + 20 sn bitiş ekranı | Tek çağrı: "Beşte kaç? Yorumlara yaz." Son 20 sn YouTube bitiş ekranı için boş (bir sonraki uzun video + abone ol öğeleri). |

Neden bu format:
- Shorts'tan gelen izleyici uzun videoda aynı soruları tanır, ama yeni bilgi alır (aynı içeriği tekrar satmıyoruz).
- "Puanını tut" izleyiciyi sona kadar tutar, sayaç ya da efekt gerekmeden (Final Inventory dersi 7).
- Yorum çağrısı tek ve ölçülebilir: "5'te kaç?".
- Short'un sesi yeniden kullanılır; ElevenLabs'e yalnızca yeni anlatım gider (u01 için ~2.100 kredi).
- Bölüm başlıkları (YouTube chapters) otomatik çıkar, açıklamaya yapıştırılır.

Ara sıra ikinci tür: bir Short açıkça tuttuysa (Final Inventory dersi 5), o hafta derlemenin yerine o konuya tek konuluk derin video ("Depremde ilk 60 saniye") yapılabilir. Aynı araç, tek bölümle.

## Haftalık takvim

| Gün | Ne | Nereden |
|---|---|---|
| Pzt-Cum | 1 Short/gün, hep aynı saatte | Metricool |
| Cumartesi | Uzun video (o haftanın 5 sorusu) | YouTube Studio'da zamanlanmış yükleme |
| Pazar | Yayın yok. Haftalık kontrol: hangi Short tuttu, gelecek haftanın 5 konusu seçilir | YouTube Studio analiz |

Saat: ilk 2 hafta Shorts 19:00, uzun video cumartesi 13:00 (Türkiye saati); sonra Metricool'un "en iyi saat" önerisine göre sabitlenir, ama her hafta aynı saat (Final Inventory dersi 4).

**Metricool ücretsiz plan: ayda en fazla 20 yayın** (yalnızca yayınlananlar sayılır, sayaç her ayın 1'inde sıfırlanır; [Metricool yardım](https://help.metricool.com/en/main-differences-between-free-and-paid-plans-bl0v9)).
- 5 Short/hafta ayda ~22 yayın eder; 20'yi aşan 1-2 Short YouTube Studio'nun kendi zamanlayıcısıyla zamanlanır.
- Uzun video her zaman YouTube Studio'dan yüklenir: "Test et ve karşılaştır" (thumbnail A/B), bitiş ekranı ve bölümler orada ayarlanıyor. Metricool limitinden yemez.
- Günde 1 Short'tan fazlasına çıkılırsa limit hesaplanmadan çıkılmaz.

Shorts'tan uzun videoya köprü: uzun video yayınlanınca o haftanın 5 Short'unda "İlgili video" alanına uzun video bağlanır. Gelecek haftanın Short'larına da bir önceki uzun video bağlanır.

## ElevenLabs bütçesi (Starter, ayda 40.000 kredi)

| Kalem | Adet/ay | Kredi |
|---|---|---|
| Short (~520) | ~22 | ~11.500 |
| Uzun video yeni anlatım (~2.000-3.000) | ~4,3 | ~11.000 |
| Toplam | | ~22.500 |

Geriye ~17.500 kredi kalır: tekrar çekimler ve gerekirse Veo klipleri (klip başı ~2.400) için.

## Haftalık üretim akışı
1. Pazar: 5 konu seçilir (KONULAR.md), Short JSON'ları yazılır.
2. Pzt-Per: Short'lar üretilir, Metricool'a zamanlanır.
3. Perşembe: uzun video JSON'u yazılır (Short'lar zaten hazır; yalnızca `giris`, her bölümün `derin` kısmı ve `kapanis`). Bilgiler resmi kaynaktan (AFAD, Sağlık Bakanlığı, Kızılay, NPS...), kaynak bölümün `kaynak` alanına.
4. Cuma: `--metin` çıktısı ElevenLabs'te tek seferde üretilir, `split.py` ile bölünür, render edilir (bulutta 8 dk video ~15 dk sürer).
5. Cuma: 3 thumbnail varyantı (ChatGPT), 2'si "Test et ve karşılaştır"a. YouTube Studio'da cumartesiye zamanlanır.

Komutlar ve JSON alanları: [NASIL.md](../NASIL.md) "Uzun video" bölümü.

## Thumbnail (uzun video, 16:9)
Kural Shorts'takiyle aynı: ChatGPT'de 3 varyant, dürüst kanca, 2'si "Test et ve karşılaştır"a. Uzun video için hazır istemler: [u01_YUKLEME.md](u01_YUKLEME.md).
