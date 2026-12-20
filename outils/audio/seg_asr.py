import json,numpy as np,wave,subprocess,sys,difflib,re
sys.argv_save=sys.argv[:]; sys.argv=['x']; exec(open('/root/vt/check.py').read().split("if __name__")[0]); sys.argv=sys.argv_save
src=sys.argv[1]; out=sys.argv[2]
L=[l['t'] for l in json.load(open(sys.argv[3]))['lines']]
w=wave.open(src); sr=w.getframerate(); a=np.frombuffer(w.readframes(w.getnframes()),np.int16)
af=a.astype(float)/32768; hop=int(sr*0.01)
db=np.array([20*np.log10(np.sqrt(np.mean(af[i:i+hop]**2))+1e-9) for i in range(0,len(af)-hop,hop)])
sil=db<-40; cuts=[0.0];i=0
while i<len(sil):
    if sil[i]:
        j=i
        while j<len(sil) and sil[j]: j+=1
        if (j-i)*0.01>=0.12: cuts.append((i+j)/2*0.01)
        i=j
    else: i+=1
cuts.append(len(a)/sr); cuts=sorted(set(cuts))
chunks=[]
for k in range(len(cuts)-1):
    s,e=int(cuts[k]*sr),int(cuts[k+1]*sr)
    if e-s<sr*0.05: continue
    o=wave.open('/tmp/c.wav','wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(sr);o.writeframes(a[s:e].tobytes());o.close()
    chunks.append((cuts[k],cuts[k+1],asr('/tmp/c.wav')))
for c in chunks: print(round(c[0],2),round(c[1],2),c[2])
nm=lambda s:" ".join(norm(s))
n=len(L);C=len(chunks)
def sim(k,i,j):
    t=" ".join(c[2] for c in chunks[i:j]); return difflib.SequenceMatcher(None,nm(L[k]),nm(t)).ratio()
D=np.full((n+1,C+1),-1e9);D[0,0]=0;P={}
for k in range(1,n+1):
    for j in range(1,C+1):
        for i in range(max(0,j-6),j):
            if D[k-1,i]>-1e8:
                v=D[k-1,i]+sim(k-1,i,j)
                if v>D[k,j]: D[k,j]=v;P[(k,j)]=i
j=C;segs=[]
for k in range(n,0,-1): i=P[(k,j)]; segs.append((i,j)); j=i
segs=segs[::-1]
for k,(i,j) in enumerate(segs):
    s,e=chunks[i][0],chunks[j-1][1]
    print(k,round(s,2),round(e,2),'|',L[k][:40],'|'," ".join(c[2] for c in chunks[i:j])[:60])
    subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-ss',str(s),'-to',str(e),'-af','silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse','-ar','44100',f'{out}/v{k}.wav'],check=True)
