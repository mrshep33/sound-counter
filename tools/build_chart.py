#!/usr/bin/env python3
"""Build a standalone chart preview (plain tiles plus the not-yet-ready table) from index.html's data + tools/chart_template.html.
Usage: python3 tools/build_chart.py [--inline-audio OUT.html]
The boxy Sound Chart now lives in index.html (the landing page). This script only makes tools/_build/chart.html, which is git-ignored and never published.
Re-run after the spelling data (SP), symbols (LAB) or anchor pictures (IMG) change in index.html."""
import re, sys, base64, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
idx = (root / 'index.html').read_text()
def line(prefix):
    m = re.search(r'^' + re.escape(prefix) + r'.*$', idx, re.M); assert m, prefix; return m.group(0)
sp = re.search(r'^const SP=\{.*?^\};', idx, re.M | re.S).group(0)
import json
sheet = 'const SHEET=' + json.dumps(json.load(open(root / 'tools' / 'classroom_sheet.json')), ensure_ascii=False) + ';'
data = '\n'.join([line('const IMG='), line('const LAB='), sp, line('const pctOf='), line('const pctTxt='), sheet])
tpl = (root / 'tools' / 'chart_template.html').read_text()
def make(audio_js):
    return tpl.replace('/*DATA*/', data + '\n' + audio_js)
out = root / 'tools' / '_build'; out.mkdir(exist_ok=True)
(out / 'chart.html').write_text(make("const AUDIO=k=>'sounds/'+k+'.m4a';"))
if len(sys.argv) > 2 and sys.argv[1] == '--inline-audio':
    a = {p.stem: 'data:audio/mp4;base64,' + base64.b64encode(p.read_bytes()).decode() for p in (root / 'sounds').glob('*.m4a')}
    import json
    pathlib.Path(sys.argv[2]).write_text(make('const AUD=' + json.dumps(a) + ';const AUDIO=k=>AUD[k];'))
