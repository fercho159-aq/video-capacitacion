#!/bin/zsh
# Voz (Kokoro) y tiempos por palabra (whisper) de cada escena de guion_pantalla.txt.
# Uso, desde la carpeta del video: ../_base/narrar.sh [s01 s02 ...]   (sin argumentos: todas)
# pronuncia.txt, una por línea: «WhatsApp=guasap». Solo cambia lo que dice la voz, no el subtítulo.
set -e
export HYPERFRAMES_PYTHON=${HYPERFRAMES_PYTHON:-$HOME/.cache/hyperframes/tts-venv/bin/python}
VOZ=${VOZ:-ef_dora}
[[ -f guion_pantalla.txt ]] || { echo "corre esto desde la carpeta del video"; exit 1; }
mkdir -p audio
ESCENAS=("$@")
[[ ${#ESCENAS} -eq 0 ]] && ESCENAS=($(grep '|' guion_pantalla.txt | cut -d'|' -f1))
for e in $ESCENAS; do
  texto=$(grep "^$e|" guion_pantalla.txt | cut -d'|' -f2-)
  [[ -n "$texto" ]] || { echo "no existe la escena $e"; exit 1; }
  if [[ -f pronuncia.txt ]]; then
    while IFS='=' read -r a b || [[ -n "$a" ]]; do [[ -n "$a" ]] && texto=${texto//"$a"/$b}; done < pronuncia.txt
  fi
  npx --yes hyperframes@0.8.33 tts "$texto" --voice $VOZ --output audio/$e.wav >/dev/null
  (cd audio && npx --yes hyperframes@0.8.33 transcribe $e.wav --model small --language es >/dev/null && mv transcript.json $e.json)
  echo "$e guion: $texto"
  echo "$e se oye: $(python3 -c "import json,sys;print(' '.join(w['text'] for w in json.load(open(sys.argv[1]))))" audio/$e.json)"
done
