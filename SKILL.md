---
name: video-capacitacion
description: Hace videos que enseñan a usar un sistema o explican qué cambió en él, con pantallas reales de la app, voz en español, subtítulos, acercamientos y tarjetas, y los entrega listos para WhatsApp. Usar siempre que el usuario pida un video para el personal, usuarios o clientes de una app o sistema (tutorial, guía, capacitación, novedades, «explica los cambios en un video», «video de cómo se usa»), también en vertical para celular, y para corregir o regrabar uno de esos videos (carpetas docs/videos con guion_pantalla.txt y construir.py). No es para reels, promocionales ni editar video grabado.
---

# Video de capacitación de un sistema

El personal lo verá una vez, muchas veces en el celular, y hará lo que diga. Por eso pesa más que sea **cierto y legible** que vistoso: una frase inexacta enseña a trabajar mal.

Motor: HyperFrames (HTML → MP4), voz Kokoro `ef_dora`, tiempos por palabra con whisper, pantallas con puppeteer. Todo corre en la Mac.

## 1. Acordar

Decide con lo que ya se sabe y pregunta solo lo que falte: para quién es, qué cubre, y formato. Horizontal 1920x1080 si se usa en computadora; vertical si el sistema se usa en celular. Para novedades, unos 90 segundos; una guía paso a paso por puesto puede durar 8 a 10 minutos.

Muestra el guion antes de producir. Si los cambios aún no están en producción, dilo desde el principio: el video se puede grabar en local, pero no se manda hasta que lo que dice sea verdad.

## 2. Crear la carpeta

Si el proyecto ya tiene `docs/videos/_base/`, úsalo tal cual y copia la estructura del video más reciente parecido: su marca y sus ayudas ya están ajustadas, y su README manda sobre esta skill. Si no:

```bash
S=~/.claude/skills/video-capacitacion
python3 $S/scripts/nuevo.py <proyecto>/docs/videos/<video> --marca "#1d4ed8" --acento "#2aa8a0" --logo <logo.png> [--vertical]
```

Toma los colores y el logo de la app. La carpeta sale con un ejemplo de tres escenas que funciona: reemplázalo.

## 3. Guion

`guion_pantalla.txt`, una línea `sNN|texto` por escena.

- Una idea y una o dos frases por escena, de unos 5 a 12 segundos: 4 escenas para 25 segundos, 7 a 9 para 90. La duración la da el guion; si queda corto o largo, ajusta el texto, no los silencios. Primera escena: qué es y para quién. Última: dos o tres cosas que recordar.
- De usted, con verbos de acción y los **nombres exactos** de botones y pantallas.
- Di también lo que sorprendería: cuándo no aparece, cuándo se borra, qué hacer si falta. El silencio también enseña mal. Caso real: «aparecen las alergias declaradas» hacía creer que, si no aparecían, el paciente no tenía; hubo que agregar «y si no aparecen, pregúntelas».

**Verifica cada afirmación contra el código antes de grabar la voz**, incluidos títulos y tarjetas. En el último video, cinco frases de un guion ya aprobado eran inexactas. Si eso cambia lo aprobado, díselo al usuario al entregar.

## 4. Pantallas

Copia `capturar.mjs` y graba contra la app **compilada en local**, con una base **nueva y ficticia**. El guion de capturas borra y crea datos, así que nunca se apunta a producción ni a una base existente. Antes de arrancar, revisa que el `.env` local no mande correos, WhatsApp ni cobros de verdad; usa un servicio falso.

- Nombres claramente inventados pero naturales («Laura Ejemplo Méndez»), teléfonos `55 0000 00XX`. Nada de PIN, claves, `localhost`, «(pruebas)» ni datos reales a la vista.
- `exige(page, "texto")` antes de cada `foto`: si la pantalla no muestra lo que la voz dice, falla ahí y no en el video final.
- Mide en `foto` todo lo que vayas a señalar. `puppeteer-core` suele estar en el `node_modules` de otro proyecto; apunta `NODE_PATH` ahí en vez de instalarlo en la app.
- Al terminar, cierra los servidores que abriste.

Mira las capturas antes de armar. Si la propia app contradice al video (un texto viejo, por ejemplo), avísale al usuario: suele ser una falla de la app que conviene corregir.

## 5. Voz

```bash
cd <video> && ../_base/narrar.sh          # todas, una tras otra
../_base/narrar.sh s03 s07                # solo las que cambiaron
```

Imprime el guion y lo que se oye. Una palabra rara al principio de la escena suele ser de la voz: cambia la entrada («Retire…» sonó «Pretire…» y «Revise…», «Previse…»; con «Por último, retire…» quedó bien) y regraba. Lo que se pronuncia distinto de como se escribe va en `pronuncia.txt` (`WhatsApp=guasap`, `QR=cu erre`, `$500=quinientos pesos`); los subtítulos no cambian.

## 6. Armado

Escribe `construir.py` siguiendo [references/armado.md](references/armado.md) (escenas, zooms, marcos, tarjetas y errores comunes). Luego:

```bash
python3 construir.py && npx --yes hyperframes@0.8.33 check
python3 $S/scripts/revisar.py <video>            # hojas de fotogramas; ábrelas con Read
```

`check` debe dar 0 errores. Se tolera el aviso `composition_file_too_large`; los demás, revísalos. No ve si un marco señala lo equivocado: hay que mirar **todas** las hojas. Busca:

- el marco, el cursor o el zoom en otro lugar, o cortando texto;
- que lo que se ve contradiga lo que se oye en ese segundo;
- tarjetas que duran menos de un segundo y medio, o que aparecen después de cuando servían;
- texto que no se lee en celular, encimado o cortado;
- datos que parezcan reales o rastros técnicos.

Una caja de subtítulos vacía en un fotograma suele ser el instante entre dos frases; confírmalo con `--at` un par de décimas después.

## 7. Render y entrega

```bash
mkdir -p renders
npx --yes hyperframes@0.8.33 render -w 1 -f 30 -q high -o renders/<Nombre>.mp4
ffmpeg -i renders/<Nombre>.mp4 -c:v libx264 -b:v 900k -maxrate 1200k -bufsize 2400k -c:a aac -b:a 96k -movflags +faststart renders/<Nombre>_WhatsApp.mp4
python3 $S/scripts/revisar.py <video> renders/<Nombre>_WhatsApp.mp4
```

- **No subas de `hyperframes@0.8.33`** sin comparar fotogramas: con 0.8.150, `check` pasa, pero el video sale sin encabezados, tarjetas, marcos ni subtítulos.
- Renderiza en segundo plano, con un solo proceso y nada pesado al lado. La Mac tiene 8 GB, y un `check` a la vez da «Navigation timeout». Referencia: 90 segundos de video, unos 3 minutos; 9 minutos, unos 20.
- `revisar.py` saca los fotogramas del **archivo final**, mide tamaño y volumen, y compara la voz con el guion. Mira esas hojas también: el render puede salir distinto del armado.
- Borra `revision/` y los registros. Agrega el video a `docs/videos/README.md` si existe: público, duración, y qué video anterior queda desactualizado.

Entrega las dos rutas completas, la duración, qué cambió del guion aprobado y qué no se comprobó (nadie lo ha escuchado de corrido). Propón un mensaje de 3 a 5 líneas para acompañarlo.

**Mandarlo es otro paso.** Solo si el usuario lo pide, con la skill `whatsapp`, y cuando lo que el video afirma ya sea cierto en producción. Si alguna parte aún no lo es, díselo antes de abrir la ventana de envío. Sin commit ni push, salvo que lo pida.

## Repartir el trabajo

Si el usuario pidió varios agentes, o el video es largo, estos trabajos son independientes:

| Trabajo | Modelo | Cuándo |
|---|---|---|
| Capturas: base ficticia, app local y `capturar.mjs` | Sonnet | desde el inicio |
| Verificar guion, títulos y tarjetas contra el código, solo lectura | Opus | con el guion escrito, antes de la voz |
| README y mensaje para el grupo | Haiku | en cualquier momento |
| Revisar los fotogramas sin conocer tu trabajo, solo lectura | Opus | con el armado listo, antes del render |

La voz, el armado y el render llévalos tú. Pide a cada agente solo defectos con su arreglo mínimo. Si las capturas se repiten, las medidas cambian: vuelve a armar y a mirar los fotogramas. Sin agentes, haz tú mismo las dos revisiones; no se saltan.
