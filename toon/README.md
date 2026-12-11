# toon/ — Ne Yapardın? Toon Studio

Beta Version Toon Studio kitinin (MIT, https://github.com/BetaVersionHQ/beta-version-toon-studio, lisans `LICENSE-toon-studio.md`)
kanala uyarlanmış kopyası. Claude Code senaryoyu ve çekimleri kod olarak yazar, Blender'da render eder, altyazı/efekt/müzik ekler.
Talimatlar: `skill/SKILL.md`.

Kanal için yapılan değişiklikler:
- `toon_compose.py`: kâğıt-gren filigranı ve "Made with Beta Version" bitiş kartı (siyahtan açılan) kaldırıldı; `--logo` ile kanal logosu isteğe bağlı.
- `toon_words.py`: Türkçe whisper (`TOON_LANG=tr` varsayılan, model `small`).
- `el_words.py`: ElevenLabs kelime zamanlarını `voice_words.json`'a çevirir.
- `kare_tarama.py`: her render sonunda kare taraması; şüpheli çıktı `.BOZUK.mp4` olur (`toon_render_all.ps1` ve `toon_run.py`).
- `toon_run.py` + `bl_shim.py`: PowerShell/Blender uygulaması olmadan Linux bulutunda pip `bpy` ile render.
- `assets/brand/logo.png`: Ne Yapardın? logosu (setlerdeki logo levhaları).
