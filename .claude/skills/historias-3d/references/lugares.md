# Crear lugares y trajes

El estilo es de videojuego 3D, no de foto: lee antes `estilo-juego.md`, que también lista las ciudades nuevas y la biblioteca de cosas.

## Qué hace que un lugar se vea de película
1. **Paleta:** un color dominante y un acento (azul con dorado, verde con rojo).
2. **Capas:** algo cerca, algo en medio, algo lejos. Nunca una pared vacía detrás del actor.
3. **Arquitectura con relieve:** marcos, molduras, columnas, vigas. No cajas lisas.
4. **Luz con motivo:** cálida (velas, lámparas, sol) contra ambiente frío; luz principal al frente izquierda.
5. **Material creíble:** piedra, madera, vidrio y tela con textura; piso que refleja un poco.
6. **Neblina y desenfoque** para dar profundidad.
7. Detalles que cuentan la historia (letreros, objetos del papel).

## Regla "wow"
Antes de dar por bueno un lugar, responde: ¿qué es lo que hace decir "wow" al verlo? Si no hay nada, agrégalo (un atardecer, una isla, un auto rojo, delfines, una torre enorme). Usa de 3 a 5 colores vivos que combinen, no todos a la vez.

## Lugares que ya existen
Exteriores: `ciudad`, `campo`, `bosque`, `playa`, `mar` (yate en mar abierto con isla, veleros y delfines), `arrecife` (bajo el agua: corales, peces, rayos de sol), `carretera` (costera, con autos de colores). Interiores: `salon`, `sala`, `recamara`, `tribunal`, `comisaria`, `hospital`, `castillo`, `cueva`.

Parque de diversiones propio, de noche: `santilandia` (avenida con puestos y rueda al fondo), `santilandia_entrada`, `santilandia_carrusel`, `santilandia_rueda` (la escalera para subir a la rueda; las cabinas quedan arriba). Es el mismo mundo de `canal-3d/roblox/`.

## Mar y agua
Usa `marino.py`: `m_agua(orilla)` es el material y `oceano(centro, z, material, ola=…)` simula las olas con espuma; `lejos` llega al horizonte; `isla`, `palma` y `gaviotas` lo visten. Todo objeto de agua debe llamarse `agua…`: así el video lo mueve solo. Tormenta: más `ola` y `viento`, hora `noche`.

## Autos y objetos
`objetos.py`: `auto` (modelo `deportivo`, `clasico`, `camioneta`, `sedan`; `color`, `raya`, `patrulla`, `taxi`, `placa`), `lancha`, `velero`, `delfin`, `dinero`, `cofre`, `trofeo`, `ovni`, `regalo`. Color vivo siempre. No uses marcas ni logos reales. Lo demás (muebles, animales, comida, transporte, edificios) está en la biblioteca de `estilo-juego.md`.

## Lugar nuevo
Escribe una función en `lugares.py` (interiores, exteriores) o `fantasia.py` y agrégala a `LUGARES`. Actores en (0,0) mirando a -Y, cámara en -Y; deja libres 3 m alrededor. Devuelve `dict(suelo=z)`; en interiores suma `interior=True` y `amb=((r,g,b,1), fuerza)`.
Piezas listas: `cuarto`, `mesa`, `silla`, `librero`, `cuadro`, `planta`, `lampara_pie`; `edificio`, `farola`, `coche`, `arbol`, `mata`; `columna`, `vitral`, `estandarte`, `brasero`, `candelabro`, `vela`, `fuego`, `torno`, `sillar`, `marmol`, `losa_pulida`. `regar` pone miles de copias (pasto, hojas) sin gastar memoria; `copiar` duplica grupos.
Prueba con `ver_lugar.py` y compara con los que ya existen antes de darlo por bueno. No uses emblemas protegidos ni marcas reales.

## Traje nuevo
Agrégalo a `assets/trajes.json`: `torso`, `manga`, `puno`, `pantalon`, `zapato`, `suela`, `bota`, `guantes`, `sombrero` (policia vaquero bombero casco chef gorra), y `detalles` (ver `detalle()` en `actores.py`: cuello botones corbata cinturon bolsas placa hombreras cierre abierta solapas pechera overol franja letra capucha estetoscopio capa radio cadena chaleco texto). Si falta un detalle, prográmalo ahí. Revisa con `prueba_elenco.py foto.png traje santi`.
