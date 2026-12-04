import json, subprocess, sys, math
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
NAVY = (11, 22, 38); CARD = (19, 35, 58); CARD2 = (27, 47, 76)
TEAL = (20, 184, 166); WHITE = (245, 247, 250); SLATE = (148, 163, 184); DIM = (71, 85, 105)

MONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
def mont(size, w=800):
    f = ImageFont.truetype(MONT, size)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
def inter(size, wt="SemiBold"):
    return ImageFont.truetype(f"/usr/share/fonts/opentype/inter/Inter-{wt}.otf", size)

F_HOOK = mont(92); F_CAP = mont(74); F_LABEL = mont(34, 800); F_LOGO = mont(36, 700)
F_PROMPT = inter(36, "Medium"); F_RESP = inter(32, "Regular"); F_UI = inter(28, "SemiBold")
F_KEY = mont(120); F_SMALL = inter(40, "SemiBold")

def wrap(draw, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= maxw: cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def ease(x): return 1 - (1 - min(max(x, 0), 1)) ** 3

def draw_caption(d, text, y0, font, maxw=940, hl=()):
    lines = wrap(d, text, font, maxw)
    lh = font.size * 1.22
    y = y0
    for ln in lines:
        words = ln.split()
        total = d.textlength(ln, font=font)
        x = (W - total) / 2
        for i, w in enumerate(words):
            col = TEAL if w.strip(".,!?:\"'").upper() in hl else WHITE
            d.text((x, y), w, font=font, fill=col)
            x += d.textlength(w + " ", font=font)
        y += lh
    return y

def logo(d):
    d.text((70, 90), "›_", font=mont(44), fill=TEAL)
    d.text((140, 96), "The Digital Prompt", font=F_LOGO, fill=WHITE)

def card(d, scene, t, dur):
    x0, y0, x1, y1 = 60, 230, W - 60, 1010
    d.rounded_rectangle((x0, y0, x1, y1), 36, fill=CARD, outline=CARD2, width=3)
    for i, c in enumerate([(239, 68, 68), (234, 179, 8), (34, 197, 94)]):
        d.ellipse((x0 + 34 + i * 40, y0 + 30, x0 + 58 + i * 40, y0 + 54), fill=c)
    d.text((x0 + 170, y0 + 26), scene.get("app", "AI chat"), font=F_UI, fill=SLATE)
    d.line((x0, y0 + 84, x1, y0 + 84), fill=CARD2, width=2)
    if scene.get("label"):
        lab = scene["label"]; lw = d.textlength(lab, font=F_LABEL)
        d.rounded_rectangle((x0, y0 - 74, x0 + lw + 48, y0 - 18), 28, fill=TEAL)
        d.text((x0 + 24, y0 - 70), lab, font=F_LABEL, fill=NAVY)
    # prompt typing
    prompt = scene.get("prompt", "")
    typed_frac = ease(t / max(dur * 0.35, 0.8))
    shown = prompt[: int(len(prompt) * typed_frac)]
    lines = wrap(d, shown, F_PROMPT, x1 - x0 - 120) if shown else []
    by = y0 + 120
    if prompt:
        full = wrap(d, prompt, F_PROMPT, x1 - x0 - 120)
        bh = len(full) * 48 + 44
        d.rounded_rectangle((x0 + 40, by, x1 - 40, by + bh), 26, fill=CARD2)
        for i, ln in enumerate(lines):
            d.text((x0 + 70, by + 22 + i * 48), ln, font=F_PROMPT, fill=WHITE)
        if typed_frac < 1 and int(t * 3) % 2 == 0:
            lx = x0 + 70 + (d.textlength(lines[-1], font=F_PROMPT) if lines else 0)
            ly = by + 22 + max(len(lines) - 1, 0) * 48
            d.rectangle((lx + 4, ly + 4, lx + 8, ly + 42), fill=TEAL)
        by += bh + 40
    # response lines
    resp = scene.get("resp", [])
    start = dur * 0.4
    for i, r in enumerate(resp):
        a = ease((t - start - i * 0.35) / 0.4)
        if a <= 0: break
        if by > y1 - 70: break
        col = tuple(int(NAVY[k] + (c - NAVY[k]) * a) for k, c in enumerate(WHITE if r.startswith("✓") or r[:2].strip().rstrip('.').isdigit() else SLATE))
        rl = wrap(d, r, F_RESP, x1 - x0 - 120)
        for ln in rl[:2]:
            d.text((x0 + 60, by), ln, font=F_RESP, fill=col)
            by += 44
        by += 14

def frame(scene, t, dur):
    im = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(im)
    logo(d)
    kind = scene.get("kind", "step")
    if kind == "cta":
        a = ease(t / 0.5)
        y = 330
        d.text((W / 2, y), "Want all of it?", font=F_HOOK, fill=WHITE, anchor="mt")
        steps = scene.get("steps", ["1  Follow", "2  Comment"])
        for i, s in enumerate(steps):
            yy = 520 + i * 130
            d.rounded_rectangle((240, yy, 840, yy + 100), 50, fill=CARD2)
            d.text((W / 2, yy + 50), s, font=mont(54), fill=WHITE, anchor="mm")
        kw = scene["keyword"]
        s = 0.9 + 0.1 * math.sin(t * 5)
        kwf = mont(int(scene.get("kwsize",120) * s))
        kwidth = d.textlength(kw, font=kwf)
        d.rounded_rectangle((W / 2 - kwidth / 2 - 50, 860, W / 2 + kwidth / 2 + 50, 1040), 40, fill=TEAL)
        d.text((W / 2, 950), kw, font=kwf, fill=NAVY, anchor="mm")
        draw_caption(d, scene["caption"], 1140, F_CAP, hl=scene.get("hl", ()))
        if scene.get("kwsize",120)==120: d.text((W / 2, 1560), "thedigitalprompt.store", font=F_SMALL, fill=SLATE, anchor="mt")
    else:
        card(d, scene, t, dur)
        cap = scene.get("caption", "")
        font = F_HOOK if kind == "hook" else F_CAP
        draw_caption(d, cap, 1090, font, hl=scene.get("hl", ()))
        if kind == "hook":
            d.rectangle((W / 2 - 160, 1060, W / 2 - 160 + 320 * ease(t / 0.6), 1068), fill=TEAL)
    return im

def render(spec, out):
    scenes = spec["scenes"]
    total = sum(s["dur"] for s in scenes)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", spec["music"],
        "-filter_complex", f"[1:a]atrim=0:{total},afade=t=in:d=0.3,afade=t=out:st={total-1.2}:d=1.2,volume=0.9[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out],
        stdin=subprocess.PIPE)
    for s in scenes:
        n = int(s["dur"] * FPS)
        for i in range(n):
            p.stdin.write(frame(s, i / FPS, s["dur"]).tobytes())
    p.stdin.close(); p.wait()
    return total

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1]))
    if len(sys.argv) > 3:
        s = spec["scenes"][int(sys.argv[3])]
        frame(s, s["dur"] * 0.9, s["dur"]).save(sys.argv[2]); sys.exit()
    print(render(spec, sys.argv[2]))
