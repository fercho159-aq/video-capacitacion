#!/usr/bin/env python3
"""Crea la carpeta de un video nuevo y, si el proyecto no la tiene, su _base/ con la marca.

    python3 nuevo.py <proyecto>/docs/videos/<video> --marca "#1d4ed8" --acento "#2aa8a0" --logo logo.png [--vertical]

Nunca sobrescribe: un _base/ que ya existe se usa tal cual.
"""
import argparse, colorsys, re, shutil, sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
p = argparse.ArgumentParser()
p.add_argument("video", type=Path)
p.add_argument("--marca", default="#1d4ed8")
p.add_argument("--acento", default="#2aa8a0")
p.add_argument("--logo", type=Path)
p.add_argument("--vertical", action="store_true")
a = p.parse_args()

rgb = {}
for n in ("marca", "acento"):
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", getattr(a, n)):
        sys.exit(f"--{n} debe ser #rrggbb")
    rgb[n] = [int(getattr(a, n)[i:i + 2], 16) for i in (1, 3, 5)]
if a.logo and not a.logo.is_file():
    sys.exit(f"no existe el logo: {a.logo}")
if a.video.exists():
    sys.exit(f"ya existe: {a.video}")


def tono(c, luz):
    """Mismo color con otra luminosidad: oscuro para texto, claro para fondos."""
    h, l, s = colorsys.rgb_to_hls(*[x / 255 for x in c])
    return "#" + "".join(f"{round(x * 255):02x}" for x in colorsys.hls_to_rgb(h, luz(l), s))


def accion():
    """Color de «acción»: el de la marca, salvo que se confunda con alerta, aviso o hecho."""
    h, _, s = colorsys.rgb_to_hls(*[x / 255 for x in rgb["marca"]])
    return tono(rgb["marca"], lambda l: min(l, 0.33)) if s > 0.25 and 0.47 < h < 0.9 else "#1e40af"


base = a.video.parent / "_base"
if base.exists():
    print(f"se usa el _base que ya existe: {base} (no se tocó; ignora marca y acento)")
else:
    shutil.copytree(SKILL / "base", base, ignore=shutil.ignore_patterns("__pycache__"))
    valores = {"ACCION": accion(), "MARCA": a.marca, "ACENTO": a.acento,
               "MARCA_OSCURO": tono(rgb["marca"], lambda l: min(l, 0.33)), "MARCA_CLARO": tono(rgb["marca"], lambda l: 0.94),
               "ACENTO_OSCURO": tono(rgb["acento"], lambda l: min(l, 0.31)),
               "MARCA_RGB": ", ".join(map(str, rgb["marca"])), "ACENTO_RGB": ", ".join(map(str, rgb["acento"]))}
    for f in base.glob("*.tpl"):
        t = f.read_text()
        for k, v in valores.items():
            t = t.replace(f"@@{k}@@", v)
        if not a.logo:
            t = re.sub(r'<img [^>]*src="logo\.png"[^>]*>', "", t)
        f.write_text(t)
    if a.logo:
        shutil.copy(a.logo, base / "logo.png")

shutil.copytree(SKILL / "ejemplo", a.video)
for f in base.glob("logo*.png"):
    shutil.copy(f, a.video / f.name)
shutil.copy(base / "hyperframes.json", a.video)
(a.video / "package.json").write_text(f'{{\n  "name": "video-{a.video.name}",\n  "private": true,\n  "type": "module"\n}}\n')
if a.vertical:
    c = a.video / "construir.py"
    t = c.read_text().replace("\nMARCA = {", "\nmotor.vertical()\n\nMARCA = {", 1)
    c.write_text(t.replace("motor.Video(AQUI, MARCA, ESCENAS)", 'motor.Video(AQUI, MARCA, ESCENAS, plantilla="plantilla_vertical.tpl")'))
print(f"listo: {a.video}")
