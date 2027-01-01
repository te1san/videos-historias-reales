# Guion y formato del episodio

## Cómo contar la historia
La estructura completa está en `formula-viral.md`. En corto:
- **Gancho:** empieza en el momento más tenso o absurdo; explica después cómo llegaron ahí.
- Santi narra en primera persona, rápido y con frases cortas. Una idea absurda con **una regla estricta** que se repite.
- Una toma = una frase corta (1.5 a 4 s). Cambia cámara, gesto o lugar en cada toma.
- Chistes que regresan, un problema que crece, un momento de corazón y un giro final.
- Short: 2:15 a 2:50, vertical. Largo: sigue `guion-largo.md`.

## Personajes
Santi (plan para todo, ninguno sale bien) · Vale (inventora, dice la verdad) · Taco (ajolote abogado, serio, cobra en tortas) · Bruno (rival presumido) · Doña Chelo (abuela peligrosa) · Director Cuadros (autoridad gruñona).

## JSON
```json
{"titulo": "", "formato": "9:16", "trajes": {"santi": "policia"},
 "escenas": [{"lugar": "ciudad", "hora": "dia", "musica": "alegre", "op": {},
  "tomas": [{"texto": "Lo que se oye.", "voz": "santi", "camara": "medio", "zoom": [1, 1.07], "fx": "pop",
   "actores": [{"quien": "santi", "traje": "policia", "expr": "feliz", "accion": [[0, "saludar"], [1, "hablar"]], "x": -0.7, "y": 0, "giro": 10}]}]}]}
```
- `formato`: 16:9 | 9:16. `hora`: dia | atardecer | noche. `musica`: alegre | tension | misterio | triste | no. `fx`: pop | golpe | brillo | whoosh.
- `camara`: general | medio | cerca | bajo | alto | lado, o `{"pos": [x,y,z], "mira": [x,y,z], "lente": 35}`. `enfoca`: a quién. `temblor`: 0 a 2.
- `objetos` de la escena (quietos) o de una toma (con movimiento): `{"tipo": "auto", "modelo": "deportivo", "color": "#ff1f2e", "raya": "#ffffff", "x": 2, "y": 4, "giro": -100}`. En una toma suma `"hacia": [dx, dy], "en": segundos` y el auto avanza con las llantas girando. `giro` 0 mira a la derecha y -90 a la cámara. Lista completa en `lugares.md`.
- Un objeto con movimiento también acepta `"brinca": 0.35` (salta mientras avanza). En vertical caben unos 1.3 m a cada lado del centro: revisa que lo que entra a cuadro sí se vea.
- `"rebobina": 4, "dur": 0.9, "contador": {"titulo": "OBJECIONES", "de": 3, "a": 2}` en lugar de una toma normal: regresa el tiempo por las 4 tomas anteriores con un reloj dorado. No se dibuja, la crea `montar.py`.
- `"camFija": true` deja la cámara quieta aunque el personaje corra; `"z"` en un actor lo sube encima de algo; `"previo": 0.3` entra al corte con el gesto ya hecho (sirve para el primer cuadro del video).
- Repite la misma cámara y posiciones entre tomas del mismo lugar: el fondo se reutiliza y se ahorran unos 3 minutos por toma.
- `fx` puede ser una lista: `["whoosh", "gallina"]`. Hay golpe, brillo, pop, whoosh, splash, gallina, risas y rebobina.
- `tono` de la escena: alegre (lo normal) | aventura | magico | tension | misterio | triste. Cambia color y contraste; si falta, sale de la música.
- `contorno` (0 a 1, normal 0.35): luz alrededor de los personajes. `calidad` del episodio: rapida | pro | cine.
- `contador` (marcador fijo arriba a la izquierda) y `cartel` (letrero grande): ver `retos.md`.
- **Datos obligatorios del episodio** (los revisa `revisar.py`): `persona` (quién importa, debe salir antes del segundo 15), `promesa`, `gancho_final`, y `razon` en cada escena. `gancho_aprobado` y `guion_aprobado` van en `true` solo cuando el usuario ya dijo que sí.
- `"paneo": [-1, 1]` en una toma: la cámara recorre la escena de izquierda a derecha ([1, -1] al revés) sin tardar más en dibujar. Acerca un poco la imagen para tener espacio.
- Al caminar de lado el personaje muestra media cara; con `"perfil": true` en el actor va de perfil completo.
- `expr` (también lista con tiempos): neutral feliz risa triste llora enojo susto pena duda orgullo serio decidido malvado amor dormido panico.
- `accion`: quieto hablar saludar caminar correr brincar celebrar senalar pensar cruzado cadera reir llorar asustado enojado salir triste poder saludo_militar caer. Para moverse: `"hacia": [dx, dy], "en": segundos`.
- Metros: x derecha, y hacia el fondo. Sin `x`, los actores se reparten solos.
- El fondo de cada toma es fijo, menos el agua, que se mueve sola; la cámara puede acercarse, recorrer (`paneo`) y temblar.
