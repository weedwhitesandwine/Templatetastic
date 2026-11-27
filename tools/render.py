"""Python twin of TemplatetasticModule.render (keep the two in step), for store pictures.
   page(pattern, spacing_mm, shade=136, weight=2, margins=(top, bottom, left, right) in mm,
        header=False, margin_line=False, centre_line=False, w=1920, h=2560) -> PIL image"""
import os
from PIL import Image, ImageDraw, ImageFont

PX_PER_MM = 300 / 25.4
TOOLBAR_LEFT = (5, 10, 13, 5)  # the default preset: top, bottom, left, right in mm
F_ = lambda n: ImageFont.truetype(SEMI, n)
SEMI = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'fonts', 'Jost-SemiBold.ttf')


def page(pattern, spacing, shade=136, weight=2, margins=TOOLBAR_LEFT, header=False, margin_line=False, centre_line=False, w=1920, h=2560, margin_line_at=25):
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
    def label(text, x, y, g):
        f = F_(round(3.2 * PX_PER_MM))
        for ch in text:
            d.text((x, y), ch, font=f, fill=g, anchor='ls'); x += f.getlength(ch) + 0.15 * 3.2 * PX_PER_MM

    cornell = pattern == 'cornell'
    header = header or cornell
    if header:
        hy = y0 + 20 * PX_PER_MM
        hline(x0, x1, hy, strong, lw + 1)
        dx = x1 - max(45 * PX_PER_MM, (x1 - x0) * 0.3)
        ly = hy - 6 * PX_PER_MM
        hline(dx, x1 - 3 * PX_PER_MM, ly, shade, lw)
        label('DATE', dx, ly - 2 * PX_PER_MM, strong)
        if cornell: label('TOPIC', x0 + 3 * PX_PER_MM, ly - 2 * PX_PER_MM, strong)
        y0 = hy
    ww, hh = x1 - x0, y1 - y0
    dot = lambda x, y: d.ellipse((x - r, y - r, x + r, y + r), fill=shade)
    if pattern == 'dots':
        nx, ny = int(ww / s), int(hh / s)
        if centre_line and nx % 2: nx -= 1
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
        if centre_line and nx % 2: nx -= 1
        ox, oy = x0 + (ww - nx * s) / 2, y0 + (hh - ny * s) / 2
        for i in range(nx + 1): vline(ox + i * s, oy, oy + ny * s, shade, lw)
        for j in range(ny + 1): hline(ox, ox + nx * s, oy + j * s, shade, lw)
    elif pattern == 'lines':
        y = y0 + s
        while y <= y1 + 0.5:
            hline(x0, x1, y, shade, lw); y += s
    elif pattern == 'cornell':
        cue = x0 + ww * 0.3
        sy = y0 + round(hh * 0.78 / s) * s
        y = y0 + s
        while y <= y1 + 0.5:
            if y < sy - 0.5: hline(cue, x1, y, shade, lw)
            elif y > sy + 0.5: hline(x0, x1, y, shade, lw)
            y += s
        hline(x0, x1, sy, strong, lw + 1)
        vline(cue, y0, sy, strong, lw + 1)
        label('CUES', x0 + 3 * PX_PER_MM, y0 + 6 * PX_PER_MM, strong)
        label('NOTES', cue + 3 * PX_PER_MM, y0 - 1.5 * PX_PER_MM + min(s, 7.5 * PX_PER_MM), strong)
        label('SUMMARY', x0 + 3 * PX_PER_MM, sy + min(s, 7.5 * PX_PER_MM) - 1.5 * PX_PER_MM, strong)
    elif pattern == 'music':
        gap, pitch = s / 4, s * 2.2
        n = int((hh - s) / pitch) + 1
        oy = y0 + (hh - ((n - 1) * pitch + s)) / 2
        for k in range(n):
            for l in range(5): hline(x0 + (5 * PX_PER_MM if ml < 1 else 0), x1 - (5 * PX_PER_MM if mr < 1 else 0), oy + k * pitch + l * gap, shade, lw)
    if margin_line: vline(x0 + margin_line_at * PX_PER_MM, y0 if header else top, y1, strong, lw + 1)
    if centre_line: vline((x0 + x1) / 2, y0 if header else top, y1, strong, lw + 1)
    return img


# ---------------------------------------------------------------- Draw patterns
# Curves and slanted lines: drawn at twice the size and shrunk, so they come out smooth
# like Android's anti-aliased drawing (close, not pixel-exact).
import math

def draw_page(pattern, shade=136, weight=2, margins=TOOLBAR_LEFT, header=False, w=1920, h=2560, **o):
    K = 2
    img = Image.new('L', (w * K, h * K), 255)
    d = ImageDraw.Draw(img)
    lw = {1: 2, 2: 3, 3: 5}[weight]
    strong, light = max(0, shade - 51), min(230, shade + 51)
    P = PX_PER_MM * K
    mt, mb, ml, mr = (m * P for m in margins)
    x0, x1, y0, y1 = ml, w * K - mr, mt, h * K - mb

    def ln(a, b, c, e, g, wd):
        d.line((a, b, c, e), fill=g, width=round(wd * K))

    def dash(a, b, c, e, g, wd, on=12, off=18):
        L = math.hypot(c - a, e - b)
        if L == 0: return
        ux, uy = (c - a) / L, (e - b) / L
        t = 0
        while t < L:
            t2 = min(L, t + on * K)
            ln(a + ux * t, b + uy * t, a + ux * t2, b + uy * t2, g, wd)
            t = t2 + off * K

    if header:
        hy = y0 + 20 * P
        ln(x0, hy, x1, hy, strong, lw + 1)
        dx = x1 - max(45 * P, (x1 - x0) * 0.3)
        ly = hy - 6 * P
        ln(dx, ly, x1 - 3 * P, ly, shade, lw)
        f = ImageFont.truetype(SEMI, round(3.2 * P))
        x = dx
        for ch in 'DATE':
            d.text((x, ly - 2 * P), ch, font=f, fill=strong, anchor='ls'); x += f.getlength(ch) + 0.15 * 3.2 * P
        y0 = hy
    ww, hh = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2

    if pattern == 'mandala':
        rings, slices, mirror = o.get('rings', 8), o.get('slices', 12), o.get('mirror', False)
        R = min(ww, hh) / 2 - 10 * K
        for i in range(1, rings + 1):
            r = R * i / rings
            d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=strong if i == rings else shade, width=round((lw + (1 if i == rings else 0)) * K))
        for k in range(slices):
            a = k * 2 * math.pi / slices - math.pi / 2
            ln(cx, cy, cx + R * math.cos(a), cy + R * math.sin(a), shade, lw)
        if mirror:
            for k in range(slices):
                a = (k + 0.5) * 2 * math.pi / slices - math.pi / 2
                dash(cx, cy, cx + R * math.cos(a), cy + R * math.sin(a), light, max(2, lw - 1))
        d.ellipse((cx - 8 * K, cy - 8 * K, cx + 8 * K, cy + 8 * K), fill=strong)
    elif pattern == 'persp':
        points, horizon, rays, uprights = o.get('points', 1), o.get('horizon', 45), o.get('rays', 48), o.get('uprights', True)
        hy = y0 + hh * horizon / 100
        layer = Image.new('L', img.size, 255); ld = ImageDraw.Draw(layer)
        vps = [(cx, hy)] if points == 1 else [(x0 + 40 * K, hy), (x1 - 40 * K, hy)] if points == 2 else [(x0 + 40 * K, hy), (x1 - 40 * K, hy), (cx, y1 - 60 * K if horizon < 50 else y0 + 60 * K)]
        for vx, vy in vps:
            for k in range(rays):
                a = k * 2 * math.pi / rays
                ld.line((vx, vy, vx + 8000 * math.cos(a), vy + 8000 * math.sin(a)), fill=shade, width=round(max(2, lw - 1) * K))
            ld.ellipse((vx - 10 * K, vy - 10 * K, vx + 10 * K, vy + 10 * K), fill=strong)
        ld.line((x0, hy, x1, hy), fill=strong, width=round((lw + 1) * K))
        if points == 2 and uprights:
            for i in range(1, 10):
                ld.line((x0 + ww * i / 10, y0, x0 + ww * i / 10, y1), fill=light, width=2 * K)
        mask = Image.new('L', img.size, 0); ImageDraw.Draw(mask).rectangle((x0, y0, x1, y1), fill=255)
        img.paste(layer, (0, 0), mask)
    elif pattern == 'callig':
        u, asc, desc = o.get('xh', 7) * P, o.get('asc', 7) * P, o.get('desc', 7) * P
        gap, slant, step = o.get('gap', 5) * P, o.get('slant', 55), o.get('every', 6) * P
        lh = asc + u + desc + gap
        layer = Image.new('L', img.size, 255); ld = ImageDraw.Draw(layer)
        dd = d; d = ld
        y = y0 + asc + u + 30 * K
        while y + desc < y1:
            if slant:
                t = math.tan(math.radians(90 - slant)); hgt = u + asc + desc
                x = x0 - hgt * abs(t)
                while x < x1 + hgt * abs(t):
                    ln(x + (u + asc) * t, y - u - asc, x - desc * t, y + desc, min(235, light + 20), 2); x += step
            ln(x0, y, x1, y, strong, lw + 1)
            ln(x0, y - u, x1, y - u, shade, lw)
            dash(x0, y - u - asc, x1, y - u - asc, light, 2, 10, 14)
            dash(x0, y + desc, x1, y + desc, light, 2, 10, 14)
            y += lh
        d = dd
        mask = Image.new('L', img.size, 0); ImageDraw.Draw(mask).rectangle((x0, y0, x1, y1), fill=255)
        img.paste(layer, (0, 0), mask)
    elif pattern == 'comic':
        layout, gut = o.get('layout', 'six'), o.get('gutter', 4) * P
        bw = round((lw + 3) * K)
        if layout == 'story':
            fh = hh / 4
            for i in range(4):
                y = y0 + i * fh
                d.rectangle((x0 + 20 * K, y + 20 * K, x1 - 20 * K, y + 20 * K + fh * 0.62), outline=strong, width=bw)
                for k in range(1, 4):
                    ln(x0 + 20 * K, y + fh * 0.62 + 20 * K + k * 9 * P, x1 - 20 * K, y + fh * 0.62 + 20 * K + k * 9 * P, shade, lw)
        else:
            rows = {'four': [[1, 1, 1], [1, 1, 1]], 'splash': [[2.2, 1], [1, 1, 1, 1]], 'tiers': [[1, 1], [1, 1, 1], [1, 2, 1]]}.get(layout, [[1, 1, 1]] * 3)
            tot = sum(r[0] for r in rows); y = y0
            for r in rows:
                rh = (hh - gut * (len(rows) - 1)) * r[0] / tot
                cols = r[1:]; ct = sum(cols); x = x0
                for cw in cols:
                    wd = (ww - gut * (len(cols) - 1)) * cw / ct
                    d.rectangle((x, y, x + wd, y + rh), outline=strong, width=bw); x += wd + gut
                y += rh + gut
    elif pattern == 'golden':
        squares, flip, turn, thirds = o.get('squares', True), o.get('flip', False), o.get('turn', False), o.get('thirds', False)
        phi = (1 + 5 ** 0.5) / 2
        gw, gh = ww, ww * phi
        if gh > hh: gh = hh; gw = gh / phi
        layer = Image.new('L', img.size, 255); ld = ImageDraw.Draw(layer)
        rx, ry, rw, rh = x0 + (ww - gw) / 2, y0 + (hh - gh) / 2, gw, gh
        ld.rectangle((rx, ry, rx + rw, ry + rh), outline=strong, width=round((lw + 1) * K))
        cw_ = round((lw + 2) * K)
        for i in range(12):
            dd_ = i % 4
            if dd_ == 0:
                q = rw
                if squares: ld.line((rx, ry + q, rx + rw, ry + q), fill=shade, width=round(lw * K))
                ld.arc((rx - q, ry, rx + q, ry + 2 * q), 270, 360, fill=strong, width=cw_); ry += q; rh -= q
            elif dd_ == 1:
                q = rh
                if squares: ld.line((rx + rw - q, ry, rx + rw - q, ry + rh), fill=shade, width=round(lw * K))
                ld.arc((rx + rw - 2 * q, ry - q, rx + rw, ry + q), 0, 90, fill=strong, width=cw_); rw -= q
            elif dd_ == 2:
                q = rw
                if squares: ld.line((rx, ry + rh - q, rx + rw, ry + rh - q), fill=shade, width=round(lw * K))
                ld.arc((rx + rw - q, ry + rh - 2 * q, rx + rw + q, ry + rh), 90, 180, fill=strong, width=cw_); rh -= q
            else:
                q = rh
                if squares: ld.line((rx + q, ry, rx + q, ry + rh), fill=shade, width=round(lw * K))
                ld.arc((rx, ry, rx + 2 * q, ry + 2 * q), 180, 270, fill=strong, width=cw_); rx += q; rw -= q
        if flip: layer = layer.crop((0, 0, img.width, img.height)).transpose(Image.FLIP_LEFT_RIGHT)
        if turn: layer = layer.transpose(Image.FLIP_TOP_BOTTOM)
        img = Image.composite(img, layer, layer.point(lambda v: 255 if v == 255 else 0))
        d = ImageDraw.Draw(img)
        if thirds:
            for i in (1, 2):
                dash(x0 + ww * i / 3, y0, x0 + ww * i / 3, y1, light, 2, 16, 16)
                dash(x0, y0 + hh * i / 3, x1, y0 + hh * i / 3, light, 2, 16, 16)
    return img.resize((w, h), Image.LANCZOS)
