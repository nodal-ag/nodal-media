import os, subprocess, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
HERE = os.path.dirname(os.path.abspath(__file__)); SR = 24000; DUR = 22.5
k = Kokoro("/home/claude/tts/kokoro-v1.0.onnx", "/home/claude/tts/voices-v1.0.bin")
LINES = [(0.30, 2.50, "Five signs your sales are leaking."),
         (2.60, 4.35, "One: your quotes live in Excel."), (4.40, 6.15, "Two: nobody knows who called whom."),
         (6.20, 7.95, "Three: follow-ups depend on memory."), (8.00, 9.75, "Four: cheques sit in a drawer."),
         (9.80, 11.90, "Five: you see your numbers at month end."),
         (12.00, 13.75, "Vendo closes them, one by one."),
         (13.80, 17.70, "Quotes, calls, follow-ups, cheques and numbers, all in one tool."),
         (18.60, 22.30, "Vendo. Book your demo with the link in bio.")]
REVEAL = [2.6, 4.4, 6.2, 8.0, 9.8]; LENS = [26, 29, 28, 24, 34]
CLOSE = [13.8, 14.35, 14.9, 15.45, 16.0]; POP = 16.3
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
for T, L in zip(REVEAL, LENS):
    for c in range(0, L, 2): put(tone(2900 + (c % 6) * 120, 0.012, 0.035), T + c * 0.032)
for j, T in enumerate(CLOSE): put(ok_chime(j*2), T)
put(pop(), POP)
m = v + pad(n)*duck + fx
wav = os.path.join(HERE, "audio_launch4.wav"); sf.write(wav, np.stack([m, m], 1), SR)
out = os.path.join(HERE, "Vendo trend 5 signs your sales are leaking 9x16.mp4"); tmp = os.path.join(HERE, "tmp_l4.mp4")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(HERE, "launch4_silent.mp4"), "-i", wav, "-map", "0:v", "-map", "1:a",
                "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
                "-shortest", "-movflags", "+faststart", tmp], check=True)
os.replace(tmp, out); print("->", out)
