// Capturas de los videos: abrir la app local, llenar formularios respetando React,
// medir cajas (@2x) y guardar PNG + cajas.json. Cada video importa de aquí en su capturar.mjs.
//   BASE=http://localhost:3041 NODE_PATH=<carpeta con puppeteer-core>/node_modules node capturar.mjs
import { createRequire } from "module";
import { mkdir, writeFile, readFile } from "fs/promises";
import { resolve, dirname } from "path";
import { fileURLToPath } from "url";

const require = createRequire(process.env.NODE_PATH ? resolve(process.env.NODE_PATH, "x.js") : import.meta.url);
const puppeteer = require("puppeteer-core");

const AQUI = dirname(fileURLToPath(import.meta.url));
const RAIZ = resolve(AQUI, "..");
export const BASE = process.env.BASE ?? "";
// Las capturas crean y borran datos: nunca contra un servidor real.
if (!/^http:\/\/(localhost|127\.0\.0\.1)[:/]/.test(BASE)) throw new Error("BASE debe ser la app local, p. ej. http://localhost:3041");

export const lanzar = () => puppeteer.launch({ channel: "chrome", headless: "new", args: ["--hide-scrollbars", "--lang=es-MX"] });

export const espera = (ms) => new Promise((r) => setTimeout(r, ms));
const CAJAS = {};

/** Página nueva con sesión propia. Celular: { ancho: 412, alto: 760, movil: true }. */
export async function pagina(browser, { ancho = 1440, alto = 900, movil = false } = {}) {
  const page = await (await browser.createBrowserContext()).newPage();
  page.on("dialog", (d) => d.accept());
  await page.setViewport({ width: ancho, height: alto, deviceScaleFactor: 2, isMobile: movil, hasTouch: movil });
  // El indicador de desarrollo de Next no debe salir en las tomas.
  await page.evaluateOnNewDocument(() => document.addEventListener("DOMContentLoaded", () => {
    const css = document.createElement("style");
    css.textContent = "nextjs-portal{display:none!important}";
    document.head.appendChild(css);
  }));
  return page;
}

/** Falla si la pantalla no muestra el texto que el video narra. */
export async function exige(page, texto) {
  await page.waitForFunction((t) => document.body.innerText.includes(t), { timeout: 15000 }, texto)
    .catch(() => { throw new Error(`falta «${texto}» en ${page.url()}`); });
}

export async function ir(page, ruta) {
  await page.goto(`${BASE}${ruta}`, { waitUntil: "networkidle0" });
  await espera(350);
}

/** Escribe respetando React (setter nativo + eventos). */
export async function set(page, selector, valor) {
  const ok = await page.evaluate((sel, val) => {
    const el = document.querySelector(sel);
    if (!el) return false;
    const proto = el instanceof HTMLTextAreaElement ? HTMLTextAreaElement.prototype
      : el instanceof HTMLSelectElement ? HTMLSelectElement.prototype : HTMLInputElement.prototype;
    Object.getOwnPropertyDescriptor(proto, "value").set.call(el, val);
    el.dispatchEvent(new Event("input", { bubbles: true }));
    el.dispatchEvent(new Event("change", { bubbles: true }));
    return true;
  }, selector, valor);
  if (!ok) throw new Error(`campo no encontrado: ${selector}`);
}

export async function llenar(page, campos) {
  for (const [name, valor] of Object.entries(campos)) {
    const sel = `[name="${name}"]`;
    const tipo = await page.evaluate((s) => document.querySelector(s)?.tagName, sel);
    if (tipo === "SELECT") await page.select(sel, valor);
    else await set(page, sel, valor);
  }
}

export async function marcar(page, name, on = true) {
  await page.evaluate((n, v) => {
    const el = document.querySelector(`input[name="${n}"]`);
    if (el && el.checked !== v) el.click();
  }, name, on);
}

/** Clic en el primer botón o enlace cuyo texto contenga `texto`. */
export async function clic(page, texto, { navega = true, tag = "button, a" } = {}) {
  const ok = await page.evaluate((t, tg) => {
    const el = [...document.querySelectorAll(tg)].find((e) => e.textContent.trim().includes(t));
    if (!el) return false;
    el.scrollIntoView({ block: "center" });
    el.click();
    return true;
  }, texto, tag);
  if (!ok) throw new Error(`no encontré «${texto}»`);
  if (navega) await page.waitForNavigation({ waitUntil: "networkidle0", timeout: 20000 }).catch(() => {});
  await espera(500);
}

/**
 * Mide elementos para cajas.json. Cada entrada es {clave: css} o
 * {clave: {texto, tag}} (primer elemento más chico que contiene ese texto; «a|b» = alternativas). Coordenadas
 * en px del PNG (@2x), con el scroll sumado cuando la captura es de página completa.
 */
export async function medir(page, sels, full) {
  return page.evaluate((entradas, f) => {
    const o = {};
    for (const [clave, def] of Object.entries(entradas)) {
      let el = null;
      if (typeof def === "string") el = document.querySelector(def);
      else {
        // Texto con alternativas «a|b»; gana el elemento más chico que lo contenga.
        const opciones = def.texto.split("|");
        const cands = [...document.querySelectorAll(def.tag ?? "*")].filter((e) => e.children.length < 40 && opciones.some((t) => e.textContent.trim().includes(t)));
        el = cands.sort((a, b) => a.textContent.length - b.textContent.length)[0] ?? null;
      }
      if (!el) { o[clave] = null; continue; }
      const r = el.getBoundingClientRect();
      if (!r.width || !r.height) { o[clave] = null; continue; }
      const dy = f ? window.scrollY : 0;
      o[clave] = [r.x, r.y + dy, r.width, r.height].map((v) => Math.round(v * 2));
    }
    return o;
  }, sels, full);
}

export async function foto(page, rol, nombre, sels = {}, { full = true, scrollTo = 0 } = {}) {
  const dir = resolve(RAIZ, rol, "capturas");
  await mkdir(dir, { recursive: true });
  await page.evaluate((y) => window.scrollTo(0, y), scrollTo);
  await espera(250);
  const cajas = await medir(page, sels, full);
  for (const [k, v] of Object.entries(cajas)) if (!v) throw new Error(`sin medir: ${nombre} → ${k}`);
  const ruta = resolve(dir, `${nombre}.png`);
  await page.screenshot({ path: ruta, fullPage: full });
  const png = await readFile(ruta);
  const size = [png.readUInt32BE(16), png.readUInt32BE(20)];
  (CAJAS[rol] ??= {})[nombre] = { _size: size, ...Object.fromEntries(Object.entries(cajas).filter(([, v]) => v)) };
  console.log(`   ✓ ${rol}/${nombre} ${size.join("x")}`);
}

export async function guardarCajas() {
  for (const rol of Object.keys(CAJAS)) {
    if (!Object.keys(CAJAS[rol]).length) continue;
    const ruta = resolve(RAIZ, rol, "capturas", "cajas.json");
    let previas = {};
    try { previas = JSON.parse(await readFile(ruta, "utf8")); } catch {}
    await writeFile(ruta, JSON.stringify({ ...previas, ...CAJAS[rol] }, null, 1));
  }
}

