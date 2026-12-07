import json
W=json.load(open('qa_final.json'))
SH=3.70-3.4667
FIX={'latira':'TIRA','bertunggu':'BERTUNGKU','berurung':'BERURUT','herbal':'HERBA','bengkak':'BENGKUNG','cld':'CL','eddie':'CL','look':'LAUK','ashura':'ASYURA','confirmation':'CONFINEMENT','orang':'KORANG','berkeira':'BERKIRA'}
out=[]
for i,w in enumerate(W):
    t=w['w'].strip(); c=t.strip(',.?!').lower(); s,e=w['s'],w['e']
    if s>=3.46: s-=SH; e-=SH
    if s>3.2 and s<3.47 and c=='so': continue
    if c in ('haa','so'): continue
    if c in ('lepas','tu') and 22.3<w['s']<22.9: continue      # spurious
    if c=='tu' and 37.8<w['s']<37.9: continue
    if c=='si': continue
    if c=='pun' and 59.5<w['s']<59.7: t='APA'; c='apa'
    if c=='pun' and 50.8<w['s']<51.0: t='PULA'; c='pula'
    if c=='mandi' and 16.1<w['s']<16.2: c='makan'
    if c=='ni' and out and out[-1]['t']=='NI': continue
    if t.startswith('-') and out:
        out[-1]['t']+='-'+t[1:].strip(',.?!').upper(); out[-1]['e']=round(e,3); continue
    txt=FIX.get(c,c.upper())
    out.append({'t':txt,'s':round(s,3),'e':round(e,3),'brk':t.endswith(('.','?','!',','))})
print(' '.join(o['t'] for o in out))
# sentence/pieces boundaries -> group break
P=json.load(open('pieces.json'))
starts=[p['at'] for p in P if p['text']]
def piece_of(t):
    k=0
    for i,a in enumerate(starts):
        if t>=a-0.05: k=i
    return k
groups=[];cur=[]
for w in out:
    if cur and (len(cur)==3 or piece_of(w['s'])!=piece_of(cur[-1]['s']) or cur[-1]['brk'] and len(cur)>=2 or w['s']-cur[-1]['e']>0.6):
        groups.append(cur); cur=[]
    cur.append(w)
groups.append(cur)
# merge single-word orphans into previous group when previous <3? keep max 3
G=[]
for i,g in enumerate(groups):
    s=g[0]['s']-0.05
    nxt=groups[i+1][0]['s']-0.05 if i+1<len(groups) else g[-1]['e']+0.4
    e=min(g[-1]['e']+0.2,nxt)
    G.append({'start':round(max(s,0.15),3),'end':round(e,3),'words':[{'t':w['t'],'s':w['s'],'e':w['e']} for w in g]})
json.dump(G,open('captions.json','w'),ensure_ascii=False)
for g in G: print(f"{g['start']:6.2f}-{g['end']:6.2f}  {' '.join(w['t'] for w in g['words'])}")
