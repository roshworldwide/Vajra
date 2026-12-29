import MasteryCore
import MetalKit
import SwiftUI

/// Every lesson and lab as one star in a galaxy with two arms: competitive programming and engineering.
/// A star is only as bright as the evidence behind it. Nothing here is decoration standing in for progress.
struct Star: Identifiable, Equatable {
    enum Kind { case lesson, lab }
    let id: String, title: String, group: String, kind: Kind
    var p: SIMD3<Float>
    var status = SkillStatus.new, next = false
}
enum SkyMap {
    static func place(arm: Int, t: Float, jitter j: SIMD3<Float>) -> SIMD3<Float> {
        let r = 0.10 + 0.92 * pow(t, 0.86), a = Float(arm) * .pi + 0.35 + t * 4.7
        let w = 0.035 + 0.05 * t
        return SIMD3(cos(a) * r + j.x * w, j.y * 0.045, sin(a) * r + j.z * w)
    }
    static func stars(_ c: ContentIndex, app: AppModel?) -> [Star] {
        var g = SplitMix(41), out: [Star] = []
        func j() -> SIMD3<Float> { SIMD3(.random(in: -1...1, using: &g), .random(in: -1...1, using: &g), .random(in: -1...1, using: &g)) }
        let bands = Band.all.map(\.id), strands = Band.strands.map(\.id), done = Set(app?.attempts.filter { $0.outcome == .passed && $0.independent }.map(\.item) ?? [])
        let next = app?.nextLesson
        for (b, id) in bands.enumerated() { for k in 0..<8 { let q = j(); let ls = c.lessons.filter { $0.group == id }; guard k < ls.count else { continue }; let l = ls[k]
            var s = Star(id: l.id, title: l.title, group: id, kind: .lesson, p: place(arm: 0, t: (Float(b) + (Float(k) + 0.5) / 9) / 14, jitter: q)); s.status = app?.skills[l.skill]?.status ?? .new; s.next = l.id == next; out.append(s) } }
        for (b, id) in strands.enumerated() {
            let ls = c.lessons.filter { $0.group == id }, xs = c.labs.filter { $0.group == id }
            for k in 0..<10 { let q = j(); let t = (Float(b) + (Float(k) + 0.5) / 11) / 12, p = place(arm: 1, t: t, jitter: q)
                if k < 4 { guard k < ls.count else { continue }; var s = Star(id: ls[k].id, title: ls[k].title, group: id, kind: .lesson, p: p); s.status = app?.skills[ls[k].skill]?.status ?? .new; out.append(s) }
                else { guard k - 4 < xs.count else { continue }; let x = xs[k - 4]; var s = Star(id: x.id, title: x.sealed && !done.contains(x.id) ? "Unseen lab" : x.title, group: id, kind: .lab, p: p); s.status = done.contains(x.id) ? .independent : app?.attempts.contains { $0.item == x.id } == true ? .learning : .new; out.append(s) } }
        }
        return out
    }
    static func center(_ group: String) -> SIMD3<Float>? {
        if let b = Band.all.firstIndex(where: { $0.id == group }) { return place(arm: 0, t: (Float(b) + 0.5) / 14, jitter: .zero) }
        if let b = Band.strands.firstIndex(where: { $0.id == group }) { return place(arm: 1, t: (Float(b) + 0.5) / 12, jitter: .zero) }
        return nil
    }
}

@Observable final class SkyState {
    var hover: (star: Star, at: CGPoint)?
    @ObservationIgnored weak var view: SkyMTKView?
}
struct SkyView: NSViewRepresentable {
    let stars: [Star]; let state: SkyState
    var center = CGPoint(x: 0.5, y: 0.5), scale: CGFloat = 0.52, labels = false, tilt: Float = 0.92, focus: String?
    var onPick: (Star) -> Void = { _ in }
    func makeNSView(context: Context) -> SkyMTKView { let v = SkyMTKView(); state.view = v; push(v); return v }
    func updateNSView(_ v: SkyMTKView, context: Context) { push(v) }
    private func push(_ v: SkyMTKView) { v.state = state; v.onPick = onPick; v.set(stars, center: center, scale: scale, labels: labels, tilt: tilt, focus: focus) }
}

final class SkyMTKView: MTKView, MTKViewDelegate, Snapshotting {
    private struct P { var pos: SIMD2<Float>, size: Float, ring: Float, color: SIMD4<Float> }
    private struct U { var size: SIMD2<Float>, dark: Float, pad: Float = 0 }
    private struct V { var pos: SIMD2<Float>, pad: SIMD2<Float> = .zero, color: SIMD4<Float> }
    var state: SkyState?, onPick: (Star) -> Void = { _ in }
    private var stars: [Star] = [], dust: [(SIMD3<Float>, Float)] = [], queue: MTLCommandQueue?, dots: MTLRenderPipelineState?, lines: MTLRenderPipelineState?
    private var center = CGPoint(x: 0.5, y: 0.5), scale: CGFloat = 0.5, tilt: Float = 0.92, labels = false, focus: String?
    private var turn = SIMD2<Float>(0, 0), goal = SIMD2<Float>(0, 0), born = CACurrentMediaTime(), glow: Float = 0
    private var names: [String: CATextLayer] = [:]
    private static let source = """
    #include <metal_stdlib>
    using namespace metal;
    struct P { float2 pos; float size; float ring; float4 color; };
    struct U { float2 size; float dark; float pad; };
    struct O { float4 pos [[position]]; float2 uv; float4 color; float ring; float px; };
    vertex O dv(uint v [[vertex_id]], uint i [[instance_id]], constant P* p [[buffer(0)]], constant U& u [[buffer(1)]]) {
        float2 c = float2(v & 1, v >> 1) * 2 - 1; O o; float2 q = p[i].pos + c * p[i].size;
        o.pos = float4(q.x / u.size.x * 2 - 1, 1 - q.y / u.size.y * 2, 0, 1); o.uv = c; o.color = p[i].color; o.ring = p[i].ring; o.px = p[i].size; return o;
    }
    fragment float4 df(O o [[stage_in]], constant U& u [[buffer(1)]]) {
        float d = length(o.uv); if (d > 1) discard_fragment();
        float core = smoothstep(0.17, 0.09, d), halo = pow(max(0.0, 1 - d), 3.2) * 0.55;
        float ring = o.ring * smoothstep(1.6 / o.px, 0.0, abs(d - 0.52)) * 0.9;
        float a = clamp((core + halo + ring) * o.color.a, 0.0, 1.0);
        return float4(o.color.rgb * a, u.dark > 0.5 ? a * 0.55 : a);
    }
    struct L { float2 pos; float2 pad; float4 color; };
    struct M { float4 pos [[position]]; float4 color; };
    vertex M lv(uint v [[vertex_id]], constant L* l [[buffer(0)]], constant U& u [[buffer(1)]]) { M o; o.pos = float4(l[v].pos.x / u.size.x * 2 - 1, 1 - l[v].pos.y / u.size.y * 2, 0, 1); o.color = l[v].color; return o; }
    fragment float4 lf(M m [[stage_in]]) { return float4(m.color.rgb * m.color.a, m.color.a); }
    """
    init() {
        super.init(frame: .zero, device: MTLCreateSystemDefaultDevice())
        delegate = self; isPaused = true; enableSetNeedsDisplay = true; preferredFramesPerSecond = 60; layer?.isOpaque = false; clearColor = MTLClearColor(red: 0, green: 0, blue: 0, alpha: 0); colorPixelFormat = .bgra8Unorm
        guard let device, let lib = try? device.makeLibrary(source: Self.source, options: nil) else { return }
        queue = device.makeCommandQueue()
        func pipe(_ v: String, _ f: String) -> MTLRenderPipelineState? { let d = MTLRenderPipelineDescriptor(); d.vertexFunction = lib.makeFunction(name: v); d.fragmentFunction = lib.makeFunction(name: f); let c = d.colorAttachments[0]!; c.pixelFormat = colorPixelFormat; c.isBlendingEnabled = true; c.sourceRGBBlendFactor = .one; c.destinationRGBBlendFactor = .oneMinusSourceAlpha; c.sourceAlphaBlendFactor = .one; c.destinationAlphaBlendFactor = .oneMinusSourceAlpha; return try? device.makeRenderPipelineState(descriptor: d) }
        dots = pipe("dv", "df"); lines = pipe("lv", "lf")
        var g = SplitMix(7); func n() -> Float { (Float.random(in: -1...1, using: &g) + .random(in: -1...1, using: &g) + .random(in: -1...1, using: &g)) }
        for _ in 0..<2600 { let t = pow(Float.random(in: 0...1, using: &g), 0.8); dust.append((SkyMap.place(arm: Int.random(in: 0...1, using: &g), t: t, jitter: SIMD3(n() * 1.7, n() * 0.9, n() * 1.7)), .random(in: 0.05...0.30, using: &g))) }
        for _ in 0..<500 { let r = abs(n()) * 0.09, a = Float.random(in: 0...(2 * .pi), using: &g); dust.append((SIMD3(cos(a) * r, n() * 0.03, sin(a) * r), .random(in: 0.1...0.4, using: &g))) }
        setAccessibilityElement(true); setAccessibilityRole(.image)
    }
    required init(coder: NSCoder) { fatalError() }
    override var isOpaque: Bool { false }
    override var isFlipped: Bool { true }
    override func viewDidChangeEffectiveAppearance() { needsDisplay = true }
    override func viewDidMoveToWindow() { born = CACurrentMediaTime(); wake() }
    private func wake() { if !Still.on && !AppModel.shared.settings.lowPower { isPaused = false; enableSetNeedsDisplay = false } else { needsDisplay = true } }

    func set(_ s: [Star], center c: CGPoint, scale z: CGFloat, labels l: Bool, tilt t: Float, focus f: String?) {
        let changed = s != stars || c != center || z != scale || f != focus || l != labels; stars = s; center = c; scale = z; labels = l; tilt = t; focus = f
        let lit = s.filter { $0.status != .new }.count; setAccessibilityLabel("Map of \(s.count) lessons and labs. \(lit) have evidence so far.")
        if changed { wake() }
    }
    private func project(_ p: SIMD3<Float>, _ size: SIMD2<Float>) -> (SIMD2<Float>, Float) {
        let a = -0.35 + turn.x, x = p.x * cos(a) - p.z * sin(a), z = p.x * sin(a) + p.z * cos(a), k = tilt + turn.y
        let y = p.y * sin(k) * 1 - z * cos(k) * 1, d = z * sin(k) + p.y * cos(k), s = 2.7 / (2.7 + d), u = Float(scale) * min(size.x, size.y * 1.5)
        return (SIMD2(Float(center.x) * size.x + x * s * u, Float(center.y) * size.y - y * s * u), s)
    }
    private func color(_ s: Star, dark: Bool) -> (SIMD4<Float>, Float) {
        func c(_ n: NSColor, _ a: Float) -> SIMD4<Float> { var q = SIMD4<Float>(1, 1, 1, a); effectiveAppearance.performAsCurrentDrawingAppearance { if let k = n.usingColorSpace(.sRGB) { q = SIMD4(Float(k.redComponent), Float(k.greenComponent), Float(k.blueComponent), a) } }; return q }
        switch s.status {
        case .new: return (c(Ink.nsText, dark ? 0.62 : 0.55), s.kind == .lab ? 9 : 11)
        case .learning: return (c(Ink.nsIce, 0.75), 11)
        case .assisted: return (c(Ink.nsRose, 0.85), 12)
        case .independent: return (c(Ink.nsIon, 0.95), 15)
        case .retained: return (c(dark ? Ink.hex(0xFFFFFF) : Ink.nsIon, 1), 21)
        case .needsReview: return (c(Ink.nsWarn, 0.95), 14)
        }
    }
    private func encode(_ e: MTLRenderCommandEncoder, _ size: SIMD2<Float>, _ px: Float, now: Double, final: Bool) {
        let dark = effectiveAppearance.bestMatch(from: [.aqua, .darkAqua]) == .darkAqua, t = final ? 10 : Float(now - born)
        var u = U(size: size, dark: dark ? 1 : 0), out: [P] = []; out.reserveCapacity(dust.count + stars.count)
        let grey: SIMD3<Float> = dark ? SIMD3(0.80, 0.79, 0.78) : SIMD3(0.42, 0.40, 0.38)
        // Warm where the path begins, then plain dust: the one bright star is the next thing to do.
        func tint(_ r: Float) -> SIMD3<Float> { guard dark else { return grey }; let a = SIMD3<Float>(1, 0.82, 0.56), b = SIMD3<Float>(0.82, 0.79, 0.76), c = SIMD3<Float>(0.56, 0.56, 0.60), x = min(1, r); return x < 0.5 ? a + (b - a) * (x * 2) : b + (c - b) * (x * 2 - 1) }
        for (p, a) in dust { let r = sqrt(p.x * p.x + p.z * p.z), k = min(1, max(0, t * 1.6 - r * 1.4)); let (q, s) = project(p, size); out.append(P(pos: q, size: 4.4 * s * px, ring: 0, color: SIMD4(tint(r), a * k * (dark ? 1.0 : 0.6)))) }
        var seg: [V] = [], last: Star?
        for s in stars {
            let r = sqrt(s.p.x * s.p.x + s.p.z * s.p.z), k = min(1, max(0, t * 1.5 - r * 1.3)), (q, z) = project(s.p, size)
            var (c, w) = color(s, dark: dark); let dim: Float = focus == nil || focus == s.group ? 1 : 0.3; c.w *= k * dim
            if s.next { c = SIMD4(dark ? SIMD3(1, 0.71, 0.33) : SIMD3(0.61, 0.33, 0.04), k); w = 26 }
            if state?.hover?.star.id == s.id { w *= 1.35; c.w = 1 }
            out.append(P(pos: q, size: w * z * px, ring: s.next ? 1 : 0, color: c))
            if let l = last, l.group == s.group, s.kind == l.kind { let (o, _) = project(l.p, size); let on = l.status != .new && s.status != .new; let la = (on ? 0.4 : dark ? 0.17 : 0.2) * k * dim; let lc = on ? SIMD3<Float>(c.x, c.y, c.z) : grey; seg.append(V(pos: o, color: SIMD4(lc, la))); seg.append(V(pos: q, color: SIMD4(lc, la))) }
            last = s
        }
        if let lines, !seg.isEmpty, let b = device?.makeBuffer(bytes: seg, length: MemoryLayout<V>.stride * seg.count) { e.setRenderPipelineState(lines); e.setVertexBuffer(b, offset: 0, index: 0); e.setVertexBytes(&u, length: MemoryLayout<U>.stride, index: 1); e.drawPrimitives(type: .line, vertexStart: 0, vertexCount: seg.count) }
        if let dots, !out.isEmpty, let b = device?.makeBuffer(bytes: out, length: MemoryLayout<P>.stride * out.count) { e.setRenderPipelineState(dots); e.setVertexBuffer(b, offset: 0, index: 0); e.setVertexBytes(&u, length: MemoryLayout<U>.stride, index: 1); e.setFragmentBytes(&u, length: MemoryLayout<U>.stride, index: 1); e.drawPrimitives(type: .triangleStrip, vertexStart: 0, vertexCount: 4, instanceCount: out.count) }
    }
    func mtkView(_ v: MTKView, drawableSizeWillChange s: CGSize) { needsDisplay = true }
    func draw(in v: MTKView) {
        let now = CACurrentMediaTime(); turn += (goal - turn) * 0.07
        guard let r = currentRenderPassDescriptor, let dr = currentDrawable, let b = queue?.makeCommandBuffer(), let e = b.makeRenderCommandEncoder(descriptor: r) else { return }
        let still = Still.on, px = Float(window?.backingScaleFactor ?? 2)
        encode(e, SIMD2(Float(drawableSize.width), Float(drawableSize.height)), px, now: now, final: still); e.endEncoding(); b.present(dr); b.commit()
        placeLabels(px)
        let d = goal - turn; if (now - born > 2.2 && abs(d.x) + abs(d.y) < 0.0006) || still || window?.occlusionState.contains(.visible) != true { isPaused = true; enableSetNeedsDisplay = true }
    }
    private func placeLabels(_ px: Float) {
        guard labels else { names.values.forEach { $0.removeFromSuperlayer() }; names = [:]; return }
        CATransaction.begin(); CATransaction.setDisableActions(true)
        for b in Band.all + Band.strands { guard let p = SkyMap.center(b.id) else { continue }
            let l = names[b.id] ?? { let l = CATextLayer(); l.string = b.title; l.font = NSFont.systemFont(ofSize: 11, weight: .medium); l.fontSize = 11; l.contentsScale = CGFloat(px); l.alignmentMode = .center; layer?.addSublayer(l); names[b.id] = l; return l }()
            effectiveAppearance.performAsCurrentDrawingAppearance { l.foregroundColor = (focus == b.id ? Ink.nsText : Ink.nsSecond).cgColor }; l.opacity = focus == nil || focus == b.id ? 0.9 : 0.35
            let (q, _) = project(p * 1.0 + SIMD3(0, 0.10, 0), SIMD2(Float(bounds.width), Float(bounds.height))); l.frame = CGRect(x: CGFloat(q.x) - 70, y: (isFlipped ? CGFloat(q.y) : bounds.height - CGFloat(q.y)) - 20, width: 140, height: 15)
            let top = isFlipped ? l.frame.minY : bounds.height - l.frame.maxY; l.isHidden = top < 58 || top > bounds.height - 62 || l.frame.minX < 4 || l.frame.maxX > bounds.width - 4 }
        CATransaction.commit()
    }
    func snapshot(scale px: CGFloat) -> CGImage? { render(CGSize(width: bounds.width * px, height: bounds.height * px)) { e, z in encode(e, SIMD2(Float(z.width), Float(z.height)), Float(px), now: 0, final: true) } }

    // MARK: Pointer
    override func updateTrackingAreas() { trackingAreas.forEach(removeTrackingArea); addTrackingArea(NSTrackingArea(rect: bounds, options: [.mouseMoved, .mouseEnteredAndExited, .activeInKeyWindow], owner: self)) }
    private func star(at p: CGPoint) -> (Star, CGPoint)? {
        let z = SIMD2(Float(bounds.width), Float(bounds.height)); var best: (Star, CGPoint, CGFloat)?
        for s in stars { let (q, _) = project(s.p, z), c = CGPoint(x: CGFloat(q.x), y: CGFloat(q.y)), d = hypot(c.x - p.x, c.y - p.y); if d < 20, d < (best?.2 ?? 99) { best = (s, c, d) } }
        return best.map { ($0.0, $0.1) }
    }
    override func mouseMoved(with e: NSEvent) {
        let p = convert(e.locationInWindow, from: nil); goal = SIMD2(Float(p.x / max(1, bounds.width) - 0.5) * 0.22, Float(p.y / max(1, bounds.height) - 0.5) * 0.12); wake()
        let h = star(at: p); if h?.0.id != state?.hover?.star.id { state?.hover = h.map { ($0.0, $0.1) }; if h != nil { NSHapticFeedbackManager.defaultPerformer.perform(.alignment, performanceTime: .now) } }
    }
    override func mouseExited(with e: NSEvent) { state?.hover = nil; goal = .zero; wake() }
    override func mouseDown(with e: NSEvent) { if let s = star(at: convert(e.locationInWindow, from: nil)) { onPick(s.0) } else { super.mouseDown(with: e) } }
}

/// Metal views draw into an image when the screen itself cannot be captured.
protocol Snapshotting: MTKView { func snapshot(scale: CGFloat) -> CGImage? }
extension MTKView {
    func render(_ z: CGSize, _ body: (MTLRenderCommandEncoder, CGSize) -> Void) -> CGImage? {
        guard z.width >= 1, z.height >= 1, let device, let q = device.makeCommandQueue() else { return nil }
        let w = Int(z.width), h = Int(z.height), d = MTLTextureDescriptor.texture2DDescriptor(pixelFormat: .bgra8Unorm, width: w, height: h, mipmapped: false); d.usage = [.renderTarget, .shaderRead]; d.storageMode = .shared
        guard let t = device.makeTexture(descriptor: d), let b = q.makeCommandBuffer() else { return nil }
        let r = MTLRenderPassDescriptor(); r.colorAttachments[0].texture = t; r.colorAttachments[0].loadAction = .clear; r.colorAttachments[0].clearColor = MTLClearColor(red: 0, green: 0, blue: 0, alpha: 0); r.colorAttachments[0].storeAction = .store
        guard let e = b.makeRenderCommandEncoder(descriptor: r) else { return nil }; body(e, z); e.endEncoding(); b.commit(); b.waitUntilCompleted()
        var px = [UInt8](repeating: 0, count: w * h * 4); t.getBytes(&px, bytesPerRow: w * 4, from: MTLRegionMake2D(0, 0, w, h), mipmapLevel: 0)
        return px.withUnsafeMutableBytes { CGContext(data: $0.baseAddress, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4, space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.premultipliedFirst.rawValue | CGBitmapInfo.byteOrder32Little.rawValue)?.makeImage() }
    }
}
