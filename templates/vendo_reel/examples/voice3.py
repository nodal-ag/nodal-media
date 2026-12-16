import os, subprocess, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
HERE = os.path.dirname(os.path.abspath(__file__)); SR = 24000; DUR = 18.5
k = Kokoro("/home/claude/tts/kokoro-v1.0.onnx", "/home/claude/tts/voices-v1.0.bin")
LINES = [(0.30, 2.85, "Where did all your cash go?"),
         (3.25, 4.55, "A cheque still in the drawer."), (4.85, 6.15, "An invoice paid late."),
         (6.45, 7.75, "A quote nobody followed up."), (8.05, 9.45, "A delivery never invoiced."),
         (9.60, 12.90, "Vendo follows each one, until the money is in."),
         (14.30, 18.30, "Vendo. Book your demo with the link in bio.")]
TAP1 = [3.0, 4.6, 6.2, 7.8]; TAP2 = [10.1, 10.75, 11.4, 12.05]; POP = 12.5
def trim(x, thr=0.01):
    i = np.nonzero(np.abs(x) > thr)[0]; return x[max(0, i[0]-240): i[-1]+2400] if len(i) else x
def tone(f, d, amp):
    t = np.arange(int(SR*d))/SR; env = np.minimum(1, t/0.004) * np.minimum(1, (d-t)/0.01)
    return amp*np.sin(2*np.pi*f*t)*env
def pos_beep():   # card-terminal style double beep
    return np.concatenate([tone(2050, 0.075, 0.12), np.zeros(int(SR*0.04)), tone(2050, 0.075, 0.12)])
def ok_chime(i):
    return np.concatenate([tone(1320*2**(i/12), 0.07, 0.10), tone(1760*2**(i/12), 0.14, 0.10)*np.exp(-np.arange(int(SR*0.14))/SR*12)])
def pop(amp=0.16):
    t = np.arange(int(SR*0.35))/SR; return amp*np.sin(2*np.pi*(520+500*np.exp(-t*18))*t)*np.exp(-t*11)
def pad(n):
    t = np.arange(n)/SR; ch = [110.0, 164.81, 220.0, 277.18]
    x = sum(np.sin(2*np.pi*f*t+i)*(0.5+0.5*np.sin(2*np.pi*0.07*t+i))/(i+1) for i, f in enumerate(ch))
    x = (x + 0.15*np.sin(2*np.pi*880*t)*(0.5+0.5*np.sin(2*np.pi*0.25*t))) * 0.06
    return x * np.clip(np.minimum(t/1.2, (DUR-t)/1.5), 0, 1)
n = int(SR*DUR); v = np.zeros(n)
for s, e, txt in LINES:
    sp = 0.95
    while True:
        a, _ = k.create(txt, voice="af_heart", speed=sp, lang="en-us"); a = trim(np.asarray(a, float))
        if len(a)/SR <= e - s - 0.05 or sp >= 1.12: break
        sp += 0.04
    i = int(s*SR); v[i:i+len(a)] += a[:n-i]; print(f"{s:5.2f}s {len(a)/SR:4.2f}s/{e-s:4.2f}s speed {sp:.2f} {txt}")
v = v/np.abs(v).max()*0.85
env = np.convolve(np.abs(v), np.ones(int(SR*0.25))/(SR*0.25), "same"); duck = 1-0.6*np.clip(env/0.08, 0, 1)
fx = np.zeros(n)
def put(x, t):
    q = int(t*SR); fx[q:q+len(x)] += x[:n-q]
for T in TAP1: put(pos_beep(), T)
for j, T in enumerate(TAP2): put(ok_chime(j*2), T)
put(pop(), POP)
m = v + pad(n)*duck + fx
wav = os.path.join(HERE, "audio_launch3.wav"); sf.write(wav, np.stack([m, m], 1), SR)
out = os.path.join(HERE, "Vendo trend where did all your cash go 9x16.mp4"); tmp = os.path.join(HERE, "tmp_l3.mp4")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(HERE, "launch3_silent.mp4"), "-i", wav, "-map", "0:v", "-map", "1:a",
                "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
                "-shortest", "-movflags", "+faststart", tmp], check=True)
os.replace(tmp, out); print("->", out)
