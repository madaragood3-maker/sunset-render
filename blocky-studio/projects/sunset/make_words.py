"""Fallback aligner (no Whisper offline). Finds pauses in the narration, then a DP matches the script's
sentence/clause ends to those pauses so each stretch of words gets a plausible speaking rate; words are spread by letter weight."""
import re, json, subprocess, math
WAV="projects/sunset/audio/narration.wav"; SCRIPT="projects/sunset/script.txt"; OUT="projects/sunset/words.json"
dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",WAV]))
log=subprocess.run(["ffmpeg","-hide_banner","-i",WAV,"-af","silencedetect=noise=-33dB:d=0.1","-f","null","-"],capture_output=True,text=True).stderr
st=[float(x) for x in re.findall(r"silence_start: ([\d.]+)",log)]; en=[float(x) for x in re.findall(r"silence_end: ([\d.]+)",log)]
sil=list(zip(st,en))
lead=sil[0][1] if sil and sil[0][0]<0.05 else 0.0
sil=[s for s in sil if s[0]>=0.05]
speech_end=st[-1] if len(st)>len(en) else dur
sil=[s for s in sil if s[1]<speech_end]
iv=[];t=lead
for a,b in sil:
    if a>t: iv.append((t,a))
    t=b
iv.append((t,speech_end))
cum=[0.0]
for a,b in iv: cum.append(cum[-1]+(b-a))
total=cum[-1]
def T(c):
    for k,(a,b) in enumerate(iv):
        if c<=cum[k+1]+1e-9: return a+max(0,c-cum[k])
    return iv[-1][1]
def C(t):
    c=0.0
    for a,b in iv:
        if t>=b: c+=b-a
        elif t>a: c+=t-a
    return c
sc=[C(a) for a,b in sil]          # speech-time position of each silence
sd=[b-a for a,b in sil]
lines=[l for l in open(SCRIPT,encoding="utf-8").read().split("\n") if l.strip()]
words=[];lineof=[]
for li,l in enumerate(lines):
    for w in l.split():
        if re.search(r"\w",w): words.append(w);lineof.append(li)
n=len(words)
wt=[len(re.sub(r"[^\w]","",re.sub(r"[\u064b-\u0652]","",w)))+0.8 for w in words]
pos=[0.0]
for x in wt: pos.append(pos[-1]+x)
punct=re.compile(r"[.,،؟?!:…»]$|\.\.\.$")
anch=[]   # (index of last word before the pause, strength)
for i,w in enumerate(words[:-1]):
    if lineof[i+1]!=lineof[i]: anch.append((i,2))
    elif punct.search(w): anch.append((i,1))
g=total/pos[-1]                                   # global speech seconds per weight unit
A=len(anch); K=len(sil)
INF=1e18
# dp over (anchor j matched to silence k); j=-1 is the start (speech time 0, weight 0)
def seg_cost(w0,c0,w1,c1):
    W=w1-w0; S=c1-c0
    if S<=0.05*W*g: return INF
    r=math.log(S/(W*g)); return W*r*r
best={(-1,-1):(0.0,None)}
order=[(j,k) for j in range(A) for k in range(K)]
for (j,k) in order:
    i,s=anch[j]; w1=pos[i+1]; c1=sc[k]
    cand=None
    for (pj,pk),(v,_) in best.items():
        if pj>=j or pk>=k: continue
        w0=0.0 if pj<0 else pos[anch[pj][0]+1]; c0=0.0 if pk<0 else sc[pk]
        c=v+seg_cost(w0,c0,w1,c1)
        # skipped anchors between pj and j: strong ones cost more
        c+=sum(6.0 if anch[m][1]==2 else 2.0 for m in range(pj+1,j))
        # reward long pauses for strong anchors, penalise tiny pauses
        c+= (0.0 if sd[k]>=0.25 else 3.0) if s==2 else 0.0
        if cand is None or c<cand[0]: cand=(c,(pj,pk))
    if cand: best[(j,k)]=cand
# finish: close at end of speech
endc=None
for (pj,pk),(v,_) in best.items():
    w0=0.0 if pj<0 else pos[anch[pj][0]+1]; c0=0.0 if pk<0 else sc[pk]
    c=v+seg_cost(w0,c0,pos[-1],total)+sum(6.0 if anch[m][1]==2 else 2.0 for m in range(pj+1,A))
    if endc is None or c<endc[0]: endc=(c,(pj,pk))
chain=[];cur=endc[1]
while cur!=(-1,-1):
    chain.append(cur);cur=best[cur][1]
chain.reverse()
ts=[0.0]*n;te=[0.0]*n
bounds=[(-1,0.0,0.0)]+[(anch[j][0],pos[anch[j][0]+1],sc[k]) for j,k in chain]+[(n-1,pos[-1],total)]
for b in range(len(bounds)-1):
    i0=bounds[b][0]+1;i1=bounds[b+1][0]
    w0,c0=bounds[b][1],bounds[b][2]; w1,c1=bounds[b+1][1],bounds[b+1][2]
    for i in range(i0,i1+1):
        a=c0+(pos[i]-w0)/(w1-w0)*(c1-c0); z=c0+(pos[i+1]-w0)/(w1-w0)*(c1-c0)
        ts[i]=T(a); te[i]=T(a+(z-a)*0.93)
out={"speech_end":round(speech_end,3),"words":[{"w":w,"t":round(a,3),"end":round(b,3)} for w,a,b in zip(words,ts,te)]}
json.dump(out,open(OUT,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(n,"words,",K,"silences,",len(chain),"/",A,"anchors matched; speech ends",round(speech_end,2))
gaps=[ts[i+1]-ts[i] for i in range(n-1)]
print("min word gap",round(min(gaps),3),"max",round(max(gaps),3))
