import os, subprocess, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
HERE = os.path.dirname(os.path.abspath(__file__)); SR = 24000
k = Kokoro("/home/claude/tts/kokoro-v1.0.onnx", "/home/claude/tts/voices-v1.0.bin")
V = {
 "1": dict(video="launch1_silent.mp4", out="Vendo launch 1 Vendo is here 9x16.mp4", dur=28.5,
   lines=[(0.30, 5.85, "Vendo is here: one subscription that follows each client from the first call to the paid invoice."),
          (6.10, 9.50, "Every morning, your sales reps see who to call, and why."),
          (9.70, 13.80, "Every follow-up has a date, and your WhatsApp messages are ready to send."),
          (14.00, 19.30, "When a lead is won, its quote is already started, and it becomes the invoice without retyping."),
          (19.50, 22.70, "Then you follow every payment, down to the last cheque."),
          (23.60, 28.30, "To see Vendo with your team, book a thirty-minute demo with the link in bio.")],
   ticks=[7.0, 10.6, 14.9], pop=20.4),
 "2": dict(video="launch2_silent.mp4", out="Vendo launch 2 demo with your own clients 9x16.mp4", dur=23.0,
   lines=[(0.30, 3.30, "Want to see Vendo before you subscribe?"),
          (3.50, 7.45, "Book a thirty-minute demo with our team, at a time that suits you."),
          (7.65, 13.40, "Send us one of your prospect files. We import it, and we create your first quote together."),
          (13.65, 17.80, "You see Vendo working with your own clients, and then you decide."),
          (18.70, 22.80, "Vendo. Book your demo with the link in bio.")],
   ticks=[4.65, 14.65, 15.3, 15.95], pop=16.6),
}
def trim(x, thr=0.01):
    i = np.nonzero(np.abs(x) > thr)[0]; return x[max(0, i[0]-240): i[-1]+2400] if len(i) else x
def pad(n, dur):
    t = np.arange(n)/SR; ch = [110.0, 164.81, 220.0, 277.18]
    x = sum(np.sin(2*np.pi*f*t+i)*(0.5+0.5*np.sin(2*np.pi*0.07*t+i))/(i+1) for i, f in enumerate(ch))
    x = (x + 0.15*np.sin(2*np.pi*880*t)*(0.5+0.5*np.sin(2*np.pi*0.25*t))) * 0.06
    return x * np.clip(np.minimum(t/1.2, (dur-t)/1.5), 0, 1)
def tick(f, amp=0.10):
    t = np.arange(int(SR*0.09))/SR; return amp*np.sin(2*np.pi*f*t)*np.exp(-t*40)
def pop(amp=0.16):
    t = np.arange(int(SR*0.35))/SR; return amp*np.sin(2*np.pi*(520+500*np.exp(-t*18))*t)*np.exp(-t*11)
for name, c in V.items():
    n = int(SR*c["dur"]); v = np.zeros(n)
    for s, e, txt in c["lines"]:
        sp = 0.95
        while True:
            a, _ = k.create(txt, voice="af_heart", speed=sp, lang="en-us"); a = trim(np.asarray(a, float))
            if len(a)/SR <= e - s - 0.05 or sp >= 1.12: break
            sp += 0.04
        i = int(s*SR); v[i:i+len(a)] += a[:n-i]
        print(f"{name} {s:5.2f}s {len(a)/SR:4.2f}s/{e-s:4.2f}s speed {sp:.2f} {txt}")
    v = v/np.abs(v).max()*0.85
    env = np.convolve(np.abs(v), np.ones(int(SR*0.25))/(SR*0.25), "same"); duck = 1-0.6*np.clip(env/0.08, 0, 1)
    fx = np.zeros(n)
    for j, tt in enumerate(c["ticks"]):
        tk = tick(1320+110*j); q = int(tt*SR); fx[q:q+len(tk)] += tk
    p = pop(); q = int(c["pop"]*SR); fx[q:q+len(p)] += p
    m = v + pad(n, c["dur"])*duck + fx
    wav = os.path.join(HERE, f"audio_launch{name}.wav"); sf.write(wav, np.stack([m, m], 1), SR)
    tmp = os.path.join(HERE, f"tmp_launch{name}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(HERE, c["video"]), "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, os.path.join(HERE, c["out"])); print("->", c["out"])
