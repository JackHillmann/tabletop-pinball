"""Generate the placeholder sound pack for the DFPlayer Mini.

    python tools/make_sounds.py

Writes sounds/mp3/0001.wav ... 0019.wav. The DFPlayer plays WAV as well as MP3, and only the number at the start of
the name matters. Copy the "mp3" folder to the root of a FAT32 microSD card. Swap in real recordings any time: keep
the number, and any MP3 or WAV works.

The sounds are synthesized the same way as the playable demo's (square / saw / triangle tones with pitch sweeps, plus
filtered noise), so the machine sounds like the demo until real sounds replace them. No copyrighted music: the
Multiball "fanfare" is an original placeholder.
"""
import math, os, random, struct, wave

RATE = 22050
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sounds", "mp3")
random.seed(12)

def blank(sec): return [0.0] * int(RATE * sec)

def osc(kind, phase):
    p = phase % 1.0
    if kind == "square": return 1.0 if p < 0.5 else -1.0
    if kind == "saw": return 2.0 * p - 1.0
    if kind == "triangle": return 4.0 * abs(p - 0.5) - 1.0
    return math.sin(2 * math.pi * p)

def tone(buf, f0, f1, dur, kind, vol, delay=0.0):
    """Exponential pitch sweep f0 -> f1 and an exponential fade to ~0, like the demo's WebAudio tones."""
    start, n, ph = int(delay * RATE), int(dur * RATE), 0.0
    need = start + n
    if len(buf) < need: buf.extend([0.0] * (need - len(buf)))
    for i in range(n):
        t = i / n
        f = f0 * (max(20.0, f1) / f0) ** t
        ph += f / RATE
        buf[start + i] += osc(kind, ph) * vol * (0.001 / vol) ** t if vol > 0 else 0
    return buf

def noise(buf, dur, vol, freq, delay=0.0, q=1.2):
    """Band-passed white noise (biquad), fading out."""
    start, n = int(delay * RATE), int(dur * RATE)
    need = start + n
    if len(buf) < need: buf.extend([0.0] * (need - len(buf)))
    w0 = 2 * math.pi * freq / RATE; alpha = math.sin(w0) / (2 * q)
    b0, b2, a0, a1, a2 = alpha, -alpha, 1 + alpha, -2 * math.cos(w0), 1 - alpha
    x1 = x2 = y1 = y2 = 0.0
    for i in range(n):
        x = random.uniform(-1, 1)
        y = (b0 * x + b2 * x2 - a1 * y1 - a2 * y2) / a0
        x2, x1, y2, y1 = x1, x, y1, y
        buf[start + i] += y * 3.0 * vol * (0.001 / vol) ** (i / n)
    return buf

def seq(notes, dur, kind, vol, gap):
    b = []
    for i, f in enumerate(notes): tone(b, f, f, dur, kind, vol, i * gap)
    return b

SOUNDS = {
    1: ("start", lambda: seq([392, 523, 659, 784], .13, "square", .30, .11)),
    2: ("launch", lambda: noise([], .35, .6, 600)),
    3: ("pop", lambda: noise(tone([], 180, 60, .12, "square", .45), .05, .5, 2000)),
    4: ("sling", lambda: tone(noise([], .06, .7, 3000), 400, 120, .08, "triangle", .45)),
    5: ("target", lambda: tone([], 880, 880, .10, "square", .25)),
    6: ("lane", lambda: tone([], 660, 990, .12, "triangle", .45)),
    7: ("spin", lambda: tone([], 1500, 1400, .025, "square", .15)),
    8: ("bonus", lambda: noise(seq([523, 659, 784, 1047], .15, "square", .3, .09), 1.1, .4, 900, .35)),
    9: ("save", lambda: tone(tone([], 784, 784, .12, "square", .3), 1047, 1047, .22, "square", .3, .13)),
    10: ("drain", lambda: tone(tone(tone([], 392, 370, .25, "saw", .25), 349, 330, .25, "saw", .25, .27), 311, 200, .6, "saw", .25, .54)),
    11: ("game over", lambda: seq([523, 392, 330, 262], .22, "triangle", .35, .2)),
    12: ("saucer", lambda: tone([], 140, 60, .15, "square", .5)),
    13: ("kick", lambda: tone(noise([], .08, .7, 1500), 300, 100, .10, "square", .35)),
    14: ("ramp", lambda: tone([], 300, 1200, .45, "saw", .2)),
    15: ("ready", lambda: seq([659, 784, 659, 784], .10, "square", .28, .12)),
    16: ("cyclone multiball", None),          # built below: an original fanfare
    17: ("jackpot", lambda: seq([784, 988, 1175, 1568], .18, "square", .32, .10)),
    18: ("champion bonus", None),
    19: ("tilt", lambda: tone(tone([], 110, 100, .35, "saw", .4), 110, 100, .35, "saw", .4, .45)),
}

def fanfare(long=False):
    """Original brass-ish fanfare (saw + square, small vibrato-free), plus a cyclone 'whoosh'."""
    b = []
    melody = [(523, .18), (659, .18), (784, .18), (1047, .45), (988, .15), (1047, .15), (1175, .6)]
    if long: melody += [(1047, .18), (1175, .18), (1319, .18), (1568, .9)]
    t = 0.0
    for f, d in melody:
        tone(b, f, f, d * 1.1, "saw", .18, t); tone(b, f / 2, f / 2, d * 1.1, "square", .12, t); t += d
    for k in range(3): tone(b, 500, 1100, .35, "saw", .10, .1 + k * .35)
    noise(b, 1.4, .35, 500, .2, q=.8)
    return b

def write(num, name, data):
    peak = max(1e-9, max(abs(x) for x in data))
    scale = 0.85 / peak if peak > 0.85 else 1.0
    tail = blank(.05)
    frames = b"".join(struct.pack("<h", int(max(-1, min(1, x * scale)) * 32767)) for x in data + tail)
    path = os.path.join(OUT, "%04d.wav" % num)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(frames)
    return path, len(data) / RATE

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for num, (name, fn) in SOUNDS.items():
        data = fanfare(False) if num == 16 else fanfare(True) if num == 18 else fn()
        path, sec = write(num, name, data)
        print("%04d.wav  %-18s %.2f s" % (num, name, sec))
