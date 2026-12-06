"""Fallback aligner (Whisper model can't be downloaded here): anchors the script's lines and punctuation pauses
to the silences found in the narration, then spreads words by letter count over the speech between anchors."""
import re, json, subprocess, bisect
WAV="projects/knock/audio/narration.wav"; SCRIPT="projects/knock/script.txt"; OUT="projects/knock/words.json"
dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",WAV]))
log=subprocess.run(["ffmpeg","-hide_banner","-i",WAV,"-af","silencedetect=noise=-38dB:d=0.15","-f","null","-"],capture_output=True,text=True).stderr
st=[float(x) for x in re.findall(r"silence_start: ([\d.]+)",log)]; en=[float(x) for x in re.findall(r"silence_end: ([\d.]+)",log)]
sil=[(a,b) for a,b in zip(st,en)]
lead = sil[0][1] if sil and sil[0][0]<0.05 else 0.0
sil=[s for s in sil if s[0]>=0.05]
speech_end=st[-1] if len(st)>len(en) else dur
sil=[s for s in sil if s[1]<speech_end]
# speech intervals
iv=[];t=lead
for a,b in sil:
    if a>t: iv.append((t,a))
    t=b
iv.append((t,speech_end))
cum=[0.0]
for a,b in iv: cum.append(cum[-1]+(b-a))
def C(t):  # cumulative speech time at absolute time t
    k=bisect.bisect_right([a for a,b in iv],t)-1
    if k<0: return 0.0
    a,b=iv[k]; return cum[k]+max(0,min(t,b)-a)
def T(c):  # absolute time at cumulative speech c
    for k,(a,b) in enumerate(iv):
        if c<=cum[k+1]+1e-9: return a+(c-cum[k])
    return iv[-1][1]
total=cum[-1]
lines=[l for l in open(SCRIPT,encoding="utf-8").read().split("\n") if l.strip()]
words=[];lineof=[]
for li,l in enumerate(lines):
    for w in l.split():
        if re.search(r"\w",w): words.append(w);lineof.append(li)
wt=[len(re.sub(r"[^\w]","",w))+0.6 for w in words]; P=sum(wt)
pos=[0.0]
for x in wt: pos.append(pos[-1]+x)
# anchors: after word i (end of line, or word ending in punctuation) -> a silence
punct=re.compile(r"[.,،؟?!:…»]$")
anch=[]  # (word index after which a pause occurs, strength)
for i,w in enumerate(words):
    if i==len(words)-1: break
    if lineof[i+1]!=lineof[i]: anch.append((i,2))
    elif punct.search(w) or w.endswith("..."): anch.append((i,1))
sc=[ (C(a)+C(b))/2 for a,b in sil]  # speech-time position of each silence
used=-1;pairs={}
for i,s in anch:
    exp=pos[i+1]/P*total
    best=None
    for k in range(used+1,len(sil)):
        d=abs(sc[k]-exp)
        if best is None or d<best[0]: best=(d,k)
        if sc[k]>exp+total*0.2: break
    if best and best[0]<(total*0.08 if s==2 else total*0.05):
        pairs[i]=best[1];used=best[1]
# build time anchors in speech-time: segment words between anchors
bounds=[-1]+sorted(pairs)+[len(words)-1]
ts=[0.0]*len(words);te=[0.0]*len(words)
cstart=0.0
for bi in range(len(bounds)-1):
    i0=bounds[bi]+1;i1=bounds[bi+1]
    c0=0.0 if bi==0 else sc[pairs[bounds[bi]]]
    c1=total if bi==len(bounds)-2 else sc[pairs[bounds[bi+1]]]
    seg=sum(wt[i0:i1+1]);c=c0
    for i in range(i0,i1+1):
        n=wt[i]/seg*(c1-c0)
        ts[i]=T(c)+0.0;te[i]=T(c+n*0.92);c+=n
out={"speech_end":round(speech_end,3),"words":[{"w":w,"t":round(a,3),"end":round(b,3)} for w,a,b in zip(words,ts,te)]}
json.dump(out,open(OUT,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(len(words),"words,",len(sil),"silences,",len(pairs),"/",len(anch),"anchors matched; speech ends",round(speech_end,2))
for i in (0,5,12,20,40,80,120,144): print(i,words[i],out["words"][i]["t"],out["words"][i]["end"])
