"""InkHub listing pictures for Templatetastic (hero + previews), 1920 x 2560, 16 greys.
   uv run -q --with pillow==11.3.0 python -I tools/inkhub_images.py OUTDIR"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import page, draw_page, PX_PER_MM

W, H = 1920, 2560
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'fonts')
BOLD, SEMI = os.path.join(FONTS, 'Jost-Bold.ttf'), os.path.join(FONTS, 'Jost-SemiBold.ttf')
F = lambda p, n: ImageFont.truetype(p, n)


def spaced(d, s, path, size, spacing, cx, y, fill=0, max_w=W - 160):
    f = F(path, size); ws = [f.getlength(c) for c in s]
    total = sum(ws) + spacing * (len(s) - 1)
    if total > max_w:  # shrink a long title to fit
        k = max_w / total; size, spacing = round(size * k), spacing * k
        f = F(path, size); ws = [f.getlength(c) for c in s]
    x = cx - (sum(ws) + spacing * (len(s) - 1)) / 2
    for c, w in zip(s, ws):
        d.text((x, y), c, font=f, fill=fill, anchor='ls'); x += w + spacing


def centred(d, s, path, size, cx, y, fill=0):
    d.text((cx, y), s, font=F(path, size), fill=fill, anchor='ms')


def place(canvas, pg, w, cx, cy, angle=0, shadow=True):
    h = round(w * 4 / 3)
    c = pg.convert('L').resize((w, h), Image.LANCZOS)
    fr = Image.new('LA', (w + 6, h + 6), (0, 255)); fr.paste(Image.merge('LA', (c, Image.new('L', c.size, 255))), (3, 3))
    if angle: fr = fr.rotate(angle, resample=Image.BICUBIC, expand=True)
    x, y = round(cx - fr.width / 2), round(cy - fr.height / 2)
    if shadow:
        sh = Image.new('LA', fr.size, (0, 0)); sh.paste((0, 110), mask=fr.split()[1])
        sh = sh.filter(ImageFilter.GaussianBlur(14)); canvas.paste(sh, (x + 18, y + 22), sh)
    canvas.paste(fr, (x, y), fr)


def chip(d, x, y, label, on=False, size=40):
    f = F(SEMI, size); w = f.getlength(label) + 50
    d.rounded_rectangle((x, y, x + w, y + size + 34), radius=14, outline=0, width=4, fill=0 if on else 255)
    d.text((x + 25, y + size + 10), label, font=f, fill=255 if on else 0, anchor='ls')
    return x + w + 18


def close(pg):
    return pg.crop((0, 0, 1080, 1440))


def q16(img):
    return img.convert('L').point(lambda v: round(v / 17) * 17)


def card(img, d, x, y, w, title, text, pages):
    h = 420
    d.rounded_rectangle((x, y, x + w, y + h), radius=30, outline=0, width=6)
    tx = x + 40
    for pg in pages:
        place(img, pg, 190, tx + 95, y + h / 2, 0, shadow=False); tx += 215
    d.text((tx + 30, y + 150), title, font=F(BOLD, 110), fill=0, anchor='ls')
    yy = y + 230
    for ln in text:
        d.text((tx + 30, yy), ln, font=F(SEMI, 44), fill=0, anchor='ls'); yy += 62


def hero():
    img = Image.new('L', (W, H), 255); d = ImageDraw.Draw(img)
    spaced(d, 'TEMPLATETASTIC', BOLD, 160, 34, W / 2, 290)
    centred(d, 'A template maker for your Supernote', SEMI, 64, W / 2, 410)
    card(img, d, 120, 540, W - 240, 'Write', ['Dots, lines, grid, isometric,', 'music staves, Cornell, blank'],
         [page('dots', 8, shade=85, weight=3), page('lines', 9, shade=85, weight=3), page('grid', 8, shade=85, weight=3)])
    card(img, d, 120, 1020, W - 240, 'Draw', ['Mandala, perspective, calligraphy,', 'comic panels, golden spiral'],
         [draw_page('mandala', shade=85, weight=3, rings=6), draw_page('persp', shade=85, weight=3, rays=36), draw_page('golden', shade=85, weight=3)])
    place(img, page('lines', 7, header=True), 520, W / 2 - 470, 1990, 6)
    place(img, draw_page('callig'), 520, W / 2 + 470, 1990, -6)
    place(img, draw_page('mandala', rings=8, slices=16, mirror=True), 580, W / 2, 1960, 0)
    d.rectangle((0, H - 110, W, H), fill=0)
    centred(d, 'Real millimetres  ·  12 patterns  ·  margins for any toolbar  ·  Manta and Nomad', SEMI, 44, W / 2, H - 42, 255)
    return q16(img)


def drawn():
    img = Image.new('L', (W, H), 255); d = ImageDraw.Draw(img)
    spaced(d, 'DRAW', BOLD, 120, 24, W / 2, 250)
    centred(d, 'Guides for drawing and lettering', SEMI, 56, W / 2, 360)
    items = [(draw_page('mandala', rings=8, slices=12, mirror=True), 'Mandala'), (draw_page('persp', points=2), 'Perspective'),
             (draw_page('callig'), 'Calligraphy'), (draw_page('comic', layout='tiers'), 'Comic panels'), (draw_page('golden', thirds=True), 'Golden spiral')]
    cw, gap = 480, 70
    for i, (pg, name) in enumerate(items):
        r, c = divmod(i, 3)
        n = 3 if r == 0 else 2
        x0 = (W - (n * cw + (n - 1) * gap)) / 2
        cx = x0 + c * (cw + gap) + cw / 2
        cy = 860 + r * 1040
        place(img, pg, cw, cx, cy, 0, shadow=False)
        centred(d, name, SEMI, 52, cx, cy + cw * 2 / 3 + 85)
    return q16(img)


def patterns():
    img = Image.new('L', (W, H), 255); d = ImageDraw.Draw(img)
    spaced(d, 'WRITE', BOLD, 120, 24, W / 2, 250)
    centred(d, 'Seven writing patterns, each at any spacing (close-ups)', SEMI, 56, W / 2, 360)
    items = [('dots', 5, 'Dots'), ('lines', 7, 'Lines'), ('grid', 5, 'Grid'), ('isodots', 5, 'Isometric dots'),
             ('music', 8, 'Music staves'), ('cornell', 7, 'Cornell'), ('blank', 5, 'Blank')]
    cw, gap = 400, 50
    for i, (p, sp, name) in enumerate(items):
        r, c = divmod(i, 4)
        n = 4 if r == 0 else 3
        x0 = (W - (n * cw + (n - 1) * gap)) / 2
        cx = x0 + c * (cw + gap) + cw / 2
        cy = 820 + r * 1000
        place(img, close(page(p, sp)), cw, cx, cy, 0, shadow=False)
        centred(d, name, SEMI, 50, cx, cy + cw * 2 / 3 + 80)
    return q16(img)


def options():
    img = Image.new('L', (W, H), 255); d = ImageDraw.Draw(img)
    spaced(d, 'MAKE IT YOURS', BOLD, 120, 24, W / 2, 250)
    centred(d, 'Darkness, thickness, margins in mm, and extras', SEMI, 56, W / 2, 360)
    items = [
        (page('dots', 5, shade=187, weight=1), 'Light and fine'),
        (page('grid', 5, shade=85, weight=3), 'Dark and bold'),
        (page('lines', 8, margins=(20, 20, 20, 20), margin_line=True), '20mm margins all round, margin line'),
        (page('dots', 5, header=True, centre_line=True), 'Header with date, centre line'),
    ]
    cw = 600
    for i, (pg, cap) in enumerate(items):
        r, c = divmod(i, 2)
        cx, cy = W / 2 + (c - 0.5) * (cw + 180), 960 + r * 1000
        place(img, pg.crop((840, 0, 1920, 1440)) if i == 3 else close(pg), cw, cx, cy, 0, shadow=False)
        centred(d, cap, SEMI, 50, cx, cy + cw * 2 / 3 + 80)
    return q16(img)


def actual():
    img = Image.new('L', (W, H), 255); d = ImageDraw.Draw(img)
    spaced(d, 'REAL SIZE', BOLD, 120, 24, W / 2, 250)
    centred(d, '5mm means 5mm. Check it at actual size before you save.', SEMI, 52, W / 2, 360)
    full = page('dots', 5, header=True)
    crop = full.crop((520, 60, 1920, 1560))
    img.paste(crop, ((W - 1400) // 2, 520))
    d.rectangle(((W - 1400) // 2 - 3, 517, (W + 1400) // 2 + 2, 2022), outline=0, width=4)
    # a ruler along the bottom, in mm
    rx, ry = (W - 1400) // 2 + 60, 2150
    d.rectangle((rx - 20, ry - 30, rx + 1300, ry + 110), outline=0, width=4)
    for m in range(0, 106):
        x = rx + m * PX_PER_MM
        ln = 70 if m % 10 == 0 else 45 if m % 5 == 0 else 25
        d.rectangle((round(x) - 1, ry - 30, round(x) + 1, ry - 30 + ln), fill=0)
        if m % 10 == 0: d.text((x, ry + 90), str(m // 10), font=F(SEMI, 36), fill=0, anchor='ms')
    centred(d, 'cm', SEMI, 36, rx + 1270, ry + 90)
    return q16(img)


def main(out):
    os.makedirs(out, exist_ok=True)
    hero().save(os.path.join(out, 'Templatetastic 1 hero.png'), optimize=True)
    patterns().save(os.path.join(out, 'Templatetastic 2 write.png'), optimize=True)
    drawn().save(os.path.join(out, 'Templatetastic 3 draw.png'), optimize=True)
    options().save(os.path.join(out, 'Templatetastic 4 make it yours.png'), optimize=True)
    actual().save(os.path.join(out, 'Templatetastic 5 real size.png'), optimize=True)


if __name__ == '__main__':
    main(sys.argv[1])
