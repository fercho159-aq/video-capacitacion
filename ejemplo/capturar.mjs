// Capturas del video. Solo app y base locales, con datos ficticios.
//   BASE=http://localhost:3041 NODE_PATH=<carpeta con puppeteer-core>/node_modules node capturar.mjs
import { basename, dirname } from "path";
import { fileURLToPath } from "url";
import { lanzar, pagina, ir, exige, llenar, foto, guardarCajas } from "../_base/captura-lib.mjs";

const VIDEO = basename(dirname(fileURLToPath(import.meta.url)));
const b = await lanzar();
try {
  const page = await pagina(b); // celular: pagina(b, { ancho: 412, alto: 760, movil: true })
  await ir(page, "/");
  await exige(page, "Reservar"); // el texto que la voz menciona
  await llenar(page, { nombre: "Laura Ejemplo Méndez", telefono: "55 0000 0071" });
  await foto(page, VIDEO, "02-reservar", {
    nombre: "[name=nombre]",
    telefono: "[name=telefono]",
    guardar: { texto: "Guardar", tag: "button" },
  });
  await guardarCajas();
} finally {
  await b.close();
}
