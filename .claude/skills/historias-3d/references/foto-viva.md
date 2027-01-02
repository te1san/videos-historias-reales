# Foto viva: animar las imágenes que mande el usuario

Úsala cuando el usuario mande sus propias imágenes y quiera un video con ellas. Cada imagen se vuelve un escenario 2.5D: el fondo se rellena detrás de los personajes, cada personaje queda suelto, la profundidad mueve la cámara de verdad y la cara se dibuja de nuevo para que hable, mire y parpadee. No gasta créditos.

Ejemplo completo: `canal-3d/episodios/ultima-foto/` (33 tomas a partir de 18 imágenes).

## Pasos
1. Mira **todas** las imágenes y escribe el guion con la estructura del usuario (`estructura-usuario.md`, `gancho.md`). Las imágenes se adaptan al guion, no al revés: una misma imagen da varias tomas cambiando encuadre, luz y gesto.
2. `bash vivo/foto/instala.sh` (una vez por sesión).
3. Carpeta de trabajo con `img/*.png`. Ahí dentro, con `PY=~/.cache/historias3d/vision/env/bin/python`:
   - `$PY .../1_nitidez.py` duplica la nitidez (`g/`).
   - `$PY .../2_mapa.py` prepara los recortes (`emb/`).
   - `recortes.json`: por imagen y capa, lista de `[caja, puntos que sí, puntos que no]`. `$PY .../3_recorta.py` y mira `recortes.jpg`.
   - `capas.json`: orden de atrás hacia adelante y cajas de ojos, cejas y boca. Opciones: `casco` (rellena lo tapado), `quad` (foto de cuatro esquinas), `mas`, `recorta`. `$PY .../4_capas.py [imagen]` (20 a 90 s por imagen; reparte en dos procesos). Al final, `$PY .../5_limpia.py` quita pedacitos sueltos de los rasgos.
4. Enlaza `out/` en `~/.cache/historias3d/capas/<episodio>`.
5. `escenas.js` con `vivo/foto.js`: `Lamina` (abre, pon, rostro), `ve` (cámara), `polaroid`, `burbujas`, `monedaOro`, `telon`, `humo`. Luz, agua, quemado de foto, ondas y halo van por capa.
6. Lo demás es igual que siempre: voces, `--foto`, borrador `--borrador --escala .34`, `sonido.py`, `ritmo.py`, `oye.py`, final.

## Lo que enseñó el primer video
- Mira las capas sobre **magenta**: ahí se ven pedazos de cortina, letras o brazos mal cortados.
- Astillas en la orilla del pelo = huecos del fondo metidos en la profundidad. `tapa()` ya los cierra; si sale en un fondo sin personajes sueltos, suaviza su `-z.png`.
- El movimiento lateral (`dx`) arriba de .5 enseña el borde negro de la imagen.
- Lo que sale dentro de la foto debe ser coherente: si la foto se borró, sigue borrada en las tomas siguientes hasta que algo la reviva.
- Tomas de más de 2.5 s en una sola imagen se sienten quietas: córtalas a un acercamiento a mitad de la frase.
- Portada: las capas sueltas sirven tal cual (ver `portada.py` del episodio): villano enorme atrás, cara llorando adelante, contorno de luz y letras doradas.
- Mira **cada cara a tamaño real antes del dibujo final**: en chiquito no se ven restos de cejas ni bocas mal dibujadas.
- Si una ceja la tapa el pelo, no la pongas como rasgo en `capas.json`: se queda pegada a la piel y se ve entera.
- Final en vertical 1080×1920: cerca de un cuadro por segundo por proceso; con tres o cuatro procesos, unos 10 minutos por minuto de video.
