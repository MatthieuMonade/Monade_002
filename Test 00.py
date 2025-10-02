# veo_image2video_genai_localimage.py
import os, sys, time
from pathlib import Path
from mimetypes import guess_type
from dotenv import load_dotenv

from google import genai
from google.genai import types

IMAGE_DIR = Path("./image")
OUTPUT_DIR = Path("./output")
MODEL = "veo-3.0-fast-generate-001"   # ou "veo-3.0-fast-generate-001"

def pick_image(folder: Path) -> Path:
    exts = {".png", ".jpg", ".jpeg", ".webp"}
    cands = [p for p in sorted(folder.iterdir()) if p.suffix.lower() in exts]
    if not cands:
        raise FileNotFoundError(f"Aucune image trouvée dans {folder}")
    return cands[0]

def main():
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Erreur: GEMINI_API_KEY absente du .env", file=sys.stderr)
        sys.exit(1)

    if not IMAGE_DIR.exists():
        print("Erreur: dossier ./image introuvable", file=sys.stderr)
        sys.exit(1)

    # Paramètres
    prompt = "A slow cinematic push-in shot of a brutalist building at sunrise, soft haze, lens flare."
    aspect_ratio = "16:9"
    resolution = "720p"
    seed = None

    # Choisir l'image locale
    img_path = pick_image(IMAGE_DIR)
    mime = guess_type(str(img_path))[0] or "image/png"
    img_bytes = img_path.read_bytes()

    print(f"[·] Image: {img_path}")
    print(f"[·] Prompt: {prompt}")
    print(f"[·] Modèle: {MODEL} | Aspect: {aspect_ratio} | Résolution: {resolution}")

    # Client Gemini API
    client = genai.Client(api_key=api_key)

    try:
        # Construire un objet Image attendu par Veo:
        image_obj = types.Image(image_bytes=img_bytes, mime_type=mime)

        # Lancer la génération vidéo (image → vidéo)
        operation = client.models.generate_videos(
            model=MODEL,
            prompt=prompt,
            image=image_obj,
            config=types.GenerateVideosConfig(
                aspect_ratio=aspect_ratio,
                resolution=resolution,
                seed=seed,
            )
        )

        # Poll jusqu'à complétion
        while not operation.done:
            print("En génération…")
            time.sleep(6)
            operation = client.operations.get(operation)

        # Récupération & sauvegarde
        generated_video = operation.response.generated_videos[0]
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        outfile = OUTPUT_DIR / f"veo_image2video_{time.strftime('%Y%m%d-%H%M%S')}.mp4"
        client.files.download(file=generated_video.video)
        generated_video.video.save(str(outfile))
        print(f"[✓] Vidéo enregistrée : {outfile.resolve()}")

    except Exception as e:
        print(f"[ERREUR] {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
