<!doctype html>
<!-- PLANTILLA: no editar index.html a mano; editar plantilla_vertical.tpl o el construir.py del video y correr `python3 construir.py`. -->
<html lang="es" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@600;700;800&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;700;800&display=swap" rel="stylesheet" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
      /* Color = significado: azul acción, verde hecho, ámbar aviso, rojo alerta. */
      :root {
        --accion: @@ACCION@@;
        --rojo: #ef4444;   --verde: #10b981;   --ambar: #f59e0b;   --azul: @@MARCA@@;   --teal: @@ACENTO@@;
        --rojo-t: #c0392b; --verde-t: #047857; --ambar-t: #b45309; --azul-t: @@MARCA_OSCURO@@; --teal-t: @@ACENTO_OSCURO@@;
        --canvas: #f4f6fa; --papel: #ffffff;   --superficie-2: #eef2f8; --superficie-3: @@MARCA_CLARO@@;
        --linea: #dce1e8;  --linea-suave: #e9edf2; --linea-dura: #c3cad4;
        --tinta: #16202e;  --tinta-2: #4e5560; --tinta-3: #6b7684;
        --marca: @@MARCA@@;  --marca-hi: @@MARCA_OSCURO@@; --marca-tinte: @@MARCA_CLARO@@;
        --banda: linear-gradient(90deg, @@MARCA@@ 0 62%, @@ACENTO@@ 0 100%);
      }
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { width: 1080px; height: 1920px; overflow: hidden; background: var(--canvas); }
      body { font-family: "Inter", system-ui, sans-serif; color: var(--tinta); }
      .mono, .enc-etq, .g-etq, .win-url, .i-etq, .i-pill, .o-etq, .o-marca, .c-etq, .c-num, .r-etq, .l-num, .x-etq, .o-hora, .a-etq, .a-num { font-family: "JetBrains Mono", ui-monospace, monospace; }
      #root { position: relative; width: 1080px; height: 1920px; overflow: hidden; background: var(--canvas); }

      /* ---------- firma de marca: banda de 4 cuadros ---------- */
      #banda { position: absolute; left: 0; right: 0; top: 0; height: 10px; background: var(--banda); z-index: 90; }

      /* ---------- fondo ---------- */
      #reticula { position: absolute; inset: 0;
        background-image: linear-gradient(to right, rgba(220, 225, 232, 0.75) 2px, transparent 2px),
                          linear-gradient(to bottom, rgba(220, 225, 232, 0.75) 2px, transparent 2px);
        background-size: 72px 72px; background-position: 36px 36px; }
      .brillo { position: absolute; border-radius: 50%; }
      #brillo-a { width: 1300px; height: 1300px; right: -520px; top: -640px;
        background: radial-gradient(circle, rgba(@@MARCA_RGB@@, 0.16) 0%, rgba(@@MARCA_RGB@@, 0) 66%); }
      #brillo-b { width: 1200px; height: 1200px; left: -560px; bottom: -560px;
        background: radial-gradient(circle, rgba(@@ACENTO_RGB@@, 0.16) 0%, rgba(@@ACENTO_RGB@@, 0) 66%); }
      /* marca de agua: la cruz del logotipo, girando muy despacio */
      #marca-fondo { position: absolute; left: -150px; bottom: -130px; width: 620px; height: 620px; opacity: 0.07; }

      /* ---------- progreso (cada segmento toma un color de la banda) ---------- */
      #prog { position: absolute; left: 80px; right: 80px; top: 40px; display: flex; gap: 8px; opacity: 0; }
      .seg { flex: 1; height: 7px; border-radius: 4px; background: var(--superficie-3); overflow: hidden; }
      .seg i { display: block; width: 100%; height: 100%; background: var(--marca); transform: scaleX(0); transform-origin: left center; }
      .seg.c0 i { background: var(--azul); } .seg.c1 i { background: var(--teal); }

      /* ---------- encabezado ---------- */
      .enc { position: absolute; left: 80px; top: 84px; width: 560px; opacity: 0; z-index: 5; }
      .enc.ancho { width: 1760px; }
      .enc-etq { display: flex; align-items: center; gap: 12px; font: 700 20px "JetBrains Mono", monospace; letter-spacing: 0.18em; color: var(--azul-t); }
      .enc-banda { display: inline-flex; gap: 3px; }
      .enc-banda i { width: 11px; height: 11px; border-radius: 2.6px; display: block; }
      .enc-banda i:nth-child(1) { background: var(--azul); } .enc-banda i:nth-child(2) { background: var(--teal); }
      .enc-tit { font: 800 58px/1.0 "Montserrat", "Inter", sans-serif; letter-spacing: -0.03em; color: var(--tinta); margin: 14px 0 12px; }
      .enc-sub { font: 500 24px/1.25 "Inter", sans-serif; color: var(--tinta-2); }
      .fantasma { position: absolute; left: 60px; bottom: 96px; font: 800 300px/0.8 "Montserrat", "Inter", sans-serif;
        letter-spacing: -0.06em; color: rgba(78, 85, 96, 0.09); opacity: 0; z-index: 1; }

      /* ---------- ventana del navegador / hoja ancha ---------- */
      .win { position: absolute; left: __WIN_X__px; top: __WIN_Y__px; width: __WIN_W__px; z-index: 10; opacity: 0;
        border-radius: 18px; background: var(--tinta); padding: 0 0 6px; box-shadow: 0 50px 110px rgba(17, 19, 24, 0.26), 0 14px 32px rgba(17, 19, 24, 0.15); }
      .win-barra { height: __BAR__px; display: flex; align-items: center; gap: 14px; padding: 0 20px; }
      .win-luz { width: 13px; height: 13px; border-radius: 50%; background: #3a4049; }
      .win-luz:nth-child(1) { background: #ef4444; } .win-luz:nth-child(2) { background: #f59e0b; } .win-luz:nth-child(3) { background: #10b981; }
      .win-url { flex: 1; margin-left: 10px; height: 30px; border-radius: 8px; background: #2a2f37; color: #c3cad4;
        font: 500 16px "JetBrains Mono", monospace; display: flex; align-items: center; padding: 0 16px; gap: 10px; letter-spacing: 0.02em; }
      .win-url svg { width: 15px; height: 15px; }
      .pantalla { position: relative; margin: 0 6px; width: __SCR_W__px; height: __SCR_H__px; overflow: hidden; background: var(--canvas); border-radius: 0 0 12px 12px; }
      #win-xl .win-barra { display: none; }
      #win-xl { padding-top: 6px; }
      #win-xl .pantalla { border-radius: 12px; }
      .capa { position: absolute; inset: 0; opacity: 0; }
      .hoja { position: absolute; left: 0; top: 0; width: __SCR_W__px; transform-origin: 0 0; }
      .hoja img { display: block; width: 100%; }
      /* tapa el texto de un campo para "escribirlo" despues (barre de derecha a izquierda) */
      .mask { position: absolute; background: var(--papel); transform-origin: right center; }

      /* cursor, clic, marcos */
      .fxcapa { position: absolute; inset: 0; transform-origin: 0 0; pointer-events: none; z-index: 20; }
      .cur { position: absolute; width: 0; height: 0; z-index: 30; opacity: 0; }
      .cur svg { position: absolute; left: -3px; top: -2px; width: 34px; height: 34px; filter: drop-shadow(0 3px 5px rgba(17, 19, 24, 0.45)); }
      .cur-onda { position: absolute; left: -30px; top: -30px; width: 60px; height: 60px; border-radius: 50%; border: 5px solid var(--azul); opacity: 0; }
      .marco { position: absolute; border: 4px solid var(--azul-t); border-radius: 12px; opacity: 0; z-index: 25; box-shadow: 0 0 0 6px rgba(@@MARCA_RGB@@, 0.18); }
      .marco-azul  { border-color: var(--accion);  box-shadow: 0 0 0 6px color-mix(in srgb, var(--accion) 18%, transparent); }
      .marco-verde { border-color: var(--verde-t); box-shadow: 0 0 0 6px rgba(16, 185, 129, 0.22); }
      .marco-ambar { border-color: var(--ambar-t); box-shadow: 0 0 0 6px rgba(245, 158, 11, 0.22); }
      .marco-rojo  { border-color: var(--rojo-t);  box-shadow: 0 0 0 6px rgba(239, 68, 68, 0.18); }
      .marco-tinta { border-color: var(--tinta);   box-shadow: 0 0 0 6px rgba(17, 19, 24, 0.14); }

      /* ---------- globos (columna izquierda) ---------- */
      .globo { position: absolute; left: 80px; display: flex; align-items: center; gap: 16px; padding: 14px 24px 14px 14px;
        background: var(--papel); border: 3px solid var(--azul-t); border-radius: 22px; width: 560px; opacity: 0; z-index: 50;
        box-shadow: 0 20px 46px rgba(17, 19, 24, 0.16); }
      .g-ico { width: 58px; height: 58px; border-radius: 16px; display: grid; place-items: center; color: var(--papel); background: var(--azul-t); flex: none; }
      .g-ico svg { width: 32px; height: 32px; }
      .g-etq { display: block; font: 700 17px "JetBrains Mono", monospace; letter-spacing: 0.14em; color: var(--tinta-2); }
      .g-main { display: block; font: 700 26px/1.15 "Montserrat", "Inter", sans-serif; color: var(--tinta); letter-spacing: -0.01em; }
      .globo-azul  { border-color: var(--accion); }  .globo-azul .g-ico  { background: var(--accion); }
      .globo-verde { border-color: var(--verde-t); } .globo-verde .g-ico { background: var(--verde-t); }
      .globo-ambar { border-color: var(--ambar-t); } .globo-ambar .g-ico { background: var(--ambar-t); }
      .globo-rojo  { border-color: var(--rojo-t); }  .globo-rojo .g-ico  { background: var(--rojo-t); }
      .globo-tinta { border-color: var(--tinta); }   .globo-tinta .g-ico { background: var(--tinta); }

      /* ---------- intro ---------- */
      #intro { position: absolute; left: 80px; top: 150px; width: 1000px; display: flex; flex-direction: column; gap: 26px; z-index: 6; }
      #i-logo { height: 96px; }
      #i-logo img { height: 96px; width: auto; display: block; }
      .i-etq { font: 700 24px "JetBrains Mono", monospace; letter-spacing: 0.28em; color: var(--azul-t); }
      .i-linea { display: block; overflow: hidden; padding-bottom: 6px; }
      .i-linea span { display: block; font: 800 104px/1.0 "Montserrat", "Inter", sans-serif; letter-spacing: -0.045em; color: var(--tinta); }
      #i-l3 span { color: var(--azul); }
      #i-sub { font: 500 32px/1.3 "Inter", sans-serif; color: var(--tinta-2); max-width: 900px; }
      .i-pills { display: flex; gap: 14px; }
      .i-pill { font: 700 22px "JetBrains Mono", monospace; letter-spacing: 0.12em; padding: 14px 24px;
        border: 3px solid var(--linea-dura); border-radius: 40px; color: var(--tinta-2); background: var(--papel); }
      #i-doc { position: absolute; right: 90px; top: 110px; width: 640px; z-index: 5; opacity: 0;
        border-radius: 10px; box-shadow: 0 50px 100px rgba(17, 19, 24, 0.28); transform: rotate(4deg); }
      #i-doc img { display: block; width: 100%; border-radius: 10px; }

      /* ---------- lienzos de escena completa ---------- */
      .lienzo { position: absolute; left: 80px; top: 330px; width: 1760px; height: 560px; opacity: 0; z-index: 6; }
      .cards { display: flex; gap: 32px; height: 100%; }
      .card { flex: 1; background: var(--papel); border: 3px solid var(--linea); border-radius: 28px; padding: 40px 44px; display: flex; flex-direction: column; gap: 14px;
        box-shadow: 0 20px 50px rgba(17, 19, 24, 0.07); }
      .card .c-ico { width: 72px; height: 72px; border-radius: 20px; background: var(--tinta-2); color: var(--papel); display: grid; place-items: center; }
      .card .c-ico svg { width: 40px; height: 40px; }
      .card.azul  { border-color: var(--azul-t); }  .card.azul .c-ico  { background: var(--azul-t); }
      .card.verde { border-color: var(--verde-t); } .card.verde .c-ico { background: var(--verde-t); }
      .card.ambar { border-color: var(--ambar-t); } .card.ambar .c-ico { background: var(--ambar-t); }
      .card.rojo  { border-color: var(--rojo-t); }  .card.rojo .c-ico  { background: var(--rojo-t); }
      .c-etq { font: 700 19px "JetBrains Mono", monospace; letter-spacing: 0.16em; color: var(--tinta-2); margin-top: 10px; }
      .c-tit { font: 800 40px/1.05 "Montserrat", "Inter", sans-serif; letter-spacing: -0.03em; color: var(--tinta); }
      .c-num { font: 800 64px/1 "JetBrains Mono", monospace; letter-spacing: -0.04em; color: var(--azul-t); margin-top: 8px; font-variant-numeric: tabular-nums; }
      .c-num::after { content: attr(data-n); }
      .c-sub { font: 500 24px/1.3 "Inter", sans-serif; color: var(--tinta-2); }
      .c-lista { list-style: none; display: flex; flex-direction: column; gap: 10px; margin-top: 6px; }
      .c-lista li { font: 600 24px/1.25 "Inter", sans-serif; color: var(--tinta); display: flex; gap: 12px; align-items: flex-start; }
      .c-lista li::before { content: ""; width: 12px; height: 12px; border-radius: 3px; background: var(--azul); flex: none; margin-top: 10px; }

      /* tres cajas + aviso */
      .regla { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 32px; }
      .r-caja { background: var(--papel); border: 3px solid var(--linea); border-radius: 26px; padding: 34px 38px; display: flex; flex-direction: column; gap: 10px; }
      .r-etq { font: 700 19px "JetBrains Mono", monospace; letter-spacing: 0.16em; color: var(--azul-t); }
      .r-tit { font: 800 36px/1.05 "Montserrat", "Inter", sans-serif; letter-spacing: -0.03em; }
      .r-txt { font: 500 25px/1.3 "Inter", sans-serif; color: var(--tinta-2); }
      .aviso { margin-top: 30px; display: flex; align-items: center; gap: 24px; background: var(--papel); border: 3px solid var(--ambar-t); border-radius: 26px; padding: 26px 34px;
        box-shadow: 0 20px 46px rgba(17, 19, 24, 0.12); }
      .aviso .g-ico { background: var(--ambar-t); width: 66px; height: 66px; }
      .aviso .a-etq { font: 700 19px "JetBrains Mono", monospace; letter-spacing: 0.16em; color: var(--ambar-t); }
      .aviso .a-txt { font: 700 30px/1.2 "Inter", sans-serif; color: var(--tinta); }
      .aviso .a-num { margin-left: auto; font: 800 46px/1 "JetBrains Mono", monospace; letter-spacing: -0.03em; color: var(--ambar-t); white-space: nowrap; font-variant-numeric: tabular-nums; }

      /* lista numerada de dos columnas */
      .lista2 { list-style: none; display: grid; grid-template-columns: 1fr 1fr; gap: 20px 32px; }
      .l-fila { display: flex; align-items: center; gap: 24px; padding: 22px 30px 22px 22px; background: var(--papel); border: 3px solid var(--linea); border-radius: 24px;
        box-shadow: 0 14px 30px rgba(17, 19, 24, 0.07); }
      .l-num { width: 62px; height: 62px; border-radius: 16px; background: var(--tinta-2); color: var(--papel); flex: none; font: 800 30px "JetBrains Mono", monospace; display: grid; place-items: center; }
      .l-fila:nth-child(2n+1) .l-num { background: var(--azul-t); } .l-fila:nth-child(2n+2) .l-num { background: var(--teal-t); }
      .l-txt { flex: 1; font: 700 28px/1.15 "Inter", sans-serif; color: var(--tinta); }
      .l-txt small { display: block; font: 500 21px/1.2 "Inter", sans-serif; color: var(--tinta-2); margin-top: 4px; }
      .l-ico { width: 40px; height: 40px; color: var(--azul-t); flex: none; }

      /* ---------- cierre ---------- */
      #outro { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 28px; opacity: 0; z-index: 6; }
      .o-etq { font: 700 24px "JetBrains Mono", monospace; letter-spacing: 0.28em; color: var(--azul-t); }
      #o-url { font: 800 84px/1 "Montserrat", "Inter", sans-serif; letter-spacing: -0.045em; color: var(--tinta); }
      #o-url span { color: var(--azul-t); }
      .o-horas { display: flex; gap: 22px; }
      .o-hora { font: 700 30px "JetBrains Mono", monospace; letter-spacing: 0.1em; padding: 16px 30px; border: 3px solid var(--linea-dura); border-radius: 40px; color: var(--tinta-2); background: var(--papel); }
      .o-marca { display: flex; align-items: center; gap: 16px; font: 700 22px "JetBrains Mono", monospace; letter-spacing: 0.24em; color: var(--tinta-2); margin-top: 30px; }
      .o-logo { height: 44px; width: auto; display: block; }

      /* ---------- subtitulos ---------- */
      #sub-panel { position: absolute; left: 80px; right: 80px; bottom: 34px; height: 106px; background: var(--tinta); border-radius: 24px; z-index: 80; opacity: 0;
        box-shadow: 0 20px 50px rgba(17, 19, 24, 0.3); overflow: hidden; }
      #sub-panel::before { content: ""; position: absolute; left: 0; right: 0; top: 0; height: 5px; background: var(--banda); }
      .sub-grupo { position: absolute; inset: 0; display: flex; flex-wrap: wrap; align-content: center; justify-content: center; gap: 0 12px; padding: 0 48px;
        font: 700 36px/1.2 "Inter", sans-serif; color: #8b93a0; text-align: center; opacity: 0; }

      #fundido { position: absolute; inset: 0; background: var(--tinta); opacity: 0; z-index: 100; }
    
      /* ============================================================
         VERTICAL 1080x1920 (celular): solo lo que cambia de la horizontal.
         Arriba encabezado, al centro el teléfono, abajo globo y subtítulos.
         ============================================================ */
      .enc, .enc.ancho { top: 76px; width: 920px; }
      .enc-etq { font-size: 25px; }
      .enc-tit { font-size: 70px; margin: 12px 0 10px; white-space: nowrap; }
      .enc-sub { font-size: 32px; }
      .fantasma { left: auto; right: 40px; top: 90px; bottom: auto; font-size: 240px; }
      .win { border-radius: 44px; padding-bottom: 6px; }
      .win-barra { padding: 0 26px; }
      .win-luz { display: none; }
      .win-url { margin-left: 0; justify-content: center; font-size: 21px; letter-spacing: 0; height: 34px; }
      .pantalla { border-radius: 0 0 38px 38px; }
      .globo { width: 920px; padding: 18px 30px 18px 18px; gap: 22px; }
      .g-ico { width: 78px; height: 78px; border-radius: 20px; }
      .g-ico svg { width: 44px; height: 44px; }
      .g-etq { font-size: 23px; }
      .g-main { font-size: 37px; overflow-wrap: anywhere; }
      #intro { top: 470px; width: 920px; gap: 36px; }
      #i-logo, #i-logo img { height: 140px; }
      .i-etq { font-size: 27px; }
      .i-linea span { font-size: 138px; }
      #i-sub { font-size: 42px; }
      .i-pills { flex-wrap: wrap; }
      .i-pill { font-size: 28px; }
      #outro { padding: 0 80px 160px; gap: 40px; }
      .o-etq { font-size: 28px; }
      #o-url { font-size: 120px; text-align: center; }
      #o-url span { display: block; font-size: 60px; line-height: 1.1; letter-spacing: -0.01em; margin-top: 14px; }
      .o-horas { flex-direction: column; align-items: stretch; text-align: center; }
      .o-hora { font-size: 36px; }
      .o-marca { flex-direction: column; font-size: 24px; letter-spacing: 0.12em; }
      .o-logo { height: 90px; }
      #sub-panel { bottom: 60px; height: 170px; }
      .sub-grupo { font-size: 43px; padding: 0 30px; gap: 0 13px; }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="__TOTAL__" data-width="1080" data-height="1920">
      <div id="reticula"></div>
      <div class="brillo" id="brillo-a"></div>
      <div class="brillo" id="brillo-b"></div>
      <svg id="marca-fondo" viewBox="0 0 32 32" data-layout-ignore>
        <rect x="2" y="2" width="20" height="20" rx="5" fill="@@MARCA@@"/>
        <rect x="18" y="18" width="12" height="12" rx="3" fill="@@ACENTO@@"/>
      </svg>
      <div id="banda"></div>

      <div id="prog">__PROG__</div>

      __ENCABEZADOS__

      <div id="intro">
        <div id="i-logo"><img src="logo.png" alt=""></div>
        <div class="i-etq">__INTRO_ETQ__</div>
        <div>
          <span class="i-linea" id="i-l1"><span>__INTRO_L1__</span></span>
          <span class="i-linea" id="i-l2"><span>__INTRO_L2__</span></span>
          <span class="i-linea" id="i-l3"><span>__INTRO_L3__</span></span>
        </div>
        <div id="i-sub">__INTRO_SUB__</div>
        <div class="i-pills">__INTRO_PILLS__</div>
      </div>
      __INTRO_DOC__

      __LIENZOS__

      <div class="win" id="win-nav" data-layout-allow-overflow>
        <div class="win-barra"><span class="win-luz"></span><span class="win-luz"></span><span class="win-luz"></span>
          <div class="win-url"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><rect x="5.5" y="10.5" width="13" height="9.5" rx="2"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5"/></svg><span id="url-txt">__URL__</span></div></div>
        <div class="pantalla" id="pantalla-nav">
          __CAPAS_NAV__
          <div class="fxcapa" id="fx-nav">
          __FX_NAV__
          </div>
        </div>
      </div>
      <div class="win" id="win-xl" data-layout-allow-overflow>
        <div class="win-barra"></div>
        <div class="pantalla" id="pantalla-xl">
          __CAPAS_XL__
          <div class="fxcapa" id="fx-xl">
          __FX_XL__
          </div>
        </div>
      </div>

      __GLOBOS__

      <div id="outro">
        <div class="o-etq">__OUTRO_ETQ__</div>
        <div id="o-url">__OUTRO_URL__</div>
        <div class="o-horas">__OUTRO_PILLS__</div>
        <div class="o-marca">
          <img class="o-logo" src="logo.png" alt="">
          __OUTRO_MARCA__
        </div>
      </div>

      <div id="sub-panel">
        __SUBS__
      </div>

      <div id="fundido"></div>

__AUDIOS__
    </div>

    <script>
      (function () {
        window.__timelines = window.__timelines || {};
        var D = __DATOS__;
        var K = D.K, TOTAL = D.total;
        var tl = gsap.timeline({ paused: true });
        var $ = function (id) { return document.getElementById(id); };
        var esc = {}; D.escenas.forEach(function (e, i) { e.i = i; esc[e.id] = e; });
        var PRIMERA = D.escenas[0], ULTIMA = D.escenas[D.escenas.length - 1];
        /* T2 = fin de la intro; TFIN = inicio del cierre */
        var T2 = D.escenas.length > 1 ? D.escenas[1].t : TOTAL;
        var TFIN = ULTIMA.modo === "outro" ? ULTIMA.t : TOTAL;
        function veces(ciclo) { return Math.max(0, Math.ceil(TOTAL / ciclo) - 1); }
        function fi(el, from, to, t) { if (typeof el === "string" && !document.querySelector(el)) return; to.immediateRender = false; tl.fromTo(el, from, to, t); }
        function mata(el, t) { tl.set(el, { visibility: "hidden" }, t); }

        /* ---- fondo ---- */
        tl.to("#brillo-a", { x: -80, y: 60, scale: 1.08, duration: 7, ease: "sine.inOut", yoyo: true, repeat: veces(7) }, 0);
        tl.to("#brillo-b", { x: 60, y: -40, duration: 8.5, ease: "sine.inOut", yoyo: true, repeat: veces(8.5) }, 0);
        tl.to("#marca-fondo", { rotation: 180, duration: TOTAL, ease: "none" }, 0);
        tl.to("#reticula", { backgroundPosition: "108px 36px", duration: TOTAL, ease: "none" }, 0);

        /* ---- intro ---- */
        if (PRIMERA.modo === "intro") {
          fi("#i-logo img", { opacity: 0, y: 30, scale: 0.9 }, { opacity: 1, y: 0, scale: 1, duration: 0.7, ease: "expo.out" }, 0.15);
          fi("#intro .i-etq", { opacity: 0, letterSpacing: "0.6em" }, { opacity: 1, letterSpacing: "0.28em", duration: 0.8, ease: "power2.out" }, 0.3);
          fi(".i-linea span", { yPercent: 105 }, { yPercent: 0, duration: 0.75, ease: "expo.out", stagger: 0.12 }, 0.45);
          fi("#i-sub", { opacity: 0, x: -36 }, { opacity: 1, x: 0, duration: 0.6, ease: "power3.out" }, 1.0);
          fi(".i-pill", { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.5, ease: "back.out(1.8)", stagger: 0.09 }, 1.25);
          if ($("i-doc")) {
            fi("#i-doc", { opacity: 0, y: 120, rotation: 10 }, { opacity: 1, y: 0, rotation: 4, duration: 1.0, ease: "expo.out" }, 0.7);
            tl.to("#i-doc", { y: -12, duration: 3, ease: "sine.inOut", yoyo: true, repeat: Math.ceil(T2 / 3) }, 1.7);
            tl.to("#i-doc", { y: 200, opacity: 0, duration: 0.5, ease: "power3.in" }, T2 - 0.45);
            mata("#i-doc", T2 + 0.1);
          }
          tl.to("#intro", { y: -120, opacity: 0, filter: "blur(10px)", duration: 0.5, ease: "power3.in" }, T2 - 0.45);
          mata("#intro", T2 + 0.1);
        }

        /* ---- progreso ---- */
        var segs = document.querySelectorAll("#prog .seg i");
        if (segs.length) {
          fi("#prog", { opacity: 0, y: -20 }, { opacity: 1, y: 0, duration: 0.5, ease: "power2.out" }, T2);
          D.escenas.filter(function (e) { return e.modo !== "intro" && e.modo !== "outro"; }).forEach(function (e, k) {
            if (segs[k]) fi(segs[k], { scaleX: 0 }, { scaleX: 1, duration: 0.7, ease: "power2.inOut" }, e.t + 0.2);
          });
          tl.to("#prog", { opacity: 0, duration: 0.3, ease: "power1.in" }, TFIN - 0.3);
          mata("#prog", TFIN + 0.05);
        }

        /* ---- encabezados ---- */
        D.escenas.forEach(function (e) {
          var enc = $("enc-" + e.id), fan = $("fan-" + e.id);
          if (!enc) return;
          var sig = D.escenas[e.i + 1] || { t: TOTAL }, t = e.t;
          fi(enc, { opacity: 0, y: 50, filter: "blur(8px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.6, ease: "expo.out" }, t + 0.05);
          fi(enc.querySelector(".enc-etq"), { x: -40 }, { x: 0, duration: 0.5, ease: "power3.out" }, t + 0.08);
          fi(enc.querySelectorAll(".enc-banda i"), { scale: 0 }, { scale: 1, duration: 0.4, ease: "back.out(3)", stagger: 0.05 }, t + 0.2);
          fi(enc.querySelector(".enc-tit"), { x: -60 }, { x: 0, duration: 0.7, ease: "power4.out" }, t + 0.1);
          fi(enc.querySelector(".enc-sub"), { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.5, ease: "sine.out" }, t + 0.35);
          fi(fan, { opacity: 0, y: 120 }, { opacity: 1, y: 0, duration: 1.1, ease: "power2.out" }, t);
          tl.to(fan, { y: -20, duration: Math.max(0.2, e.dur - 1.2), ease: "none" }, t + 1.1);
          tl.to(enc, { opacity: 0, y: -40, filter: "blur(8px)", duration: 0.4, ease: "power2.in" }, sig.t - 0.3);
          tl.to(fan, { opacity: 0, y: -120, duration: 0.4, ease: "power2.in" }, sig.t - 0.3);
          mata(enc, sig.t + 0.12); mata(fan, sig.t + 0.12);
        });

        /* ---- ventanas: aparecen y desaparecen por escena segun su modo ---- */
        var modoPrev = "intro";
        D.escenas.forEach(function (e) {
          ["nav", "xl"].forEach(function (m) {
            var w = $("win-" + m);
            if (e.modo === m && modoPrev !== m) {
              fi(w, { opacity: 0, y: 70, scale: 0.96 }, { opacity: 1, y: 0, scale: 1, duration: 0.7, ease: "expo.out" }, e.t - 0.15);
            }
            if (e.modo !== m && modoPrev === m) {
              tl.to(w, { opacity: 0, y: 60, scale: 0.97, duration: 0.4, ease: "power2.in" }, e.t - 0.45);
            }
          });
          modoPrev = e.modo;
        });
        tl.to("#win-nav", { y: -4, duration: 3, ease: "sine.inOut", yoyo: true, repeat: veces(3) }, 0);

        /* ---- lienzos de escena completa ---- */
        D.escenas.forEach(function (e) {
          var l = $("lienzo-" + e.id);
          if (!l) return;
          var sig = D.escenas[e.i + 1] || { t: TOTAL };
          fi(l, { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "sine.out" }, e.t + 0.1);
          tl.to(l, { opacity: 0, y: -40, duration: 0.4, ease: "power2.in" }, sig.t - 0.35);
          mata(l, sig.t + 0.1);
        });

        /* Entradas por elemento de lienzo, disparadas por palabra ancla.
           construir.py llena D.anim con {sel, t, efecto, stagger?}. */
        var EFECTOS = {
          sube:    [{ opacity: 0, y: 90 }, { opacity: 1, y: 0, duration: 0.7, ease: "back.out(1.4)" }],
          baja:    [{ opacity: 0, y: -70 }, { opacity: 1, y: 0, duration: 0.6, ease: "expo.out" }],
          izq:     [{ opacity: 0, x: -60 }, { opacity: 1, x: 0, duration: 0.6, ease: "power3.out" }],
          der:     [{ opacity: 0, x: 60 }, { opacity: 1, x: 0, duration: 0.6, ease: "back.out(1.5)" }],
          escala:  [{ opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.7, ease: "power4.out" }],
          aparece: [{ opacity: 0 }, { opacity: 1, duration: 0.45, ease: "sine.out" }]
        };
        (D.anim || []).forEach(function (a) {
          var par = EFECTOS[a.efecto] || EFECTOS.aparece;
          var to = Object.assign({}, par[1]);
          if (a.stagger) to.stagger = a.stagger;
          fi(a.sel, par[0], to, a.t);
        });
        (D.ocultos || []).forEach(function (sel) { tl.set(sel, { opacity: 0 }, 0); });

        /* Contador sin callbacks (seek() los suprime): escalera de set() con el
           numero ya formateado, leido por CSS con attr(data-n). */
        function cuenta(sel, fin, t, d) {
          var el = document.querySelector(sel);
          if (!el) return;
          var pasos = 22, ease = gsap.parseEase("power2.out");
          for (var i = 0; i <= pasos; i++) {
            var v = Math.round(fin * ease(i / pasos));
            tl.set(el, { attr: { "data-n": v.toLocaleString("es-MX") } }, t + d * i / pasos);
          }
        }
        (D.contadores || []).forEach(function (c) { cuenta(c.sel, c.fin, c.t, c.d); });

        /* ---- eventos dentro de la ventana ---- */
        D.eventos.forEach(function (e) {
          var el;
          switch (e.tipo) {
            case "img":
              el = $(e.capa);
              tl.set(el.firstElementChild, { x: 0, y: -e.scroll * K, scale: 1 }, Math.max(0, e.t - 0.01));
              if (e.fade > 0) fi(el, { opacity: 0 }, { opacity: 1, duration: e.fade, ease: "sine.inOut" }, e.t);
              else tl.set(el, { opacity: 1 }, e.t);
              if (e.prev) tl.set($(e.prev), { opacity: 0 }, e.t + Math.max(e.fade, 0.02) + 0.02);
              break;
            case "scroll":
              tl.to($(e.capa).firstElementChild, { y: -e.y * K, duration: e.d, ease: "power2.inOut" }, e.t);
              break;
            case "zoom":
              el = $(e.capa).firstElementChild;
              var fxl = $("fx-" + e.win);
              tl.to(el, { x: e.x, y: e.y, scale: e.s, duration: e.d, ease: "power2.inOut" }, e.t);
              tl.to(fxl, { x: e.x, y: e.y + e.scroll * K * e.s, scale: e.s, duration: e.d, ease: "power2.inOut" }, e.t);
              tl.to(el, { x: 0, y: -e.scroll * K, scale: 1, duration: e.d, ease: "power2.inOut" }, e.fin);
              tl.to(fxl, { x: 0, y: 0, scale: 1, duration: e.d, ease: "power2.inOut" }, e.fin);
              break;
            case "click":
              el = $(e.id);
              var onda = el.querySelector(".cur-onda"), svg = el.querySelector("svg");
              fi(el, { opacity: 0, x: 60, y: 90 }, { opacity: 1, x: 0, y: 0, duration: 0.55, ease: "power3.out" }, e.t - 0.6);
              tl.to(svg, { scale: 0.82, duration: 0.09, ease: "power1.in" }, e.t);
              tl.to(svg, { scale: 1, duration: 0.16, ease: "power2.out" }, e.t + 0.09);
              fi(onda, { opacity: 0.95, scale: 0.3 }, { opacity: 0, scale: 2.2, duration: 0.6, ease: "expo.out" }, e.t);
              tl.to(el, { opacity: 0, duration: 0.3, ease: "power1.in" }, e.t + 0.55);
              mata(el, e.t + 0.9);
              break;
            case "marco":
              el = $(e.id);
              fi(el, { opacity: 0, scale: 1.06 }, { opacity: 1, scale: 1, duration: 0.28, ease: "back.out(2)" }, e.t);
              tl.to(el, { opacity: 0, duration: 0.22, ease: "power1.in" }, e.t + e.d);
              mata(el, e.t + e.d + 0.24);
              break;
            case "escribe":
              tl.to($(e.mask), { scaleX: 0, duration: e.d, ease: "steps(9)" }, e.t);
              break;
            case "globo":
              el = $(e.id);
              fi(el, { opacity: 0, x: -70, scale: 0.9 }, { opacity: 1, x: 0, scale: 1, duration: 0.5, ease: "back.out(1.6)" }, e.t);
              fi(el.querySelector(".g-ico"), { rotation: -25, scale: 0.4 }, { rotation: 0, scale: 1, duration: 0.55, ease: "expo.out" }, e.t + 0.08);
              tl.to(el, { opacity: 0, scale: 0.95, duration: 0.2, ease: "power2.in" }, e.fin);
              mata(el, e.fin + 0.22);
              break;
          }
        });

        /* ---- subtitulos ---- */
        fi("#sub-panel", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.5, ease: "power3.out" }, 0.7);
        D.grupos.forEach(function (g, i) {
          var el = $("sg" + i);
          fi(el, { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.2, ease: "power2.out" }, g.s);
          g.w.forEach(function (w, j) {
            var sw = $("sw" + i + "-" + j);
            tl.set(sw, { color: "#8fb0ff" }, w.s);          /* palabra activa: azul de marca aclarado sobre tinta */
            tl.set(sw, { color: "#f4f6f8" }, Math.max(w.s + 0.05, w.e));
          });
          tl.to(el, { opacity: 0, duration: 0.12, ease: "power2.in" }, g.e - 0.12);
          tl.set(el, { opacity: 0, visibility: "hidden" }, g.e);
        });

        /* ---- cierre ---- */
        if (ULTIMA.modo === "outro") {
          var wo = D.palabras;
          var tUrl = wo.outro_url != null ? wo.outro_url : TFIN + 0.4;
          var tPills = wo.outro_pills != null ? wo.outro_pills : TFIN + 0.9;
          fi("#outro", { opacity: 0 }, { opacity: 1, duration: 0.4, ease: "sine.out" }, TFIN + 0.05);
          fi("#outro .o-etq", { opacity: 0, letterSpacing: "0.6em" }, { opacity: 1, letterSpacing: "0.28em", duration: 0.7, ease: "power2.out" }, TFIN + 0.1);
          fi("#o-url", { opacity: 0, y: 60, scale: 0.9 }, { opacity: 1, y: 0, scale: 1, duration: 0.7, ease: "expo.out" }, tUrl - 0.2);
          fi(".o-hora", { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.5, ease: "back.out(2)", stagger: 0.15 }, tPills - 0.1);
          fi(".o-marca", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.5, ease: "sine.out" }, tUrl + 1.2);
          fi(".o-logo", { opacity: 0, scale: 0.8 }, { opacity: 1, scale: 1, duration: 0.5, ease: "back.out(2)" }, tUrl + 1.35);
          tl.set("#o-url, .o-hora, .o-marca", { opacity: 0 }, 0);
        }
        tl.to("#sub-panel", { opacity: 0, y: 30, duration: 0.4, ease: "power2.in" }, TOTAL - 1.5);
        mata("#sub-panel", TOTAL - 1.05);
        fi("#fundido", { opacity: 0 }, { opacity: 1, duration: 0.9, ease: "power1.inOut" }, TOTAL - 1.0);

        /* autolint de subtitulos */
        D.grupos.forEach(function (g, i) {
          tl.seek(g.e + 0.01);
          var cs = window.getComputedStyle($("sg" + i));
          if (cs.opacity !== "0" && cs.visibility !== "hidden") console.warn("[caption-lint] grupo " + i + " visible en " + (g.e + 0.01).toFixed(2));
        });
        tl.seek(0);

        window.__timelines["main"] = tl;
      })();
    </script>
  </body>
</html>
