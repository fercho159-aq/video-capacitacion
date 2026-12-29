"""Arma index.html:  python3 construir.py && npx --yes hyperframes@0.8.33 check"""
import sys
from pathlib import Path

AQUI = Path(__file__).parent
sys.path.insert(0, str(AQUI.parent / "_base"))
import motor  # noqa: E402

MARCA = {
    "url": "ventas.ejemplo.mx",
    "intro": {"etiqueta": "NOVEDADES", "lineas": ["Qué cambió", "en el", "sistema."],
              "sub": "Una frase que diga para qué sirve.", "pills": ["MOSTRADOR"], "doc": None},
    "outro": {"etiqueta": "QUE RECORDAR", "url_html": "Revise<span> y confirme.</span>",
              "pills": ["REVISE EL TELÉFONO"], "firma": "EMPRESA · SISTEMA"},
}


def nav(i, *encabezado):
    return {"id": i, "modo": "nav", "encabezado": encabezado}


ESCENAS = [
    {"id": "s01", "modo": "intro", "lead": 1.2, "cola": 0.8},
    nav("s02", "1 · MOSTRADOR", "Reservar", "nombre y teléfono"),
    {"id": "s03", "modo": "outro", "cola": 2.4},
]

V = motor.Video(AQUI, MARCA, ESCENAS)
P, K, CAP_W, CAP_H = V.P, motor.K, motor.CAP_W, motor.CAP_H
globo, click, w = V.globo, V.click, V.palabra


# Marcos y cursor comparten una capa por ventana: los zooms de una escena no deben encimarse.
def acerca(ev, t, fin, z, *claves, d=0.6):
    """Zoom z centrado en las cajas `claves` de cajas.json, sin pasar del ancho visible."""
    r = V.union(*claves)
    P.zoom(ev, t, fin, r, s=max(1, min(z, 0.94 * motor.SCR_W / r[2])), d=d)


def encuadra(ev, t, fin, z, x, y, d=0.6):
    """Zoom z con la esquina superior izquierda en (x, y) de la captura @2x."""
    P.zoom(ev, t, fin, [x * K, y * K, CAP_W / z * K, CAP_H / z * K], s=z, d=d)


def marco(ev, t, d, *claves, tono="azul"):
    x, y, an, al = V.union(*claves)
    V.marco(ev, t, [x - 1, y - 1, an + 2, al + 2], d=d, tono=tono)


@V.escena("s02")
def _s02(ev):
    e = "s02"
    P.muestra(ev, 0.0, "02-reservar", fade=0.35)
    t1, t2 = w(e, "nombre"), w(e, "oprima|prima")
    acerca(ev, t1 - 0.6, V.fr(e, 1.0) + 0.1, 1.4, "nombre", "guardar")
    marco(ev, t1, t2 - t1 - 0.7, "nombre", "telefono")
    globo(ev, t1, 0, "OBLIGATORIO", "Nombre y teléfono", icono="persona", fin=t2 - 0.2)
    click(ev, t2 + 0.5, "guardar", tono="verde")
    globo(ev, t2, 0 if motor.H > motor.W else 1, "AL TERMINAR", "Oprima Guardar", tono="verde")


V.generar()
