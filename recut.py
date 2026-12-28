"""Re-cut Reels: shirt + joke on screen from frame 1, punch-in, caption swap,
CTA bar, original synthesized beat baked in. Usage: python3 recut.py [name ...]"""
import math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

VW, VH, FPS, DUR = 1080, 1920, 30, 7.0
RED, BG, INK = (215, 38, 61), (17, 17, 19), (255, 255, 255)
FONT = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
IMG = "shop/img/{}.jpg"
OUT = "videos_recut"
SHIRTS = {"04": "04_bitchaustion", "05": "05_fuckarounditis", "06": "06_dumbfuckery",
          "07": "07_nope", "09": "09_shovel_weekend", "11": "11_pray_for_me",
          "12": "12_eulogy", "13": "13_delight", "14": "14_resting_face",
          "20": "20_animals", "24": "24_assholiday", "26": "26_dark_side",
          "27": "27_not_bossy", "28": "28_alibi", "29": "29_meant_every_word",
          "30": "30_trunk", "31": "31_cant_fix_stupid", "32": "32_yall_need_jesus"}

# name: (layout, hook, swap line shown from 2.6 s, shirt ids)
JOBS = {
    "rc01_monday_pray": ("single", "POV: FIRST MONDAY\nBACK AFTER\nTHE HOLIDAYS", "SEND THIS TO YOUR\nWORK BESTIE", ["11"]),
    "rc02_delight_family": ("single", "POV: MEETING YOUR\nPARTNER'S FAMILY\nFOR THE FIRST TIME", "TOO HONEST?\nSEND IT TO THEM", ["13"]),
    "rc03_stupid_three_times": ("single", "WHEN YOU'VE\nEXPLAINED IT\nTHREE TIMES", "SEND THIS TO THE\nPATIENT ONE", ["31"]),
    "rc04_shovel_friend": ("single", "SEND THIS TO THE\nFRIEND WHO'D HELP\nNO QUESTIONS ASKED", "YOU KNOW\nEXACTLY WHO", ["09"]),
    "rc05_bitchaustion_coworker": ("single", "SMILED AT PEOPLE\nALL DECEMBER?\nTHERE'S A WORD", "SEND THIS TO THE\nCOWORKER WHO GETS IT", ["04"]),
    "rc06_grid_monday": ("grid", "WHICH ONE ARE YOU\nON A MONDAY?", "COMMENT\nYOUR NUMBER", ["11", "04", "14", "07"]),
}


def font(size):
    return ImageFont.truetype(FONT, size)


def fit_lines(d, text, maxw, size):
    while size > 30:
        f = font(size)
        if all(d.textlength(l, font=f) <= maxw for l in text.split("\n")):
            return f
        size -= 4
    return font(size)


def draw_block(d, text, y, maxw, size, fill=INK, spacing=10):
    f = fit_lines(d, text, maxw, size)
    for line in text.split("\n"):
        w = d.textlength(line, font=f)
        d.text(((VW - w) / 2, y), line, font=f, fill=fill)
        y += f.size + spacing
    return y


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def shirt_layer(ids):
    if len(ids) == 1:
        return Image.open(IMG.format(SHIRTS[ids[0]])).convert("RGB").resize((1080, 1080), Image.LANCZOS)
    cell = 530
    grid = Image.new("RGB", (1080, 1080), (226, 222, 214))
    d = ImageDraw.Draw(grid)
    for i, sid in enumerate(ids):
        im = Image.open(IMG.format(SHIRTS[sid])).convert("RGB").resize((cell, cell), Image.LANCZOS)
        x, y = (i % 2) * 550 + 0, (i // 2) * 550 + 0
        grid.paste(im, (x, y))
        d.ellipse([x + 18, y + 18, x + 108, y + 108], fill=RED)
        n = str(i + 1); f = font(64)
        d.text((x + 63 - d.textlength(n, font=f) / 2, y + 22), n, font=f, fill=INK)
    return grid


def frame(t, layout, hook, swap, shirt, logo):
    im = Image.new("RGB", (VW, VH), BG)
    # shirt: starts at 1.0, punch to 1.10 at 0.8 s, slow drift after
    if layout == "grid":
        s, ay = 1.0 + 0.004 * t, 0.5
    else:  # start framed on the shirt, punch toward the chest print
        s = 1.18 + 0.17 * ease((t - 0.8) / 0.25) + 0.01 * t
        ay = 0.5 - 0.12 * ease((t - 0.8) / 0.25)
    sw = int(1080 * s)
    sh = shirt.resize((sw, sw), Image.BILINEAR)
    top = 560
    ox = (sw - 1080) // 2
    oy = int((sw - 1080) * ay)
    im.paste(sh.crop((ox, oy, ox + 1080, oy + 1080)), (0, top))
    d = ImageDraw.Draw(im)
    # hook text, always on screen (keeps the loop seamless)
    draw_block(d, hook, 120, 980, 120)
    # swap line on a red bar under the shirt from 2.6 s
    if t >= 2.6:
        a = ease((t - 2.6) / 0.2)
        y0 = int(1640 + (1 - a) * 60)
        d.rectangle([0, y0, VW, y0 + 200], fill=RED)
        draw_block(d, swap, y0 + 22, 980, 76)
    else:
        lw, lh = logo.size
        im.paste(logo, ((VW - lw) // 2, 1700), logo)
    # CTA from 5.0 s
    if t >= 5.0:
        d.rectangle([0, 1520, VW, 1640], fill=INK)
        f = font(78); txt = "SHOP: LINK IN BIO"
        d.text(((VW - d.textlength(txt, font=f)) / 2, 1532), txt, font=f, fill=BG)
    return im


def beat(path, dur=DUR, sr=44100, bpm=120):
    n = int(dur * sr); t = np.arange(n) / sr
    out = np.zeros(n)
    beat_s = 60 / bpm
    def env(start, length, decay):
        e = np.zeros(n); i0 = int(start * sr); i1 = min(n, i0 + int(length * sr))
        if i0 < n:
            tt = np.arange(i1 - i0) / sr; e[i0:i1] = np.exp(-tt * decay)
        return e
    rng = np.random.default_rng(7)
    noise = rng.standard_normal(n)
    k = 0.0
    while k < dur:
        # kick: pitch-dropping sine
        e = env(k, 0.35, 9)
        ph = 2 * np.pi * (50 * (t - k) + 60 * (1 - np.exp(-(t - k) * 25)) / 25 * 25)
        out += 0.9 * e * np.sin(np.where(t >= k, ph, 0))
        # hat on offbeat
        out += 0.12 * env(k + beat_s / 2, 0.06, 60) * noise
        # snare on 2 and 4
        if round(k / beat_s) % 2 == 1:
            out += 0.35 * env(k, 0.18, 22) * noise + 0.2 * env(k, 0.12, 30) * np.sin(2 * np.pi * 190 * t)
        k += beat_s
    # bass line (A minor riff), one note per beat
    notes = [55.0, 55.0, 65.41, 49.0]
    for i in range(int(dur / beat_s) + 1):
        f0 = notes[i % 4]; e = env(i * beat_s, beat_s, 3)
        out += 0.25 * e * np.sign(np.sin(2 * np.pi * f0 * t)) * 0.6
    # impact hit at the punch-in (0.8 s) and riser into the swap (2.6 s)
    out += 0.6 * env(0.8, 0.5, 6) * (noise * 0.5 + np.sin(2 * np.pi * 70 * t))
    r0, r1 = int(2.0 * sr), int(2.6 * sr)
    out[r0:r1] += 0.25 * noise[r0:r1] * np.linspace(0, 1, r1 - r0) ** 2
    # fade edges so the loop is clean
    fade = int(0.03 * sr); out[:fade] *= np.linspace(0, 1, fade); out[-fade:] *= np.linspace(1, 0, fade)
    out = np.tanh(out * 1.2); out /= np.max(np.abs(out)) * 1.12
    pcm = (out * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())


def build(name):
    layout, hook, swap, ids = JOBS[name]
    os.makedirs(OUT, exist_ok=True)
    shirt = shirt_layer(ids)
    logo = Image.open("shop/img/logo.png").convert("RGBA")
    logo = logo.resize((360, int(360 * logo.size[1] / logo.size[0])), Image.LANCZOS)
    wav = f"/tmp/claude-0/{name}.wav"; os.makedirs("/tmp/claude-0", exist_ok=True)
    beat(wav)
    out = f"{OUT}/{name}.mp4"
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{VW}x{VH}", "-r", str(FPS), "-i", "-", "-i", wav,
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out],
                         stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(frame(i / FPS, layout, hook, swap, shirt, logo).tobytes())
    p.stdin.close(); p.wait()
    return out


if __name__ == "__main__":
    for n in (sys.argv[1:] or JOBS):
        print(build(n))
