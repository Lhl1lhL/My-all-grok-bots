import sys, subprocess
sys.argv=['x']
sys.path.insert(0,'/workspace/bot-map')
import render as R
import numpy as np, wave
NF = int(round(R.TOTAL * R.FPS))
p = subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{R.W}x{R.H}','-r',str(R.FPS),'-i','-','-c:v','libx264','-preset','slow','-crf','18','-pix_fmt','yuv420p','video_only.mp4'], stdin=subprocess.PIPE)
for f in range(NF):
    img = R.draw_frame(f / R.FPS)
    p.stdin.write(img.tobytes())
p.stdin.close(); p.wait()
print('frames', NF, 'dur', NF/R.FPS)

sr = 44100
dur = NF / R.FPS
n = int(sr * dur)
t = np.arange(n) / sr
rng = np.random.default_rng(1)
out = np.zeros(n)
beat = 60 / 100
def add(sig, start):
    i = int(start * sr)
    j = min(n, i + len(sig))
    if i < n: out[i:j] += sig[:j - i]
chords = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (196.0, 246.94, 293.66), (164.81, 207.65, 246.94)]
seg = beat * 8
for k in range(int(dur / seg) + 1):
    st = k * seg
    L = int(seg * sr)
    tt = np.arange(L) / sr
    env = np.minimum(1, tt / 0.8) * np.minimum(1, np.maximum(0, (seg - tt) / 0.8))
    s = sum(np.sin(2*np.pi*f*tt) + 0.3*np.sin(2*np.pi*2*f*tt) for f in chords[k % 4])
    add(0.035 * env * s, st)
nb = int(dur / beat) + 1
scale = [440.0, 523.25, 587.33, 659.25, 783.99, 659.25, 587.33, 523.25]
for b in range(nb):
    st = b * beat
    L = int(0.5 * sr)
    tt = np.arange(L) / sr
    f = scale[b % len(scale)]
    env = np.exp(-tt * 7)
    s = (np.sin(2*np.pi*f*tt) + 0.25*np.sin(2*np.pi*2*f*tt)) * env
    add(0.05 * s, st)
    L2 = int(0.05 * sr)
    t2 = np.arange(L2) / sr
    noise = rng.standard_normal(L2) * np.exp(-t2 * 90)
    add(0.012 * noise, st + beat / 2)
fi = int(0.6 * sr); fo = int(1.5 * sr)
out[:fi] *= np.linspace(0, 1, fi)
out[-fo:] *= np.linspace(1, 0, fo)
out = out / max(1e-9, np.max(np.abs(out))) * 0.35
st = np.stack([out, out], axis=1)
pcm = (st * 32767).astype(np.int16)
with wave.open('bg.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())
print('audio ok')
