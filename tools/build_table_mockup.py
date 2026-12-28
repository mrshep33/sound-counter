#!/usr/bin/env python3
"""Build tools/_build/table.html: a mockup of the vowel table taken from Shep's edited Google Doc
(tools/table_doc.json = that doc's table: words, fills and line weights). Not published; the live site has no table.
Usage: python3 tools/build_table_mockup.py [--inline-audio]"""
import json, re, sys, base64, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
doc = json.load(open(root / 'tools' / 'table_doc.json'))
EMBED = '--embed' in sys.argv
idx = (root / 'index.html').read_text()
IMG = json.loads(re.search(r'^const IMG=(\{.*\});$', idx, re.M).group(1))
# the color guide (Shep's "Sound Counter Color Guide" doc) wins where the table doc drifted
FIX = {'bfe9e1': '#C4EEEA', 'ffffba': '#FFF5B2', 'efefef': '#EFEFEF', 'd9d9d9': '#D9D9D9'}
IMGKEYS = ['short_a','short_e','short_i','short_o','short_u','long_a','long_e','long_i','long_o','long_u','ar','er','or','ooshort','oolong','aw','ow','oi','schwa']
SYMKEY = {}
PX = lambda sz: sz / 8 * 4 / 3          # eighths of a point -> css px
HEAVY, ROWC = '#7A6A62', '#A89C94'
rows = doc['rows']
# classify rows: header rows have no image cell
isdata = [any(c['img'] for c in r['cells']) for r in rows]
def fill(c):
    f = c['fill']
    if not f: return '#FFFFFF'
    return FIX.get(f.lower(), '#' + f.upper())
def seg(runs):
    out = ''
    for r in runs:
        t = r['t'].replace('&', '&amp;').replace('<', '&lt;')
        if not t: continue
        if r['b'] and (r['c'] or '').upper() == '0A4FD6': out += '<i>' + t + '</i>'
        else: out += t
    return out
def words(cell, kw=False):
    lines = []
    for p in cell['paras']:
        h = seg(p).replace('  ', ' ').strip()
        if h: lines.append(h)
    return lines
def spl(h):
    plain = re.sub(r'<[^>]*>', '', h)
    return '<span class="tw%s">%s</span>' % (' tlw' if len(plain) >= 8 else '', h)
def cellhtml(c, ri, ci, data, nrow):
    sp = c['span']; f = fill(c); cls = []
    bd = c['bd']
    def side(name):
        v = bd.get(name)
        if not v or v[1] == 0: return ''
        sz, col = v[1], '#' + v[2]
        return sz, col
    css = []
    # horizontal lines follow one rule so every group reads the same
    last = data and not (ri + 1 < nrow and isdata[ri + 1])
    first = data and not (ri > 0 and isdata[ri - 1])
    top = (36, HEAVY) if ri == 0 else (24, HEAVY) if (not data or first) else (18, ROWC)
    bot = (36, HEAVY) if ri == nrow - 1 else (24, HEAVY) if (not data or last) else (18, ROWC)
    for nm, v in (('top', top), ('bottom', bot)):
        css.append('border-%s:%.2fpx solid %s' % (nm, PX(v[0]), v[1]))
    for nm in ('left', 'right'):
        v = side(nm)
        if v: css.append('border-%s:%.2fpx solid %s' % (nm, PX(v[0]), v[1]))
    css.append('background:' + f)
    return css
out = []
nrow = len(rows)
grid = doc['grid']; tot = sum(grid)
cg = ''.join('<col style="width:%.2f%%">' % (g / tot * 100) for g in grid)
out.append('<table id="tbl"><colgroup>' + cg + '</colgroup><tbody>')
imgi = 0
for ri, r in enumerate(rows):
    data = isdata[ri]; tds = []; col = 0
    for ci, c in enumerate(r['cells']):
        sp = c['span']; css = cellhtml(c, ri, ci, data, nrow)
        cl = []; inner = ''
        if data and col == 0:
            sym = ''.join(x['t'] for p in c['paras'] for x in p)
            key = IMGKEYS[imgi]; cl.append('tsym'); inner = '<button type="button" data-k="%s" aria-label="Hear %s">%s</button>' % (key, sym, sym)
        elif data and col == 1:
            inner = ('<img data-k="%s" alt="">' % IMGKEYS[imgi]) if EMBED else '<img src="%s" alt="">' % IMG[IMGKEYS[imgi]]; cl.append('tpic')
        elif data and col == 2:
            inner = ''.join('<div class="tkwl">%s</div>' % w for w in words(c)); cl.append('tkw'); imgi += 1
        elif not data:
            t = ''.join(x['t'] for p in c['paras'] for x in p)
            note = re.search(r'(Usually sounds like.*)$', t)
            if note:
                head = t[:note.start()].strip()
                inner = '<b>%s</b> <em class="tnote">%s</em>' % (head, note.group(1)); cl.append('tbhd')
            else:
                inner = '<b>%s</b>' % t.strip() if t.strip() else ''; cl.append('tbhd')
        else:
            ws = words(c)
            inner = ''.join('<div class="twl">%s</div>' % ' '.join(spl(x) for x in w.split()) for w in ws) if ws else ''
        col += sp
        tds.append('<td%s colspan="%d" style="%s">%s</td>' % (' class="%s"' % ' '.join(cl) if cl else '', sp, ';'.join(css), inner))
    out.append('<tr%s>%s</tr>' % (' class="tbh"' if not data else '', ''.join(tds)))
out.append('</tbody></table>')
table = '\n'.join(out)
audio = "const AUDIO=k=>'sounds/'+k+'.m4a';"
if '--inline-audio' in sys.argv:
    a = {p.stem: 'data:audio/mp4;base64,' + base64.b64encode(p.read_bytes()).decode() for p in (root / 'sounds').glob('*.m4a')}
    audio = 'const AUD=' + json.dumps(a) + ';const AUDIO=k=>AUD[k];'
if EMBED:
    new = re.sub(r'<!--TBL-->.*?<!--/TBL-->', lambda m: '<!--TBL-->\n<div id="bxtable" hidden>' + table.replace('<table id="tbl">', '<table>') + '</div>\n<!--/TBL-->', idx, flags=re.S)
    (root / 'index.html').write_text(new); print('patched index.html'); sys.exit()
page = (root / 'tools' / 'table_mockup_template.html').read_text().replace('<!--TABLE-->', table).replace('/*AUDIO*/', audio)
o = root / 'tools' / '_build'; o.mkdir(exist_ok=True)
(o / 'table.html').write_text(page)
print('wrote', o / 'table.html', len(page))
