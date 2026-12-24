"""Builds prototypes/word-sort.html (one self-contained file) from index.html's word list and
anchor pictures, the sounds/ recordings, and prototypes/word-sort.src.html.
Run from the repo root: python3 tools/build_word_sort.py"""
import json, base64, pathlib, re
root = pathlib.Path(__file__).resolve().parent.parent
idx = (root / 'index.html').read_text().split('\n')
get = lambda name: next(l for l in idx if l.startswith('const %s=' % name))
img = json.loads(get('IMG')[len('const IMG='):].rstrip(';'))
raw = json.loads(get('RAW')[len('const RAW='):].rstrip(';'))
lab = get('LAB')[len('const LAB='):].rstrip(';')
LAB = dict(re.findall(r"(\w+):'([^']*)'", lab))
# Shep 2026-12-24: 'very' first vowel is long a for him, not short e, so it stays out of sorting
EXCLUDE = {'very'}
words = []
for w, p, *_ in raw:
    # Shep's rulings not yet in main's word list (only applied while main still has the old coding)
    PATCH = {'their': ('th=th ei=short_e r=r', 'th=th ei=long_a r=r'),      # 2026-12-23 long a like cake
             'escape': ('e=short_i s=s c=k a=long_a p=p e=-', 'e=schwa s=s c=k a=long_a p=p e=-')}  # 2026-12-23 schwa
    if w in ('all', 'also', 'always', 'already'): p = p.replace('a=aw/short_o', 'a=aw')   # Shep 2026-12-24: al- words are /aw/ only (game still accepts short o too)
    if w in PATCH and p == PATCH[w][0]: p = PATCH[w][1]
    if w in EXCLUDE: continue
    segs, alt = [], {}
    for s in p.split(' '):
        g, f = s.split('=')
        ph = [] if f == '-' else f.split('+')
        out = []
        for x in ph:
            a, *r = x.split('/')
            if a in LAB and r: alt[a] = r
            out.append(a)
        segs.append([g, out])
    words.append([w, segs, alt])
aud = {k: 'data:audio/mp4;base64,' + base64.b64encode((root / 'sounds' / (k + '.m4a')).read_bytes()).decode() for k in LAB}
src = (root / 'prototypes' / 'word-sort.src.html').read_text()
for key, val in (('WORDS', words), ('IMG', img), ('AUD', aud), ('LAB', LAB)):
    src = src.replace('/*%s*/null' % key, json.dumps(val, ensure_ascii=False))
(root / 'prototypes' / 'word-sort.html').write_text(src)
print('built', len(words), 'words,', len(src) // 1024, 'KB')
