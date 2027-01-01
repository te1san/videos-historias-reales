"""Comprueba que se entienda cada voz con la música y los efectos encima: python oye.py carpeta"""
import sys, json, os, difflib, re, unicodedata, subprocess, numpy as np, sherpa_onnx
O = sys.argv[1]; C = os.path.expanduser('~/.cache/historias3d/voz/oido'); f = lambda s: [C + '/' + x for x in os.listdir(C) if x.startswith(s) and x.endswith('.onnx')][0]
r = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=f('encoder'), decoder=f('decoder'), joiner=f('joiner'), tokens=C + '/tokens.txt', num_threads=2, model_type='nemo_transducer')
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', O + '/mezcla.wav', '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'], capture_output=True).stdout, np.float32); n = lambda s: re.sub('[^a-z0-9 ]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()).split()
H = json.load(open(O + '/audio/habla.json')); t = 0; v = set()
for q in json.load(open(O + '/tomas.json')):
    for k, d in q['voces']:
        if k in v: continue
        v.add(k); a = max(0, int((t + d - .15) * 16000)); s = r.create_stream(); s.accept_waveform(16000, x[a:a + int((H[k]['dur'] + .4) * 16000)]); r.decode_stream(s); m = difflib.SequenceMatcher(None, n(H[k]['texto']), n(s.result.text)).ratio(); print(f"{'OK ' if m > .7 else '-> '}{k:2d} {m:.2f} {H[k]['texto']} | {s.result.text}")
    t += round(q['dur'] * 24) / 24
