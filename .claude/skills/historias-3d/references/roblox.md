# Mundos de Roblox
Úsala cuando el usuario pida un mundo, mapa o lugar para Roblox Studio. Ejemplos completos: `canal-3d/roblox/santilandia.lua` (exterior, con juegos que se mueven) y `canal-3d/roblox/tribunal-del-tiempo.lua` (interior).

## El estilo es la regla; el lugar cambia
El usuario lo explicó así: si pide "una casa estilo Lego", espera un carro estilo Lego sin volver a explicar el estilo. Su estilo es el de los mundos de FrabyESP, maaresitoR y Kozzi, con diseños propios:
1. **Una familia de color por mundo** (azul índigo, rojo noche, blanco y oro, lava…) más dorado y un solo acento. Nada de arcoíris.
2. **Un protagonista enorme al fondo**, visible desde la entrada: reloj, trono, portal, torre.
3. **Camino que lleva la vista:** tapete, medallón en el piso, columnas repetidas a los dos lados.
4. **Tres tamaños de detalle:** estructura, molduras doradas y adornos chicos (velas, pendones, cristales). Un muro liso se ve básico; van ladrillos, zócalo y cornisa.
5. **Muchas luces que brillan:** velas, faroles flotando, fuego, vitrales, estrellas. Piso pulido que refleja.
6. **Un toque del canal:** ajolotes, relojes, la S de Santi.

## Cómo se hace
1. Escribe el mundo en Luau (todo con piezas creadas por código, sin modelos ni imágenes de otros). Reutiliza las funciones del ejemplo: `P`, `cil`, `bola`, `aro`, `vela`, `columna`, `vitral`, `engrane`; y de Santilandia `carpa` (techos a rayas), `fleco`, `tambor`, `estrella`, `rotulo` (letras de focos), `ajolote`, `barra`, `guirnalda`, `farol`, `arbol`, `globos`, `puesto` y el cielo pintado.
2. Un personaje mide unos 5.5 studs. El frente de un grupo es -Z. Hasta unas 13,000 piezas y 70 luces; con más, las computadoras modestas sufren.
3. Revísalo y crea el archivo de Studio con `lune` (https://github.com/lune-org/lune, versión para linux-x86_64): `lune run scripts/roblox.luau mundo.lua mundo.rbxl piezas.json`.
4. Vista previa: `PY blender/roblox_vista.py piezas.json foto.png "x,y,z" "mira_x,y,z" 21 1920 1080 20`. Mira la foto y corrige antes de enseñarla. Es aproximada: la luz de Studio cambia; dilo.
5. Entrega el `.rbxl` (se abre directo), el `.lua` (para pegar en la Command Bar) y la foto.
6. **Que tenga vida:** pon lo que se mueve en carpetas propias y un solo guion `Movimiento` dentro del modelo (ver el final de `santilandia.lua`). Pruébalo sin Studio: `lune run scripts/roblox_mueve.luau mundo.rbxl movido.rbxl movido.json 20` simula el Play, falla si algo se rompe y guarda las piezas movidas para verlas con `roblox_vista.py`.
7. **Úsalo también en los videos:** `python scripts/empaca_mundo.py piezas.json assets/mundos/nombre.json.gz`, una función corta en `blender/mundo_roblox.py` y su nombre en `LUGARES`. Queda el mismo mundo en Studio y en el motor.

## Errores ya vistos
- Dos piezas planas a la misma profundidad se ven negras: dale a una un grosor distinto.
- Las estrellas van con triángulos (`estrella`), no con barras: parecían flores.
- Revisa qué tapa a qué desde la entrada: el carrusel tapaba la cara de la rueda y las torres tapaban el letrero.
- Focos de guirnalda de 0.36 o menos; más grandes tapan la escena.
