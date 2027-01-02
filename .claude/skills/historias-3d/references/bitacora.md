# Bitácora del canal
Se lee al empezar y se actualiza al terminar cada trabajo. Lo más nuevo va arriba de cada lista. Solo hechos: lo que dijo el usuario, lo que se vio en una imagen o un dato real.

## Lo que le gusta
- **Aclaración clave (31 dic 2026):** "realista en 3D" = estilo videojuego como sus videos de referencia (también Kozzi, https://youtu.be/WikyH7Z0BO4), "no un árbol como es de real". En 1080 y todo propio, sin plagio ni créditos a nadie.
- Miniaturas nítidas, con letras doradas de borde morado, contorno de luz, chispas y fondo de película. Aprobó "¡OBJECIÓN!" y "¡ES ÉL!" (31 dic 2026).
- Quiere miniaturas cada vez más locas y más profesionales, y esa misma nitidez en los videos.
- Todo realista en 3D, alegre, colorido y "wow": un mar bonito, un carro llamativo.
- El banner y la foto de perfil del canal.
- **Su propia estructura de guion** (1 ene 2027), obligatoria: `estructura-usuario.md`.
- Quiere que el motor traiga ya listas **ciudades de videojuego** para sus futuros videos, creadas por mí. Pidió parar los objetos sueltos (31 dic 2026).

- **Los Shorts llevan miniatura vertical** (1080 × 1920): lo pidió el 31 dic 2026. Solo los videos largos van en horizontal.

## Lo que no le gusta
- **Repetir personajes de apoyo y lugares** (1 ene 2027): "ya quita el ajolote de personaje abogado", "una abuela nueva, cosas nuevas, sillas nuevas, todo realista". Cada idea estrena mundos, objetos y secundarios.
- **El carrusel largo lo aburrió un poco** (1 ene 2027): "le falta ser más extremo y mejores ideas". Causas medidas y reglas nuevas en `formula-viral.md`, 4 bis, y `vivo/ritmo.py`.
- **El video "Objeción" le pareció 5 de 10** frente a sus referencias (1 ene 2027). Pidió no rehacerlo. Lo primero que falló fue el guion: los primeros segundos no enganchan y no se parecen a los de sus referencias. Corregido en `gancho.md`.
- Objetos sueltos sobre fondo gris: le parecieron feos. Enséñale siempre una escena completa, con cielo, luces y personajes.
- Animales con pelo real y árboles de foto.
- El render simple: "muy básico", "feo".
- Mares tristes, carros superficiales, fondos sin vida.
- Que se hagan pruebas o videos sin que los pida.

## Lo aprendido
- **Santilandia (1 ene 2027):** segundo mundo propio, el parque que pidió "como de Roblox". Sirve en Studio y en los videos (`santilandia`). Falta su opinión y verlo abierto en Studio. Le pasaron tres mundos ajenos (Hotel 091, Paseo del Faro, Parque Eclipse) sin autor ni permiso claro: no se usó nada de ellos.
- **Revisión del motor (1 ene 2027), porque el usuario ya no quiere errores:** se creó `revisar.py`, que frena el video antes de dibujar. Aplicado a "Objeción" encuentra gancho flojo, primera frase que no se entiende, todos parados y ritmo lento. Error que se repita, regla nueva en `revisar.py`.
- **Lugares vistos en foto y corregidos:** mar, playa, arrecife y carretera salían pálidos u oscuros por el cielo de foto; ahora llevan cielo pintado. Recámara y hospital estaban vacíos. Los interiores usan color puro. Reino, cielo e inframundo ya se veían bien.
- **Gestos vistos en hoja y corregidos:** saludar, celebrar, cruzado, caer y brincar. Con los brazos arriba, el giro hacia afuera es negativo. Hoja nueva: `PY ver_gestos.py salida.png gesto:cara …`.
- **Qué hace "pro" a los mundos de sus referencias:** un solo color con dorado, un protagonista enorme al fondo, molduras en todo y muchas luces. El Tribunal del Tiempo (Roblox, 1 ene 2027) lo sigue; falta su opinión y verlo abierto en Studio.
- **Primer video completo (31 dic 2026):** "Objeción", 1:32 vertical, 1,062 dibujos en calidad `rapida`. Tardó unas 2 horas de dibujo con 4 grupos de tomas a la vez (`HILOS=1`, un grupo por núcleo), más 2 minutos de montaje. Úsalo para calcular tiempos.
- Una toma con un solo actor se centra en él aunque haya un objeto al lado: si el objeto importa, pon la cámara a mano (`{"pos": [0,-6.6,1.7], "mira": [0,0,1.25], "lente": 40}`) y mira la foto antes de dibujar.
- Los animales con plumas o pelo "real" se ven pelones junto a personajes de bloques. La gallina de bloques con cejas de villana combina y da risa; los demás animales conviene hacerlos igual.
- En vertical, un objeto a más de 1.3 m del centro se sale de cuadro.
- Un corte nunca debe empezar con los ojos cerrados: ya lo evita `pelicula.py`.
- Para revisar ritmo y sonido antes de dibujar: fotos de cada toma (`--foto --borrador`) y `montar.py` con ellas.
- Color puro + cielo pintado + muchas luces acerca más al estilo de sus referencias que agregar textura.
- El halo del sol y la saturación del acabado se suman: en ciudades de juego el acabado va a un tercio.
- Brazos estirados hacia la cámara se ven como bloques; no usarlos en miniaturas.

- **Segundo video (1 ene 2027), "El carrusel que se arrancó del piso", 1:18 horizontal:** primero del motor con movimiento. Pidió guion "bien loco", "nada de bobo", voces "locas, no pasivas", escenas que "parezcan un juego nítido real" y mundos locos. Falta su calificación; el anterior sacó 5 de 10.
- **Tercer video (1 ene 2027), versión larga del carrusel, 3:01, y su corte vertical de 1:01:** el del carrusel "me gustó", y pidió la misma historia con mejor guion, su propia voz (ElevenLabs, "Santiago"), más nitidez, más cortes y movimientos de cámara, más efectos y escenas más locas; "más videojuego, pero más real". Nueva referencia de calidad: youtu.be/a-9Ep3KGlEg (contorno oscuro, mechones, tela y luz cálida). Falta su calificación.
- **Cuarto video (2 ene 2027), "Vendí a mi abuela por un peso", Short vertical de 1:19:** pidió que empiece con algo que impacte, mundos, muebles y abuela nuevos, mucho movimiento, sin ajolote abogado, y que los errores del guion se corrijan antes de enseñarle el video. 48 tomas. Falta su opinión.
- **Quinto video (2 ene 2027), "Al otro lado del flash, ep. 1: La última foto", Short vertical de 1:12:** hecho con 18 imágenes suyas (Nico, Lía y Eco), animadas con los movimientos del motor. Pidió vertical, su estructura de guion y un gancho que deje a la gente "con la palabra y qué pasará". Falta su opinión.
- Siempre que pida un video largo de una historia, conviene ofrecer también el corte vertical.
- El gancho funciona mejor con culpa: no "pasó algo", sino "yo lo provoqué y lo escondí".

## Sin ver todavía
La primera vez que una idea los use, mira la foto con cuidado y corrige antes de enseñarla:
- Objetos `dinero`, `trofeo`, `ovni`, `regalo` en escena.
- `paneo`, agua en movimiento y autos que avanzan: revisados en foto o en código, falta verlos en video.
- Efectos de miniatura: velocidad, llamas, billetes, explosión, salpicón.

## Miniaturas hechas
| Fecha | Idea | Truco | Qué dijo o qué clics tuvo |
|---|---|---|---|
| 31 dic 2026 | Taco grita ¡OBJECIÓN! y Santi entra en pánico | portal y cara enorme | "me gusta el estilo" |
| 31 dic 2026 | Santi policía descubre que Bruno es el ladrón | flecha que revela | "me gusta el estilo" |
| 1 ene 2027 | Vale medio de oro, Santi no la alcanza, "¡JUGUETE!" | transformación a medias y cuatro colores fuertes | falta su opinión |
| 1 ene 2027 | Tiburón de juguete gigante, carrusel volando, "¡NO SUBAS!" (horizontal y vertical) | cielo de día, sacada del motor con movimiento | **"no se ve tan bonita"** (pálida y plana) |
| 1 ene 2027 | Cara de Vale partida: un lado llora y el otro es de oro; carrusel arrancándose del piso de noche, "¡NO SUBAS!" | dos mitades opuestas con corte de luz, hecha en Blender sobre un fondo del motor con movimiento | rehecha; falta su opinión |
| 2 ene 2027 | Eco enorme con ojos de luz detrás de Lía, que llora y sale de la foto, "¡NO ENTRES!" | vertical, armada con las capas de las imágenes del usuario | falta su opinión |
| 31 dic 2026 | Santi entre Taco y la gallina villana, "¡REGRÉSALO!" | villano enorme y reloj dorado | falta su opinión |
| 2 ene 2027 | La abuela reina con corona sobre los tubos, etiqueta de $1 y Santi aterrado, "¡VENDIDA!" | vertical; trono de calavera de noche con rayos | falta su opinión |

## Ideas propuestas
1 ene 2027: el piso es lava de verdad; las mentiras de Santi se hacen realidad; vendió a su abuela por un peso. **Eligió la de la abuela.** Guion en `canal-3d/guiones/vendi-a-mi-abuela.md`, pidió hacerla como Short vertical de 1:15.
