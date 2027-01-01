"""Makes the moving scenes for the haunted house series with Wan 2.2 (5B) on a free Google Colab GPU.

Started by szenen.ipynb. Finished scenes are kept in Google Drive, so a new start continues
where the last one stopped. Model files and settings follow the official ComfyUI template.
"""
from __future__ import annotations

import glob
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request

ROOT = os.environ.get("SZENEN_ROOT", "/content")
COMFY = os.path.join(ROOT, "ComfyUI")
OUT = os.environ.get("SZENEN_OUT", "/content/drive/MyDrive/Spukhaus")
DATA = os.path.dirname(os.path.abspath(__file__))
API = os.environ.get("SZENEN_API", "http://127.0.0.1:8188")
FRAMES, FPS, STEPS = 97, 24, 20  # 4 seconds
HF = "https://huggingface.co/Comfy-Org/"
MODELS = {
    "diffusion_models/wan2.2_ti2v_5B_fp16.safetensors": HF + "Wan_2.2_ComfyUI_Repackaged/resolve/main/split_files/",
    "vae/wan2.2_vae.safetensors": HF + "Wan_2.2_ComfyUI_Repackaged/resolve/main/split_files/",
    "text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors": HF + "Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/",
}
NEGATIVE = ("色调艳丽，过曝，静态，细节模糊不清，字幕，风格，作品，画作，画面，静止，整体发灰，最差质量，低质量，"
            "JPEG压缩残留，丑陋的，残缺的，多余的手指，画得不好的手部，画得不好的脸部，畸形的，毁容的，"
            "形态畸形的肢体，手指融合，静止不动的画面，杂乱的背景，三条腿，背景人很多，倒着走")


def graph(image: str, prompt: str, name: str, seed: int) -> dict:
    def node(kind, **inputs):
        return {"class_type": kind, "inputs": inputs}
    return {
        "1": node("UNETLoader", unet_name="wan2.2_ti2v_5B_fp16.safetensors", weight_dtype="default"),
        "2": node("CLIPLoader", clip_name="umt5_xxl_fp8_e4m3fn_scaled.safetensors", type="wan", device="default"),
        "3": node("VAELoader", vae_name="wan2.2_vae.safetensors"),
        "4": node("LoadImage", image=image),
        "5": node("CLIPTextEncode", clip=["2", 0], text=prompt),
        "6": node("CLIPTextEncode", clip=["2", 0], text=NEGATIVE),
        "7": node("Wan22ImageToVideoLatent", vae=["3", 0], start_image=["4", 0],
                  width=704, height=1280, length=FRAMES, batch_size=1),
        "8": node("ModelSamplingSD3", model=["1", 0], shift=8.0),
        "9": node("KSampler", model=["8", 0], positive=["5", 0], negative=["6", 0], latent_image=["7", 0],
                  seed=seed, steps=STEPS, cfg=5.0, sampler_name="uni_pc", scheduler="simple", denoise=1.0),
        "10": node("VAEDecode", samples=["9", 0], vae=["3", 0]),
        "11": node("CreateVideo", images=["10", 0], fps=float(FPS)),
        "12": node("SaveVideo", video=["11", 0], filename_prefix=name, format="mp4", codec="h264"),
    }


def call(path: str, body: dict | None = None) -> dict:
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(API + path, data, {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=30) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{e.code}: {e.read().decode(errors='replace')[:1500]}") from e


def setup() -> None:
    if subprocess.run(["nvidia-smi"], capture_output=True).returncode != 0:
        sys.exit("❌ Kein Grafik-Computer aktiv. Oben: Laufzeit → Laufzeittyp ändern → T4 GPU → Speichern, "
                 "dann noch einmal starten.")
    if not os.path.isdir(COMFY):
        print("1/3 Programm wird geladen …", flush=True)
        subprocess.run(["git", "clone", "-q", "--depth", "1",
                        "https://github.com/comfyanonymous/ComfyUI", COMFY], check=True)
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-r", f"{COMFY}/requirements.txt"], check=True)
    print("2/3 Video-KI wird geladen (etwa 18 GB, dauert einige Minuten) …", flush=True)
    for path, base in MODELS.items():
        target = f"{COMFY}/models/{path}"
        if not os.path.exists(target):
            subprocess.run(["curl", "-fsSL", "--retry", "5", "-C", "-", "-o", target + ".part", base + path], check=True)
            os.rename(target + ".part", target)


def start_server() -> subprocess.Popen:
    log = open(os.path.join(ROOT, "comfy.log"), "w")
    server = subprocess.Popen([sys.executable, "main.py", "--disable-auto-launch"], cwd=COMFY,
                              stdout=log, stderr=subprocess.STDOUT)
    for _ in range(150):
        try:
            call("/system_stats")
            return server
        except OSError:
            if server.poll() is not None:
                break
            time.sleep(2)
    server.kill()
    raise RuntimeError("Das Programm ist nicht gestartet.")


def make(scene: dict, server: subprocess.Popen | None, seed: int = 7) -> str:
    """One scene; returns the finished file in Google Drive."""
    name = scene["name"]
    shutil.copy(os.path.join(DATA, scene["bild"]), f"{COMFY}/input/{scene['bild']}")
    job = call("/prompt", {"prompt": graph(scene["bild"], scene["prompt"], name, seed)})["prompt_id"]
    start = time.time()
    while True:
        done = call(f"/history/{job}").get(job)
        if done:
            break
        if server and server.poll() is not None:
            raise RuntimeError("Das Programm ist abgestürzt (wahrscheinlich zu wenig Speicher).")
        print(f"\r   … läuft seit {(time.time() - start) / 60:.0f} Minuten", end="", flush=True)
        time.sleep(float(os.environ.get("SZENEN_WAIT", "10")))
    print()
    files = sorted(glob.glob(f"{COMFY}/output/{name}_*.mp4"), key=os.path.getmtime)
    if done.get("status", {}).get("status_str") != "success" or not files:
        raise RuntimeError(json.dumps(done.get("status", {}))[-1500:])
    target = os.path.join(OUT, name + ".mp4")
    shutil.copy(files[-1], target + ".part")
    os.replace(target + ".part", target)
    print(f"   ✅ fertig nach {(time.time() - start) / 60:.0f} Minuten")
    return target


def missing(scenes: list[dict]) -> list[dict]:
    return [s for s in scenes if not os.path.exists(os.path.join(OUT, s["name"] + ".mp4"))]


def main() -> None:
    os.makedirs(OUT, exist_ok=True)
    scenes = json.load(open(os.path.join(DATA, "szenen.json"), encoding="utf-8"))
    todo = missing(scenes)
    print(f"{len(scenes) - len(todo)} von {len(scenes)} Szenen sind schon fertig.")
    if todo:
        setup()
        server = None
        try:
            server = start_server()
            for i, scene in enumerate(todo, 1):
                print(f"3/3 Szene {i} von {len(todo)}: {scene['name']}", flush=True)
                make(scene, server)
        except Exception as e:
            log = os.path.join(ROOT, "comfy.log")
            tail = open(log, errors="replace").read()[-2500:] if os.path.exists(log) else ""
            sys.exit(f"\n❌ Fehler. Bitte mach davon ein Foto und schick es Claude:\n{e}\n{tail}")
        finally:
            if server:
                server.kill()
    print("\n🎉 Alles fertig! Die Videos liegen in Google Drive im Ordner „Spukhaus“.")


if __name__ == "__main__":
    main()
