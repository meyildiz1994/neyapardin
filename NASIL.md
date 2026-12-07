# "Ne yapardın?" Türkçe Shorts kanalı: nasıl üretilir

Türkçe, Shorts odaklı ikinci kanal (Final Inventory'den ayrı). Format: bir hayatta kalma / "sen olsan ne yapardın?" sorusu, kısa bir bekletme, büyük kırmızı **CEVAP** damgası, açıklama, sonda yorum çağrısı. 35-45 sn, 1080x1920.

## Kararlar (Emre, 4 Ara 2026)
- Konu yönü: "Ne yapardın / hayatta kalma" Shorts (vidIQ araştırması: "Meğer Böyleymiş Kanka" 12 Kas'ta açıldı, 22 Short'ta 2,38M izlenme, 1.160 abone; çoğu tek bir 990B'lik Short'tan).
- **Ekranda geri sayım sayacı YOK** ("cevaba diye saniye saymak mantıksız"). `ny_short.py` varsayılanı sayaçsız; tik sesleri de kapalı.
- **Ses ElevenLabs'ten.** Piper yalnızca acil yedek. Emre ses ve tempoyu beğendi.
- Kancalar sert ve merak uyandırıcı olabilir ama video vaadi mutlaka karşılasın; bilgiler doğru olsun (deprem için AFAD "çök-kapan-tutun" gibi resmi kaynak).

## Ses ayarları (ElevenLabs)
- Ses: **Doga - Upbeat and Rich**, voice_id `IuRRIAcbQK5AQk1XevPj`
- Model: `eleven_multilingual_v2`, generations_count 1
- Hesap: Starter plan, ayda 40.000 kredi; bir Short ~470-550 kredi.
- Metin: beat'ler arasına boş satır koy. Sayıları yazıyla yaz ("bin sekiz yüz elli dörtte", "yüz on ikiyi"); kısaltmaları okunduğu gibi yaz ("Afad'ın"). Ekranda doğru yazım için JSON'da `cap` alanını kullan.
- `creative_get_flow_run_status` yanıtındaki `words` listesi kelime zamanlarını verir. Her beat'in ilk kelimesinin `start` değerini al.
- Ses dosyası `elevenlabsusercontent.com` adresinden iner; bulut ortamının ağ izinlerinde bu adres olmalı.

## Üretim adımları
1. `deneme-shorts/01_asansor.json` örneğine göre bir JSON yaz: `id`, `case` (üst etiket, ör. "NE YAPARDIN? #4"), `reveal` (CEVAP damgasının çıktığı beat sırası), `beats`.
   Beat alanları: `say` (okunan metin), `show` (ekrandaki büyük yazı), `red` (kırmızı yapılacak parça), `cap` (alt yazı, `say`'den farklıysa), `big: true` (damga), `end: true` (son "YORUMLARA YAZ" beat'i), `img` (arka plan fotoğrafı; bir sonraki `img`'e kadar sürer).
2. ElevenLabs'te tüm metni tek seferde üret (beat'ler boş satırla ayrık), mp3'ü indir.
3. Sesi beat'lere böl: `python3 araclar/split.py ses.mp3 /mutlak/workdir <beat başlangıçları...>`
4. Render (JSON'daki `img` yolları çalışılan klasöre göredir, o yüzden JSON'un klasöründen çalıştır):
   `cd deneme-shorts && python3 ../araclar/ny_short.py 01_asansor.json /mutlak/workdir YOK /mutlak/cikti.mp4`
   Workdir'de `vNN.wav` dosyaları varsa Piper atlanır (3. argüman kullanılmaz). Workdir **mutlak yol** olmalı.
   Gerekenler: `pip install playwright==1.63.0 soundfile numpy`, ffmpeg, Chromium (`/opt/pw-browsers/...`). Yazı tipleri `fonts/` içinde.
5. Yükleme metni ve görsel kaynakları için `deneme-shorts/YUKLEME.md` örneğine bak. CC BY / BY-SA görsellerin kaynağı açıklamaya yazılmalı.

## Uzun video (haftada 1, yatay 1920x1080)
Plan, takvim ve bütçe: [uzun/PLAN.md](uzun/PLAN.md). Kısaca: Pzt-Cum 5 Short, cumartesi o 5 sorunun derlemesi + her birine "derin" kısım (yanlış nereden çıktı, gerçek olay, adım adım liste, kaynak). Short'un kendi sesi yeniden kullanılır; ElevenLabs'e yalnızca yeni anlatım gider. Uzun video YouTube Studio'dan zamanlanır (Metricool ücretsiz plan ayda 20 yayın).

Araç: `araclar/ny_uzun.py`. Örnek: `uzun/u01_ilk5.json`.
- JSON: `giris` (beat listesi), `bolumler` (her biri `ad`, `kaynak`, `short` + `short_ses` ya da Short yoksa `beats` + `reveal`, ve `derin`), `kapanis`. Beat alanları ny_short.py ile aynı; ek olarak `adimlar` (numaralı liste, madde başı ~1,8 sn ekranda kalır) ve `sure` (sessiz beat).
- Short'un sondaki "Yorumlara yaz" beat'i uzun videoda atlanır; tek çağrı kapanışta ("5'te kaç? Yorumlara yaz").
- Bölüm kartları ("SORU 2"), üst etiket, köşede kaynak ve son 20 sn bitiş ekranı boşluğu otomatik.
- **Kararma/titreme koruması (Emre, 6 Ara):** fotoğraf parlaklığı görselin ortalamasına göre düz zeminle eşitlenir (JSON'da `foto_hedef`, varsayılan 37), parçacık/salınım/yazı beliriş animasyonu yok, beat geçişleri 8 karelik yumuşak geçişle. Render sonunda kare taraması zorunlu: anlık kararma/parlama ya da sert parlaklık sıçraması varsa çıktı `.BOZUK.mp4` olur, yayınlanmaz.

Üretim (JSON'un klasöründen, workdir mutlak yol):
1. `python3 ../araclar/ny_uzun.py u01_ilk5.json /mutlak/wd --metin > metin.txt` yeni anlatımı ve kredi tahminini verir. Metni ElevenLabs'te tek seferde üret (Doga, multilingual v2).
2. `python3 ../araclar/ny_uzun.py u01_ilk5.json /mutlak/wd /mutlak/ses.mp3 --metin` sesi sessizliklere ve metin uzunluklarına göre `wd/yeni/` içine otomatik böler (ya da kelime zamanların varsa `split.py` ile elle).
3. `python3 ../araclar/ny_uzun.py u01_ilk5.json /mutlak/wd /mutlak/u01.mp4` render eder ve `u01.bolumler.txt` (YouTube bölümleri) yazar. Short sesleri Short JSON'undaki `baslar` listesiyle bölünür. **Yeni bir Short üretirken split.py'ye verdiğin başlangıçları o Short'un JSON'una `"baslar": [...]` olarak yaz** (ny_short.py bu alanı yok sayar); yoksa sessizliklerden tahmin edilir ve yanılabilir.
   - `--onizleme`: yeni ses yoksa o beat'leri sessiz, tahmini süreyle çizer (kredi harcamadan görüntü kontrolü). `--bolum 2`: yalnızca giriş + 2. bölüm. `--is 4`: paralel tarayıcı.
4. Yükleme metni ve thumbnail istemleri: `uzun/u01_YUKLEME.md` örneği.

## Görseller
Wikimedia Commons (kamu malı / CC). Bulut IP'sinden yavaş: istekler arasında ~25-45 sn bekle, orijinal değil `.../thumb/.../1280px-...` adresini iste, User-Agent'a iletişim URL'si koy. Openverse API bulut ortamından kapalı.

## Deneme Short'ları (4 Ara 2026)
`deneme-shorts/`: 01 asansör (38 sn), 02 suya düşen araba (40 sn), 03 deprem (43 sn). Henüz yüklenmedi; yeni kanal açılınca Metricool ile (ücretsiz plan ikinci kanalı kabul ediyor mu, kontrol edilecek).
