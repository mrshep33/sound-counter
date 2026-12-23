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
SYM={'ə':'schwa','ă':'short_a','ĕ':'short_e','ĭ':'short_i','ŏ':'short_o','ŭ':'short_u','ā':'long_a','ē':'long_e','ī':'long_i','ō':'long_o','yū':'long_u','ū':'oolong','o͝o':'ooshort','ou':'ow','aw':'aw','oi':'oi','ar':'ar','er':'er','or':'or'}
TYPE_KEY={'closed':'closed','open':'open','silent e':'vce','vowel team':'team','r-controlled':'r','consonant-le':'cle','rule breaker':'rule'}
KEYS=set(TYPE_KEY.values())
HOLD={'there','national'}   # see WORD-NOTES.md
VOWELS=set(SYM.values())
def snd(tok):
    return '+'.join('/'.join(SYM.get(x.strip(),x.strip()) for x in part.split('/')) for part in tok.split('+'))
def entry(r):
    g=[x.strip() for x in r[7].split('|')]; p=[x.strip() for x in r[8].split('|')]
    assert len(g)==len(p),(r[1],'graphemes/sounds do not line up')
    segs=[f"{a}={'-' if b=='-' else snd(b)}" for a,b in zip(g,p)]
    m=re.match(r'\s*(\d)\w* vowel:\s*(.+)',r[12] or '')
    if m:   # alternates for the Nth vowel sound
        idx=int(m.group(1))-1; alts=[SYM[x.strip()] for x in m.group(2).split(',')]
        n=-1
        for i,s in enumerate(segs):
            gname,f=s.split('=',1)
            if any(x.split('/')[0] in VOWELS for x in f.split('+')):
                n+=1
                if n==idx: segs[i]=f"{gname}={f}/"+'/'.join(alts); break
    return [r[1],' '.join(segs),r[9],[],r[5] or r[1]]
def main(csvp,html='index.html'):
    allrows=list(csv.reader(open(csvp,encoding='utf-8')));hdr=allrows[0];rows=allrows[1:]
    tcol=hdr.index('Syllable types') if 'Syllable types' in hdr else None
    s=open(html,encoding='utf-8').read()
    m=re.search(r'const RAW=(\[.*?\]);\n',s,re.S); raw=json.loads(m.group(1))
    cur={r[0]:r for r in raw}
    use=[r for r in rows if r[0].strip().upper()=='TRUE' and r[1] not in HOLD]
    want={r[1] for r in use}
    out=[r for r in raw if r[0] in want]
    sheet_types={r[1]:r[tcol].strip() for r in use if tcol is not None and len(r)>tcol and r[tcol].strip()}
    removed=[r[0] for r in raw if r[0] not in want]
    added=[]
    for r in use:
        if r[1] in cur: continue
        e=entry(r)
        v=[x.split('/')[0] for seg in e[1].split(' ') for x in seg.split('=',1)[1].split('+') if x.split('/')[0] in VOWELS]
        assert len(v)==int(float(r[2])),(r[1],'vowel count',len(v),r[2])
        out.append(e); added.append(r[1])
    changed_types=[]
    # Shep's hand corrections (tools/syllable_overrides.json) win over the sheet's column N and the guesser:
    # {"word":{"brk":"la-ter","types":"open r"}} or {"word":{"skip":true}} (left out of the syllable game).
    ovp=os.path.join(os.path.dirname(os.path.abspath(__file__)),'syllable_overrides.json')
    OV=json.load(open(ovp,encoding='utf-8')) if os.path.exists(ovp) else {}
    for e in out:
        o=OV.get(e[0])
        if o and not o.get('skip'): e[4]=o['brk']
        n=len((e[4] or e[0]).split('-'))
        cur=e[5] if len(e)>5 else ''
        if n<2:
            e[:]=e[:5]+['']; continue
        if o and o.get('skip'):
            e[:]=e[:5]+['']; continue
        if o:
            new=o['types']
            assert len(new.split(' '))==n and set(new.split(' '))<=KEYS,(e[0],'override types do not match breaks')
            if cur and cur!=new:changed_types.append(e[0])
            e[:]=e[:5]+[new]; continue
        if e[0] in sheet_types:
            names=[x.strip().lower() for x in sheet_types[e[0]].split('|')]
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
