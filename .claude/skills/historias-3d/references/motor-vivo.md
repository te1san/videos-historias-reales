# Motor con movimiento (`vivo/`)

Dibuja cada cuadro con three.js en el navegador de la máquina. Ejemplo completo: `canal-3d/episodios/carrusel-largo/` (72 tomas, 3:01, cinco mundos, con corte vertical y miniatura). Ábrelo antes de escribir un episodio y parte de él. El primero, `carrusel/` (1:18), es la versión sencilla.

## Orden de trabajo
1. `scripts/instalar.sh`.
2. **Voces:** `canal-3d/episodios/<nombre>/voces.json`, una línea por frase: `voz`, `texto`, `vel` y la actuación: `viva` (1.5 tranquila, 1.9 exagerada), `grito` (0 a 1) y `sube` (semitonos). Graba con `voz_temporal.py voces.json SALIDA` (para ir más rápido, dos procesos: `PARTES=2 PARTE=0|1 HILOS=2`). Esas voces son temporales: las buenas son las de ElevenLabs, abajo.
   - **ElevenLabs con el conector** (sin clave): pide una toma larga por personaje y emoción con `creative_generate_speech`, modelo `eleven_v4`, voz de `assets/voces.json`, varias frases separadas con `[pause]` y actuación en etiquetas (`[shouting]`, `[panicked]`, `[whispers]`). Cuesta cerca de 1 crédito por letra; nunca repitas una llamada para reintentar. El estado de la generación da los segundos de cada palabra.
   - Descarga el audio a `episodios/<nombre>/voces/` (si el primer enlace está bloqueado, sirve `fallback_download_url`). En `voces.json` cada frase lleva `id` y `corte: [archivo, desde, hasta, velocidad]`; `vivo/corta.py EPISODIO SALIDA` las separa, mide las palabras y avisa si una no se entiende.
3. **Boca:** `python3 vivo/boca.py SALIDA voces.json` crea `audio/habla.json` (boca por cuadro y palabras).
4. **Dirige:** `episodios/<nombre>/escenas.js`. Cada `toma(id, mundo, duración, [[voz, segundo]], (t, u) => {...})` es una función del tiempo: coloca actores con `act`, mueve la cámara con `camara`, agrega chispas. Una voz puede seguir en la toma siguiente con segundo negativo.
5. **Fotos:** `node vivo/render.cjs EPISODIO SALIDA --foto --escala .333 --muestras 2 --en .15,.5,.85`. Mira **todas** las tomas en tres momentos.
6. **Borrador en movimiento:** lo mismo sin `--foto`, y haz tiras con `fps=5,tile=8x2`. Ahí salen las fallas que la foto no muestra: gente que cruza frente a la cámara, objetos que tapan.
7. **Ritmo, antes de dibujar en final:** `python3 vivo/ritmo.py SALIDA` mide palabras por minuto cada 15 s. Dos baches seguidos: no se dibuja; se recorta la toma o se agrega un dato, un chiste o un problema. Solo una toma de acción pura puede ir callada.
   **Sonido:** `render.cjs ... --lista` escribe `tomas.json`; `sonido.json` pone música por sección y un efecto en cada acción; `vivo/sonido.py SALIDA sonido.json` mezcla. `vivo/oye.py SALIDA` comprueba que cada frase se entienda con la música encima.
8. **Final:** `render.cjs EPISODIO SALIDA` a tamaño completo, con 3 procesos que toman tomas de una cola. Luego `vivo/unir.sh SALIDA video.mp4`.
9. **Miniatura:** los personajes van siempre en Blender (`blender/miniatura.py`); la que salió entera de este motor al usuario no le gustó por pálida y plana. De aquí sale solo el **fondo**: una toma quieta sin personajes ni letras en `episodios/<nombre>/miniatura.js` (`--corte miniatura-fondo --foto`, y `--formato 9:16` para la vertical; la carpeta de salida necesita el enlace `audio`). Ejemplo: `canal-3d/miniaturas/carrusel-largo.json` y `carrusel-largo-vertical.json`.
10. **Versión vertical:** `--formato 9:16 --corte reel` en otra carpeta de salida que comparta `audio/`. `escenas.js` elige las tomas del corte; `camara(..., {v: {pos, mira, fov}})` da un encuadre propio para vertical, y las letras se acomodan solas. Sonido: `sonido.py SALIDA sonido.json reel` usa `musica_reel`.

## Piezas
- `motor.js`: luz, brillo, sombras, destello, zoom con desenfoque (`U.zoom`), color (`U.sat`, `U.tinte`, `U.vin`), `Obra` para construir con bloques (medidas en studs, 1 stud = .335 m).
- `mundos.js`: `santilandia` (rueda, tren, globos y faroles que salen volando), `inframundo`, `galaxia`, `cuarto` (todo gigante), `mar` (olas con espuma; `ola(x, z, t)` da la altura para que algo flote), `tiburon` (gigante, con `boca` y `nada`) y `Carrusel`, que lleva gente encima. Un mundo de Roblox se convierte con `scripts/roblox_partes.luau`.
- `mundos2.js` (del Short "Vendí a mi abuela por un peso", `canal-3d/episodios/abuela/`): `reino` (puente de cempasúchil y puerta gigante que se abre), `cascada` (río y caída de lava; con `baja` cerca de 1.3 sirve de caída libre), `trono` (sala del trono de huesos; `cae` la derrumba), `sala` (casa de la abuela, de día o `noche`, con un piso que se abre como boca), `hielo` (reino helado), `islita` (para poner dentro de `mar`). Cosas: `sillon`, `colchon`, `corona`, `moneda`, `trapeador`, `telefono`, `celular`, `pantufla`, `campana`, `sombrilla`, `etiqueta`, `recibo` (se quema) y `cerbero` (perro de tres cabezas con suéter). `demonios(gente)` le pone cuernos al público.
- `actor.js`: `MOV` (correr, huir, salto, volando, empujar, lanzar, jalar, sostener, abrazar, caer, rodar, sentado, hincado, poder, temblar, señalar, saludito…), `mezcla`, `suma`, `sec` para encadenar, `oro(k)` para volverse de oro y `contorno`.
- Acabado: las piezas llevan borde biselado y botones de juguete (`bisel`), los personajes contorno de tinta, mechones y tela (`actor.js`), y la imagen final se afila (`nit`).
- `cara.js`: 22 emociones que se mezclan; `emo(t, 'susto', [.5, 'culpa'])` cambia en el segundo .5.
- `efectos.js`: `Chispas` (ráfagas y partículas que flotan), `onda`, `Gente`.
- `exporta_personajes.py`: pasa personajes y trajes de Blender a este motor (`santi:policia`).

## Ayudas del episodio largo (en `escenas.js`)
- Las voces se llaman por nombre: `d('lava')` es su duración y `w('lava', 1)` el segundo de la palabra 1; los golpes se amarran a la palabra, no a un número.
- `SFX` son los golpes de historieta (¡CRASH!), `LIN` las líneas de velocidad y `ORO` el medidor de «% juguete». Cada palabra gritada da un golpecito de zoom sola.
- `pega(objeto, actor, 'manoD')` pone un objeto en la mano.

## Lo aprendido
- Antes del dibujo final mira cada toma en tres momentos: en este episodio seis tomas tenían un poste, la palanca o un muñeco tapando la cara.
- En las escenas de llorar el oro no debe pasar del cuello (`oro` ≤ .67): si tapa la cara se pierde la emoción.
- Silencio de música antes del susto o de la confesión.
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
- Algo enorme frente a la cámara (el perro): súbela y que mire hacia abajo; desde el suelo solo se ve la panza y tapa a quien va montado.
- Si la cámara mira al revés que de costumbre, pon `R.inv = true` en la toma: la luz principal cambia de lado y nadie queda a contraluz.
- El humo (`polvo`) tapa caras: en las tomas de impacto usa pocas bolas chicas o chispas.
- Si un personaje "no aparece" sobre un mueble que se mueve, falta `{ en: grupo }` en su `act`.
- El resplandor detrás de una puerta nunca va en amarillo plano casi blanco: franjas de naranja a morado.
