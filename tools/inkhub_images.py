"""InkHub listing pictures for Templatetastic (hero + previews), 1920 x 2560, 16 greys.
   uv run -q --with pillow==11.3.0 python -I tools/inkhub_images.py OUTDIR"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import page, PX_PER_MM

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


def hero():
    img = Image.new('L', (W, H), 255); d = ImageDraw.Draw(img)
    spaced(d, 'TEMPLATETASTIC', BOLD, 160, 34, W / 2, 290)
    centred(d, 'Make your own page templates, right on your Supernote', SEMI, 60, W / 2, 410)
    x = 150
    for i, (lab, on) in enumerate([('Dots', False), ('Lines', True), ('Grid', False), ('Isometric dots', False), ('Music staves', False), ('Cornell', False)]):
        x = chip(d, x, 520, lab, on)
    # spacing control
    y = 680
    d.text((150, y + 60), 'Spacing', font=F(BOLD, 56), fill=0, anchor='ls')
    x = chip(d, 470, y, '−', size=48)
    d.text((x + 20, y + 62), '7mm', font=F(BOLD, 60), fill=0, anchor='ls')
    chip(d, x + 190, y, '+', size=48)
    y = 840
    d.text((150, y + 60), 'Darkness', font=F(BOLD, 56), fill=0, anchor='ls')
    x = 470
    for lab, on in [('Light', False), ('Medium', True), ('Dark', False), ('Black', False)]:
        x = chip(d, x, y, lab, on)
    y = 1000
    d.text((150, y + 60), 'Margins', font=F(BOLD, 56), fill=0, anchor='ls')
    x = 470
    for lab, on in [('Toolbar left', True), ('Toolbar right', False), ('Toolbar top', False), ('Toolbar bottom', False)]:
        x = chip(d, x, y, lab, on, size=36)
    y = 1160
    d.text((150, y + 60), 'Extras', font=F(BOLD, 56), fill=0, anchor='ls')
    x = 470
    for lab, on in [('Header with date', True), ('Margin line', False), ('Centre line', False)]:
        x = chip(d, x, y, lab, on)
    pages = [page('dots', 5), page('lines', 7, header=True), page('grid', 5, shade=187)]
    place(img, pages[0], 560, W / 2 - 540, 1840, 6)
    place(img, pages[2], 560, W / 2 + 540, 1840, -6)
    place(img, pages[1], 640, W / 2, 1810, 0)
    centred(d, 'Saved in MyStyle, ready in the template list', SEMI, 52, W / 2, 2380)
    d.rectangle((0, H - 110, W, H), fill=0)
    centred(d, 'Real millimetres  ·  7 patterns  ·  saves to MyStyle  ·  Manta and Nomad', SEMI, 44, W / 2, H - 42, 255)
    return q16(img)


def patterns():
    img = Image.new('L', (W, H), 255); d = ImageDraw.Draw(img)
    spaced(d, 'PATTERNS', BOLD, 120, 24, W / 2, 250)
    centred(d, 'Seven to start from, each at any spacing (close-ups)', SEMI, 56, W / 2, 360)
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
    patterns().save(os.path.join(out, 'Templatetastic 2 patterns.png'), optimize=True)
    options().save(os.path.join(out, 'Templatetastic 3 make it yours.png'), optimize=True)
    actual().save(os.path.join(out, 'Templatetastic 4 real size.png'), optimize=True)


if __name__ == '__main__':
    main(sys.argv[1])
