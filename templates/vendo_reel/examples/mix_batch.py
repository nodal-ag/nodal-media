"""Voice, sound design and final mux. usage: mix.py A|B|C"""
import os,sys,subprocess,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
SR=24000; HERE=os.path.dirname(os.path.abspath(__file__)); R=sys.argv[1]
C={"A":dict(dur=23.0,voice=[(.1,2.5,"Here is your sales team's year, wrapped."),(2.8,4.85,"Most-used app: Excel."),(5.05,8.35,"Most-opened file: quote, final, version three."),(8.55,11.65,"Most-said sentence: I'll call him back tomorrow."),(11.85,14.6,"And the favourite place for cheques: the drawer."),(14.85,17.8,"Next year, put it all in one place."),(19.1,22.6,"Vendo. Book your demo with the link in bio.")],
 whoosh=[2.55,4.85,8.35,11.65,14.65],tick=[3.2,5.2,5.6,6.0,6.45,8.7,9.2,9.7,10.2,12.65,13.05,13.5],chime=[15.6,16.05,16.5,16.95],pop=17.1),
"B":dict(dur=23.6,voice=[(.1,2.0,"You just won a new client."),(2.25,8.3,"In most teams, someone now retypes the client, the lines and the prices into another program."),(8.55,14.0,"With Vendo, you mark the lead as won, and Vendo creates the client and a draft quote for you."),(14.25,18.75,"The quote is already started, with nothing retyped and one single login."),(19.9,23.3,"Vendo. Book your demo with the link in bio.")],
 whoosh=[2.0,8.35,11.05,14.05],keys=[2.95+.82*i for i in range(6)],chime=[10.3,12.0,12.6],tick=[14.7,15.1,15.45,16.1],pop=17.85),
"C":dict(dur=19.8,voice=[(.1,3.2,"Here are three things your sales team will need next year."),(3.45,6.8,"One: a single list of who to call today, and why."),(7.05,10.2,"Two: follow-ups with a date, so none of them slip."),(10.45,14.0,"Three: a clear view of who still has to pay, and when."),(14.6,19.4,"Vendo brings all three together. Book your demo with the link in bio.")],
 whoosh=[3.25,6.85,10.25],tick=[.05,.35,.65,3.9,4.1,4.3,7.35,7.5,7.65],chime=[5.3,8.5,11.75],pop=12.85)}[R]
k=Kokoro("/home/claude/tts/kokoro-v1.0.onnx","/home/claude/tts/voices-v1.0.bin"); D=C["dur"]; n=int(SR*D); v=np.zeros(n); fx=np.zeros(n)
def put(x,t):
    q=int(t*SR); x=x[:n-q]; fx[q:q+len(x)]+=x
T=lambda d:np.arange(int(SR*d))/SR
rng=np.random.default_rng(3)
def tick(): t=T(.05); return .10*np.sin(2*np.pi*1500*t)*np.exp(-t*90)
def chime(i): 
    t=T(.45); f=880*2**([0,4,7,12][i%4]/12); return .10*(np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t))*np.exp(-t*9)*np.minimum(1,t/.004)
def popf(): t=T(.4); return .18*np.sin(2*np.pi*(520+500*np.exp(-t*18))*t)*np.exp(-t*10)
def whoosh(): 
    t=T(.4); x=np.convolve(rng.normal(size=len(t)),np.ones(9)/9,"same"); return .07*x*np.sin(np.pi*t/.4)**2
def key(): t=T(.03); return .05*rng.normal(size=len(t))*np.exp(-t*160)
def trim(x):
    i=np.nonzero(abs(x)>.01)[0]; return x[max(0,i[0]-240):i[-1]+2400]
for s,e,txt in C["voice"]:
    sp=.95
    while True:
        a=trim(np.asarray(k.create(txt,voice="af_heart",speed=sp,lang="en-us")[0],float))
        if len(a)/SR<=e-s-.05 or sp>=1.12: break
        sp+=.04
    print(R,f"{s:5.2f} {len(a)/SR:.2f}/{e-s:.2f} sp {sp:.2f}", "OVER" if len(a)/SR>e-s else "")
    i=int(s*SR); a=a[:n-i]; v[i:i+len(a)]+=a
v=v/abs(v).max()*.85
for t in C.get("whoosh",[]): put(whoosh(),t)
for t in C.get("tick",[]): put(tick(),t)
for i,t in enumerate(C["chime"]): put(chime(i),t)
for t in C.get("keys",[]):
    for j in range(7): put(key(),t+.12+j*.08)
put(popf(),C["pop"])
t=np.arange(n)/SR; pad=sum(np.sin(2*np.pi*f*t+i)*(.5+.5*np.sin(2*np.pi*.07*t+i))/(i+1) for i,f in enumerate([110.,164.81,220.,277.18]))*.06
pad*=np.clip(np.minimum(t/.8,(D-t)/1.5),0,1); env=np.convolve(abs(v),np.ones(6000)/6000,"same")
m=v+pad*(1-.6*np.clip(env/.08,0,1))+fx; w=f"{HERE}/{R}.wav"; sf.write(w,np.stack([m,m],1),SR)
subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f"{HERE}/{R}_silent.mp4","-i",w,"-map","0:v","-map","1:a","-c:v","copy","-af","loudnorm=I=-14:TP=-1.5:LRA=11","-ar","48000","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",f"{HERE}/{R}_final.mp4"],check=True)
