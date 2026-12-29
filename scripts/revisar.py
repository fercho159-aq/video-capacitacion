#!/usr/bin/env python3
"""Hojas de fotogramas para ver el video, y pruebas del archivo final.

    python3 revisar.py <carpeta>                    # fotogramas del armado, antes de renderizar
    python3 revisar.py <carpeta> <video.mp4>        # fotogramas, medidas y voz del archivo final
    ... --at 9,17.5,21                              # solo esos segundos
    ... --salida <carpeta>                          # por defecto <carpeta>/revision (borrarla al terminar)
"""
import argparse, difflib, json, os, re, shutil, subprocess, sys, unicodedata
from pathlib import Path

HF = ["npx", "--yes", "hyperframes@0.8.33"]
p = argparse.ArgumentParser()
p.add_argument("carpeta", type=Path)
p.add_argument("mp4", type=Path, nargs="?")
p.add_argument("--at")
p.add_argument("--salida", type=Path)
a = p.parse_args()
aqui = a.carpeta.resolve()
sal = (a.salida or aqui / "revision").resolve()
if a.mp4 and not a.mp4.is_file():
    sys.exit(f"no existe: {a.mp4}")
sal.mkdir(parents=True, exist_ok=True)
for viejo in [*sal.glob("f*.png"), *sal.glob("hoja*.png")]:
    viejo.unlink()

m = re.search(r"var D = (\{.*\});\n", (aqui / "index.html").read_text())
D = json.loads(m.group(1))
# Tres momentos por escena: entrada, medio y casi al final, cuando ya están todas las tarjetas.
ts = [float(x) for x in a.at.split(",")] if a.at else [
    round(e["t"] + e["dur"] * f, 2) for e in D["escenas"] for f in (0.2, 0.55, 0.88)]


def corre(*cmd, **k):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **k)
    if r.returncode:
        sys.exit(f"falló: {' '.join(map(str, cmd))[:200]}\n{(r.stderr or r.stdout)[-1500:]}")
    return r


if a.mp4:
    for i, t in enumerate(ts):
        corre("ffmpeg", "-v", "error", "-y", "-ss", t, "-i", a.mp4, "-frames:v", 1, sal / f"f{i:03d}.png")
else:
    tmp = sal / "_snap"
    shutil.rmtree(tmp, ignore_errors=True)
    corre(*HF, "snapshot", "--no-end", "--describe", "false", "--at", ",".join(map(str, ts)), "-o", tmp, cwd=aqui)
    # El nombre trae el segundo: se ordena por número, no por texto.
    fs = sorted(tmp.glob("frame-*.png"), key=lambda f: [float(x) for x in re.findall(r"\d+(?:\.\d+)?", f.stem)])
    if len(fs) != len(ts):
        sys.exit(f"pedí {len(ts)} fotogramas y salieron {len(fs)}")
    for i, f in enumerate(fs):
        f.rename(sal / f"f{i:03d}.png")
    shutil.rmtree(tmp)

ancho, _ = map(int, corre("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", sal / "f000.png").stdout.strip().split(","))
cols, w = (2, 900) if ancho >= 1900 else (4, 450)
por = cols * (3 if cols == 2 else 1)
for h in range(0, len(ts), por):
    n = h // por
    corre("ffmpeg", "-v", "error", "-y", "-start_number", h, "-framerate", 1, "-i", sal / "f%03d.png", "-frames:v", 1,
          "-vf", f"scale={w}:-2,tile={cols}x{por // cols}:nb_frames={min(por, len(ts) - h)}:padding=6", sal / f"hoja{n:02d}.png")
    print(f"{sal}/hoja{n:02d}.png  segundos: {', '.join(map(str, ts[h:h + por]))}")

if not a.mp4:
    sys.exit()

fallas = []
info = json.loads(corre("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", a.mp4).stdout)
tipos = {s["codec_type"]: s for s in info["streams"]}
dur, mb = float(info["format"]["duration"]), os.path.getsize(a.mp4) / 1e6
v = tipos.get("video", {})
print(f"\n{a.mp4.name}: {v.get('width')}x{v.get('height')} {v.get('codec_name')} · {dur:.1f} s · {mb:.1f} MB")
if "audio" not in tipos:
    sys.exit("FALLA: el archivo no tiene audio")
if abs(dur - D["total"]) > 1:
    fallas.append(f"dura {dur:.1f} s y el armado {D['total']:.1f} s")
vol = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(a.mp4), "-af", "volumedetect", "-vn", "-f", "null", "-"], capture_output=True, text=True).stderr
print("volumen:", ", ".join(re.findall(r"(?:mean|max)_volume: \S+ dB", vol)))

corre("ffmpeg", "-v", "error", "-y", "-i", a.mp4, "-ar", 16000, "-ac", 1, sal / "voz.wav")
corre(*HF, "transcribe", "voz.wav", "--model", "small", "--language", "es", cwd=sal)


def limpia(t):
    t = unicodedata.normalize("NFD", t.lower())
    return re.findall(r"[a-z0-9]+", "".join(c for c in t if unicodedata.category(c) != "Mn"))


guion = " ".join(l.split("|", 1)[1] for l in (aqui / "guion_pantalla.txt").read_text().splitlines() if "|" in l)
g, o = limpia(guion), limpia(" ".join(x["text"] for x in json.loads((sal / "transcript.json").read_text())))
s = difflib.SequenceMatcher(None, g, o, autojunk=False)
print(f"voz contra guion: {s.ratio():.0%} igual. Diferencias (guion → se oye); confirma si son de la voz o de la transcripción:")
for op, i, j, k, l in s.get_opcodes():
    if op != "equal":
        print(f"  «{' '.join(g[i:j])}» → «{' '.join(o[k:l])}»")
if s.ratio() < 0.85:
    fallas.append("la voz no coincide con el guion")
for f in fallas:
    print("FALLA:", f)
sys.exit(1 if fallas else 0)
