"""Voces con ElevenLabs. La clave NO va aquí: la pone el entorno (Network secret, header xi-api-key).
  python voces.py listar                       voces de tu cuenta
  python voces.py episodio.json carpeta        genera audio/NNN.mp3 + tiempos por palabra (solo lo que cambió)"""
import sys, os, json, base64, hashlib, subprocess, urllib.request, urllib.error
AQUI = os.path.dirname(os.path.abspath(__file__)); API = 'https://api.elevenlabs.io/v1'; VOCES = AQUI + '/../assets/voces.json'


def pedir(ruta, cuerpo=None):
    r = urllib.request.Request(API + ruta, data=json.dumps(cuerpo).encode() if cuerpo else None, headers={'xi-api-key': 'la-pone-el-entorno', 'Content-Type': 'application/json'})
    try: return json.load(urllib.request.urlopen(r, timeout=120))
    except urllib.error.HTTPError as e:
        t = e.read().decode(errors='replace')[:400]
        sys.exit(('Falta la clave de ElevenLabs (o es inválida). Entorno > Edit > Network secrets: host api.elevenlabs.io, header xi-api-key.\n' if e.code == 401 else '') + f'ElevenLabs {e.code}: {t}')


if sys.argv[1] == 'listar':
    for v in pedir('/voices')['voices']: print(v['voice_id'], '|', v['name'], '|', ', '.join(f'{k}={x}' for k, x in (v.get('labels') or {}).items()))
    sys.exit()
EP = json.load(open(sys.argv[1])); OUT = sys.argv[2] + '/audio'; os.makedirs(OUT, exist_ok=True); V = json.load(open(VOCES)); tomas = [t for e in EP['escenas'] for t in e['tomas']]
falta = {t.get('voz', 'santi') for t in tomas if t.get('texto')} - {k for k, v in V['voces'].items() if v.get('voice_id')}
if falta: sys.exit(f'Sin voz asignada en assets/voces.json: {", ".join(sorted(falta))}. Usa "listar" y elige una para cada quien.')
car = 0
for i, t in enumerate(tomas):
    if not t.get('texto'): continue
    v = V['voces'][t.get('voz', 'santi')]; c = dict(text=t['texto'], model_id=V['modelo'], voice_settings=v.get('ajustes', {})); h = hashlib.sha1(json.dumps([c, v['voice_id'], V.get('tempo')], sort_keys=True).encode()).hexdigest(); f = f'{OUT}/{i:03d}'
    if os.path.exists(f + '.json') and json.load(open(f + '.json')).get('h') == h: continue
    d = pedir(f'/text-to-speech/{v["voice_id"]}/with-timestamps?output_format=mp3_44100_128', c); open(f + '-o.mp3', 'wb').write(base64.b64decode(d['audio_base64'])); k = V.get('tempo', 1.0); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f + '-o.mp3', '-filter:a', f'atempo={k}', f + '.mp3'], check=True); os.remove(f + '-o.mp3')
    a = d['alignment']; P, w, ini = [], '', 0
    for ch, s, e in zip(a['characters'] + [' '], a['character_start_times_seconds'] + [0], a['character_end_times_seconds'] + [0]):
        if ch.isspace():
            if w: P.append([w, round(ini / k, 3), round(fin / k, 3)])
            w = ''
        else:
            if not w: ini = s
            w += ch; fin = e
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f + '.mp3'], capture_output=True, text=True).stdout); json.dump(dict(h=h, palabras=P, dur=round(max(dur, t.get('dur', 0)) + t.get('pausa', .08), 3)), open(f + '.json', 'w'), ensure_ascii=False); car += len(t['texto']); print('voz', i, t.get('voz', 'santi'))
print('caracteres gastados:', car)
