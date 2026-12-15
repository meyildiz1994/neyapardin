# "Ne yapardın?" Türkçe Shorts kanalı: nasıl üretilir

Türkçe, Shorts odaklı ikinci kanal (Final Inventory'den ayrı). Format: bir hayatta kalma / "sen olsan ne yapardın?" sorusu, kısa bir bekletme, büyük kırmızı **CEVAP** damgası, açıklama, sonda yorum çağrısı. 35-45 sn, 1080x1920.

## Yeni üretim yolu: Toon Studio (Emre, 7 Ara 2026)
Emre 7 Ara'da videoların Beta Version Toon Studio ile (Claude Code + Blender, çizgi karakterler 3D sette) yapılmasını istedi. Kit `toon/` klasöründe, talimatlar `toon/skill/SKILL.md`. Kısa film gibi kurgu ve sürekli kanca (11 Ara: sakin/uzun sahne şartı kalktı), kararma yok, kare taraması ve "ElevenLabs yalnız ses" kuralları orada da geçerli.

**Takvim (Emre, 11 Ara gece):** ana iş haftada 1 uzun tam animasyon video (Cumartesi 13:00), @halahayattasin tarzı: 2. tekil şahıs, saat saat ilerleyen hayatta kalma hikâyesi, araya "Sen ne yapardın?" durakları. Short'lar haftada 2 (Salı + Perşembe 18:00).
**Uzun video (toon, yatay):** örnek `toon/uzun/2026-12-19-deprem/`. Senaryo bölümlere ayrılır (b00..), her bölüm ayrı ElevenLabs sesi; `satirlar.txt` satır başlangıçları, `story.py` her satıra bir çekim kurar. Render `TOON_ASPECT=h` (1920x1080) ve `-Step 2` (kareler ikişerli, süre yarıya; compose aradaki kareyi tutar, kare asla atlanmaz). PC'de `YAP.ps1` (urls.txt'deki sesleri indirir, birleştirir, render, miks, tarama). ~7 dk video ≈ 7-8 saat render.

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

## Görseller
Wikimedia Commons (kamu malı / CC). Bulut IP'sinden yavaş: istekler arasında ~25-45 sn bekle, orijinal değil `.../thumb/.../1280px-...` adresini iste, User-Agent'a iletişim URL'si koy. Openverse API bulut ortamından kapalı.

## Deneme Short'ları (4 Ara 2026)
`deneme-shorts/`: 01 asansör (38 sn), 02 suya düşen araba (40 sn), 03 deprem (43 sn). Henüz yüklenmedi; yeni kanal açılınca Metricool ile (ücretsiz plan ikinci kanalı kabul ediyor mu, kontrol edilecek).
