# Armar escenas en construir.py

El ejemplo que deja `nuevo.py` ya trae las ayudas `acerca`, `encuadra` y `marco`. Los segundos son relativos al inicio de la escena.

## Datos del video

- `MARCA`: `url` (barra del navegador), `intro` (etiqueta, tres `lineas` cortas, `sub`, `pills`) y `outro` (etiqueta, `url_html` como frase grande, `pills` con lo que hay que recordar, `firma`).
- `ESCENAS`: `modo` puede ser `intro`, `nav` (ventana a la derecha y tarjetas a la izquierda), `full` (lienzo sin ventana), `xl` (ventana sola) u `outro`. `encabezado` es (etiqueta, título, subtítulo), de dos a cuatro palabras. `lead` y `cola` son el silencio antes y después de la voz.
- Lienzos sin captura: `V.lienzo_cards`, `V.lienzo_regla` y `V.lienzo_lista` (firma en `motor.py`).

## Tiempos: anclar a palabras

```python
t = w("s03", "telefono")      # cuando la voz empieza esa palabra; w(e, "cierra", 1) = la segunda vez
V.fr("s03", 0.5)              # mitad de la voz de la escena
```

Ancla a palabras y no a segundos fijos: al regrabar la voz, todo se acomoda. whisper a veces oye otra cosa; da alternativas con `|` (`"oprima|prima"`, `"marque|marke"`). Se compara el inicio de la palabra, sin acentos: `"un"` también encuentra «unos». Si no la encuentra, el error muestra lo que oyó.

Una acción se muestra **antes** de cuando importa. «Revise el teléfono» va sobre el formulario sin guardar, no sobre el mensaje ya enviado.

## Eventos

| Llamada | Qué hace |
|---|---|
| `P.muestra(ev, t, "02-pantalla", fade=0.35)` | cambia la captura; la primera, en `0.0` |
| `P.desplaza(ev, t, y)` · `V.enfoca(ev, t, clave)` | baja la página, para capturas más altas que la ventana |
| `acerca(ev, t, fin, z, *claves)` | zoom centrado en esas cajas, hasta `fin`; se limita solo para no cortarlas |
| `encuadra(ev, t, fin, z, x, y)` | zoom con esquina fija, para dejar algo fuera de cuadro |
| `marco(ev, t, dur, *claves, tono=)` | recuadro sobre una o varias cajas |
| `click(ev, t, clave, tono=)` | cursor con onda; pon la captura siguiente ~0.2 s después |
| `globo(ev, t, lugar, ETIQUETA, texto, tono=, icono=, fin=)` | tarjeta; lugares 0 a 3 en horizontal, solo 0 en vertical |

Tonos con significado: `azul` acción (toma el color de la marca, salvo si es rojo, ámbar o verde), `verde` hecho, `ambar` cuidado, `rojo` alerta. Iconos: los de `ICONOS` en `motor.py`.

La función de la escena puede devolver un segundo para alargarla cuando algo ocurre después de la voz (`return t2 + 3.0`).

## Errores comunes

- **Zooms encimados.** Marcos y cursor comparten una capa por ventana. El `fin` de un zoom va antes del inicio del siguiente, y el zoom de una captura termina antes de cambiarla. Para que una captura entre ya acercada, usa `d=0.05`.
- **Marco corrido después de repetir capturas.** Pasa si copiaste números de `cajas.json`. Calcula a partir de la caja: `V.CAJAS["03"]["casilla"] = [*V.CAJAS["03"]["sintel"][:2], 290, 40]`. Sirve también para señalar solo una parte de un elemento ancho.
- **Última tarjeta demasiado breve.** Sube la `cola` de la escena o devuelve un segundo mayor.
- **Texto chico para celular.** En horizontal, zoom de 1.3 a 2 sobre lo que se explica; una pantalla completa solo sirve para ubicarse. En vertical la pantalla ya se lee sin zoom: úsalo solo para un detalle chico, porque corta los títulos.
- **Tarjetas con frases.** Cinco palabras como máximo; la frase completa ya va en la voz y en el subtítulo.
- **`index.html` no se edita a mano:** se vuelve a generar.

## Vertical

`nuevo.py --vertical` llama a `motor.vertical()` y usa la otra plantilla. Captura con `pagina(b, { ancho: 412, alto: 760, movil: true })`. Numera las etiquetas (`"1 · RESERVAR"`): la primera palabra sale enorme de fondo, y una larga estorba al título. Hay un solo lugar para tarjetas: termina cada una (`fin=`) 0.2 s antes de la siguiente.
