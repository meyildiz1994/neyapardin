# Gemini (Veo) ile gerçekçi, dikey (9:16) kısa video klipler üretir ve Short JSON'una bağlar.
# Her beat'teki "clip_prompt" için bir klip üretir, "klip/<id>_<beat>.mp4" olarak kaydeder ve beat'e "clip" alanını yazar.
# ny_remotion.py bu klipleri sırayla, beat zamanlarına göre kesip geçişlerle birleştirir.
# Gerekenler: pip install google-genai ; GEMINI_API_KEY ortam değişkeni (Google AI Studio'dan).
# Not: Gemini API bulut ortamından kapalı; bu betiği Mac'te çalıştır.
# Kullanım (JSON'un klasöründen):  python3 ../araclar/gemini_klip.py 01_asansor.json [--model veo-3.1-fast-generate-preview] [--sadece 0,5]
import sys, os, json, time, argparse
from google import genai
from google.genai import types

ap = argparse.ArgumentParser()
ap.add_argument("spec")
ap.add_argument("--model", default=os.environ.get("VEO_MODEL", "veo-3.1-fast-generate-preview"))
ap.add_argument("--sure", type=int, default=8, help="klip süresi (sn)")
ap.add_argument("--cozunurluk", default="1080p")
ap.add_argument("--sadece", default=None, help="yalnızca bu beat sıraları, ör. 0,5")
ap.add_argument("--yeniden", action="store_true", help="var olan klibin üstüne yaz")
a = ap.parse_args()

# Gerçekçilik için her isteme eklenir. Yazı, altyazı, filigran istemiyoruz: yazıları Remotion basıyor.
STIL = ("Photorealistic live-action documentary footage, shot on a 35mm cinema camera, natural light, realistic physics, "
        "subtle handheld camera movement, shallow depth of field, vertical 9:16 framing. "
        "No text, no captions, no subtitles, no logos, no watermark.")
NEG = "text, captions, subtitles, watermark, logo, cartoon, anime, illustration, CGI look, 3D render, distorted faces, extra limbs"

client = genai.Client()  # GEMINI_API_KEY'i okur
S = json.load(open(a.spec)); os.makedirs("klip", exist_ok=True)
secili = {int(x) for x in a.sadece.split(",")} if a.sadece else None
for i, b in enumerate(S["beats"]):
    if not b.get("clip_prompt") or (secili is not None and i not in secili): continue
    out = f"klip/{S['id']}_{i:02d}.mp4"
    if os.path.exists(out) and not a.yeniden:
        b["clip"] = out; print("var:", out); continue
    print(f"beat {i}: üretiliyor ({a.model}) ...", flush=True)
    op = client.models.generate_videos(
        model=a.model,
        prompt=f"{b['clip_prompt']}\n\n{STIL}",
        config=types.GenerateVideosConfig(aspect_ratio="9:16", resolution=a.cozunurluk, duration_seconds=a.sure,
                                          negative_prompt=NEG, number_of_videos=1),
    )
    while not op.done:
        time.sleep(10); op = client.operations.get(op)
    if op.error or not op.response or not op.response.generated_videos:
        print(f"beat {i}: başarısız: {op.error}"); continue
    v = op.response.generated_videos[0].video
    client.files.download(file=v); v.save(out)
    b["clip"] = out; print("kaydedildi:", out)
    json.dump(S, open(a.spec, "w"), ensure_ascii=False, indent=1)  # her klipten sonra kaydet
json.dump(S, open(a.spec, "w"), ensure_ascii=False, indent=1)
