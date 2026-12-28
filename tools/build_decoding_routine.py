"""Builds prototypes/decoding-routine.html (one self-contained file) from index.html's anchor pictures,
the sounds/ recordings, and prototypes/decoding-routine.src.html (which holds the prototype's word data).
Run from the repo root: python3 tools/build_decoding_routine.py"""
import json, base64, pathlib, re
root = pathlib.Path(__file__).resolve().parent.parent
idx = (root / 'index.html').read_text().split('\n')
get = lambda name: next(l for l in idx if l.startswith('const %s=' % name))
img = json.loads(get('IMG')[len('const IMG='):].rstrip(';'))
lab = get('LAB')[len('const LAB='):].rstrip(';')
LAB = dict(re.findall(r"(\w+):'([^']*)'", lab))
aud = {k: 'data:audio/mp4;base64,' + base64.b64encode((root / 'sounds' / (k + '.m4a')).read_bytes()).decode() for k in LAB}
src = (root / 'prototypes' / 'decoding-routine.src.html').read_text()
for key, val in (('IMG', img), ('AUD', aud), ('LAB', LAB)):
    src = src.replace('/*%s*/null' % key, json.dumps(val, ensure_ascii=False))
(root / 'prototypes' / 'decoding-routine.html').write_text(src)
print('built', len(src) // 1024, 'KB')
