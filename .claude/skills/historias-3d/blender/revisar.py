"""Revisor automático: encuentra errores ANTES de gastar horas dibujando. pelicula.py lo corre solo y no dibuja el video si hay errores.
  PY revisar.py episodio.json        -> lista ERRORES (hay que corregirlos) y avisos (míralos)
Episodio: "gancho_aprobado": true y "guion_aprobado": true solo cuando el usuario ya dijo que sí; "persona": quién importa en la historia (vale)."""
import sys, os, re, json
AQUI = os.path.dirname(os.path.abspath(__file__)); BUENAS = {'feliz', 'risa', 'amor', 'orgullo'}
ACCIONES = set(re.findall(r"n == '(\w+)'", open(AQUI + '/acciones.py').read())) | {'caminar', 'correr'}
CAMARAS = {'general', 'medio', 'cerca', 'bajo', 'alto', 'lado'}; FX = {'pop', 'golpe', 'brillo', 'whoosh', 'splash', 'gallina', 'risas', 'rebobina'}; MUSICA = {'alegre', 'tension', 'misterio', 'triste', 'no'}; TONOS = {'alegre', 'aventura', 'magico', 'tension', 'misterio', 'triste'}
GRAVE = re.compile(r'problema|peligro|muri|ladrón|atrap|perd|miedo|secreto|descubr|culpa|escap|nadie sabe|última|no me acuerdo|amanecer|arrest', re.I)
pal = lambda s: len(re.findall(r'\w+', s or '')); lista = lambda v: [] if v is None else [v] if isinstance(v, str) else [x[1] if isinstance(x, (list, tuple)) else x for x in v]


def dura(t, f=None):
    """Segundos de la toma: del audio si ya existe; si no, a unas 210 palabras por minuto."""
    if f and os.path.exists(f): return json.load(open(f))['dur']
    return max(t.get('dur', 0), pal(t.get('texto')) / 3.5, .5) + (t.get('pausa') or 0)


def revisar(EP, salida=None):
    from caras import EXPR
    import lugares, objetos
    objetos.biblioteca(); E, A = [], []; T = [(e, t) for e in EP.get('escenas', []) for t in e.get('tomas', [])]; V = EP.get('formato') == '9:16'; ELENCO = json.load(open(AQUI + '/../assets/elenco.json')); ELENCO = set(ELENCO.get('personajes', ELENCO)); TRAJES = set(json.load(open(AQUI + '/../assets/trajes.json')))
    if not T: return ['El episodio no tiene tomas.'], []
    if EP.get('formato') not in ('9:16', '16:9'): E.append('"formato" debe ser 9:16 (Short) o 16:9 (largo).')
    if EP.get('calidad', 'pro') not in ('rapida', 'pro', 'cine'): E.append('"calidad" debe ser rapida, pro o cine.')
    def mal(i, que, v, ok): E.append(f'Toma {i}: {que} "{v}" no existe. Hay: {", ".join(sorted(ok))}.')
    for q, j in EP.get('trajes', {}).items():
        if q not in ELENCO: E.append(f'"trajes": no existe el personaje "{q}".')
        if j and j not in TRAJES: E.append(f'"trajes": no existe el traje "{j}".')
    i = 0
    for n, e in enumerate(EP['escenas']):
        if e.get('lugar') not in lugares.LUGARES: E.append(f'Escena {n + 1}: no existe el lugar "{e.get("lugar")}". Constrúyelo antes.')
        if e.get('hora', 'dia') not in ('dia', 'atardecer', 'noche'): E.append(f'Escena {n + 1}: hora "{e["hora"]}" no existe.')
        if e.get('musica', 'alegre') not in MUSICA: E.append(f'Escena {n + 1}: música "{e["musica"]}" no existe.')
        if e.get('tono', 'alegre') not in TONOS: E.append(f'Escena {n + 1}: tono "{e["tono"]}" no existe.')
        if len((e.get('razon') or '').strip()) < 8: E.append(f'Escena {n + 1}: falta "razon", la pregunta que hace seguir viendo (estructura-usuario.md).')
        i += len(e.get('tomas', []))
    antes = None
    for i, (e, t) in enumerate(T):
        if 'rebobina' in t:
            if i == 0 or not t.get('dur'): E.append(f'Toma {i}: "rebobina" necesita "dur" y tomas antes.')
            antes = None; continue
        ac = t.get('actores') or []; c = t.get('camara', 'medio'); dur = dura(t, salida and f'{salida}/audio/{i:03d}.json')
        if not ac: E.append(f'Toma {i}: no tiene actores.'); continue
        if isinstance(c, str) and c not in CAMARAS: mal(i, 'la cámara', c, CAMARAS)
        if isinstance(c, dict) and not {'pos', 'mira'} <= set(c): E.append(f'Toma {i}: la cámara a mano necesita "pos" y "mira".')
        for f in lista(t.get('fx')):
            if f not in FX: mal(i, 'el efecto', f, FX)
        ids = [a.get('quien') for a in ac]
        if len(ids) != len(set(ids)): E.append(f'Toma {i}: un personaje sale dos veces.')
        if t.get('texto') and t.get('voz', 'santi') not in ELENCO: mal(i, 'la voz', t['voz'], ELENCO)
        if t.get('enfoca') and t['enfoca'] not in ids: E.append(f'Toma {i}: enfoca a "{t["enfoca"]}", que no está en la toma.')
        for a in ac:
            q = a.get('quien')
            if q not in ELENCO: mal(i, 'el personaje', q, ELENCO)
            if a.get('traje') and a['traje'] not in TRAJES: mal(i, 'el traje', a['traje'], TRAJES)
            for x in lista(a.get('expr')):
                if x not in EXPR: mal(i, 'la cara', x, EXPR)
            for x in lista(a.get('accion')):
                if x not in ACCIONES: mal(i, 'el gesto', x, ACCIONES)
            if a.get('hacia') and not set(lista(a.get('accion'))) & {'caminar', 'correr', 'brincar', 'caer', 'salir'}: E.append(f'Toma {i}: {q} se desliza sin mover las piernas; usa caminar o correr.')
            if set(lista(a.get('accion'))) & {'caminar', 'correr'} and not a.get('hacia'): A.append(f'Toma {i}: {q} camina sin avanzar; falta "hacia".')
        for a in range(len(ac)):
            for b in range(a):
                if all(k in q for q in (ac[a], ac[b]) for k in ('x',)) and abs(ac[a]['x'] - ac[b]['x']) < .9 and abs(ac[a].get('y', 0) - ac[b].get('y', 0)) < .8: E.append(f'Toma {i}: {ids[a]} y {ids[b]} están encimados; sepáralos 1.1 m.')
        lim = 1.3 if V else 3.2
        for o in t.get('objetos', []) + e.get('objetos', []):
            if o.get('tipo') not in objetos.TIPOS: E.append(f'Toma {i}: no existe el objeto "{o.get("tipo")}".')
        if isinstance(c, str):
            for o in t.get('objetos', []):
                if abs(o.get('x', 0)) > lim and o.get('y', 2.5) < 3 and not o.get('hacia'): A.append(f'Toma {i}: "{o.get("tipo")}" está a {abs(o["x"])} m del centro y puede salir cortado.')
                if len(ac) == 1 and c in ('medio', 'cerca') and o.get('y', 2.5) < 1.5: A.append(f'Toma {i}: la cámara sigue a {ids[0]} y puede cortar "{o.get("tipo")}"; pon la cámara a mano.')
        hab = next((a for a in ac if a.get('quien') == t.get('voz', 'santi')), None)
        if hab and GRAVE.search(t.get('texto', '')) and lista(hab.get('expr')) and lista(hab.get('expr'))[0] in BUENAS: A.append(f'Toma {i}: {hab["quien"]} dice algo serio con cara "{lista(hab["expr"])[0]}": "{t["texto"]}"')
        if dur > 4.5: A.append(f'Toma {i}: dura {dur:.1f} s sin corte; divídela o agrega otro gesto.')
        fir = json.dumps([e.get('lugar'), c, sorted(map(str, ids)), [a.get('x') for a in ac]])
        if fir == antes: A.append(f'Toma {i}: repite el mismo encuadre de la toma anterior.')
        antes = fir
    # gancho: los primeros 15 segundos (references/gancho.md)
    t0 = w = 0; G = []
    for i, (e, t) in enumerate(T):
        if t0 >= 15: break
        d = dura(t, salida and f'{salida}/audio/{i:03d}.json'); w += pal(t.get('texto')) * min(1, (15 - t0) / d); G.append(t); t0 += d
    if t0 >= 12:
        txt = ' '.join(t.get('texto', '') for t in G); quien = {a.get('quien') for t in G for a in t.get('actores', [])}; per = EP.get('persona')
        if w < 50: E.append(f'Gancho flojo: {w:.0f} palabras en 15 s; las referencias dicen unas 64. Llena con problema, no con pausas.')
        if pal(G[0].get('texto')) < 4: E.append(f'Gancho: la primera frase ("{G[0].get("texto", "")}") no se entiende sola.')
        if not per: E.append('Falta "persona": quién es la persona que importa en esta historia.')
        elif per not in quien: E.append(f'Gancho: {per}, la persona que importa, no sale en los primeros 15 s.')
        if len(quien) < 2: E.append('Gancho: sale un solo personaje; falta quien crea el problema.')
        if not re.search(r'problema|pero|nadie|y no |ahora|acaba de', txt, re.I): A.append('Gancho: no encuentro el problema ("el problema es que…").')
        q = [t for t in G if t.get('actores') and all(set(lista(a.get('accion')) or ['hablar']) <= {'quieto', 'hablar'} for a in t['actores'])]
        if len(q) > len(G) / 2: E.append(f'Gancho: en {len(q)} de {len(G)} tomas todos están parados. Pon acción: correr, señalar, caer, esconderse.')
        if len(G) < 5: A.append(f'Gancho: solo {len(G)} tomas en 15 s; las referencias cambian más seguido.')
        t5 = w5 = 0
        for i, t in enumerate(G):
            if t5 < 5: d = dura(t, salida and f'{salida}/audio/{i:03d}.json'); w5 += pal(t.get('texto')) * min(1, (5 - t5) / d); t5 += d
        if w5 < 14: E.append(f'Hook: {w5:.0f} palabras en los primeros 5 s; no alcanza a explotar.')
        if re.search(r'\b(hola|bienvenid|buenas|mi nombre es|en este video)', txt, re.I): E.append('Hook: trae saludo o presentación. Empieza con la acción.')
    for k, n in (('gancho_final', 'el gancho hacia el siguiente capítulo'), ('promesa', 'qué prometen el título y la miniatura')):
        if len((EP.get(k) or '').strip()) < 8: E.append(f'Falta "{k}": {n} (estructura-usuario.md).')
    tot = sum(dura(t, salida and f'{salida}/audio/{i:03d}.json') for i, (_, t) in enumerate(T)); W = sum(pal(t.get('texto')) for _, t in T)
    if tot > 20 and W / tot * 60 < 180: A.append(f'Va lento: {W / tot * 60:.0f} palabras por minuto; las referencias van de 180 a 255.')
    if len({e.get('lugar') for e, _ in T}) < 2 and tot > 60: A.append('Todo pasa en un solo lugar.')
    mov = sum(1 for _, t in T for a in t.get('actores') or [] if a.get('hacia')) + sum(1 for _, t in T if t.get('paneo'))
    if tot > 30 and mov < len(T) * .15: A.append(f'Poco movimiento: {mov} desplazamientos en {len(T)} tomas. Haz que caminen ("hacia") y que la cámara recorra ("paneo").')
    for k, n in (('gancho_aprobado', 'el gancho'), ('guion_aprobado', 'el guion')):
        if not EP.get(k): E.append(f'El usuario todavía no aprueba {n} ("{k}": true solo cuando diga que sí).')
    return E, A


def informe(EP, salida=None):
    E, A = revisar(EP, salida)
    for x in E: print('ERROR ', x)
    for x in A: print('aviso ', x)
    print(f'{len(E)} errores, {len(A)} avisos.', 'No se puede dibujar el video.' if E else 'Listo para dibujar.'); return E, A


if __name__ == '__main__': sys.exit(1 if informe(json.load(open(sys.argv[1])), sys.argv[2] if len(sys.argv) > 2 else None)[0] else 0)
