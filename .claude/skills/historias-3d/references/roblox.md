# Mundos de Roblox
Úsala cuando el usuario pida un mundo, mapa o lugar para Roblox Studio. Ejemplo completo y aprobable: `canal-3d/roblox/tribunal-del-tiempo.lua`.

## El estilo es la regla; el lugar cambia
El usuario lo explicó así: si pide "una casa estilo Lego", espera un carro estilo Lego sin volver a explicar el estilo. Su estilo es el de los mundos de FrabyESP, maaresitoR y Kozzi, con diseños propios:
1. **Una familia de color por mundo** (azul índigo, rojo noche, blanco y oro, lava…) más dorado y un solo acento. Nada de arcoíris.
2. **Un protagonista enorme al fondo**, visible desde la entrada: reloj, trono, portal, torre.
3. **Camino que lleva la vista:** tapete, medallón en el piso, columnas repetidas a los dos lados.
4. **Tres tamaños de detalle:** estructura, molduras doradas y adornos chicos (velas, pendones, cristales). Un muro liso se ve básico; van ladrillos, zócalo y cornisa.
5. **Muchas luces que brillan:** velas, faroles flotando, fuego, vitrales, estrellas. Piso pulido que refleja.
6. **Un toque del canal:** ajolotes, relojes, la S de Santi.

## Cómo se hace
1. Escribe el mundo en Luau (todo con piezas creadas por código, sin modelos ni imágenes de otros). Reutiliza las funciones del ejemplo: `P`, `cil`, `bola`, `aro`, `vela`, `columna`, `vitral`, `engrane`.
2. Un personaje mide unos 5.5 studs. El frente de un grupo es -Z. Menos de 10,000 piezas y unas 70 luces.
3. Revísalo y crea el archivo de Studio con `lune` (https://github.com/lune-org/lune, versión para linux-x86_64): `lune run scripts/roblox.luau mundo.lua mundo.rbxl piezas.json`.
4. Vista previa: `PY blender/roblox_vista.py piezas.json foto.png "x,y,z" "mira_x,y,z" 21 1920 1080 20`. Mira la foto y corrige antes de enseñarla. Es aproximada: la luz de Studio cambia; dilo.
5. Entrega el `.rbxl` (se abre directo), el `.lua` (para pegar en la Command Bar) y la foto.
