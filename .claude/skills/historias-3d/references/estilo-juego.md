# Estilo "videojuego" y biblioteca de cosas

## El estilo del canal
Cuando el usuario dice "realista en 3D" quiere decir **videojuego 3D animado con acabado de película**, no fotografía. Referencias: los videos de FrabyESP, maaresitoR y Kozzi. Se toma el estilo, nunca sus personajes, escenarios ni diseños.
- Formas limpias y redondeadas, plástico pintado con degradado suave (`liso` en `ciudades.py`). Nada de pelo mechón por mechón, manchas ni texturas de foto.
- Cielo pintado con 4 o 5 colores fuertes, nubes de borde marcado, y sol o luna grande (`cielo_juego`).
- Muchas luces visibles: ventanas, faroles, letreros, llamas.
- Ojos de animales: óvalo negro con dos destellos.
- Imagen final en 1080p. Las ciudades de juego usan color puro (`scene['juego']`), porque el color de cine las lava.

Todo es propio: está modelado con código. No descargues modelos ni texturas: el usuario no quiere derechos de otros ni dar créditos. Sin marcas ni logos.

## Cómo se llama y qué lo forma
Animación 3D **estilizada de videojuego de bloques** (tipo Roblox), con luz de película. Se arma con: personajes de bloques con cara dibujada, mundo de formas simples y colores fuertes, luz cálida contra sombra fría, cámara cercana que cambia cada 2 a 4 segundos, poses exageradas y subtítulo de una palabra. Es el estilo fijo del canal: no preguntes cuál usar. No uses la marca Roblox ni sus logos o avatares.

## Prioridad
El usuario pidió **no seguir agregando objetos sueltos** (31 dic 2026). Lo que importa son las **ciudades y mundos**. Crea un objeto nuevo solo si una idea de video lo necesita.

## Ciudades y mundos
`blender/ciudades.py`, se usan como `lugar`: `metropoli` (gran ciudad), `reino` (castillo y casitas), `festival` (faroles, siempre de noche), `cielo` (templos sobre nubes), `inframundo` (lava y fortaleza), `pueblo` (mexicano, papel picado). Las que aceptan `hora`: `metropoli`, `reino`, `cielo`, `pueblo`.
Si la historia pasa en una ciudad, usa `metropoli` y no la `ciudad` antigua, que tiene color de cine. Para un castillo, `reino`.
**Ciudad nueva** (nieve, desierto, futurista, dulces, pirata…): copia la forma de una. Son cinco pasos: `aire` y `cielo_juego`, suelo, 3 a 5 edificios distintos repetidos con `poner_calle`, un lugar principal enorme al fondo, y adornos con `cuerda`, `copiar`, `arbol_j`, `pino_j`, `nube` o `peñasco`. Agrégala a `CIUDADES`.

## Biblioteca de cosas
Se usan en `objetos` de una escena, una foto o una miniatura: `{"tipo": "gallina", "x": 2, "y": -1, "giro": -20, "esc": 1.5}`. Medidas en metros, base en el piso, frente hacia la cámara. Muchas aceptan `color`. Entre paréntesis, otros nombres.
- **Muebles y decoración:** `sofa`, `sillon`, `silla`, `silla_oficina` (silla_gamer), `banco`, `mesa` (comedor), `mesa_centro`, `escritorio`, `cama`, `buro` (mesa_noche), `closet` (ropero), `librero` (estante), `mueble_tv`, `tapete` (alfombra), `cortina`, `lampara_pie`, `lampara_mesa`, `lampara_techo` (candil), `cuadro`, `espejo`, `florero`, `reloj` (reloj_pared), `chimenea`
- **Electrónica:** `television` (tv, tele), `laptop`, `computadora` (pc), `celular` (telefono), `tableta` (tablet), `consola` (videojuego), `control` (mando), `bocina` (altavoz), `audifonos`, `camara`, `ventilador`
- **Cocina:** `refrigerador` (refri), `estufa` (horno), `microondas`, `licuadora`, `cafetera`, `tostador`, `cocina` (barra_cocina), `olla`, `sarten`, `plato`, `taza` (cafe), `vaso`, `cubiertos`, `lavadora`
- **Baño:** `inodoro` (excusado), `lavabo` (lavamanos), `tina` (banera), `pato_hule`
- **Escuela y oficina:** `pupitre`, `pizarron` (pizarra), `libro`, `lapiz`, `mochila`, `globo_terraqueo`, `caja_carton` (caja)
- **Animales:** `vaca`, `caballo`, `perro`, `gato`, `cerdo` (cochino), `oveja` (borrego), `gallina`, `gallo`, `pato`, `pollito`, `pajaro` (loro), `conejo`, `leon`, `elefante`, `dinosaurio` (trex), `pez`, `mariposa`
- **Plantas y rocas:** `flor`, `girasol`, `maceta` (planta), `cactus`, `pino`, `arbol`, `cerezo`, `roca` (piedra)
- **Comida:** `hamburguesa`, `pizza`, `taco_comida` (tacos), `huevo_frito`, `pastel`, `fresa`, `manzana`, `platano` (banana), `naranja`, `sandia`, `frutero`, `helado`, `dona`, `refresco` (soda), `palomitas`
- **Transporte:** `bicicleta` (bici), `moto` (motocicleta), `autobus` (camion_escolar), `camion` (trailer), `tractor`, `avion`, `helicoptero`, `cohete`
- **Edificios:** `casa`, `farol`, `casa_blanca` (casa_moderna, mansion), `escuela`, `granero` (granja), `paja`, `rascacielos` (edificio), `tienda`, `iglesia`
- **Objetos varios:** `silla_playa`, `balon` (pelota), `balon_basket`, `guitarra`, `robot`, `maleta`, `paraguas`, `globos`, `oso_peluche` (peluche), `corona`, `espada`, `pocion`, `semaforo`, `banca`, `fogata`, `tienda_campana` (casa_campana), `dron`, `martillo`, `llave`, `foco`
- **De antes (`objetos.py`):** `auto`, `lancha`, `velero`, `delfin`, `dinero`, `cofre`, `trofeo`, `ovni`, `regalo`

**Cosa nueva:** escribe una función con `@cosa('nombre', grupo=…)` en `hogar.py` o `naturaleza.py`; recibe `p`, que arma piezas: `p.c` caja, `p.b` bloque blando, `p.y` cilindro, `p.e` esfera, `p.k` torno, `p.tubo`, `p.t` aro, `p.pl` placa, `p.sub` otra cosa de la biblioteca. Para cuerpos, `fundir` junta bolas en una sola piel; `cuadrupedo` y `ave` hacen animales completos. Mírala con `PY catalogo.py carpeta 0/1 nombre`.

## Una sola foto
`PY foto.py foto.json salida.jpg` hace una imagen terminada en 1080p sin video; `--prueba` la hace chica y rápida. Ejemplo: `canal-3d/fotos/pueblo.json`.
