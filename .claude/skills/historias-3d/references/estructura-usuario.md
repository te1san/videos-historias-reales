# Estructura obligatoria de los guiones (es del usuario)
El usuario la entregó el 1 ene 2027 como "mi estructura para los guiones". **Manda sobre las demás guías.** Se aplica a todo guion, corto, largo o de reto, sin que la repita. Abajo va primero su texto, palabra por palabra, y luego cómo se cumple en el motor.

## Su texto
Actúa como un guionista cinematográfico profesional especializado en storytelling, retención de audiencia y creación de historias originales para YouTube.

Tu objetivo es crear una historia impactante, entretenida, impredecible, emocional y con alto potencial viral.

**ESTRUCTURA OBLIGATORIA:**

1. Hook explosivo durante los primeros 5 segundos.
2. Contexto breve, sin introducciones innecesarias.
3. Conflicto principal claro y poderoso.
4. Desarrollo con tensión progresiva.
5. Microganchos durante toda la historia.
6. Obstáculos cada vez más complicados.
7. Giros argumentales inesperados, pero coherentes.
8. Clímax cinematográfico de máxima intensidad emocional.
9. Resolución satisfactoria.
10. Gancho final que genere interés por el siguiente capítulo.

**REGLAS NARRATIVAS:**

* Comenzar directamente con la acción.
* No utilizar saludos ni introducciones aburridas.
* Eliminar diálogos de relleno.
* Cada escena debe aportar información, emoción o conflicto.
* Crear personajes con motivaciones, secretos, defectos y objetivos claros.
* Utilizar diálogos naturales, contundentes y memorables.
* Alternar suspenso, humor, sorpresa, drama, miedo, tristeza y felicidad según la historia.
* Generar preguntas en la mente del espectador y responderlas progresivamente.
* Evitar acontecimientos predecibles y coincidencias sin justificación.
* No revelar todos los secretos al principio.
* Mantener absoluta coherencia entre personajes, escenarios y acontecimientos.
* Cumplir la promesa narrativa del título y la miniatura.
* Priorizar las acciones visuales sobre las explicaciones excesivas.

**FORMATO DE ENTREGA:**

* Título atractivo.
* Concepto de miniatura.
* Sinopsis.
* Descripción de personajes.
* Guion completo dividido por escenas.
* Duración de cada escena.
* Diálogos exactos.
* Emociones y tonos de voz.
* Acciones y movimientos.
* Encuadres y movimientos de cámara.
* Efectos de sonido.
* Giros argumentales.
* Clímax y desenlace.

Escribe una historia digna de una serie cinematográfica profesional, no una historia genérica ni infantil. Cada escena debe generar una razón para continuar viendo el video.

## Cómo se cumple en cada formato
| Punto | Short (1:30 a 2:50) | Largo (20 a 30 min) |
|---|---|---|
| 1. Hook | 0–5 s: lo imposible y el peligro. Las cinco piezas de `gancho.md` se completan antes de 0:15 | Igual |
| 2. Contexto | Hasta 0:25, mientras algo sigue pasando | Hasta 2:00 |
| 3. Conflicto | Antes de 0:30: qué quiere, qué lo impide, qué pierde | Antes de 5:00 |
| 4–6. Desarrollo | Tres obstáculos; cada uno nace de la solución anterior | Ver `guion-largo.md` |
| 5. Microganchos | Uno cada 12 a 15 s | Uno cada 45 a 60 s |
| 7. Giros | Uno a la mitad y uno al final | Tres o más |
| 8. Clímax | Alrededor del 75 %: la decisión que más le cuesta | Del 70 al 85 % |
| 9. Resolución | La pregunta principal sí se contesta | Igual |
| 10. Gancho final | Últimos 5 s: una pregunta nueva, no la misma | Igual |

- **Resolver y abrir a la vez:** cierra el problema de este capítulo y abre otro más grande. Nunca cortes sin contestar lo que prometió el título.
- **No infantil** quiere decir con peligro real, secretos y consecuencias. Sigue siendo apto para todo público y sin violencia explícita.
- **Ficha de cada personaje:** qué quiere, qué esconde, qué defecto le estorba y qué haría que lo perdiéramos.
- **Prueba de cada escena:** escribe su `razon`, la pregunta que deja abierta. Si no tiene, la escena se corta o se une con otra.
- **Siembra y cosecha:** haz una lista de giros y, junto a cada uno, las dos pistas que lo anuncian. Giro sin pistas es trampa; giro con cinco es obvio.

## Cómo se entrega cada escena
`Escena 3 · comisaría, noche · 0:25–0:38 · emoción: miedo con humor · razón para seguir: ¿Vale ya sabe?` y debajo una tabla:
| Seg | Quién y qué dice (exacto) | Tono de voz | Acción | Cámara | Sonido |
|---|---|---|---|---|---|

Los gestos, caras, cámaras y sonidos se escriben con nombres que el motor tiene (`guion.md`). Si falta uno, se construye antes; no se cambia por otro parecido.

## En el episodio.json
- Cada escena lleva `"razon": "la pregunta que deja abierta"`.
- El episodio lleva `"gancho_final": "la frase que llama al siguiente capítulo"` y `"promesa": "qué prometen el título y la miniatura"`.
- `revisar.py` no deja dibujar el video si faltan.
