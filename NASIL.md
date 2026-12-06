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

## Animasyonlu sürüm: Remotion + Three.js + gerçekçi klipler (4 Ara 2026)
`ny_short.py` aynen duruyor ve çalışıyor. Yeni Short'lar için `araclar/ny_remotion.py` aynı JSON'u ve aynı `vNN.wav` parçalarını kullanır; format kuralları aynı (üst etiket, kırmızı vurgu, CEVAP damgası, alt yazı, sayaç YOK, sonda "YORUMLARA YAZ").
- **Remotion** (`animasyon/`): videoyu kare kare React ile çizer; beat'leri, geçişleri ve kinetik yazıyı yönetir, klipleri beat zamanlarına göre keser ve birleştirir.
- **Three.js** (`animasyon/src/Scene3D.tsx`): derinlikli, hafif atmosfer parçacıkları (alan derinliği bulanıklığıyla) ve hacimsel ışık huzmeleri. Üstüne film greni ve renk düzeltmesi. Bilerek sade (önceki kanal dersi: sayaç ve gösterişli efekt tutmadı). CEVAP anı kıvılcımları varsayılan kapalı, JSON'da `"patlama": true` ile açılır.
- **Kararma/titreme yasak (Emre, 6 Ara):** `ny_remotion.py` arka planı (klip ve fotoğraflar) önce ffmpeg ile tek parça videoya dizer; gren, parçacık, sarsıntı, kelime animasyonu varsayılan kapalı. Render sonunda her kare taranır, anlık kararma/parlama varsa çıktı `.BOZUK.mp4` diye ayrılır ve yayınlanmaz.
- **İlk kare kuralı:** ilk beat'in sorusu ilk karede tam görünür, arka plan ilk kareden hareketli. İlk beat'e mümkünse olay/insan gösteren bir `clip` koy; ilk cümle rakam ya da şok durum olsun.
- **Gerçekçi klipler (Gemini / Veo)**: beat'e `clip_prompt` yaz (İngilizce, sahneyi tarif et), `araclar/gemini_klip.py` dikey 9:16 Veo klibi üretip `klip/` altına kaydeder ve beat'e `clip` alanını yazar. Gerçekçilik/yazısızlık talimatı betik tarafından eklenir. Gemini API bulut ortamından kapalı: Mac'te `GEMINI_API_KEY` ile çalıştır. Alternatif: ElevenLabs'te Veo 3.1 Lite (klip başı ~2.400 kredi; Veo 3.1 Fast ~7.300).
- Klip segmentten kısaysa en fazla %50 ağır çekime alınır, yine yetmezse döner. `clip` ve `img` bir sonraki `clip`/`img`'e kadar sürer, aralarında yumuşak geçiş var.
- Yeni JSON alanları (ny_short.py yok sayar): üst düzey `fx` = `toz` (varsayılan) | `yagmur` | `kar` | `kabarcik` (su altı) | `kul` (yangın) | `yok`; beat'te `clip`, `clip_prompt`, `fx`.

Kurulum (bir kez): `cd animasyon && npm ci` (Node 18+; Remotion kendi Chromium'unu indirir). Bireysel kullanımda Remotion ücretsiz.

Üretim:
1. JSON + ses + `split.py` adımları yukarıdaki gibi.
2. (İsteğe bağlı) `cd deneme-shorts && python3 ../araclar/gemini_klip.py 04_x.json`
3. `cd deneme-shorts && python3 ../araclar/ny_remotion.py 04_x.json /mutlak/workdir /mutlak/cikti.mp4`
   - Mac'te varsayılan `--gl angle`; GPU'suz bulut sunucusunda `--gl swangle`.
   - Önizleme: `--kare 60,400` yalnızca o karelerin PNG'sini çıkarır.
   - Tasarımı canlı izlemek için: `cd animasyon && npx remotion studio` (önce bir render çalıştırıp `workdir/props.json`'u Studio'da props olarak yapıştır).

## Görseller
Wikimedia Commons (kamu malı / CC). Bulut IP'sinden yavaş: istekler arasında ~25-45 sn bekle, orijinal değil `.../thumb/.../1280px-...` adresini iste, User-Agent'a iletişim URL'si koy. Openverse API bulut ortamından kapalı.

## Deneme Short'ları (4 Ara 2026)
`deneme-shorts/`: 01 asansör (38 sn), 02 suya düşen araba (40 sn), 03 deprem (43 sn). Henüz yüklenmedi; yeni kanal açılınca Metricool ile (ücretsiz plan ikinci kanalı kabul ediyor mu, kontrol edilecek).
