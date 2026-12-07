import json, re, subprocess
G="""TIRA PUN DAPAT | BEREHAT BANYAK | SEBAB CL | BANYAK BANTU | JAGAKAN BABY |
PAGI-PAGI CL | AKAN AMBIL BABY | LEPAS TU DIA | AKAN MANDIKAN BABY |
SEMENTARA TU KITA | AKAN MAKAN SARAPAN | YANG CL SEDIAKAN |
LEPAS TU DAH | HABIS BABY MANDI | DAH SIAP | WANGI-WANGI |
KITA BERSAUNA DULU | LEPAS MAKAN | LEPAS DARIPADA TU | KITA BERURUT |
LEPAS TU KITA | MANDI HERBA | CL DAH SEDIAKAN | HERBA UNTUK | KITA MANDI |
BARULAH KITA BERTUNGKU | CL AKAN | JAGAKAN BABY | KITA BEREHAT KEJAP |
LEPAS TU | DALAM PUKUL 12 | MACAM TU | CL DAH SIAP | UNTUK MASAKAN | TENGAH HARI |
SERIOUSLY | SIAPA CAKAP | LAUK PANTANG | TAK SEDAP? | BAGI TIRA SEDAP | CL NI MASAK |
REHAT KITA | LAMA LAH | DALAM PUKUL 4 | MACAM TU | CL AKAN | MANDIKAN BABY |
DAN JUGA TIRA | PUN AKAN | MANDI HERBA | KADANG-KADANG ADA JUGA | BUAT SCRUB | PAKAIKAN BENGKUNG |
DALAM MALAM | MACAM TU | TIRA AKAN MAKAN | UNTUK MALAM PULA |
HARI-HARI TIRA | MEMANG DIPENUHI | DENGAN JADUAL | TAPI ALHAMDULILLAH | TIRA BANYAK REST | LAH SEBENARNYA |
PALING BEST | CL NI | TAK BERKIRA | APA KERJA DIA | DIA SELALU | JAGAKAN BABY | TIME TIRA | TAK SIHAT |
KORANG TOLONGLAH | BOOK ASYURA CONFINEMENT | TIRA MEMANG RECOMMEND"""
groups=[g.split() for g in G.replace('\n',' ').split('|')]
exec(open('caps2.py').read().split('# sentence/pieces')[0].replace("print(' '.join(o['t'] for o in out))",''))
flat=[w for g in groups for w in g]
assert len(flat)==len(out),(len(flat),len(out))
for a,b in zip(flat,out):
    assert a.rstrip('?')==b['t'],(a,b['t'])
k=0;R=[]
for g in groups:
    ws=out[k:k+len(g)]; 
    R.append([dict(t=t,s=w['s'],e=w['e']) for t,w in zip(g,ws)]); k+=len(g)
F=[]
for i,g in enumerate(R):
    s=g[0]['s']-0.04
    nxt=R[i+1][0]['s']-0.04 if i+1<len(R) else g[-1]['e']+0.4
    e=min(g[-1]['e']+0.25,nxt)
    F.append({'start':round(max(s,0.12),3),'end':round(e,3),'words':g})
json.dump(F,open('captions.json','w'),ensure_ascii=False)
mx=max(len(g['words']) for g in F); print(len(F),'groups, max words',mx)
for g in F[:6]+F[-4:]: print(f"{g['start']:6.2f}-{g['end']:6.2f}  {' '.join(w['t'] for w in g['words'])}")
