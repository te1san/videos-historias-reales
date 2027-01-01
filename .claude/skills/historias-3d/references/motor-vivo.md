# Motor con movimiento (`vivo/`)

Dibuja cada cuadro con three.js en el navegador de la máquina. Ejemplo completo: `canal-3d/episodios/carrusel/` (35 tomas, 1:18, cuatro mundos). Ábrelo antes de escribir un episodio y parte de él.

## Orden de trabajo
1. `scripts/instalar.sh`.
2. **Voces:** `canal-3d/episodios/<nombre>/voces.json`, una línea por frase: `voz`, `texto`, `vel` y la actuación: `viva` (1.5 tranquila, 1.9 exagerada), `grito` (0 a 1) y `sube` (semitonos). Graba con `voz_temporal.py voces.json SALIDA` (para ir más rápido, dos procesos: `PARTES=2 PARTE=0|1 HILOS=2`). Con la clave de ElevenLabs usa `blender/voces.py` y deja los mismos `audio/NNN.mp3` y `.json`.
3. **Boca:** `python3 vivo/boca.py SALIDA voces.json` crea `audio/habla.json` (boca por cuadro y palabras).
4. **Dirige:** `episodios/<nombre>/escenas.js`. Cada `toma(id, mundo, duración, [[voz, segundo]], (t, u) => {...})` es una función del tiempo: coloca actores con `act`, mueve la cámara con `camara`, agrega chispas. Una voz puede seguir en la toma siguiente con segundo negativo.
5. **Fotos:** `node vivo/render.cjs EPISODIO SALIDA --foto --escala .333 --muestras 2 --en .15,.5,.85`. Mira **todas** las tomas en tres momentos.
6. **Borrador en movimiento:** lo mismo sin `--foto`, y haz tiras con `fps=5,tile=8x2`. Ahí salen las fallas que la foto no muestra: gente que cruza frente a la cámara, objetos que tapan.
7. **Sonido:** `render.cjs ... --lista` escribe `tomas.json`; `sonido.json` pone música por sección y un efecto en cada acción; `vivo/sonido.py SALIDA sonido.json` mezcla. `vivo/oye.py SALIDA` comprueba que cada frase se entienda con la música encima.
8. **Final:** `render.cjs EPISODIO SALIDA` a tamaño completo, con 3 procesos que toman tomas de una cola. Luego `vivo/unir.sh SALIDA video.mp4`.
9. **Miniatura:** una toma quieta en `episodios/<nombre>-miniatura/`, con su propio `letras`.

## Piezas
- `motor.js`: luz, brillo, sombras, destello, zoom con desenfoque (`U.zoom`), color (`U.sat`, `U.tinte`, `U.vin`), `Obra` para construir con bloques (medidas en studs, 1 stud = .335 m).
- `mundos.js`: `santilandia` (rueda, tren, globos y faroles que salen volando), `inframundo`, `galaxia`, `cuarto` (todo gigante) y `Carrusel`, que lleva gente encima. Un mundo de Roblox se convierte con `scripts/roblox_partes.luau`.
- `actor.js`: `MOV` (correr, huir, salto, volando, empujar, lanzar, jalar, sostener, abrazar, caer, rodar, sentado, hincado, poder, temblar, señalar, saludito…), `mezcla`, `suma`, `sec` para encadenar, `oro(k)` para volverse de oro y `contorno`.
- `cara.js`: 22 emociones que se mezclan; `emo(t, 'susto', [.5, 'culpa'])` cambia en el segundo .5.
- `efectos.js`: `Chispas` (ráfagas y partículas que flotan), `onda`, `Gente`.
- `exporta_personajes.py`: pasa personajes y trajes de Blender a este motor (`santi:policia`).

## Lo aprendido
- La cara de quien habla va libre: ni postes, ni brazos, ni letras encima. Dentro del carrusel la cámara va por dentro de los postes (radio menor de 5.2 m).
- Zoom con desenfoque solo en golpes cortos; fijo, menos de .02 o se pierde nitidez.
- Blanco grande bajo luces se quema: pisos de color y luces de punto bajas.
- En mundos de un solo color (lava), la luz principal va casi blanca y el relleno frío, o los personajes se pierden.
- Destello blanco de un cuadro o dos para cambiar de mundo.
- El nombre de una voz en grito se entiende mejor si no lleva pausa antes.

## Tiempos medidos (4 núcleos, sin tarjeta gráfica)
- 1,872 cuadros en 1080p (1:18): unos 20 minutos con 3 procesos a la vez. El borrador a un tercio: unos 5 minutos.
- Entrega: recomprime con `-crf 20 -maxrate 9M`; el maestro pesa el doble y GitHub no acepta más de 100 MB.
- Revisión final: `blackdetect`, `freezedetect`, `ebur128` (cerca de -14 LUFS), `oye.py` y una hoja con un cuadro por segundo.
