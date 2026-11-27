"""Малює іконку TapeDeck у стилі iOS 6 (скевоморфізм): сучасна пласка іконка з нотою →
стара касета. Креслення в координатах 1024×1024, масштабується до будь-якого розміру.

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


def grad(path, top, bottom, angle=-90):
    NSGradient.alloc().initWithStartingColor_endingColor_(top, bottom).drawInBezierPath_angle_(path, angle)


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


# ── фон: темний «лінен» з текстурою, як у iOS 6 ─────────────────────────────
def background():
    base = rrect(100, 100, 824, 824, 185)
    save()
    shadow(0, -14, 30, rgb(0, 0, 0, 0.55))
    rgb(40, 44, 52).setFill()
    base.fill()
    restore()
    save()
    base.addClip()
    grad(base, rgb(74, 80, 94), rgb(28, 30, 36))
    rnd = random.Random(7)  # тонка текстура тканини
    for _ in range(9000):
        x, y = rnd.uniform(100, 924), rnd.uniform(100, 924)
        (rgb(255, 255, 255, 0.035) if rnd.random() < 0.5 else rgb(0, 0, 0, 0.06)).setFill()
        NSBezierPath.fillRect_(NSMakeRect(x, y, rnd.choice((1, 2)), 1))
    for y in range(100, 924, 6):  # горизонтальне плетіння
        rgb(255, 255, 255, 0.018).setFill()
        NSBezierPath.fillRect_(NSMakeRect(100, y, 824, 2))
    restore()
    # внутрішня фаска
    rgb(255, 255, 255, 0.18).setStroke()
    edge = rrect(103, 103, 818, 818, 182)
    edge.setLineWidth_(4)
    edge.stroke()


# ── сучасна іконка: пласка, рожева, нота ────────────────────────────────────
def modern_tile():
    x, y, w = 160, 600, 250
    tile = rrect(x, y, w, w, 56)
    save()
    shadow(0, -8, 18, rgb(0, 0, 0, 0.5))
    rgb(214, 51, 108).setFill()
    tile.fill()
    restore()
    text("♫", "Helvetica Neue", 170, rgb(255, 255, 255), x + w / 2 + 4, y + w / 2 + 6)


# ── стрілка: глянцева, вигнута від сучасної іконки до касети ───────────────
def arrow():
    p = NSBezierPath.bezierPath()
    p.moveToPoint_(NSMakePoint(425, 715))
    p.curveToPoint_controlPoint1_controlPoint2_(NSMakePoint(705, 610), NSMakePoint(560, 760), NSMakePoint(690, 720))
    p.setLineWidth_(34)
    p.setLineCapStyle_(1)
    head = NSBezierPath.bezierPath()
    tip, ang = NSMakePoint(716, 540), math.radians(-80)
    for i, (a, r) in enumerate(((0, 0), (150, 80), (-150, 80))):
        t = ang + math.radians(a)
        pt = NSMakePoint(tip.x + r * math.cos(t), tip.y + r * math.sin(t))
        head.moveToPoint_(pt) if i == 0 else head.lineToPoint_(pt)
    head.closePath()
    # тінь
    save()
    shadow(0, -8, 14, rgb(0, 0, 0, 0.65))
    rgb(255, 255, 255).setStroke()
    p.stroke()
    rgb(255, 255, 255).setFill()
    head.fill()
    restore()
    # об'єм: зверху світліше, знизу сріблясте
    outline = p.copy()
    outline.setLineWidth_(34)
    save()
    shape = NSBezierPath.bezierPath()
    shape.appendBezierPath_(head)
    shape.addClip()
    grad(NSBezierPath.bezierPathWithRect_(NSMakeRect(600, 500, 220, 140)), rgb(255, 255, 255), rgb(200, 206, 216))
    restore()
    rgb(255, 255, 255, 0.9).setStroke()
    hl = p.copy()
    hl.setLineWidth_(10)
    t = NSAffineTransform.transform()
    t.translateXBy_yBy_(0, 7)
    t.transformBezierPath_(hl).stroke()


# ── касета ─────────────────────────────────────────────────────────────────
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
    # намотана стрічка
    grad(oval(cx, cy, tape_r), rgb(92, 60, 40), rgb(58, 36, 24))
    rgb(0, 0, 0, 0.25).setStroke()
    for r in range(28, int(tape_r), 6):
        ring = oval(cx, cy, r)
        ring.setLineWidth_(1)
        ring.stroke()
    # біла бобіна з зубцями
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
    # фаска корпусу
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
    text("TapeDeck", "Marker Felt Wide", 54, rgb(40, 40, 60), lx + lw / 2, ly + lh - 42)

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
    # скло з відблиском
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


# ── фірмовий глянець iOS 6 ─────────────────────────────────────────────────
def gloss():
    base = rrect(100, 100, 824, 824, 185)
    save()
    base.addClip()
    g = NSBezierPath.bezierPath()
    g.moveToPoint_(NSMakePoint(100, 924))
    g.lineToPoint_(NSMakePoint(100, 640))
    g.curveToPoint_controlPoint1_controlPoint2_(NSMakePoint(924, 640), NSMakePoint(330, 560), NSMakePoint(694, 560))
    g.lineToPoint_(NSMakePoint(924, 924))
    g.closePath()
    grad(g, rgb(255, 255, 255, 0.26), rgb(255, 255, 255, 0.0))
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
    background()
    cassette()
    modern_tile()
    arrow()
    gloss()
    restore()
    rep.representationUsingType_properties_(NSPNGFileType, {}).writeToFile_atomically_(out, True)


if __name__ == "__main__":
    render(int(sys.argv[1]), sys.argv[2])
