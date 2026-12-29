import MetalKit
import SwiftUI

/// The live wire between code and result. It is drawn on the GPU and only while something is changing:
/// at rest it renders one frame and sleeps, so an idle window costs nothing.
@Observable final class WireState {
    enum Mode: Float { case rest = 0, typing = 1, building = 2, running = 3, pass = 4, fail = 5, waiting = 6 }
    private(set) var mode = Mode.rest
    @ObservationIgnored weak var view: WireMTKView?
    /// Vertical position (0 top … 1 bottom) the light gathers at: the caret, or the failing line.
    @ObservationIgnored var focus: Float = 0.5
    func set(_ m: Mode, at y: Float? = nil) { if let y { focus = min(1, max(0, y)) }; mode = m; view?.poke(m, focus) }
}

final class WireMTKView: MTKView, MTKViewDelegate, Snapshotting {
    private struct U { var size: SIMD2<Float>; var time: Float; var since: Float; var mode: Float; var focus: Float; var dark: Float; var still: Float }
    private var queue: MTLCommandQueue?, pipe: MTLRenderPipelineState?
    private var t0 = CACurrentMediaTime(), changed = CACurrentMediaTime(), mode = WireState.Mode.rest, focus: Float = 0.5, shown: Float = 0.5
    private static let source = """
    #include <metal_stdlib>
    using namespace metal;
    struct U { float2 size; float time; float since; float mode; float focus; float dark; float still; };
    vertex float4 v(uint i [[vertex_id]]) { float2 p = float2((i << 1) & 2, i & 2); return float4(p * 2 - 1, 0, 1); }
    // One filament: amber that runs a little hotter and a little cooler along its length.
    float3 film(float t) { float w = 0.5 + 0.5 * cos(6.2832 * t); return mix(float3(0.93, 0.52, 0.18), float3(1.0, 0.80, 0.50), w); }
    fragment float4 f(float4 p [[position]], constant U& u [[buffer(0)]]) {
        float y = p.y / u.size.y, x = (p.x / u.size.x - 0.5) * 2.0;
        float d = y - u.focus, s = u.since, amp = 0.0, glow = 0.0, core = 0.10;
        float3 c = film(y * 0.55 + u.time * 0.05);
        if (u.mode == 1.0) { float k = exp(-s * 3.2); amp = 0.34 * k * sin(d * 46.0 - s * 17.0) * exp(-abs(d) * 6.0); glow = k * exp(-d * d * 70.0); core = 0.12 + 0.5 * glow; }
        else if (u.mode == 2.0) { float b = fract(y * 1.4 - u.time * 0.9); glow = pow(b, 7.0); core = 0.16 + 0.84 * glow; amp = 0.07 * sin(y * 40.0 - u.time * 12.0) * glow; }
        else if (u.mode == 3.0) { float b = fract(y * 2.6 - u.time * 2.0); glow = 0.35 + 0.65 * pow(b, 4.0); core = 0.35 + 0.6 * glow; amp = 0.11 * sin(y * 30.0 + u.time * 9.0); }
        else if (u.mode == 4.0) { float k = exp(-s * 1.5); float w = smoothstep(0.0, 0.10, s * 1.9 - abs(d)); glow = k * w; core = 0.12 + 0.9 * glow; c = mix(c, float3(1.0, 0.86, 0.62), 0.65 * w); }
        else if (u.mode == 5.0) { float k = 0.42 + 0.58 * exp(-s * 1.4); glow = k * exp(-d * d * 260.0); core = 0.08 + glow; c = float3(1.0, 0.46, 0.39); amp = 0.5 * exp(-s * 5.0) * sin(d * 90.0 - s * 40.0) * exp(-abs(d) * 9.0); }
        else if (u.mode == 6.0) { float b = 0.5 + 0.5 * sin(u.time * 2.2); glow = 0.45 * b; core = 0.2 + 0.4 * b; c = mix(c, float3(0.91, 0.86, 0.60), 0.6); }
        if (u.still > 0.5) { amp = 0.0; if (u.mode == 2.0 || u.mode == 3.0) { glow = 0.4; core = 0.7; } }
        float q = abs(x - amp), px = 2.0 / u.size.x;
        float line = smoothstep(px * 1.7, px * 0.35, q) * core;
        float halo = glow * exp(-q * q * 9.0) * (u.dark > 0.5 ? 0.42 : 0.20);
        float a = clamp(line + halo, 0.0, 1.0);
        if (u.dark < 0.5) { c *= 0.62; }
        float edge = smoothstep(0.0, 0.05, y) * smoothstep(1.0, 0.95, y);
        a *= edge;
        return float4(c * a, a);
    }
    """
    init() {
        super.init(frame: .zero, device: MTLCreateSystemDefaultDevice())
        delegate = self; isPaused = true; enableSetNeedsDisplay = true; preferredFramesPerSecond = 60
        layer?.isOpaque = false; clearColor = MTLClearColor(red: 0, green: 0, blue: 0, alpha: 0); colorPixelFormat = .bgra8Unorm
        guard let device, let lib = try? device.makeLibrary(source: Self.source, options: nil) else { return }
        queue = device.makeCommandQueue()
        let d = MTLRenderPipelineDescriptor()
        d.vertexFunction = lib.makeFunction(name: "v"); d.fragmentFunction = lib.makeFunction(name: "f")
        let c = d.colorAttachments[0]!; c.pixelFormat = colorPixelFormat; c.isBlendingEnabled = true; c.sourceRGBBlendFactor = .one; c.destinationRGBBlendFactor = .oneMinusSourceAlpha; c.sourceAlphaBlendFactor = .one; c.destinationAlphaBlendFactor = .oneMinusSourceAlpha
        pipe = try? device.makeRenderPipelineState(descriptor: d)
        setAccessibilityElement(false)
    }
    required init(coder: NSCoder) { fatalError() }
    override var isOpaque: Bool { false }
    override func hitTest(_ p: NSPoint) -> NSView? { nil }
    override func viewDidChangeEffectiveAppearance() { needsDisplay = true }

    func poke(_ m: WireState.Mode, _ f: Float) {
        if m != mode || m == .typing || m == .fail { changed = CACurrentMediaTime() }
        mode = m; focus = f
        isPaused = false; enableSetNeedsDisplay = false
    }
    func mtkView(_ view: MTKView, drawableSizeWillChange size: CGSize) { needsDisplay = true }
    func draw(in view: MTKView) {
        let now = CACurrentMediaTime(), since = now - changed, still = Still.on
        shown += (focus - shown) * (still ? 1 : 0.28)
        guard let pipe, let r = currentRenderPassDescriptor, let dr = currentDrawable, let b = queue?.makeCommandBuffer(), let e = b.makeRenderCommandEncoder(descriptor: r) else { return }
        encode(e, pipe, drawableSize, now, still); e.endEncoding()
        b.present(dr); b.commit()
        let settled: Bool = switch mode { case .rest: true; case .typing: since > 1.4; case .pass: since > 3; case .fail: since > 3.5; case .waiting, .building, .running: still }
        if settled || window?.occlusionState.contains(.visible) != true { isPaused = true; enableSetNeedsDisplay = true }
    }
}
extension WireMTKView {
    private func encode(_ e: MTLRenderCommandEncoder, _ pipe: MTLRenderPipelineState, _ z: CGSize, _ now: Double, _ still: Bool) {
        var u = U(size: SIMD2(Float(z.width), Float(z.height)), time: Float(now - t0), since: Float(now - changed), mode: mode.rawValue, focus: shown, dark: effectiveAppearance.bestMatch(from: [.aqua, .darkAqua]) == .darkAqua ? 1 : 0, still: still ? 1 : 0)
        e.setRenderPipelineState(pipe); e.setFragmentBytes(&u, length: MemoryLayout<U>.stride, index: 0); e.drawPrimitives(type: .triangle, vertexStart: 0, vertexCount: 3)
    }
    func snapshot(scale: CGFloat) -> CGImage? { guard let pipe else { return nil }; shown = focus; return render(CGSize(width: bounds.width * scale, height: bounds.height * scale)) { encode($0, pipe, $1, CACurrentMediaTime(), false) } }
}
struct WireView: NSViewRepresentable {
    let state: WireState
    func makeNSView(context: Context) -> WireMTKView { let v = WireMTKView(); state.view = v; return v }
    func updateNSView(_ v: WireMTKView, context: Context) { state.view = v }
}
