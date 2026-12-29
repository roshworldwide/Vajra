// Draws the app icon: one light travelling along a wire in a dark room. Original artwork, no outside assets.
// Usage: swift Tools/icon.swift <folder.iconset>
import AppKit

func draw(_ px: Int) -> Data {
    let n = CGFloat(px), k = n / 1024
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: px, pixelsHigh: px, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
    NSGraphicsContext.saveGraphicsState(); NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
    let c = NSGraphicsContext.current!.cgContext, space = CGColorSpace(name: CGColorSpace.sRGB)!
    func rgb(_ v: UInt32, _ a: CGFloat = 1) -> CGColor { CGColor(srgbRed: CGFloat(v >> 16 & 255) / 255, green: CGFloat(v >> 8 & 255) / 255, blue: CGFloat(v & 255) / 255, alpha: a) }
    let box = CGRect(x: 100 * k, y: 100 * k, width: 824 * k, height: 824 * k), shape = CGPath(roundedRect: box, cornerWidth: 186 * k, cornerHeight: 186 * k, transform: nil)
    c.saveGState(); c.setShadow(offset: CGSize(width: 0, height: -10 * k), blur: 24 * k, color: rgb(0, 0.35)); c.addPath(shape); c.setFillColor(rgb(0x0A0A0C)); c.fillPath(); c.restoreGState()
    c.saveGState(); c.addPath(shape); c.clip()
    c.drawLinearGradient(CGGradient(colorsSpace: space, colors: [rgb(0x1E1E23), rgb(0x0A0A0C)] as CFArray, locations: [0, 1])!, start: CGPoint(x: 0, y: box.maxY), end: CGPoint(x: 0, y: box.minY), options: [])
    // The light and the room it fills.
    let p = CGPoint(x: 640 * k, y: 622 * k)
    c.drawRadialGradient(CGGradient(colorsSpace: space, colors: [rgb(0xFFB454, 0.40), rgb(0xE07A2A, 0.12), rgb(0xE07A2A, 0)] as CFArray, locations: [0, 0.42, 1])!, startCenter: p, startRadius: 0, endCenter: p, endRadius: 430 * k, options: [])
    // The wire: still, then one rise where the program runs, then still again.
    let w = CGMutablePath(); var first = true
    for i in 0...400 {
        let x = CGFloat(i) / 400, t = (x - 0.655) / 0.115, y = 0.395 + 0.25 * exp(-t * t) - 0.075 * exp(-pow((x - 0.43) / 0.07, 2))
        let q = CGPoint(x: (100 + 824 * x) * k, y: (100 + 824 * y) * k); if first { w.move(to: q); first = false } else { w.addLine(to: q) }
    }
    c.setLineCap(.round); c.setLineJoin(.round)
    for (width, alpha) in [(64.0, 0.10), (34.0, 0.20)] { c.saveGState(); c.setAlpha(alpha); c.beginTransparencyLayer(auxiliaryInfo: nil); c.addPath(w); c.setLineWidth(width * k); c.setStrokeColor(rgb(0xFFB454)); c.strokePath(); c.endTransparencyLayer(); c.restoreGState() }
    c.saveGState(); c.addPath(w); c.setLineWidth(max(17 * k, 1.1)); c.replacePathWithStrokedPath(); c.clip()
    c.drawLinearGradient(CGGradient(colorsSpace: space, colors: [rgb(0xFFB454, 0.25), rgb(0xFFB454), rgb(0xFFFFFF), rgb(0xFFD49A), rgb(0xFFB454, 0.25)] as CFArray, locations: [0, 0.42, 0.655, 0.8, 1])!, start: CGPoint(x: box.minX, y: 0), end: CGPoint(x: box.maxX, y: 0), options: []); c.restoreGState()
    c.setShadow(offset: .zero, blur: 46 * k, color: rgb(0xFFE0B0, 0.95)); c.setFillColor(rgb(0xFFFFFF)); let r = max(33 * k, 1.4); c.fillEllipse(in: CGRect(x: p.x - r, y: p.y + 8 * k - r, width: 2 * r, height: 2 * r)); c.restoreGState()
    c.addPath(CGPath(roundedRect: box.insetBy(dx: 1.5 * k, dy: 1.5 * k), cornerWidth: 184 * k, cornerHeight: 184 * k, transform: nil)); c.setStrokeColor(rgb(0xFFFFFF, 0.11)); c.setLineWidth(3 * k); c.strokePath()
    NSGraphicsContext.restoreGraphicsState(); return rep.representation(using: .png, properties: [:])!
}
let out = URL(filePath: CommandLine.arguments[1]); try FileManager.default.createDirectory(at: out, withIntermediateDirectories: true)
for s in [16, 32, 128, 256, 512] { try draw(s).write(to: out.appending(path: "icon_\(s)x\(s).png")); try draw(s * 2).write(to: out.appending(path: "icon_\(s)x\(s)@2x.png")) }
