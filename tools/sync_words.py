#!/usr/bin/env python3
"""Sync the game's word list (RAW in index.html) with the Google Sheet "Sound Counter Words v4".

Usage:  python3 tools/sync_words.py path/to/sheet.csv      (File > Download > CSV, Words tab)

Rules
- Column A (Use) decides membership: TRUE = in the game, FALSE = out.
- Words already in the game keep their current RAW entry, so hand edits survive
  (also-accept sounds like water = short_o/aw, notes, user-facing codings).
- New TRUE words are converted from the sheet: Graphemes (H) + Sounds (I) -> "g=sound", Syllable
  breaks (F), Why? note (J). Column M ("2nd vowel: a, b") becomes also-accept sounds.
- HOLD lists words Shep ruled out in WORD-NOTES.md; they stay out even if the sheet says TRUE.
- Column N "Syllable types" (e.g. "Closed | R-controlled") sets each syllable's type; blank = keep the game's current value, or a
  first guess from tools/syllable_types.py for new words. Names: Closed, Open, Silent e, Vowel team, R-controlled, Consonant-le, Rule breaker.
- Prints what was added/removed and fails if any vowel count disagrees with column C or any
  -ng / -nk word is left in.
"""
import csv, json, os, re, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import syllable_types, os
SYM={'ə':'schwa','ă':'short_a','ĕ':'short_e','ĭ':'short_i','ŏ':'short_o','ŭ':'short_u','ā':'long_a','ē':'long_e','ī':'long_i','ō':'long_o','yū':'long_u','ū':'oolong','o͝o':'ooshort','ou':'ow','t\u0332h\u0332':'thv','aw':'aw','oi':'oi','ar':'ar','er':'er','or':'or'}
TYPE_KEY={'closed':'closed','open':'open','silent e':'vce','vowel + consonant + e':'vce','vowel team':'team','r-controlled':'r','consonant-le':'cle','consonant + le':'cle','rule breaker':'rule','rule-breaker':'rule'}
NO_TYPES={'none','skip'}   # a word marked none is left out of the syllable game
KEYS=set(TYPE_KEY.values())
HOLD={'national','very'}   # see WORD-NOTES.md
VOWELS=set(SYM.values())
def snd(tok):
    return '+'.join('/'.join(SYM.get(x.strip(),x.strip()) for x in part.split('/')) for part in tok.split('+'))
# Column lookup by header name (the sheet was reordered and renamed 2026-12-24); old names still work.
NAMES={'use':['Use'],'word':['Word'],'vowels':['# Vowel Sounds','Vowel sounds'],'syllables':['# Syllables','Syllables'],
 'breaks':['Syllable Breaks','Syllable breaks'],'phonemes':['# Phonemes'],'sounds':['Phonemes','Sounds'],
 'graphemes':['Graphemes'],'alts':['Also Accept Phonemes','Also accept sounds'],'types':['Syllable Types','Syllable types'],
 'why':['Graphemes Why','Why? note'],'whynote':['Why? note']}
def cols(hdr):
    low=[h.strip().lower() for h in hdr]; out={}
    for k,names in NAMES.items():
        for n in names:
            if n.lower() in low: out[k]=low.index(n.lower()); break
    need=['use','word','vowels','breaks','sounds','graphemes']
    miss=[k for k in need if k not in out]
    assert not miss,('sheet headers not found:',miss,hdr)
    # "Phonemes" used to be a count; if '# Phonemes' is absent and Phonemes holds a number, it is the old layout
    return out
def get(r,C,k):
    return r[C[k]].strip() if k in C and len(r)>C[k] else ''
def entry(r,C):
    g=[x.strip() for x in r[C['graphemes']].split('|')]; p=[x.strip() for x in r[C['sounds']].split('|')]
    assert len(g)==len(p),(r[C['word']],'graphemes/sounds do not line up')
    segs=[f"{a}={'-' if b=='-' else snd(b)}" for a,b in zip(g,p)]
    for part in (get(r,C,'alts') or '').split(';'):   # e.g. "1st vowel: ŏ; 2nd vowel: ĭ"
        m=re.match(r'\s*(\d)\w* vowel:\s*(.+)',part)
        if not m: continue
        idx=int(m.group(1))-1; alts=[SYM[x.strip()] for x in m.group(2).split(',')]
        n=-1
        for i,s in enumerate(segs):
            gname,f=s.split('=',1)
            if any(x.split('/')[0] in VOWELS for x in f.split('+')):
                n+=1
                if n==idx: segs[i]=f"{gname}={f}/"+'/'.join(alts); break
    return [r[C['word']],' '.join(segs),get(r,C,'why') or get(r,C,'whynote'),[],get(r,C,'breaks') or r[C['word']]]
def main(csvp,html='index.html'):
    allrows=list(csv.reader(open(csvp,encoding='utf-8')));hdr=allrows[0];rows=allrows[1:]
    C=cols(hdr); tcol=C.get('types')
    s=open(html,encoding='utf-8').read()
    m=re.search(r'const RAW=(\[.*?\]);\n',s,re.S); raw=json.loads(m.group(1))
    cur={r[0]:r for r in raw}
    use=[r for r in rows if r[C['use']].strip().upper()=='TRUE' and r[C['word']] not in HOLD]
    want={r[C['word']] for r in use}
    out=[r for r in raw if r[0] in want]
    sheet_types={r[C['word']]:r[tcol].strip() for r in use if tcol is not None and len(r)>tcol and r[tcol].strip()}
    removed=[r[0] for r in raw if r[0] not in want]
    added=[]
    for r in use:
        if r[C['word']] in cur: continue
        e=entry(r,C)
        v=[x.split('/')[0] for seg in e[1].split(' ') for x in seg.split('=',1)[1].split('+') if x.split('/')[0] in VOWELS]
        assert len(v)==int(float(r[C['vowels']])),(r[C['word']],'vowel count',len(v),r[C['vowels']])
        out.append(e); added.append(r[C['word']])
    changed_types=[]
    for e in out:
        n=len((e[4] or e[0]).split('-'))
        cur=e[5] if len(e)>5 else ''
        if n<2:
            e[:]=e[:5]+['']; continue
        if e[0] in sheet_types:
            names=[x.strip().lower() for x in sheet_types[e[0]].split('|')]
            if names[0] in NO_TYPES:
                e[:]=e[:5]+['']; continue
            assert all(x in TYPE_KEY for x in names),(e[0],'unknown syllable type',names)
            new=' '.join(TYPE_KEY[x] for x in names)
        elif cur:
            new=cur
        else:
            new=' '.join(syllable_types.types_for(e[0],e[1],e[4]))
        assert len(new.split(' '))==n and set(new.split(' '))<=KEYS,(e[0],'syllable types do not match the breaks',new,e[4])
        if cur and cur!=new:changed_types.append(e[0])
        e[:]=e[:5]+[new]
    bad=[e[0] for e in out if re.search(r'ng|nk',e[0])]
    assert not bad,('ng/nk words still in:',bad)
    new='const RAW='+json.dumps(out,ensure_ascii=False)+';\n'
    s=s[:m.start()]+new+s[m.end():]
    open(html,'w',encoding='utf-8').write(s)
    print(f'{len(raw)} -> {len(out)} words. removed {len(removed)}: {removed}\nadded {len(added)}: {added}\nsyllable types changed from the sheet: {changed_types}')
if __name__=='__main__': main(sys.argv[1])
