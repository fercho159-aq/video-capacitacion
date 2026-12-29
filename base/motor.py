"""Motor de los videos de capacitación (HyperFrames): arma index.html desde construir.py.

Cada video es una carpeta hermana de _base/ con:

  guion_pantalla.txt        una línea «sNN|texto» por escena: lo que se lee en los subtítulos
  audio/sNN.wav / .json     narración y tiempos por palabra (los crea narrar.sh)
  capturas/*.png            pantallas del sistema @2x
  capturas/cajas.json       {captura: {clave: [x, y, w, h] @2x, "_size": [w, h]}}
  construir.py              MARCA, ESCENAS y las @V.escena del video

Lo que cambia por video vive en construir.py; lo que cambia por marca, en plantilla.tpl.
"""
import difflib
import html
import json
import re
import subprocess
import unicodedata
from pathlib import Path

BASE = Path(__file__).parent

# ==========================================================================
# Geometría del cuadro (no depende del contenido)
# ==========================================================================
W, H = 1920, 1080
CAP_W, CAP_H = 2880, 1800            # ventana capturada (1440x900 @2x)
SCR_W = 1168                         # ancho de la pantalla dentro de la ventana
K = SCR_W / CAP_W
SCR_H = round(CAP_H * K)             # 730
BAR = 46
WIN_W = SCR_W + 12
WIN_X, WIN_Y = W - 80 - WIN_W, 122
SX0, SY0 = WIN_X + 6, WIN_Y + BAR    # origen de la pantalla en el cuadro
SLOT_Y = [318, 452, 586, 720]        # globos: 4 ranuras en la columna izquierda


def vertical():
    """Pasa la geometría a 1080x1920 con un celular de 412x760 @2x. Llamar antes de Video(...)."""
    global W, H, CAP_W, CAP_H, SCR_W, K, SCR_H, WIN_W, WIN_X, WIN_Y, SX0, SY0, SLOT_Y
    W, H, CAP_W, CAP_H, SCR_W = 1080, 1920, 824, 1520, 600
    K = SCR_W / CAP_W
    SCR_H, WIN_W, WIN_Y, SLOT_Y = round(CAP_H * K), SCR_W + 12, 296, [1490]
    WIN_X = (W - WIN_W) // 2
    SX0, SY0 = WIN_X + 6, WIN_Y + BAR


DEFECTO = {"modo": "full", "lead": 0.5, "cola": 0.7, "encabezado": None, "lienzo": None, "armar": None}

E = html.escape


def dur_audio(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(p)], capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def norm(t):
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9.]", "", t).strip(".")


# ==========================================================================
# Iconos
# ==========================================================================
ICONOS = {
    "check": '<path d="M5 12.5l4.2 4.2L19 7"/>',
    "reloj": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
    "info": '<circle cx="12" cy="12" r="8.5"/><path d="M12 11v5.5M12 7.8v.2"/>',
    "caja": '<path d="M4 8l8-4 8 4v8.5l-8 4-8-4z"/><path d="M4 8l8 4 8-4M12 12v8.5"/>',
    "persona": '<circle cx="12" cy="8" r="3.6"/><path d="M5 20c.8-4 3.6-6 7-6s6.2 2 7 6"/>',
    "x": '<path d="M7 7l10 10M17 7L7 17"/>',
    "tabla": '<rect x="3.5" y="5" width="17" height="14" rx="2"/><path d="M3.5 10h17M9 10v9M15 10v9"/>',
    "nube": '<path d="M7 18.5a4 4 0 0 1-.5-8 5.5 5.5 0 0 1 10.6 1.5A3.3 3.3 0 0 1 17 18.5z"/>',
    "lapiz": '<path d="M4 20l4-1L19.5 7.5a1.8 1.8 0 0 0-2.5-2.5L5.5 16.5z"/><path d="M14.5 7.5l2.5 2.5"/>',
    "link": '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7L11.5 6.8"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1.5-1.5"/>',
    "etiqueta": '<path d="M4 11.5V4.5h7l8.5 8.5-7 7L4 11.5Z"/><circle cx="8" cy="8" r="1.3"/>',
    "grafica": '<path d="M4 20V4M4 20h16M8 16.5V11M12.5 16.5V7.5M17 16.5v-4"/>',
    "firma": '<path d="M4 17.5c3-6 5-6 6-2s2 4 4-1 3-4 6 1"/><path d="M3.5 20.5h17"/>',
    "corazon": '<path d="M12 20s-7-4.6-7-10a3.8 3.8 0 0 1 7-2 3.8 3.8 0 0 1 7 2c0 5.4-7 10-7 10z"/>',
    "receta": '<path d="M6 3.5h9l4 4v13H6z"/><path d="M15 3.5v4h4M9 12h6M9 16h6"/>',
    "lupa": '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/>',
    "campana": '<path d="M6 16.5V11a6 6 0 0 1 12 0v5.5l1.5 2h-15z"/><path d="M10 20.5a2 2 0 0 0 4 0"/>',
    "bisturi": '<path d="M4 20l9-9M13 11l6.5-6.5a1.5 1.5 0 0 1 2 2L15 13z"/><path d="M4 20h5"/>',
    "candado": '<rect x="5.5" y="10.5" width="13" height="9.5" rx="2"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5"/>',
    "guardar": '<path d="M5 4.5h11l3 3v12H5z"/><path d="M8 4.5v5h7v-5M8 19.5v-5h8v5"/>',
    "salida": '<path d="M10 4.5H5v15h5"/><path d="M14 8l4 4-4 4M18 12H9"/>',
    "doc": '<path d="M6 3.5h9l4 4v13H6z"/><path d="M15 3.5v4h4"/>',
    "pasos": '<path d="M4 6.5h5M4 12h9M4 17.5h13"/><circle cx="19" cy="6.5" r="1.4"/><circle cx="19" cy="12" r="1.4"/><circle cx="19" cy="17.5" r="1.4"/>',
    "alerta": '<path d="M12 4 3.5 19h17z"/><path d="M12 10v4M12 16.5v.2"/>',
}


def icono(nombre, clase="ico"):
    return (f'<svg class="{clase}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICONOS[nombre]}</svg>')


# ==========================================================================
# Pantalla: qué captura se ve, a qué altura y con qué zoom
# ==========================================================================
class Pantalla:
    def __init__(self, cajas):
        self.cajas = cajas
        self.capa = None
        self.img = None
        self.scroll = 0
        self.n = 0
        self.capas = []       # {id, img, masks, win}

    def muestra(self, ev, t, img, scroll=0, fade=0.3, masks=(), win="nav"):
        """Cambia la captura visible. `masks` tapa campos para escribirlos luego."""
        if img not in self.cajas:
            raise KeyError(f"captura sin medir: {img} (falta en cajas.json)")
        self.n += 1
        cid = f"L{self.n}"
        prev = self.capa if (self.capas and self.capas[-1]["win"] == win) else None
        self.capas.append({"id": cid, "img": img, "masks": list(masks), "win": win})
        ev.append({"tipo": "img", "t": t, "capa": cid, "prev": prev, "scroll": scroll, "fade": fade})
        self.capa, self.img, self.scroll = cid, img, scroll
        return cid

    def desplaza(self, ev, t, y, d=0.9):
        """Scroll de la página a `y` px (@2x)."""
        maxy = self.cajas[self.img]["_size"][1] - CAP_H
        y = max(0, min(y, maxy))
        ev.append({"tipo": "scroll", "t": t, "capa": self.capa, "y": y, "d": d})
        self.scroll = y

    def caja(self, sel):
        """Rect del selector, en coordenadas de pantalla y con el scroll actual."""
        if sel not in self.cajas[self.img]:
            raise KeyError(f"{self.img}: selector sin medir: {sel}\n  medidos: {list(self.cajas[self.img])}")
        x, y, w, h = self.cajas[self.img][sel]
        return [x * K, (y - self.scroll) * K, w * K, h * K]

    def zoom(self, ev, t, fin, r, s=None, d=0.8):
        """Acerca la hoja a la caja r y regresa en `fin`."""
        x, y, w, h = r
        if s is None:
            s = min(2.1, 0.86 * SCR_W / w)
        px = -x * s + (SCR_W - w * s) / 2
        py = -(y + self.scroll * K) * s + (SCR_H - h * s) / 2
        alto = self.cajas[self.img]["_size"][1] * K
        px = min(0, max(px, SCR_W - SCR_W * s))
        py = min(0, max(py, SCR_H - alto * s))
        ev.append({"tipo": "zoom", "t": t, "fin": fin, "capa": self.capa, "x": round(px, 1), "y": round(py, 1),
                   "s": round(s, 3), "d": d, "scroll": self.scroll, "win": self.capas[-1]["win"]})


def recorte(r, dx=0, dy=0, dw=0, dh=0):
    return [r[0] + dx, r[1] + dy, r[2] + dw, r[3] + dh]


# ==========================================================================
# El video
# ==========================================================================
class Video:
    def __init__(self, aqui, marca, escenas, sel=None, defecto=None, plantilla="plantilla.tpl"):
        self.aqui = Path(aqui)
        self.marca = marca
        self.plantilla = plantilla
        self.SEL = sel or {}
        self.CONSTRUCTORES, self.LIENZOS = {}, {}
        self.ANIMS, self.CONTADORES, self.OCULTOS = [], [], []
        self.PAL = {}

        cajas = self.aqui / "capturas/cajas.json"
        self.CAJAS = json.loads(cajas.read_text()) if cajas.exists() else {}
        for extra in sorted(self.aqui.glob("capturas/cajas_*.json")):
            self.CAJAS.update(json.loads(extra.read_text()))
        self.P = Pantalla(self.CAJAS)

        # guiones, audio y whisper
        self.GUION = {}
        for linea in (self.aqui / "guion_pantalla.txt").read_text().splitlines():
            if "|" in linea:
                k, v = linea.split("|", 1)
                self.GUION[k] = v.strip()
        self.IDS = list(self.GUION)
        if not self.IDS:
            raise SystemExit("guion_pantalla.txt vacío: escribe una línea 'sNN|texto' por escena.")
        base_def = dict(DEFECTO)
        base_def.update(defecto or {})
        self.CFG = {}
        for eid in self.IDS:
            c = dict(base_def)
            c.update(next((e for e in escenas if e["id"] == eid), {}))
            self.CFG[eid] = c
        sobran = [e["id"] for e in escenas if e["id"] not in self.GUION]
        if sobran:
            raise SystemExit(f"ESCENAS tiene ids que no están en guion_pantalla.txt: {sobran}")
        faltan = [i for i in self.IDS if not (self.aqui / f"audio/{i}.wav").exists()]
        if faltan:
            raise SystemExit(f"Falta la narración de: {faltan}. Corre ../_base/narrar.sh primero.")
        self.HABLA = {i: dur_audio(self.aqui / f"audio/{i}.wav") for i in self.IDS}
        self.WHISPER = {i: json.loads((self.aqui / f"audio/{i}.json").read_text()) for i in self.IDS}
        self.LEAD = {i: self.CFG[i]["lead"] for i in self.IDS}
        self.COLA = {i: self.CFG[i]["cola"] for i in self.IDS}
        self.MODO = {i: self.CFG[i]["modo"] for i in self.IDS}

    # ---- palabras ancla -------------------------------------------------
    def _busca(self, esc, token, n, campo):
        objetivos = [norm(t) for t in token.split("|")]
        vistos = 0
        for w in self.WHISPER[esc]:
            if any(norm(w["text"]).startswith(o) for o in objetivos):
                if vistos == n:
                    return self.LEAD[esc] + w[campo]
                vistos += 1
        raise KeyError(f"{esc}: no encuentro '{token}' en {[w['text'] for w in self.WHISPER[esc]]}")

    def palabra(self, esc, token, n=0):
        """Segundo (relativo al inicio de la escena) en que la voz EMPIEZA `token`."""
        return self._busca(esc, token, n, "start")

    def fin_palabra(self, esc, token, n=0):
        return self._busca(esc, token, n, "end")

    def fr(self, e, f):
        """Segundo relativo a la escena, como fracción f (0-1) de la voz."""
        return round(self.LEAD[e] + self.HABLA[e] * f, 3)

    def tiempos_guion(self, esc):
        """Alinea las palabras del guion de pantalla con las que oyó whisper."""
        guion = self.GUION[esc].split()
        wh = self.WHISPER[esc]
        a = [norm(x) for x in guion]
        b = [norm(w["text"]) for w in wh]
        t = [None] * len(guion)
        for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
            for j in range(blk.size):
                t[blk.a + j] = (wh[blk.b + j]["start"], wh[blk.b + j]["end"])
        fin = self.HABLA[esc]
        for i in range(len(t)):
            if t[i] is None:
                prev = next((t[j][1] for j in range(i - 1, -1, -1) if t[j]), 0.0)
                k = next((j for j in range(i + 1, len(t)) if t[j]), None)
                sig = t[k][0] if k is not None else fin
                hueco = [j for j in range(i, k if k is not None else len(t)) if t[j] is None]
                paso = (sig - prev) / (len(hueco) or 1)
                for n, j in enumerate(hueco):
                    t[j] = (prev + n * paso, prev + (n + 1) * paso)
        return list(zip(guion, t))

    # ---- eventos dentro de la ventana ------------------------------------
    def union(self, *sels):
        cs = [self.P.caja(s) for s in sels]
        x0 = min(c[0] for c in cs); y0 = min(c[1] for c in cs)
        x1 = max(c[0] + c[2] for c in cs); y1 = max(c[1] + c[3] for c in cs)
        return [x0, y0, x1 - x0, y1 - y0]

    def click(self, ev, t, sel, marco=True, tono="azul"):
        x, y, w, h = self.P.caja(self.SEL.get(sel, sel))
        if marco:
            ev.append({"tipo": "marco", "t": t - 0.5, "d": 0.9, "r": [x, y, w, h], "tono": tono})
        ev.append({"tipo": "click", "t": t, "x": x + w / 2, "y": y + h / 2})

    def marco(self, ev, t, r, d=1.4, tono="azul"):
        ev.append({"tipo": "marco", "t": t, "d": d, "r": r, "tono": tono})

    def globo(self, ev, t, slot, etiqueta, texto, tono="azul", icono="check", fin=None):
        """Tarjeta en la columna izquierda. slot 0..3 (ver SLOT_Y). fin=None -> fin de escena."""
        ev.append({"tipo": "globo", "t": t, "fin": fin, "slot": slot, "etq": etiqueta,
                   "txt": texto, "tono": tono, "icono": icono})

    def escribe(self, ev, t, capa, idx, d=0.7):
        ev.append({"tipo": "escribe", "t": t, "mask": f"{capa}-m{idx}", "d": d})

    def mascara(self, img, sel):
        x, y, w, h = self.CAJAS[img][self.SEL.get(sel, sel)]
        return [(x + 12) * K, (y + 12) * K, (w - 24) * K, (h - 24) * K]

    def realce(self, ev, t, fin, sel, tono="azul", z=None, margen=6):
        """Zoom + marco sobre un elemento medido en cajas.json."""
        r = self.P.caja(self.SEL.get(sel, sel))
        self.marco(ev, t, recorte(r, -margen, -margen, 2 * margen, 2 * margen), d=max(1.0, fin - t), tono=tono)
        self.P.zoom(ev, t, fin, r, s=z)

    def enfoca(self, ev, t, sel, margen=40):
        """Desplaza la página para que `sel` quede a la vista (sin zoom)."""
        x, y, w, h = self.CAJAS[self.P.img][self.SEL.get(sel, sel)]
        objetivo = max(0, y - margen * 2)
        if objetivo + CAP_H > self.CAJAS[self.P.img]["_size"][1]:
            objetivo = self.CAJAS[self.P.img]["_size"][1] - CAP_H
        self.P.desplaza(ev, t, objetivo)

    # ---- lienzos -----------------------------------------------------------
    def anim(self, sel, t, efecto="sube", stagger=None):
        assert efecto in ("sube", "baja", "izq", "der", "escala", "aparece"), efecto
        self.ANIMS.append({"sel": sel, "t": t, "efecto": efecto, "stagger": stagger})

    def cuenta(self, sel, fin, t, d=1.2):
        self.CONTADORES.append({"sel": sel, "fin": fin, "t": t, "d": d})

    def oculta(self, *sels):
        self.OCULTOS.extend(sels)

    def escena(self, nombre):
        def deco(fn):
            self.CONSTRUCTORES[nombre] = fn
            return fn
        return deco

    def lienzo(self, nombre):
        def deco(fn):
            self.LIENZOS[nombre] = fn
            return fn
        return deco

    # ---- lienzos prefabricados (tres cajas, lista, tarjetas) --------------
    def lienzo_cards(self, esc, cards, contadores=(), fraccion=(0.10, 0.35, 0.60)):
        """cards: [(tono, icono, etiqueta, titulo, sub)] -> tres tarjetas que entran una a una."""
        ids = [f"{esc}-c{i}" for i in range(len(cards))]
        self.oculta(*[f"#{i}" for i in ids])
        for i, cid in enumerate(ids):
            self.anim(f"#{cid}", self.fr(esc, fraccion[i] if i < len(fraccion) else 0.7), "sube")
        for sel, fin, f, d in contadores:
            self.cuenta(sel, fin, self.fr(esc, f), d)
        h = "".join(
            f'<div class="card {tono}" id="{cid}"><div class="c-ico">{icono(ic)}</div>'
            f'<div class="c-etq">{E(etq)}</div><div class="c-tit">{E(tit)}</div>'
            + (f'<div class="c-num" id="{num_id}" data-n="0"></div>' if num_id else "")
            + f'<div class="c-sub">{E(sub)}</div></div>'
            for cid, (tono, ic, etq, tit, sub, *rest) in zip(ids, cards)
            for num_id in [rest[0] if rest else None])
        return f'<div class="lienzo" id="lienzo-{esc}"><div class="cards">{h}</div></div>'

    def lienzo_regla(self, esc, cajas, aviso=None, fraccion=(0.12, 0.38, 0.62, 0.82)):
        """cajas: [(etiqueta, titulo, texto)] x3 + aviso opcional (icono, etiqueta, texto, num)."""
        ids = [f"{esc}-r{i}" for i in range(len(cajas))]
        self.oculta(*[f"#{i}" for i in ids])
        efectos = ["izq", "sube", "der"]
        for i, cid in enumerate(ids):
            self.anim(f"#{cid}", self.fr(esc, fraccion[i]), efectos[i % 3])
        h = "".join(
            f'<div class="r-caja" id="{cid}"><div class="r-etq">{E(etq)}</div>'
            f'<div class="r-tit">{E(tit)}</div><div class="r-txt">{E(txt)}</div></div>'
            for cid, (etq, tit, txt) in zip(ids, cajas))
        av = ""
        if aviso:
            ic, etq, txt, num = aviso
            self.oculta(f"#{esc}-aviso")
            self.anim(f"#{esc}-aviso", self.fr(esc, fraccion[3] if len(fraccion) > 3 else 0.82), "baja")
            av = (f'<div class="aviso" id="{esc}-aviso"><div class="g-ico">{icono(ic)}</div>'
                  f'<div><div class="a-etq">{E(etq)}</div><div class="a-txt">{E(txt)}</div></div>'
                  + (f'<div class="a-num">{E(num)}</div>' if num else "") + '</div>')
        return f'<div class="lienzo" id="lienzo-{esc}"><div class="regla">{h}</div>{av}</div>'

    def lienzo_lista(self, esc, filas, efecto="sube", inicio=0.10, stagger=0.24):
        """filas: [(titulo, detalle)] -> lista numerada de dos columnas."""
        self.oculta(f"#lienzo-{esc} .l-fila")
        self.anim(f"#lienzo-{esc} .l-fila", self.fr(esc, inicio), efecto, stagger=stagger)
        h = "".join(
            f'<li class="l-fila"><div class="l-num">{i + 1}</div>'
            f'<div class="l-txt">{E(tit)}<small>{E(det)}</small></div></li>'
            for i, (tit, det) in enumerate(filas))
        return f'<div class="lienzo" id="lienzo-{esc}"><ul class="lista2">{h}</ul></div>'

    # ---- línea de tiempo y HTML -------------------------------------------
    def generar(self, salida="index.html"):
        IDS, CFG, LEAD, COLA, HABLA, MODO = self.IDS, self.CFG, self.LEAD, self.COLA, self.HABLA, self.MODO
        P = self.P
        escenas, eventos, lienzos_html = [], [], []
        inicio = 0.0
        for eid in IDS:
            cfg = CFG[eid]
            ev = []
            n_anim, n_cont = len(self.ANIMS), len(self.CONTADORES)
            ultimo = 0.0
            if cfg["lienzo"]:
                lienzos_html.append(self.LIENZOS[cfg["lienzo"]](eid))
            fn = self.CONSTRUCTORES.get(cfg["armar"] or eid)
            if fn:
                ultimo = fn(ev) or 0.0
            dur = max(LEAD[eid] + HABLA[eid] + COLA[eid], ultimo + 0.6)
            for x in ev:
                x["t"] = round(inicio + x["t"], 3)
                if x.get("fin") is not None:
                    x["fin"] = round(inicio + x["fin"], 3)
                x["esc"] = eid
            for a in self.ANIMS[n_anim:]:
                a["t"] = round(inicio + a["t"], 3)
            for c in self.CONTADORES[n_cont:]:
                c["t"] = round(inicio + c["t"], 3)
            escenas.append({"id": eid, "t": round(inicio, 3), "dur": round(dur, 3), "modo": MODO[eid]})
            eventos += ev
            inicio += dur
        TOTAL = round(inicio, 3)
        ESC_T = {e["id"]: e for e in escenas}

        for x in eventos:
            if x["tipo"] == "globo" and x["fin"] is None:
                e = ESC_T[x["esc"]]
                x["fin"] = round(e["t"] + e["dur"] - 0.3, 3)

        PAL = dict(self.PAL)
        ult = escenas[-1]
        if ult["modo"] == "outro":
            PAL.setdefault("outro_url", round(ult["t"] + 0.4, 3))
            PAL.setdefault("outro_pills", round(ult["t"] + 0.9, 3))

        # subtítulos: grupos de <=7 palabras que cortan en puntuación
        grupos = []
        for eid in IDS:
            base = ESC_T[eid]["t"] + LEAD[eid]
            pals = self.tiempos_guion(eid)
            actual = []
            for i, (txt, (a, b)) in enumerate(pals):
                actual.append({"txt": txt, "s": round(base + a, 3), "e": round(base + b, 3)})
                corta = txt[-1] in ".,!?;:" or len(actual) >= 7
                if corta or i == len(pals) - 1:
                    grupos.append(actual)
                    actual = []
        crudos, grupos = grupos, []
        for i, g in enumerate(crudos):
            ini = g[0]["s"] - 0.08
            fin = max(g[-1]["e"] + 0.9, ini + 0.3)
            # Un grupo de una palabra corta no puede pisar al siguiente.
            if i + 1 < len(crudos):
                fin = min(fin, crudos[i + 1][0]["s"] - 0.1)
            grupos.append({"w": g, "s": round(ini, 3), "e": round(max(fin, ini + 0.05), 3)})
        for a_, b_ in zip(grupos, grupos[1:]):
            assert a_["e"] <= b_["s"], (a_, b_)

        # HTML
        enc_html = []
        for eid in IDS:
            enc = CFG[eid]["encabezado"]
            if not enc:
                continue
            etq, tit, sub = enc
            num = etq.split()[0]
            ancho = " ancho" if MODO[eid] == "full" else ""
            enc_html.append(
                f'<div class="enc{ancho}" id="enc-{eid}">'
                f'<div class="enc-etq"><span class="enc-banda"><i></i><i></i></span>{E(etq)}</div>'
                f'<h2 class="enc-tit">{E(tit)}</h2><div class="enc-sub">{E(sub)}</div></div>'
                f'<div class="fantasma" id="fan-{eid}" aria-hidden="true" data-layout-allow-overflow data-layout-ignore>'
                f'{num.zfill(2) if num.isdigit() else E(num)}</div>')

        capas = {"nav": [], "xl": []}
        for c in P.capas:
            masks = "".join(
                f'<div class="mask" id="{c["id"]}-m{i}" style="left:{m[0]:.1f}px;top:{m[1]:.1f}px;'
                f'width:{m[2]:.1f}px;height:{m[3]:.1f}px"></div>' for i, m in enumerate(c["masks"]))
            capas[c["win"]].append(
                f'<div class="capa" id="{c["id"]}"><div class="hoja">'
                f'<img src="capturas/{c["img"]}.png" alt="">{masks}</div></div>')

        CURSOR = ('<svg viewBox="0 0 24 24"><path d="M5 3l14 8.5-6.2 1.6L9.5 19z" fill="#16202e" stroke="#ffffff" '
                  'stroke-width="1.6" stroke-linejoin="round"/></svg>')
        fx = {"nav": [], "xl": []}
        for i, x in enumerate(eventos):
            x["id"] = f"fx{i}"
            win = MODO[x["esc"]] if MODO[x["esc"]] in ("nav", "xl") else "nav"
            if x["tipo"] == "click":
                fx[win].append(f'<div class="cur" id="{x["id"]}" style="left:{x["x"]:.1f}px;top:{x["y"]:.1f}px">'
                               f'<span class="cur-onda"></span>{CURSOR}</div>')
            elif x["tipo"] == "marco":
                r = x["r"]
                fx[win].append(f'<div class="marco marco-{x.get("tono", "azul")}" id="{x["id"]}" '
                               f'style="left:{r[0]-5:.1f}px;top:{r[1]-5:.1f}px;width:{r[2]+10:.1f}px;height:{r[3]+10:.1f}px"></div>')

        globos_html = []
        for x in eventos:
            if x["tipo"] == "globo":
                globos_html.append(
                    f'<div class="globo globo-{x["tono"]}" id="{x["id"]}" style="top:{SLOT_Y[x["slot"]]}px">'
                    f'<span class="g-ico">{icono(x["icono"])}</span><span class="g-txt">'
                    f'<span class="g-etq">{E(x["etq"])}</span><span class="g-main">{E(x["txt"])}</span></span></div>')

        subs_html = []
        for i, g in enumerate(grupos):
            ws = " ".join(f'<span class="sw" id="sw{i}-{j}">{E(w["txt"])}</span>' for j, w in enumerate(g["w"]))
            subs_html.append(f'<div class="sub-grupo" id="sg{i}">{ws}</div>')

        audios = "\n".join(
            f'      <audio id="a-{e["id"]}" src="audio/{e["id"]}.wav" data-start="{e["t"] + LEAD[e["id"]]:.3f}" '
            f'data-duration="{HABLA[e["id"]]:.3f}" data-track-index="{2 + i % 2}" data-volume="1"></audio>'
            for i, e in enumerate(escenas))

        n_prog = sum(1 for e in escenas if e["modo"] not in ("intro", "outro"))
        prog = "".join(f'<div class="seg c{i % 2}"><i></i></div>' for i in range(n_prog))

        intro, outro = self.marca["intro"], self.marca["outro"]
        l1, l2, l3 = (intro["lineas"] + ["", "", ""])[:3]
        intro_doc = (f'<div id="i-doc" data-layout-allow-overflow><img src="{intro["doc"]}.png" alt=""></div>'
                     if intro.get("doc") else "")

        DATOS = {"total": TOTAL, "K": K, "escenas": escenas, "eventos": eventos, "grupos": grupos,
                 "palabras": PAL, "anim": self.ANIMS, "contadores": self.CONTADORES, "ocultos": self.OCULTOS}

        plantilla = (BASE / self.plantilla).read_text()
        out = (plantilla
               .replace("__TOTAL__", f"{TOTAL:.3f}")
               .replace("__PROG__", prog)
               .replace("__ENCABEZADOS__", "\n".join(enc_html))
               .replace("__LIENZOS__", "\n".join(lienzos_html))
               .replace("__CAPAS_NAV__", "\n".join(capas["nav"])).replace("__FX_NAV__", "\n".join(fx["nav"]))
               .replace("__CAPAS_XL__", "\n".join(capas["xl"])).replace("__FX_XL__", "\n".join(fx["xl"]))
               .replace("__GLOBOS__", "\n".join(globos_html))
               .replace("__SUBS__", "\n".join(subs_html))
               .replace("__AUDIOS__", audios)
               .replace("__URL__", E(self.marca["url"]))
               .replace("__INTRO_ETQ__", E(intro["etiqueta"]))
               .replace("__INTRO_L1__", E(l1)).replace("__INTRO_L2__", E(l2)).replace("__INTRO_L3__", E(l3))
               .replace("__INTRO_SUB__", E(intro["sub"]))
               .replace("__INTRO_PILLS__", "".join(f'<span class="i-pill">{E(p)}</span>' for p in intro["pills"]))
               .replace("__INTRO_DOC__", intro_doc)
               .replace("__OUTRO_ETQ__", E(outro["etiqueta"]))
               .replace("__OUTRO_URL__", outro["url_html"])
               .replace("__OUTRO_PILLS__", "".join(f'<span class="o-hora">{E(p)}</span>' for p in outro["pills"]))
               .replace("__OUTRO_MARCA__", E(outro["firma"]))
               .replace("__DATOS__", json.dumps(DATOS, ensure_ascii=False))
               .replace("__WIN_X__", str(WIN_X)).replace("__WIN_Y__", str(WIN_Y)).replace("__WIN_W__", str(WIN_W))
               .replace("__BAR__", str(BAR)).replace("__SCR_W__", str(SCR_W)).replace("__SCR_H__", str(SCR_H)))
        (self.aqui / salida).write_text(out)
        print(f"{salida}: {TOTAL:.1f}s, {len(escenas)} escenas, {len(P.capas)} capas, "
              f"{sum(1 for x in eventos if x['tipo']=='click')} clics, {len(grupos)} grupos de subtítulos")
        for e in escenas:
            print(f"  {e['id']}  {e['t']:6.2f}s  +{e['dur']:.2f}s  {e['modo']}")
        return TOTAL
