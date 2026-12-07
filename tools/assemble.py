# Build list of kept pieces (frame-aligned), compress internal pauses, render audio for QA
import json, numpy as np, librosa, soundfile as sf, sys
FPS=30
cuts=json.load(open('cuts.json'))
src={'int':'int_clean.wav','bts':'bts_clean.wav'}
aud={k:librosa.load(v,sr=48000)[0] for k,v in src.items()}
env={}
for k,y in aud.items():
    import scipy.signal as ss
    b,a=ss.butter(4,[150,3800],btype='band',fs=48000); yb=ss.filtfilt(b,a,y)
    r=librosa.feature.rms(y=yb,frame_length=1200,hop_length=480)[0]; env[k]=20*np.log10(r+1e-9)
def fr(t): return round(t*FPS)/FPS
pieces=[]
for lab,s,a,b,txt in cuts:
    e=env[s]; nf=np.percentile(e,10); sp=np.percentile(e,80); thr=nf+(sp-nf)*0.3
    i0,i1=int(a*100),int(b*100); low=e[i0:i1]<thr
    # find internal low runs > 0.30s, keep 0.10 of each side
    cur=a; i=0; segs=[]
    while i<len(low):
        if low[i]:
            j=i
            while j<len(low) and low[j]: j+=1
            ra,rb=a+i/100,a+j/100
            if rb-ra>0.30 and ra>a+0.05 and rb<b-0.05:
                segs.append((cur,ra+0.08)); cur=rb-0.06
            i=j
        else: i+=1
    segs.append((cur,b))
    for k,(x,y) in enumerate(segs):
        pieces.append({'label':lab if len(segs)==1 else f"{lab}.{k}",'src':s,'in':fr(x),'out':fr(y),'text':txt if k==0 else ''})
t=0
for p in pieces:
    p['at']=round(t,4); t+=p['out']-p['in']
json.dump(pieces,open('pieces.json','w'),indent=1)
print('total',round(t,2),'pieces',len(pieces))
# audio render with 10ms fades
out=[]
for p in pieces:
    y=aud[p['src']][int(round(p['in']*48000)):int(round(p['out']*48000))].copy()
    f=480; ramp=np.linspace(0,1,f); y[:f]*=ramp; y[-f:]*=ramp[::-1]
    out.append(y)
sf.write('voice_cut.wav',np.concatenate(out),48000)
for p in pieces: print(f"{p['label']:6} {p['src']} {p['in']:7.3f}-{p['out']:7.3f} at {p['at']:6.2f}  {p['text']}")
