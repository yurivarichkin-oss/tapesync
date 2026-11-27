"""Малює іконку TapeSync: дві іконки, склеєні по діагоналі.

Зверху зліва — сучасна пласка музична іконка (рожево-червоний градієнт, біла нота).
Знизу справа — касета в стилі iOS 6 (скевоморфізм: тканина, глянець, гвинтики).
Сучасна половина накриває частину касети, по центру — круглий значок синхронізації.

Креслення в координатах 1024×1024, масштабується до будь-якого розміру.
Використання: python make_icon.py <розмір> <вихідний.png>
"""
import math
import random
import sys

from AppKit import (NSBezierPath, NSBitmapImageRep, NSColor, NSCompositingOperationSourceOver,
                    NSFont, NSFontAttributeName, NSForegroundColorAttributeName, NSGradient,
                    NSGraphicsContext, NSMakePoint, NSMakeRect, NSPNGFileType, NSShadow, NSString)
from Foundation import NSAffineTransform

S = 1024
K = 1.0  # масштаб тіней: NSShadow не масштабується разом із малюнком
X0, X1 = 100, 924  # межі іконки (сітка macOS: 824×824 з відступом 100)
RADIUS = 185


# ── допоміжне ──────────────────────────────────────────────────────────────
def rgb(r, g, b, a=1.0):
    return NSColor.colorWithCalibratedRed_green_blue_alpha_(r / 255, g / 255, b / 255, a)


def rrect(x, y, w, h, r):
    return NSBezierPath.bezierPathWithRoundedRect_xRadius_yRadius_(NSMakeRect(x, y, w, h), r, r)


def oval(cx, cy, r):
    return NSBezierPath.bezierPathWithOvalInRect_(NSMakeRect(cx - r, cy - r, 2 * r, 2 * r))


def shadow(dx, dy, blur, color):
    sh = NSShadow.alloc().init()
    sh.setShadowOffset_((dx * K, dy * K))
    sh.setShadowBlurRadius_(blur * K)
    sh.setShadowColor_(color)
    sh.set()


def grad(path, a, b, angle=-90):
    NSGradient.alloc().initWithStartingColor_endingColor_(a, b).drawInBezierPath_angle_(path, angle)


def text(s, font, size, color, cx, cy):
    attrs = {NSFontAttributeName: NSFont.fontWithName_size_(font, size) or NSFont.boldSystemFontOfSize_(size),
             NSForegroundColorAttributeName: color}
    ns = NSString.stringWithString_(s)
    w, h = ns.sizeWithAttributes_(attrs)
    ns.drawAtPoint_withAttributes_((cx - w / 2, cy - h / 2), attrs)


def save():
    NSGraphicsContext.saveGraphicsState()


def restore():
    NSGraphicsContext.restoreGraphicsState()


def base_shape():
    return rrect(X0, X0, X1 - X0, X1 - X0, RADIUS)


def modern_half():
    """Трикутник зверху зліва: від лівого нижнього до правого верхнього кута."""
    p = NSBezierPath.bezierPath()
    p.moveToPoint_(NSMakePoint(X0 - 50, X0 - 50))
    p.lineToPoint_(NSMakePoint(X1 + 50, X1 + 50))
    p.lineToPoint_(NSMakePoint(X0 - 50, X1 + 50))
    p.closePath()
    return p


# ── стара половина: касета в стилі iOS 6 ───────────────────────────────────
def linen_background():
    base = base_shape()
    grad(base, rgb(74, 80, 94), rgb(28, 30, 36))
    rnd = random.Random(7)  # тонка текстура тканини
    for _ in range(9000):
        x, y = rnd.uniform(X0, X1), rnd.uniform(X0, X1)
        (rgb(255, 255, 255, 0.035) if rnd.random() < 0.5 else rgb(0, 0, 0, 0.06)).setFill()
        NSBezierPath.fillRect_(NSMakeRect(x, y, rnd.choice((1, 2)), 1))
    for y in range(X0, X1, 6):
        rgb(255, 255, 255, 0.018).setFill()
        NSBezierPath.fillRect_(NSMakeRect(X0, y, X1 - X0, 2))


def screw(cx, cy):
    save()
    shadow(0, -2, 3, rgb(0, 0, 0, 0.6))
    grad(oval(cx, cy, 14), rgb(230, 230, 235), rgb(120, 120, 128))
    restore()
    rgb(70, 70, 75).setStroke()
    for a in (45, 135):
        t = math.radians(a)
        p = NSBezierPath.bezierPath()
        p.moveToPoint_(NSMakePoint(cx - 9 * math.cos(t), cy - 9 * math.sin(t)))
        p.lineToPoint_(NSMakePoint(cx + 9 * math.cos(t), cy + 9 * math.sin(t)))
        p.setLineWidth_(3)
        p.stroke()


def reel(cx, cy, tape_r):
    grad(oval(cx, cy, tape_r), rgb(92, 60, 40), rgb(58, 36, 24))
    rgb(0, 0, 0, 0.25).setStroke()
    for r in range(28, int(tape_r), 6):
        ring = oval(cx, cy, r)
        ring.setLineWidth_(1)
        ring.stroke()
    grad(oval(cx, cy, 28), rgb(250, 250, 250), rgb(190, 190, 195))
    rgb(60, 60, 60).setFill()
    oval(cx, cy, 14).fill()
    rgb(250, 250, 250).setFill()
    for i in range(6):
        t = math.radians(i * 60)
        NSBezierPath.fillRect_(NSMakeRect(cx + 11 * math.cos(t) - 3, cy + 11 * math.sin(t) - 3, 6, 6))


def cassette():
    x, y, w, h = 230, 170, 600, 390
    body = rrect(x, y, w, h, 34)
    save()
    shadow(0, -16, 26, rgb(0, 0, 0, 0.7))
    rgb(30, 30, 30).setFill()
    body.fill()
    restore()
    grad(body, rgb(70, 70, 74), rgb(24, 24, 26))
    rgb(255, 255, 255, 0.22).setStroke()
    b2 = rrect(x + 3, y + 3, w - 6, h - 6, 31)
    b2.setLineWidth_(3)
    b2.stroke()

    # паперова наклейка з ретро-смугами
    lx, ly, lw, lh = x + 34, y + 120, w - 68, h - 150
    label = rrect(lx, ly, lw, lh, 14)
    save()
    shadow(0, -2, 4, rgb(0, 0, 0, 0.5))
    grad(label, rgb(250, 240, 214), rgb(228, 212, 176))
    restore()
    save()
    label.addClip()
    for i, c in enumerate((rgb(232, 96, 60), rgb(244, 160, 60), rgb(214, 51, 108))):
        c.setFill()
        NSBezierPath.fillRect_(NSMakeRect(lx, ly + 58 + i * 20, lw, 14))
    restore()
    text("TapeSync", "Marker Felt Wide", 42, rgb(40, 40, 60), lx + lw / 2 + 112, ly + lh - 40)

    # віконце зі стрічкою
    wx, wy, ww, wh = x + 150, ly + 62, w - 300, 96
    win = rrect(wx, wy, ww, wh, 48)
    save()
    shadow(0, 2, 4, rgb(255, 255, 255, 0.5))
    rgb(20, 20, 22).setFill()
    win.fill()
    restore()
    save()
    win.addClip()
    reel(wx + 48, wy + wh / 2, 64)
    reel(wx + ww - 48, wy + wh / 2, 44)
    grad(rrect(wx, wy + wh / 2, ww, wh / 2, 0), rgb(255, 255, 255, 0.28), rgb(255, 255, 255, 0.02))
    restore()

    # нижня трапеція з отворами
    tz = NSBezierPath.bezierPath()
    tz.moveToPoint_(NSMakePoint(x + 110, y))
    tz.lineToPoint_(NSMakePoint(x + 140, y + 92))
    tz.lineToPoint_(NSMakePoint(x + w - 140, y + 92))
    tz.lineToPoint_(NSMakePoint(x + w - 110, y))
    tz.closePath()
    grad(tz, rgb(56, 56, 60), rgb(34, 34, 36))
    rgb(255, 255, 255, 0.15).setStroke()
    tz.setLineWidth_(2)
    tz.stroke()
    for hx in (x + 200, x + w - 200):
        rgb(10, 10, 10).setFill()
        oval(hx, y + 46, 16).fill()
    for hx in (x + 268, x + w - 268):
        rgb(10, 10, 10).setFill()
        rrect(hx - 14, y + 30, 28, 30, 6).fill()
    for sx, sy in ((x + 26, y + 26), (x + w - 26, y + 26), (x + 26, y + h - 26), (x + w - 26, y + h - 26),
                   (x + w / 2, y + 22)):
        screw(sx, sy)


def gloss():
    """Фірмовий глянець iOS 6 у верхній частині іконки."""
    g = NSBezierPath.bezierPath()
    g.moveToPoint_(NSMakePoint(X0, X1))
    g.lineToPoint_(NSMakePoint(X0, 640))
    g.curveToPoint_controlPoint1_controlPoint2_(NSMakePoint(X1, 640), NSMakePoint(330, 560), NSMakePoint(694, 560))
    g.lineToPoint_(NSMakePoint(X1, X1))
    g.closePath()
    grad(g, rgb(255, 255, 255, 0.26), rgb(255, 255, 255, 0.0))


def old_icon():
    linen_background()
    save()  # касета більша й зсунута вправо-вниз: видно бобіни, наклейку й гвинтики
    t = NSAffineTransform.transform()
    t.translateXBy_yBy_(640, 395)
    t.scaleBy_(1.22)
    t.translateXBy_yBy_(-530, -365)
    t.concat()
    cassette()
    restore()
    gloss()


# ── сучасна половина: пласка, яскрава, з нотою ─────────────────────────────
def note_glyph(cx, cy, s):
    """Подвійна нота ♫ (власне креслення): нахилені головки, штилі, скісне ребро."""
    rgb(255, 255, 255).setFill()
    hw, hh = 0.38 * s, 0.27 * s          # головка
    gap, rise = 0.58 * s, 0.12 * s       # відстань між нотами, підйом другої
    stw, stem_h, beam_t = 0.075 * s, 0.80 * s, 0.15 * s
    heads = ((cx - gap / 2, cy - 0.34 * s), (cx + gap / 2, cy - 0.34 * s + rise))
    stems = []
    for hx, hy in heads:
        head = NSBezierPath.bezierPathWithOvalInRect_(NSMakeRect(-hw / 2, -hh / 2, hw, hh))
        t = NSAffineTransform.transform()
        t.translateXBy_yBy_(hx, hy)
        t.rotateByDegrees_(22)
        t.transformBezierPath_(head).fill()
        sx = hx + hw / 2 - stw - 0.01 * s  # штиль від правого краю головки
        NSBezierPath.fillRect_(NSMakeRect(sx, hy, stw, stem_h))
        stems.append((sx, hy + stem_h))
    (x1, top1), (x2, top2) = stems
    beam = NSBezierPath.bezierPath()
    beam.moveToPoint_(NSMakePoint(x1, top1 - beam_t))
    beam.lineToPoint_(NSMakePoint(x1, top1))
    beam.lineToPoint_(NSMakePoint(x2 + stw, top2))
    beam.lineToPoint_(NSMakePoint(x2 + stw, top2 - beam_t))
    beam.closePath()
    beam.fill()


def modern_icon():
    base = base_shape()
    grad(base, rgb(255, 94, 120), rgb(222, 24, 74), -60)  # рожево-червоний, як у сучасних іконок
    # м'яке світіння у верхньому куті
    grad(oval(250, 800, 420), rgb(255, 255, 255, 0.18), rgb(255, 255, 255, 0.0), -45)
    save()
    shadow(0, -6, 18, rgb(120, 0, 30, 0.35))
    note_glyph(318, 700, 265)
    restore()


# ── значок синхронізації ───────────────────────────────────────────────────
def arc_arrow(cx, cy, r, start, end, width, color):
    p = NSBezierPath.bezierPath()
    p.appendBezierPathWithArcWithCenter_radius_startAngle_endAngle_clockwise_((cx, cy), r, start, end, False)
    p.setLineWidth_(width)
    p.setLineCapStyle_(1)
    color.setStroke()
    color.setFill()
    p.stroke()
    a = math.radians(end)  # наконечник по дотичній
    tip = (cx + r * math.cos(a), cy + r * math.sin(a))
    d = (-math.sin(a), math.cos(a))  # напрям руху проти годинникової
    n = (math.cos(a), math.sin(a))
    L, W = width * 1.6, width * 1.35
    head = NSBezierPath.bezierPath()
    head.moveToPoint_(NSMakePoint(tip[0] + d[0] * L, tip[1] + d[1] * L))
    head.lineToPoint_(NSMakePoint(tip[0] + n[0] * W, tip[1] + n[1] * W))
    head.lineToPoint_(NSMakePoint(tip[0] - n[0] * W, tip[1] - n[1] * W))
    head.closePath()
    head.fill()


def sync_badge(cx=512, cy=512, r=118):
    save()
    shadow(0, -10, 22, rgb(0, 0, 0, 0.55))
    rgb(240, 240, 244).setFill()
    oval(cx, cy, r).fill()
    restore()
    grad(oval(cx, cy, r), rgb(255, 255, 255), rgb(205, 208, 216))  # срібний обідок
    grad(oval(cx, cy, r - 12), rgb(250, 250, 252), rgb(226, 228, 234))
    rgb(0, 0, 0, 0.12).setStroke()
    ring = oval(cx, cy, r - 12)
    ring.setLineWidth_(2)
    ring.stroke()
    pink = rgb(222, 34, 84)
    arc_arrow(cx, cy, r * 0.55, 200, 330, 20, pink)
    arc_arrow(cx, cy, r * 0.55, 20, 150, 20, pink)
    # глянець iOS 6 на значку
    save()
    oval(cx, cy, r - 12).addClip()
    grad(NSBezierPath.bezierPathWithRect_(NSMakeRect(cx - r, cy, 2 * r, r)),
         rgb(255, 255, 255, 0.55), rgb(255, 255, 255, 0.05))
    restore()


def render(size, out):
    global K
    K = size / S
    rep = NSBitmapImageRep.alloc().initWithBitmapDataPlanes_pixelsWide_pixelsHigh_bitsPerSample_samplesPerPixel_hasAlpha_isPlanar_colorSpaceName_bytesPerRow_bitsPerPixel_(
        None, size, size, 8, 4, True, False, "NSCalibratedRGBColorSpace", 0, 0)
    save()
    ctx = NSGraphicsContext.graphicsContextWithBitmapImageRep_(rep)
    NSGraphicsContext.setCurrentContext_(ctx)
    ctx.setCompositingOperation_(NSCompositingOperationSourceOver)
    ctx.setImageInterpolation_(3)
    t = NSAffineTransform.transform()
    t.scaleBy_(size / S)
    t.concat()

    base = base_shape()
    save()  # тінь усієї іконки
    shadow(0, -14, 30, rgb(0, 0, 0, 0.5))
    rgb(40, 44, 52).setFill()
    base.fill()
    restore()

    save()
    base.addClip()
    old_icon()
    # сучасна половина лежить зверху: тінь уздовж шва показує, що вона накриває касету
    save()
    shadow(10, -10, 24, rgb(0, 0, 0, 0.6))
    rgb(222, 24, 74).setFill()
    modern_half().fill()
    restore()
    save()
    modern_half().addClip()
    modern_icon()
    restore()
    # тонкий світлий край шва
    seam = NSBezierPath.bezierPath()
    seam.moveToPoint_(NSMakePoint(X0 - 50, X0 - 50))
    seam.lineToPoint_(NSMakePoint(X1 + 50, X1 + 50))
    seam.setLineWidth_(3)
    rgb(255, 255, 255, 0.35).setStroke()
    seam.stroke()
    restore()

    sync_badge()
    restore()
    rep.representationUsingType_properties_(NSPNGFileType, {}).writeToFile_atomically_(out, True)


if __name__ == "__main__":
    render(int(sys.argv[1]), sys.argv[2])
