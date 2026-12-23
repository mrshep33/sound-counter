"""Propose a syllable type for every syllable of a word (first guess, for Shep to review in the sheet).

Types: closed, open, vce (silent e), team (vowel team), r (r-controlled), cle (consonant-le), rule (rule breaker).
Input: a word's syllable breaks ("to-geth-er") and its grapheme=sound string ("t=t o=oolong g=g ...").
"""
import re
VOWELS={'short_a','short_e','short_i','short_o','short_u','long_a','long_e','long_i','long_o','long_u','aw','oi','oolong','ooshort','ow','schwa','ar','er','or'}
LONG={'long_a','long_e','long_i','long_o','long_u'}
SHORT={'short_a','short_e','short_i','short_o','short_u'}
def segs(p):
    out=[]
    for s in p.split(' '):
        g,f=s.split('=',1)
        ph=[x.split('/')[0] for x in f.split('+')] if f!='-' else []
        out.append((g,ph))
    return out
def split_syllables(word,brk,sg):
    """Assign each grapheme to a syllable by walking the letters of each syllable chunk."""
    chunks=brk.split('-');res=[[] for _ in chunks];ci=0;used=0
    for g,ph in sg:
        while ci<len(chunks)-1 and used>=len(chunks[ci]):ci+=1;used=0
        res[ci].append((g,ph));used+=len(g)
    return res
def classify(sg,nsyl):
    v=[(i,g,[x for x in ph if x in VOWELS]) for i,(g,ph) in enumerate(sg)]
    vs=[(i,g,p) for i,g,p in v if p]
    if not vs:return 'rule'
    # consonant + le  (ta-ble)
    if len(vs)==1 and vs[0][1].endswith('le') and vs[0][2][0]=='schwa' and len(sg[vs[0][0]][1])==2:return 'cle'
    if len(vs)>1:return 'rule'
    i,g,p=vs[0];k=p[0]
    after=sg[i+1:]
    last=sg[-1]
    if k in ('ar','er','or'):return 'r'
    # sh sound spelled ti/ci/si (-tion): an exception on purpose
    if any(gg in('ti','ci','si') and ph==['sh'] for gg,ph in sg):return 'rule'
    silent_e=last[0]=='e' and last[1]==[] and len(sg)>i+1 and last is not sg[i]
    if len(g)>1:
        return 'team'
    if silent_e and all(a[1] and a[1][0] not in VOWELS or not a[1] for a in after[:-1]) and len(after)>=2:
        return 'vce' if k in LONG or k=='oolong' else 'rule'
    if not after:   # vowel is the last sound
        if k in LONG:return 'open'
        if k=='schwa' and nsyl>1:return 'open'
        return 'rule'
    # vowel followed by consonants only
    if k in SHORT or k=='schwa':return 'closed'
    return 'rule'
def types_for(word,p,brk):
    sg=segs(p);ch=split_syllables(word,brk or word,sg)
    return [classify(s,len(ch)) for s in ch]
if __name__=='__main__':
    import json,sys
    s=open('index.html',encoding='utf-8').read()
    raw=json.loads(re.search(r'const RAW=(\[.*?\]);\n',s,re.S).group(1))
    for r in raw:
        if '-' in (r[4] or ''):print(r[0],r[4],types_for(r[0],r[1],r[4]))
