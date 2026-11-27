"""Python twin of TemplatetasticModule.render (keep the two in step), for store pictures.
   page(pattern, spacing_mm, shade=136, weight=2, margins=(top, bottom, left, right) in mm,
        header=False, margin_line=False, centre_line=False, w=1920, h=2560) -> PIL image"""
import os
from PIL import Image, ImageDraw, ImageFont

PX_PER_MM = 300 / 25.4
TOOLBAR_LEFT = (5, 10, 11, 5)  # the default preset: top, bottom, left, right in mm
SEMI = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'fonts', 'Jost-SemiBold.ttf')


def page(pattern, spacing, shade=136, weight=2, margins=TOOLBAR_LEFT, header=False, margin_line=False, centre_line=False, w=1920, h=2560):
    img = Image.new('L', (w, h), 255)
    d = ImageDraw.Draw(img)
    s = spacing * PX_PER_MM
    lw = {1: 2, 2: 3, 3: 5}[weight]
    r = {1: 2.5, 2: 3.5, 3: 5}[weight]
    strong = max(0, shade - 51)

    # same pixels as Android drawing a stroke centred on round(v) + 0.5
    def hline(xa, xb, y, g, wd):
        y = round(y) - (wd - 1) // 2; d.rectangle((round(xa), y, round(xb), y + wd - 1), fill=g)

    def vline(x, ya, yb, g, wd):
        x = round(x) - (wd - 1) // 2; d.rectangle((x, round(ya), x + wd - 1, round(yb)), fill=g)

    mt, mb, ml, mr = (m * PX_PER_MM for m in margins)
    x0, x1, y0, y1 = ml, w - mr, mt, h - mb
    top = y0
    if header:
        hy = y0 + 20 * PX_PER_MM
        hline(x0, x1, hy, strong, lw + 1)
        dx = x1 - max(45 * PX_PER_MM, (x1 - x0) * 0.3)
        ly = hy - 6 * PX_PER_MM
        hline(dx, x1 - 3 * PX_PER_MM, ly, shade, lw)
        f = ImageFont.truetype(SEMI, round(3.2 * PX_PER_MM))
        x = dx
        for ch in 'DATE':
            d.text((x, ly - 2 * PX_PER_MM), ch, font=f, fill=strong, anchor='ls'); x += f.getlength(ch) + 0.15 * 3.2 * PX_PER_MM
        y0 = hy
    ww, hh = x1 - x0, y1 - y0
    dot = lambda x, y: d.ellipse((x - r, y - r, x + r, y + r), fill=shade)
    if pattern == 'dots':
        nx, ny = int(ww / s), int(hh / s)
        ox, oy = x0 + (ww - nx * s) / 2, y0 + (hh - ny * s) / 2
        for j in range(ny + 1):
            for i in range(nx + 1): dot(ox + i * s, oy + j * s)
    elif pattern == 'isodots':
        rs = s * 0.8660254
        nx, ny = int(ww / s), int(hh / rs)
        ox, oy = x0 + (ww - nx * s) / 2, y0 + (hh - ny * rs) / 2
        for j in range(ny + 1):
            off = s / 2 if j % 2 else 0
            for i in range(nx + 1):
                x = ox + i * s + off
                if x <= x1 + 0.5: dot(x, oy + j * rs)
    elif pattern == 'grid':
        nx, ny = int(ww / s), int(hh / s)
        ox, oy = x0 + (ww - nx * s) / 2, y0 + (hh - ny * s) / 2
        for i in range(nx + 1): vline(ox + i * s, oy, oy + ny * s, shade, lw)
        for j in range(ny + 1): hline(ox, ox + nx * s, oy + j * s, shade, lw)
    elif pattern in ('lines', 'cornell'):
        y = y0 + s
        while y <= y1 + 0.5:
            hline(x0, x1, y, shade, lw); y += s
        if pattern == 'cornell':
            sy = y0 + round(((y1 - hh * 0.22) - y0) / s) * s
            hline(x0, x1, sy, strong, lw + 1)
            vline(x0 + ww * 0.3, y0, sy, strong, lw + 1)
    elif pattern == 'music':
        gap, pitch = s / 4, s * 2.2
        n = int((hh - s) / pitch) + 1
        oy = y0 + (hh - ((n - 1) * pitch + s)) / 2
        for k in range(n):
            for l in range(5): hline(x0 + (5 * PX_PER_MM if ml < 1 else 0), x1 - (5 * PX_PER_MM if mr < 1 else 0), oy + k * pitch + l * gap, shade, lw)
    if margin_line: vline(x0 + 25 * PX_PER_MM, y0 if header else top, y1, strong, lw + 1)
    if centre_line: vline(w / 2, y0 if header else top, y1, strong, lw + 1)
    return img
