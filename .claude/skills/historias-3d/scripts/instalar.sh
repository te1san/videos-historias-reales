#!/bin/bash
# Deja listo el motor (Blender gratis + fuentes). Se puede repetir sin problema.
set -e
AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
D=~/.cache/historias3d; mkdir -p $D/blender $D/fuentes; cd $D/blender
[ -x venv/bin/python ] || uv venv -q --python 3.13 venv
venv/bin/python -c 'import bpy, resvg_py, PIL, numpy' 2>/dev/null || uv pip install -q --python venv/bin/python bpy==5.2.6 resvg_py numpy pillow fonttools brotli
if [ ! -f $D/fuentes/sub.ttf ]; then
  cd $D && npm i --silent --no-save @fontsource/fredoka @fontsource/luckiest-guy
  $D/blender/venv/bin/python -c "
from fontTools.ttLib import TTFont
for a,b in (('luckiest-guy/files/luckiest-guy-latin-400-normal','titulo'),('fredoka/files/fredoka-latin-700-normal','sub')):
    f=TTFont('node_modules/@fontsource/'+a+'.woff2'); f.flavor=None; f.save('fuentes/'+b+'.ttf')"
fi
# motor con movimiento (vivo/): three.js, personajes y mundos ya convertidos, y Python de voz y sonido
A="$AQUI/assets/vivo"; mkdir -p $D/vivo/mundos; cd $D/vivo
[ -d node_modules/three ] || npm i --silent --no-save three@0.170
[ -d personajes ] || tar xzf "$A/personajes.tgz"
for f in "$A"/*.json.gz; do o=mundos/$(basename "${f%.gz}"); [ -f "$o" ] || gzip -dc "$f" > "$o"; done
[ -x $D/voz/venv/bin/python ] && { $D/voz/venv/bin/python -c 'import scipy, pyworld' 2>/dev/null || $D/voz/venv/bin/pip -q install scipy pyworld 'setuptools<81'; } || true
echo "listo: $D/blender/venv/bin/python"
