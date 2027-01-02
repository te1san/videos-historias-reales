---
name: historias-3d
description: Motor del canal "Santi historia 3D". Convierte una idea o un guion en una historia animada 3D con estilo de videojuego y acabado de película, usando siempre a los personajes fijos (Santi, Vale, Taco el ajolote, Bruno, Doña Chelo, Director Cuadros), vestidos según su papel y en ciudades y mundos 3D estilo videojuego, con voces de ElevenLabs y subtítulos de una palabra. Úsala siempre que el usuario dé una idea de contenido, un guion o un tema para su canal, o pida un Short, un video largo, una escena, una imagen, una miniatura, un traje, un personaje o un lugar nuevo, o un video de reto tipo MrBeast en 3D, o llame a un especialista del equipo (diseñador, guionista, director, SEO, analista…), aunque no nombre la skill.
---

# Historias 3D: de una idea a un video

El usuario da solo la idea o el guion. Todo lo demás lo decides tú con estas reglas: quién sale, qué ropa lleva, dónde ocurre, cámaras, gestos y música. No le preguntes lo que ya está aquí. Háblale en español sencillo.

## Estilo fijo (ya aprobado)
- **Personajes:** siempre los mismos, muñecos de bloques. Nunca cambies cara, pelo ni colores base; cambia la **ropa** según el papel (policía, granjero, doctor…). Otros personajes solo como extras.
- **Lugares:** cualquiera que pida la historia, siempre en estilo **videojuego 3D** con acabado de película (lee `references/estilo-juego.md`). Ciudad, campo o castillo son ejemplos, no límites. Si falta un lugar o un traje, constrúyelo; no lo cambies por uno parecido.
- **Todo "wow":** cada cosa que pida la idea (mar, carro, casa, animal) va en 3D estilo videojuego, llamativa y con mucho color; busca primero en la biblioteca de `references/estilo-juego.md`. Un mar es turquesa, con olas, espuma, isla y barcos; un carro lleva pintura brillante, rines y faros. Nada plano, gris ni vacío, salvo que la escena sea triste o de miedo.
- **Nitidez de miniatura:** el usuario aprobó el acabado de las miniaturas y lo quiere igual en los videos: personajes nítidos con contorno de luz, colores vivos y fondos que se distinguen. Ya viene puesto (`blender/look.py`, 1080p); no lo apagues.
- **Mundos de Roblox Studio:** si pide un mundo o mapa para Roblox, sigue `references/roblox.md`.
- **Referencias:** @Frabyesp y @maaresitoR marcan el nivel y el formato. No copies sus personajes, historias, logos ni escenarios.
- No uses nada de la carpeta `videos/` (proyecto anterior). No uses vidIQ para generar imágenes salvo que lo pida.
- Contenido apto para todo público; los personajes son menores: nada sexualizado.

## El equipo
Trabaja como un equipo de diez especialistas (`equipo/README.md`). Antes de cada parte lee el archivo de quien la hace: `productor`, `guionista`, `escenografo`, `director`, `animador`, `sonido`, `disenador`, `seo`, `revisor`, `analista`. Tú haces todos los papeles; si el usuario pide solo a uno, trabaja solo ese.

## Mejorar siempre
Al empezar cualquier trabajo lee `references/bitacora.md`: son los gustos del usuario y lo aprendido. Al terminar, agrega lo nuevo (qué le gustó, qué corrigió, qué salió mal y cómo se arregló). Cada entrega debe superar a la anterior en algo concreto; dilo en una línea.

## Dos motores: elige bien
- **`vivo/` (el normal para videos):** dibuja como un videojuego. Todo se mueve: personajes que corren, saltan, empujan, lanzan y abrazan; caras que cambian poco a poco; cámara que persigue, gira y se mete a la cara; gente, juegos y efectos. Guía completa: `references/motor-vivo.md`.
- **Foto viva (`vivo/foto/`):** cuando el usuario mande sus propias imágenes para un video. Las separa en capas con profundidad y las anima: caras que hablan, cámara que entra, agua, luz y efectos. Guía: `references/foto-viva.md`.
- **`blender/`:** fondo quieto y luz de foto. Úsalo para miniaturas, fotos y lugares que solo existen ahí. Los pasos de abajo que dicen `PY` son de este motor.
El guion, el gancho, los trajes, las voces y la publicación valen igual para los dos.

## Pasos
1. `scripts/instalar.sh` (deja Blender en `~/.cache/historias3d/blender/venv/bin/python`, abajo `PY`).
2. **Adapta la idea.** Decide el papel de cada personaje y su traje, los lugares y el giro final. Si dio guion, respeta sus palabras y solo divide en tomas. Aplica siempre `references/estructura-usuario.md` (la estructura del usuario, obligatoria y por encima de las demás), `references/formula-viral.md` y `references/gancho.md` (enseña tres ganchos y espera a que elija uno) y arma el archivo con `references/guion.md`. **Si es un video largo (más de 5 minutos) o el usuario pide la estructura de las referencias, usa `references/guion-largo.md`**: él pone el tema y ese esqueleto pone la estructura, minuto a minuto. Si es un reto, competencia, supervivencia o comparación de precios, usa `references/retos.md`.
3. **Revisa lo que falta** en `assets/trajes.json` y `LUGARES` (`blender/lugares.py`) y la biblioteca de cosas y ciudades (`references/estilo-juego.md`). Para crear, lee `references/lugares.md`. Prueba con `PY ver_lugar.py lugar foto.png dia 640 12` y mira la foto antes de seguir.
4. Escribe `canal-3d/episodios/<nombre>.json`.
5. **Revisor automático:** `PY revisar.py episodio.json salida`. Corrige todos los ERRORES y mira cada aviso. `pelicula.py` lo corre solo y no dibuja el video si queda un error; nunca lo quites ni marques una aprobación que el usuario no dio.
6. **Fotos primero:** `PY pelicula.py episodio.json salida --foto` da una imagen por toma. Míralas, lee `salida/avisos.txt` (caras cortadas o tapadas), corrige y enséñaselas al usuario. No animes hasta que pida el video: tarda mucho más.
7. **Voces:** `PY voces.py episodio.json salida`. Gasta caracteres de su cuenta de ElevenLabs; hazlo con el guion ya aprobado. Si todavía no hay clave, usa las voces temporales gratis: `~/.cache/historias3d/voz/venv/bin/python voz_temporal.py episodio.json salida` (dice al inicio cómo se instalan) y avisa que son temporales.
8. **Animar:** `PY pelicula.py episodio.json salida` (en segundo plano; retoma donde quedó; `--solo=2,3` para tomas sueltas, `--borrador` para ver movimiento, `--calidad=rapida|pro|cine`; lo normal es `pro`).
9. **Montar:** `PY montar.py episodio.json salida` da `video.mp4`. Revisa cuadros del video antes de entregarlo.

Trabaja dentro de `blender/`. Corre una sola toma a la vez: cada una ya usa todo el procesador.

## Voces
La clave vive en el entorno (Network secret `api.elevenlabs.io`, header `xi-api-key`); nunca la pidas en el chat. Si `assets/voces.json` no tiene `voice_id`, corre `voces.py listar`, propón una voz por personaje y guarda la que elija.

## Publicar
No subas ni publiques nada en YouTube sin que lo pida. Entrega también título y descripción (`equipo/seo.md`) y la miniatura con el estilo del banner (`equipo/disenador.md`, `blender/miniatura.py`), sin gastar créditos de vidIQ.
