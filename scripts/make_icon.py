"""Малює іконку застосунку (🎵 на рожевому фоні) у PNG заданого розміру.

Використання: python make_icon.py <розмір> <вихідний.png>
"""
import sys

from AppKit import (NSBezierPath, NSBitmapImageRep, NSColor, NSFont, NSFontAttributeName,
                    NSGraphicsContext, NSMakeRect, NSPNGFileType, NSString)

size, out = int(sys.argv[1]), sys.argv[2]
rep = NSBitmapImageRep.alloc().initWithBitmapDataPlanes_pixelsWide_pixelsHigh_bitsPerSample_samplesPerPixel_hasAlpha_isPlanar_colorSpaceName_bytesPerRow_bitsPerPixel_(
    None, size, size, 8, 4, True, False, "NSCalibratedRGBColorSpace", 0, 0)
NSGraphicsContext.saveGraphicsState()
NSGraphicsContext.setCurrentContext_(NSGraphicsContext.graphicsContextWithBitmapImageRep_(rep))

pad = size * 0.1  # відступ, як у стандартних іконок macOS
rect = NSMakeRect(pad, pad, size - 2 * pad, size - 2 * pad)
NSColor.colorWithCalibratedRed_green_blue_alpha_(0.84, 0.2, 0.42, 1).setFill()  # #d6336c
NSBezierPath.bezierPathWithRoundedRect_xRadius_yRadius_(rect, size * 0.18, size * 0.18).fill()

note = NSString.stringWithString_("🎵")
attrs = {NSFontAttributeName: NSFont.systemFontOfSize_(size * 0.5)}
w, h = note.sizeWithAttributes_(attrs)
note.drawAtPoint_withAttributes_(((size - w) / 2, (size - h) / 2), attrs)

NSGraphicsContext.restoreGraphicsState()
rep.representationUsingType_properties_(NSPNGFileType, {}).writeToFile_atomically_(out, True)
