# Crear lugares y trajes

## Qué hace que un lugar se vea de película
1. **Paleta:** un color dominante y un acento (azul con dorado, verde con rojo).
2. **Capas:** algo cerca, algo en medio, algo lejos. Nunca una pared vacía detrás del actor.
3. **Arquitectura con relieve:** marcos, molduras, columnas, vigas. No cajas lisas.
4. **Luz con motivo:** cálida (velas, lámparas, sol) contra ambiente frío; luz principal al frente izquierda.
5. **Material creíble:** piedra, madera, vidrio y tela con textura; piso que refleja un poco.
6. **Neblina y desenfoque** para dar profundidad.
7. Detalles que cuentan la historia (letreros, objetos del papel).

## Lugar nuevo
Escribe una función en `lugares.py` (interiores, exteriores) o `fantasia.py` y agrégala a `LUGARES`. Actores en (0,0) mirando a -Y, cámara en -Y; deja libres 3 m alrededor. Devuelve `dict(suelo=z)`; en interiores suma `interior=True` y `amb=((r,g,b,1), fuerza)`.
Piezas listas: `cuarto`, `mesa`, `silla`, `librero`, `cuadro`, `planta`, `lampara_pie`; `edificio`, `farola`, `coche`, `arbol`, `mata`; `columna`, `vitral`, `estandarte`, `brasero`, `candelabro`, `vela`, `fuego`, `torno`, `sillar`, `marmol`, `losa_pulida`. `regar` pone miles de copias (pasto, hojas) sin gastar memoria; `copiar` duplica grupos.
Prueba con `ver_lugar.py` y compara con los que ya existen antes de darlo por bueno. No uses emblemas protegidos ni marcas reales.

## Traje nuevo
Agrégalo a `assets/trajes.json`: `torso`, `manga`, `puno`, `pantalon`, `zapato`, `suela`, `bota`, `guantes`, `sombrero` (policia vaquero bombero casco chef gorra), y `detalles` (ver `detalle()` en `actores.py`: cuello botones corbata cinturon bolsas placa hombreras cierre abierta solapas pechera overol franja letra capucha estetoscopio capa radio cadena chaleco texto). Si falta un detalle, prográmalo ahí. Revisa con `prueba_elenco.py foto.png traje santi`.
