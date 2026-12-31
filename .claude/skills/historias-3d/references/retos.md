# Videos de reto (estructura tipo MrBeast, en 3D y con historia propia)

Úsalo cuando el usuario pida un reto, supervivencia, competencia, "$1 contra $1,000,000" o "estilo MrBeast".
Sale de revisar los 50 videos más vistos que devolvió vidIQ (31 dic 2026) y leer completos tres guiones. **Se toma la estructura, nunca** su nombre, cara, logo, equipo, títulos exactos, chistes ni marcas.

## 1. Tres formatos

| Formato | Ejemplo leído | Vistas | Cuándo conviene |
|---|---|---|---|
| **Aguanta X días** | Un hombre gana $10,000 por cada día en un supermercado | 568 M | un lugar, pocos personajes: **el más fácil de hacer** |
| **De lo barato a lo imposible** | Boletos de avión de $1 a $500,000 | 632 M | muchos lugares vistosos, chistes rápidos |
| **Supervivencia en grupo** | 7 días en una isla desierta | 554 M | amistad, desastres, lugares naturales |

De esos 50 videos, 13 son de aguantar días u horas y 9 son "$1 contra…".

## 2. Lo que tienen en común
1. **La promesa completa en 15 segundos:** qué pasa, dónde, cuánto dura y qué se gana. Sin saludo. Se ve en pantalla mientras se dice.
2. **Una regla que se puede ver:** una línea roja, un círculo, un reloj. Se entiende sin sonido.
3. **Un número que avanza siempre** (día, dinero, agua). El público se queda para ver hasta dónde llega.
4. **Un giro a la regla muy pronto** (5 %): lo que parecía fácil ahora cuesta algo.
5. **Avisan lo que viene:** "más tarde no tendremos tanta suerte", "él no sabe que voy a cortar la luz". Uno cada 2 a 4 minutos, y **siempre se cumple**.
6. **Cada parte sube:** más caro, más raro, más difícil. Nunca dos partes iguales.
7. **Bloques cortos:** lo aburrido se salta en una frase ("los días 7, 8 y 9…").
8. **Amigos con un papel fijo** que se molestan con cariño; una broma que regresa.
9. **El dinero deja de importar:** al final la decisión es personal, no el premio.
10. **Final rápido:** resultado, una emoción y se acaba.

## 3. Esqueletos (en % del video)

**A. Aguanta X días**
| % | Qué pasa |
|---|---|
| 0–2 | Reto, premio y regla visible. "Y empieza ahora" |
| 2–5 | Demasiada confianza: "voy a durar años" |
| 5 | **Giro de la regla:** para ganar cada día hay que entregar algo del lugar |
| 5–33 | Se adapta, inventa, construye; mejoras cada vez más locas; se saltan días |
| 34 | **Razón personal:** para quién quiere el premio, y qué fecha se va a perder |
| 41–48 | Avisan el desastre, le dan un momento feliz y **luego se lo quitan** (sin luz) |
| 48–70 | Todo cuesta el doble; se aburre, habla solo, hace una travesura |
| 76 | **Accidente grande**, por su propia culpa |
| 83–90 | Punto más bajo: silencio, casi sin palabras |
| 93–97 | **La decisión:** más premio, o lo que de verdad quiere |
| 100 | Cruza la línea. Contador final |

**B. De lo barato a lo imposible**
Muestra 5 segundos de lo más caro (0–2 %) → empieza por lo peor, que da miedo o risa → recuerda lo mejor (9 %) → 5 a 7 niveles, cada uno con **una sorpresa, un defecto y un chiste** (11, 18, 24, 37, 57 %) → un nivel raro a la mitad → el último ocupa el 20 % final → giro: se comparte con alguien que no lo esperaba.
En los niveles altos pon un defecto absurdo; rompe la envidia y da risa.

**C. Supervivencia en grupo**
Se va el barco (0 %) → "quedan 4 horas de luz" → cada día una **meta** y un **desastre** → se acaba un recurso (18 %) → aventura innecesaria (31 %) → plan peligroso (41 %) → sorpresa escondida (59–66 %) → perdidos de noche (77 %) → se cae el refugio (86 %) → se quieren rendir (91 %) → descubren que lo mejor fue estar juntos (95 %).

## 4. Cómo se hace nuestro
Un reto solo, sin historia, en dibujos pierde fuerza: el público de MrBeast sabe que el dinero y el peligro son reales, y aquí no lo son. Se compensa con lo que él no puede hacer:
- **Lugares y reglas imposibles:** 7 días dentro de un reloj, una noche en el castillo que cambia de lugar, un volcán con cuartos de hotel.
- **Un secreto o mentira** de `guion-largo.md`: alguien hace trampa, el premio no es lo que creen, quien organiza el reto necesita perder.
- **Giro final** que cambia de qué se trataba el reto.
- El premio es algo de la historia. **No ofrezcas premios reales al público** ni digas que regalaste algo que no regalaste.
- Peligro de caricatura; nada que un niño pueda imitar y lastimarse.

Papeles: Doña Chelo pone los retos y la regla con trampa · Santi se confía · Vale calcula cuánto falta · Taco lee la letra chiquita y cobra comisión · Bruno compite y hace trampa.

**Moldes de idea** (cambia lugar, número y regla): "Sobreviví X días en ___" · "Casa de $1 contra casa de $1,000,000" · "El último en salir de ___ se queda con ___" · "Cada hora ___ se hace más ___" · "Si tocas ___, pierdes".

**Ejemplo de ficha** (muestra): *"El último que salga de la casa de mi abuela se la queda"*. Regla: cada noche desaparece un cuarto. Contador: cuartos que quedan. Giro: Doña Chelo los cierra para que por fin todos cenen en la misma mesa. Decisión: ganar la casa o abrir la puerta para que nadie se vaya.

## 5. En el motor
- **Contador en cada toma del reto:** `"contador": {"titulo": "DÍA 5 DE 7", "de": 4, "a": 3, "antes": "", "despues": " COCOS", "color": "#ffd23f"}`. Con dinero, `"antes": "$"`. Sube o baja solo durante la toma; sin `de`, se queda fijo. Lleva la cuenta en una tabla antes de escribir las tomas, para que nunca se contradiga, y cuida el singular ("1 COCO").
- **Letrero de nivel:** `"cartel": "$1 VS $1,000,000"` en la primera toma de cada nivel, con `"fx": "golpe"`.
- **Pocos personajes:** de 2 a 5 por toma. "100 personas" se cuenta con el contador, no dibujando a 100.
- **Reutiliza el lugar** y cámbialo con los días: de día, de noche, ordenado, destruido. Cada nivel de B pide un lugar nuevo, así que tarda más.
- Primera toma: el lugar completo con `general`, el reto dicho y el contador ya en pantalla.
- Ritmo parecido al largo: tomas de 1.5 a 3 s. Duración para empezar: Short de 2:30 (un solo giro) o largo de 8 a 12 minutos.

## 6. Revisión
- [ ] ¿El reto se entiende en una frase y con la primera imagen?
- [ ] ¿La regla se ve?
- [ ] ¿El número cambia en cada parte y nunca se contradice?
- [ ] ¿Cada aviso se cumple?
- [ ] ¿Cada parte es distinta y más grande que la anterior?
- [ ] ¿Hay una razón personal y una decisión al final?
- [ ] ¿Es claramente nuestro y no una copia?
