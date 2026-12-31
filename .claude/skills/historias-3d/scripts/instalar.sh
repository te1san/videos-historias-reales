#!/bin/bash
# Deja listo el motor (Blender gratis + fuentes). Se puede repetir sin problema.
set -e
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
echo "listo: $D/blender/venv/bin/python"
