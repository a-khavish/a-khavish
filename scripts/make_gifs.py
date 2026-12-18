import os, math, random, colorsys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

OUT = os.path.join(os.path.dirname(__file__), '..', 'assets')
BG = (13, 17, 23)
GREEN = (0, 255, 102)

def font(size, mono=False):
    names = (['/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'] if mono else []) + \
            ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
             '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf']
    for p in names:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def save(frames, name, dur):
    frames[0].save(os.path.join(OUT, name), save_all=True, append_images=frames[1:],
                   duration=dur, loop=0, disposal=2)

# ---------- HACKER WELCOME BANNER ----------
def welcome():
    W, H, N = 720, 200, 30
    f = font(60, mono=True); fr = font(14, mono=True)
    rain_bg = (4, 10, 7)
    rnd = random.Random(3)
    cols = [(x, rnd.randint(0, 400), rnd.choice([1, 2])) for x in range(6, W, 20)]
    trail, cell = 9, 16
    Hc = H + trail * cell
    chars = "01<>/{}$#=;_[]"
    frames = []
    for t in range(N):
        base = Image.new('RGB', (W, H), rain_bg)
        d = ImageDraw.Draw(base)
        for ci, (x, off, k) in enumerate(cols):
            head = (off + t * Hc * k / N) % Hc
            for j in range(trail):
                y = head - j * cell
                if y < -cell or y > H: continue
                a = 1 - j / trail
                c = (int(20 * a), int(190 * a * (0.5 if j else 1)) + (60 if j == 0 else 0), int(70 * a))
                if j == 0: c = (170, 255, 190)
                ch = chars[(ci * 7 + int(y // cell) * 3 + t // 3) % len(chars)]
                d.text((x, y), ch, font=fr, fill=c)
        # text mask
        mask = Image.new('L', (W, H), 0)
        md = ImageDraw.Draw(mask)
        lines = ["HELLO, WORLD.", "I'M KHAVISH" + ("_" if (t // 5) % 2 == 0 else " ")]
        for li, line in enumerate(lines):
            tw = f.getlength(line)
            md.text(((W - tw) / 2, 22 + li * 80), line, font=f, fill=255)
        halo = mask.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(5))
        base.paste((2, 6, 4), mask=halo.point(lambda v: int(v * 0.85)))
        glow = mask.filter(ImageFilter.GaussianBlur(7))
        base.paste((0, 200, 80), mask=glow.point(lambda v: min(255, v * 2)))
        base.paste(GREEN, mask=mask)
        # glitch
        if t in (8, 9, 21):
            r, g, b = base.split()
            r = ImageChops.offset(r, 4, 0); b = ImageChops.offset(b, -4, 0)
            base = Image.merge('RGB', (r, g, b))
            gr = random.Random(t)
            for _ in range(4):
                y = gr.randint(20, H - 40); h = gr.randint(6, 18); dx = gr.choice([-14, -8, 8, 14])
                strip = base.crop((0, y, W, y + h))
                base.paste(ImageChops.offset(strip, dx, 0), (0, y))
        frames.append(base)
    save(frames, 'welcome.gif', 70)

# ---------- TERMINAL ----------
def terminal():
    W, H = 640, 222
    f = font(15, mono=True)
    script = [("$ whoami", True), ("khavish auckaloo", False),
              ("$ cat role.txt", True), ("full stack developer", False),
              ("$ cat likes.txt", True), ("code, music, dogs (all of them)", False),
              ("$ ./play --mood coding", True), ("\u266a UB40 - Kingston Town", False)]
    frames, durs = [], []
    def render(lines, cursor):
        im = Image.new('RGB', (W, H), (10, 14, 12))
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, W, 26), fill=(30, 38, 34))
        for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
            d.ellipse((12 + i * 20, 8, 22 + i * 20, 18), fill=c)
        d.text((90, 5), "khavish@earth: ~", font=font(13, mono=True), fill=(150, 175, 160))
        for i, (txt, prompt) in enumerate(lines):
            y = 40 + i * 22
            if prompt:
                d.text((16, y), "$", font=f, fill=GREEN)
                d.text((16 + f.getlength("$ "), y), txt[2:], font=f, fill=(225, 255, 232))
            else:
                d.text((16, y), txt, font=f, fill=(140, 210, 255))
        if cursor is not None:
            li, txt = cursor
            x = 16 + f.getlength(txt)
            y = 40 + li * 22
            d.rectangle((x + 2, y + 2, x + 10, y + 17), fill=GREEN)
        return im
    done = []
    for txt, prompt in script:
        li = len(done)
        if prompt:
            for n in range(1, len(txt) + 1):
                if n < 2: continue
                frames.append(render(done + [(txt[:n], True)], (li, txt[:n]))); durs.append(70)
            frames.append(render(done + [(txt, True)], None)); durs.append(250)
            done.append((txt, True))
        else:
            done.append((txt, False))
            frames.append(render(done, None)); durs.append(300)
    for _ in range(3):
        frames.append(render(done, (len(done), ""))); durs.append(500)
        frames.append(render(done, None)); durs.append(500)
    frames[0].save(os.path.join(OUT, 'terminal.gif'), save_all=True, append_images=frames[1:],
                   duration=durs, loop=0, disposal=2)

# ---------- EQUALIZER ----------
def equalizer():
    W, H, N = 560, 48, 24
    bars, bw, gap = 40, 10, 4
    rnd = random.Random(11)
    params = [(rnd.choice([1, 2, 3]), rnd.random() * 6.28) for _ in range(bars)]
    frames = []
    for t in range(N):
        im = Image.new('RGB', (W, H), BG)
        d = ImageDraw.Draw(im)
        for i, (k, ph) in enumerate(params):
            v = 0.5 + 0.5 * math.sin(2 * math.pi * k * t / N + ph + i * 0.35)
            segs = 1 + int(v * 8.99)
            rgb = tuple(int(c * 255) for c in colorsys.hsv_to_rgb(0.38 + 0.5 * i / bars, 0.85, 1))
            x = i * (bw + gap) + 2
            for s in range(segs):
                y1 = H - 2 - s * 5
                d.rectangle((x, y1 - 3, x + bw - 1, y1), fill=rgb)
        frames.append(im)
    save(frames, 'equalizer.gif', 70)

# ---------- HOT ----------
def hot():
    frames = []
    f = font(13)
    for c in [(255, 0, 0), (255, 230, 0)]:
        im = Image.new('RGB', (52, 38), BG)
        d = ImageDraw.Draw(im)
        pts = []
        for i in range(24):
            r = 18 if i % 2 == 0 else 12
            a = i / 24 * 2 * math.pi
            pts.append((26 + r * 1.35 * math.cos(a), 19 + r * math.sin(a)))
        d.polygon(pts, fill=(190, 190, 205), outline=(110, 110, 130))
        tw = f.getlength("NEW")
        d.text((26 - tw / 2, 11), "NEW", font=f, fill=c)
        frames.append(im)
    save(frames, 'hot.gif', 400)

# ---------- MUSIC ----------
def music():
    frames = []
    N = 16
    for t in range(N):
        im = Image.new('RGB', (72, 72), BG)
        d = ImageDraw.Draw(im)
        for j, (ox, ph) in enumerate([(10, 0), (34, math.pi)]):
            bob = 5 * math.sin(2 * math.pi * t / N + ph)
            rgb = tuple(int(c * 255) for c in colorsys.hsv_to_rgb(((t / N) + j * 0.4) % 1, 0.6, 1))
            y = 50 + bob
            d.ellipse((ox, y - 8, ox + 16, y + 4), fill=rgb)
            d.line((ox + 15, y - 3, ox + 15, y - 36), fill=rgb, width=3)
            d.polygon([(ox + 15, y - 36), (ox + 28, y - 28), (ox + 15, y - 24)], fill=rgb)
        frames.append(im)
    save(frames, 'music.gif', 70)

# ---------- MARIO ----------
COL = {'R': (216, 40, 0), 'B': (136, 56, 0), 'S': (252, 188, 176), 'K': (0, 0, 0),
       'U': (0, 88, 248), 'Y': (252, 216, 0)}
TOP = ["....RRRRR....", "...RRRRRRRRR.", "...BBBSSKS...", "..BSBSSSKSSS.", "..BSBBSSSKSSS",
       "..BBSSSSKKKK.", "....SSSSSSS..", "...RRURRR....", "..RRRURRURRR.", ".RRRRUUUURRRR",
       "SSRUYUUYUURSS", "SSSUUUUUUUSSS", "SSUUUUUUUUUSS"]
LEGS = [["..UUU....UUU..", ".BBB......BBB.", "BBBB......BBBB"],
        ["...UUU.UUU....", "..BBBB.BBBB...", "..BBBB.BBBB..."],
        ["...UUUUUU.....", "...BBBBBB.....", "..BBBBBBB....."]]

def mario():
    W, H, S, N = 640, 84, 3, 40
    seq = [0, 1, 2, 1]
    frames = []
    for i in range(N):
        im = Image.new('RGB', (W, H), (92, 148, 252))
        d = ImageDraw.Draw(im)
        for cx, cy in [(90, 16), (300, 10), (520, 18)]:
            d.ellipse((cx, cy, cx + 40, cy + 14), fill=(255, 255, 255))
            d.ellipse((cx + 10, cy - 7, cx + 30, cy + 7), fill=(255, 255, 255))
        for bx in range(0, W + 16, 16):
            for by in range(68, H, 8):
                off = 8 if ((by - 68) // 8) % 2 else 0
                d.rectangle((bx - off, by, bx - off + 15, by + 7), fill=(200, 76, 12), outline=(0, 0, 0))
        rows = TOP + LEGS[seq[i % 4]]
        x0 = int(-45 + i * (W + 60) / N)
        y0 = 68 - len(rows) * S
        for ry, row in enumerate(rows):
            for rx, ch in enumerate(row):
                if ch in COL:
                    d.rectangle((x0 + rx * S, y0 + ry * S, x0 + rx * S + S - 1, y0 + ry * S + S - 1), fill=COL[ch])
        frames.append(im)
    save(frames, 'mario.gif', 40)

# ---------- BADGES ----------
def badge(name, l1, l2, bg, fg):
    im = Image.new('RGB', (88, 31), bg)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 87, 30), outline=(255, 255, 255))
    d.line((0, 30, 87, 30), fill=(0, 0, 0)); d.line((87, 0, 87, 30), fill=(0, 0, 0))
    f = font(10)
    for i, t in enumerate([l1, l2]):
        d.text(((88 - f.getlength(t)) / 2, 4 + i * 12), t, font=f, fill=fg)
    im.save(os.path.join(OUT, name))

def badges():
    badge('b_dog.gif', 'DOG', 'FRIENDLY', (255, 221, 0), (0, 0, 0))
    badge('b_music.gif', 'I \u2665 MUSIC', 'ALL DAY', (120, 0, 160), (255, 255, 255))
    badge('b_netscape.gif', 'BEST VIEWED', 'IN NETSCAPE', (0, 70, 140), (255, 255, 255))
    badge('b_coffee.gif', 'POWERED BY', 'COFFEE', (90, 50, 20), (255, 230, 180))
    badge('b_code.gif', 'NO SLEEP', 'JUST CODE', (0, 0, 0), (0, 255, 70))

# ---------- SOCIAL ICONS ----------
def social(name, fn, N=16):
    S, size = 4, 72
    frames = []
    for t in range(N):
        big = Image.new('RGB', (size * S, size * S), BG)
        d = ImageDraw.Draw(big)
        bob = -4 * abs(math.sin(2 * math.pi * t / N))
        ox, oy = 8 * S, (12 + bob) * S
        T = lambda x, y: (ox + x * S, oy + y * S)
        fn(d, T, S)
        frames.append(big.resize((size, size), Image.LANCZOS))
    save(frames, name, 80)

def ic_github(d, T, S):
    d.ellipse([*T(0, 0), *T(56, 56)], fill=(240, 246, 252))
    k = (22, 27, 34)
    d.polygon([T(13, 22), T(14, 8), T(25, 15)], fill=k)
    d.polygon([T(43, 22), T(42, 8), T(31, 15)], fill=k)
    d.ellipse([*T(12, 14), *T(44, 42)], fill=k)
    d.ellipse([*T(20, 25), *T(26, 31)], fill=(240, 246, 252))
    d.ellipse([*T(30, 25), *T(36, 31)], fill=(240, 246, 252))
    d.ellipse([*T(22, 26), *T(25, 30)], fill=k); d.ellipse([*T(31, 26), *T(34, 30)], fill=k)
    d.arc([*T(14, 36), *T(24, 54)], 100, 250, fill=k, width=4 * S)
    d.ellipse([*T(22, 38), *T(36, 52)], fill=k)

def ic_linkedin(d, T, S):
    d.rounded_rectangle([*T(0, 0), *T(56, 56)], radius=10 * S, fill=(10, 102, 194))
    f = font(34 * S)
    bb = d.textbbox((0, 0), "in", font=f)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    cx, cy = T(28, 28)
    d.text((cx - w / 2 - bb[0], cy - h / 2 - bb[1]), "in", font=f, fill=(255, 255, 255))

def ic_reddit(d, T, S):
    o = (255, 69, 0)
    d.ellipse([*T(0, 0), *T(56, 56)], fill=o)
    d.line([T(28, 22), T(33, 11)], fill=(255, 255, 255), width=2 * S)
    d.ellipse([*T(32, 7), *T(40, 15)], fill=(255, 255, 255))
    d.ellipse([*T(6, 23), *T(17, 34)], fill=(255, 255, 255))
    d.ellipse([*T(39, 23), *T(50, 34)], fill=(255, 255, 255))
    d.ellipse([*T(10, 22), *T(46, 46)], fill=(255, 255, 255))
    d.ellipse([*T(17, 30), *T(24, 37)], fill=o)
    d.ellipse([*T(32, 30), *T(39, 37)], fill=o)
    d.arc([*T(19, 31), *T(37, 43)], 20, 160, fill=o, width=2 * S)

def ic_x(d, T, S):
    d.rounded_rectangle([*T(0, 0), *T(56, 56)], radius=10 * S, fill=(0, 0, 0), outline=(120, 120, 120), width=2 * S)
    d.line([T(15, 14), T(41, 42)], fill=(255, 255, 255), width=5 * S)
    d.line([T(41, 14), T(15, 42)], fill=(255, 255, 255), width=2 * S)

def socials():
    social('social_github.gif', ic_github)
    social('social_linkedin.gif', ic_linkedin)
    social('social_reddit.gif', ic_reddit)
    social('social_x.gif', ic_x)

for fn in (welcome, terminal, equalizer, hot, music, mario, badges, socials):
    fn(); print('ok', fn.__name__)
