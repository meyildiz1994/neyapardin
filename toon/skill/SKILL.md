---
name: ne-yapardin-toon
description: "Ne Yapardın?" kanalı için Beta Version Toon Studio kitiyle (Claude Code + Blender) 9:16 Türkçe çizgi-film Short üretir; fikirden final.mp4, kare taraması, kapak ve 18:00 zamanlamaya kadar. Toon/çizgi Short, "Toon Studio ile yap" denince kullan.
---

# Ne Yapardın? Toon Studio

Açık kaynak Beta Version Toon Studio kitinin (MIT, github.com/BetaVersionHQ/beta-version-toon-studio) kanala uyarlanmış hali.
Kit `meyildiz1994/neyapardin` reposunda `toon/` klasöründe. Her video için iki küçük dosya yazılır: `sets.py` (dünya) ve `story.py` (çekimler); kit render eder, altyazı koyar, sesi karıştırır.
Önce `toon/pipeline/toon/API.md` ve `toon/pipeline/toon/template/` dosyalarını bir kez oku, sonra onlardan yaz. Motor dosyalarını yalnızca bir şey bozulursa aç.

## Değişmez kanal kuralları (Emre)
- ElevenLabs YALNIZCA ses içindir. ElevenLabs'ten asla video veya görsel üretme.
- İzlenme süresi önce gelir (Emre, 11 Ara): sahnelerin sakin ve uzun olması gerekmez; seyirciyi tutan, sürekli kanca taşıyan hızlı kurgu serbest (sık kesme, 2-4 sn'lik çekimler, güçlü kamera hareketleri). Geçişler `cut` veya `dissolve`; `flash`, `blast`, `iris` gibi parlama/kararma yapan geçişler YOK.
- Teknik bozukluk yasak: siyaha/siyahtan geçiş, kararma, kare atlaması, tek karelik araya giren görüntü, gren YOK (bitiş kartı kitte kapatıldı, geri açma).
- Gürültü = gren: final render en az `-Samples 16` (tercihen 32). `-Samples 4` yalnız önizleme içindir, asla yayına gitmez.
- Her final videoyu zamanlamadan önce `kare_tarama.py` ile tara (`toon_run.py` / `toon_render_all.ps1` bunu kendisi yapar; şüpheli kare varsa çıktı `.BOZUK.mp4` olur ve o video yüklenmez, sorun kaynağında düzeltilir).
- Yayındaki videolara Emre sormadan dokunma. Yeni videolar onay sormadan hazırlanıp zamanlanır.
- Emre dosya indirip yüklemez: ses ve diğer dosyaları Claude kendisi alır (Emre'nin tarayıcısında indir, `C:\Users\Emre Yıldız\Downloads` klasöründen al).
- Kanal: Ne Yapardın? @neyapardin.official (UCg1HIjOllVWq3YmLszRUXtA). Emre'nin kişisel kanalına asla dokunma.

## Format: kısa film (Emre, 11 Ara)
35-45 sn, 1080x1920, 30 fps. Her video karakterli küçük bir film: adı olan bir kahraman, belli bir mekân, giderek artan tehlike.
1. **Soğuk açılış (0-2 sn):** olayın ortasından gir (kaynar su dökülüyor, araba suya gömülüyor). İlk cümle şok ya da rakam; ekranda büyük soru.
2. **Gerilim (2-12 sn):** kahraman yanlış şeyi yapmak üzere; yan karakterler yaygın yanlışı bağırır. Her 2-4 sn'de yeni çekim ya da yeni bilgi.
3. **Durdur ve sor:** "Sen olsan ne yapardın?" kısa sessizlik (sayaç yok).
4. **Açık döngüler:** cevaba giderken merak tut ("ama asıl hata ikinci adımda", "çoğu kişi üçüncüyü bilmiyor").
5. **Cevap ve sonuç:** kırmızı CEVAP levhası; doğru adımlar kahramana uygulatılarak gösterilir, kahraman kurtulur (cevap mutlaka verilir, bilgi resmi kaynaklara uygun, kanca dürüst).
6. **Kapanış:** "Sen ne yapardın? Yorumlara yaz" (tek çağrı).

## İş akışı
1. **Senaryo.** Emre senaryo verdiyse kelimesi kelimesine kullan; fikir verdiyse yukarıdaki formatta yaz: saniyede ~2,5 kelime, her satıra bir cümle, sade konuşma Türkçesi. Sayıları ve kısaltmaları okunduğu gibi yaz ("bin dokuz yüz doksan dokuz", "Afad"). `toon/reels/<tarih>-<slug>/script.txt` olarak kaydet.
2. **Klasör.** `toon/pipeline/toon/template/` klasörünü `toon/reels/<tarih>-<slug>/` olarak kopyala.
3. **Ses (ElevenLabs, yalnız ses).** Doga - Upbeat and Rich, voice_id `IuRRIAcbQK5AQk1XevPj`, model `eleven_multilingual_v2`, generations_count 1. Tüm metni tek seferde üret.
   - Kelime zamanları: `creative_get_flow_run_status` yanıtındaki `words` listesini `el_words.json` olarak kaydet, `python el_words.py <reel> el_words.json` çalıştır (whisper gerekmez).
   - Dosya: Emre'nin tarayıcısında ses dosyasını indir, Downloads'tan al, 48 kHz `voice.wav` yap: `ffmpeg -i ses.mp3 -ar 48000 voice.wav`.
   - Yedek: ses kaydı varsa `python toon_words.py <reel>` (Türkçe whisper, `TOON_LANG=tr` varsayılan).
   - Ses henüz yoksa `python toon_fake_words.py <reel> 2.5` ile yer tutucu zamanlarla başla.
4. **Çekim listesi.** `SHOTLIST.md`: her cümle için ne söylendiği ve ne görüldüğü. 2-4 mekân, her mekân birkaç cümle sürsün. Her cümleyi bir karakterin hareketi, bir levha (`plate`), bir sayı veya bir prop ile göster. Soru, CEVAP ve "YORUMLARA YAZ" levhaları `plate()` ile, Anton yazı tipi, büyük ve okunur.
5. **Kurulum.** `sets.py`: hazır setler 60 m arayla (`from toon_sets import *`): street, desert, rooftop, sea, bank, trading, datacenter, factory, store veya `room_set` (ev içi, asansör, mutfak gibi mekânlar için). Gerçek yer ya da tarihî mekân kurma. `story.py`: kelime zamanlarına göre fikir başına bir `shot()`, kamera `dolly`/`wide_push`/`track`/`arc` (yavaş), konuşurken `acting(a, b)`, geçiş `cut` veya `dissolve`. Sonra `python toon_story.py <reel>` çalıştır, işaretlenenleri düzelt.
6. **Bakış.** Birkaç kareyi still olarak al ve temas sayfasına bak: karakterler kadrajda, kamera duvar içinde değil, yazılar okunur. Sorunları düzelt, tekrar al.
7. **Render.**
   - Emre'nin PC'si (Windows, ekran kartı; tercih edilen): `toon\pipeline\toon` içinde `.\toon_render_all.ps1 -Reel <reel> -Name full_v1 -Samples 32` (önizleme: `-Res 50 -Samples 4`).
   - Bulut (Linux, ekran kartı yok, yavaş): `pip install bpy==5.2.5 numpy scipy pillow opencv-python-headless soundfile` ve `apt-get install libegl1 libegl-mesa0 libgl1-mesa-dri`; sonra `python toon_run.py <reel> --name full_v1 --res 50 --samples 16`. `toon_run.py`, Blender uygulaması yerine pip `bpy` modülünü `bl_shim.py` ile kullanır.
   - Bir çekimi düzeltmek için o çekimin karelerini sil ve komutu tekrar çalıştır: yalnız eksik kareler render olur.
8. **Ses miksajı.** `python toon_mix.py <reel> --voice voice.wav --cues cues.csv` (az ve yumuşak efekt, müzik yatağı), sonra videoya ffmpeg ile ekle (`-c:v copy`) → `final.mp4`. İstersen `toon_compose.py ... --logo` ile kanal logosu sağ üstte sabit durur.
9. **Kontrol.** `python kare_tarama.py final.mp4` → "şüpheli: 0" olmalı. Değilse yükleme, sebebi bul ve düzelt.
10. **Kapak ve yayın.** Render karelerinden 3 kapak varyantı (Anton, büyük soru), 2'si YouTube "Test et ve karşılaştır"a. YouTube Studio'dan (önce /channel/UCg1HIjOllVWq3YmLszRUXtA/videos sayfasından girerek) her gün 18:00 İstanbul saatine zamanla. Başlık + açıklama + 3-5 etiket `posting_pack.md`'ye.

Render'ları arka planda çalıştır, yalnız sonuç satırını oku. Cevapları kısa tut, Emre'ye Türkçe yaz.

## Tuzaklar
- `sets.py` değişince dünyayı yeniden kur (`-World` / `--world`), yoksa eski dünya kullanılır.
- Bitmiş kartlar ve kareler yeniden kullanılır. Poz ya da çekim değişince o çekimin dosyalarını sil veya yeni `-Name` ile render et.
- story.py'de `vis={obj: scale}` nesnenin ölçeğini AYARLAR.
- Blender'ın Python'unda PIL yok: story.py PIL gerektiren modül içe aktarmasın.
- API anahtarlarını `.env`'de tut, asla yazdırma ve reel klasörüne koyma.
