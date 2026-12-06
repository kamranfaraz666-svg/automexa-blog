#!/usr/bin/env python3
"""Draw an AUTOMEXA AI branded cover image (1600x900 PNG) for a blog article.

Usage:
  python3 tools/make_cover.py --slug my-article --title "Article title" --category "AI News" \
      --out articles/my-article/cover-fallback.png

Needs Pillow (pip install pillow). Fonts and the logo mark live next to this script.
"""
import argparse, hashlib, math, pathlib, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
W, H = 1600, 900
BG = (5, 7, 13)
NAVY = (8, 13, 25)
BLUE = (37, 99, 255)
CYAN = (0, 229, 255)
WHITE = (255, 255, 255)
GREY = (161, 170, 185)


def font(name, size, weight):
    f = ImageFont.truetype(str(HERE / 'fonts' / name), size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def make(slug, title, category, out):
    rnd = random.Random(int(hashlib.md5(slug.encode()).hexdigest()[:8], 16))
    img = Image.new('RGB', (W, H), BG)

    # soft gradient glow
    glow = Image.new('RGB', (W, H), BG)
    gd = ImageDraw.Draw(glow)
    cx, cy = rnd.randint(1050, 1350), rnd.randint(250, 600)
    for r in range(700, 0, -10):
        t = 1 - r / 700
        gd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=mix(BG, (14, 40, 120), t ** 2.2))
    img = Image.blend(img, glow, 0.9)
    d = ImageDraw.Draw(img, 'RGBA')

    # faint grid
    for x in range(0, W, 64):
        d.line([(x, 0), (x, H)], fill=(161, 170, 185, 14))
    for y in range(0, H, 64):
        d.line([(0, y), (W, y)], fill=(161, 170, 185, 14))

    # node network on the right
    nodes = [(rnd.randint(1040, 1560), rnd.randint(60, 840)) for _ in range(26)]
    for i, a in enumerate(nodes):
        near = sorted(nodes, key=lambda b: (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2)[1:3]
        for b in near:
            d.line([a, b], fill=(0, 229, 255, 55), width=2)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    for i, (x, y) in enumerate(nodes):
        r = rnd.choice([5, 6, 8, 10])
        col = CYAN if i % 3 else BLUE
        ld.ellipse([x - r * 3, y - r * 3, x + r * 3, y + r * 3], fill=col + (40,))
        ld.ellipse([x - r, y - r, x + r, y + r], fill=col + (255,))
    layer = layer.filter(ImageFilter.GaussianBlur(0.6))
    img.paste(layer, (0, 0), layer)

    # left fade so text stays readable
    fade = Image.new('L', (W, H), 0)
    fd = ImageDraw.Draw(fade)
    for x in range(0, 1100):
        a = int(235 * max(0.0, min(1.0, (1100 - x) / 500)))
        fd.line([(x, 0), (x, H)], fill=a)
    img.paste(Image.new('RGB', (W, H), BG), (0, 0), fade)
    d = ImageDraw.Draw(img, 'RGBA')

    # category chip
    cf = font('Manrope.ttf', 28, b'SemiBold')
    cat = category.strip()[:32]
    tw = d.textlength(cat, font=cf)
    d.rounded_rectangle([96, 150, 96 + tw + 44, 150 + 56], radius=28, outline=CYAN + (200,), width=2)
    d.text((118, 160), cat, font=cf, fill=CYAN)

    # title
    size = 76
    while True:
        tf = font('Sora.ttf', size, b'SemiBold')
        lines = wrap(d, title, tf, 980)
        if len(lines) <= 4 or size <= 50:
            break
        size -= 4
    y = 250
    for ln in lines[:5]:
        d.text((96, y), ln, font=tf, fill=WHITE)
        y += int(size * 1.18)

    # accent bar
    for i in range(240):
        d.line([(96 + i, y + 24), (96 + i, y + 30)], fill=mix(BLUE, CYAN, i / 240))

    # brand footer
    mark = Image.open(HERE / 'mark.png').convert('RGBA').resize((56, 56))
    img.paste(mark, (96, H - 120), mark)
    bf = font('Sora.ttf', 30, b'SemiBold')
    d.text((168, H - 110), 'AUTOMEXA AI', font=bf, fill=WHITE)
    uf = font('Manrope.ttf', 26, b'Regular')
    url = 'goautomexa.com'
    d.text((W - 96 - d.textlength(url, font=uf), H - 106), url, font=uf, fill=GREY)

    out = pathlib.Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, 'PNG', optimize=True)
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--slug', required=True)
    ap.add_argument('--title', required=True)
    ap.add_argument('--category', default='AI Insights')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    print(make(a.slug, a.title, a.category, a.out))
