import AppKit
import SwiftUI

/// A dark room with one filament in it: neutral surfaces, one amber light, and any other colour only when it means something.
/// Every text colour here has a contrast of at least 4.5 on both the page and a raised panel, in both appearances.
enum Ink {
    static func dyn(_ light: UInt32, _ dark: UInt32, _ la: Double = 1, _ da: Double = 1) -> NSColor {
        NSColor(name: nil) { $0.bestMatch(from: [.aqua, .darkAqua, .accessibilityHighContrastAqua, .accessibilityHighContrastDarkAqua])!.rawValue.lowercased().contains("dark") ? hex(dark, da) : hex(light, la) }
    }
    static func hex(_ v: UInt32, _ a: Double = 1) -> NSColor { NSColor(srgbRed: Double(v >> 16 & 255) / 255, green: Double(v >> 8 & 255) / 255, blue: Double(v & 255) / 255, alpha: a) }

    static let nsVoid = dyn(0xF2F1ED, 0x0A0A0C), nsSurface = dyn(0xFBFAF7, 0x111114), nsRaised = dyn(0xFFFFFF, 0x18181C)
    static let nsText = dyn(0x17171A, 0xEDECE9), nsSecond = dyn(0x54535A, 0xA5A4A8), nsThird = dyn(0x6B6A71, 0x86858C)
    static let nsLine = dyn(0x17171A, 0xFFFFFF, 0.10, 0.075), nsFill = dyn(0x17171A, 0xFFFFFF, 0.05, 0.05)
    static let nsIon = dyn(0x9C540A, 0xFFB454), nsPass = dyn(0x1B7044, 0x7FD6A6), nsFail = dyn(0xB5321F, 0xFF7F6E), nsWarn = dyn(0x6F6300, 0xE8DC8A), nsIce = dyn(0x38547F, 0x9DB6DC), nsRose = dyn(0x8C3F61, 0xE3A0BA), nsViolet = dyn(0x5C4B86, 0xBDB1E0)

    static let void = Color(nsColor: nsVoid), surface = Color(nsColor: nsSurface), raised = Color(nsColor: nsRaised)
    static let text = Color(nsColor: nsText), second = Color(nsColor: nsSecond), third = Color(nsColor: nsThird)
    static let line = Color(nsColor: nsLine), fill = Color(nsColor: nsFill)
    static let ion = Color(nsColor: nsIon), pass = Color(nsColor: nsPass), fail = Color(nsColor: nsFail), warn = Color(nsColor: nsWarn), ice = Color(nsColor: nsIce), rose = Color(nsColor: nsRose), violet = Color(nsColor: nsViolet)
    /// The filament: one light, thinner at the ends than in the middle.
    static let film = LinearGradient(colors: [ion.opacity(0.45), ion, ion.opacity(0.45)], startPoint: .leading, endPoint: .trailing)
}

enum Type {
    static func display(_ s: CGFloat, _ w: Font.Weight = .light) -> Font { .system(size: s, weight: w).width(.expanded) }
    static func body(_ s: CGFloat = 13, _ w: Font.Weight = .regular) -> Font { .system(size: s, weight: w) }
    static func code(_ s: CGFloat = 13, _ w: Font.Weight = .regular) -> Font { .system(size: s, weight: w, design: .monospaced) }
    static let label = Font.system(size: 11, weight: .medium)
}
extension Optional where Wrapped == Animation {
    static var settle: Animation? { Still.on ? nil : .spring(response: 0.34, dampingFraction: 0.86) }
    static var quick: Animation? { Still.on ? nil : .easeOut(duration: 0.16) }
}
/// Without motion a change is made plainly. SwiftUI's own version would hold it back until the next frame, which a hidden window never gets.
@discardableResult func withAnimation<R>(_ a: Animation?, _ body: () throws -> R) rethrows -> R { a == nil ? try body() : try SwiftUI.withAnimation(a, body) }

/// The one filled button on a screen.
struct PrimaryButton: ButtonStyle {
    @Environment(\.isEnabled) private var on
    func makeBody(configuration c: Configuration) -> some View { Inner(c: c, on: on) }
    private struct Inner: View {
        let c: Configuration, on: Bool
        @State private var hover = false
        var body: some View {
            c.label.font(Type.body(13, .semibold)).foregroundStyle(Color(nsColor: Ink.dyn(0xFFFFFF, 0x0B0906))).padding(.horizontal, 16).frame(minHeight: 32)
                .background(Capsule(style: .circular).fill(Ink.ion).brightness(hover ? 0.05 : 0)).opacity(on ? 1 : 0.35).scaleEffect(c.isPressed ? 0.97 : 1)
                .animation(.quick, value: c.isPressed).onHover { hover = $0 }.contentShape(Capsule(style: .circular))
        }
    }
}
struct QuietButton: ButtonStyle {
    var tint: Color = Ink.text
    @Environment(\.isEnabled) private var on
    func makeBody(configuration c: Configuration) -> some View { Inner(c: c, tint: tint, on: on) }
    private struct Inner: View {
        let c: Configuration, tint: Color, on: Bool
        @State private var hover = false
        var body: some View {
            c.label.font(Type.body(13, .medium)).foregroundStyle(tint).padding(.horizontal, 12).frame(minHeight: 30)
                .background(Capsule(style: .circular).fill(Ink.fill).opacity(hover || c.isPressed ? 1.8 : 1)).overlay(Capsule(style: .circular).strokeBorder(Ink.line)).opacity(on ? 1 : 0.4)
                .animation(.quick, value: hover).onHover { hover = $0 }.contentShape(Capsule(style: .circular))
        }
    }
}
struct BareButton: ButtonStyle {
    var active = false
    func makeBody(configuration c: Configuration) -> some View { Inner(c: c, active: active) }
    private struct Inner: View {
        let c: Configuration, active: Bool
        @State private var hover = false
        var body: some View { c.label.foregroundStyle(active || hover ? Ink.text : Ink.second).opacity(c.isPressed ? 0.6 : 1).contentShape(Rectangle()).onHover { hover = $0 }.animation(.quick, value: hover) }
    }
}
/// A full-width row that answers hover with a wash, not a box.
struct RowButton: ButtonStyle {
    var selected = false
    func makeBody(configuration c: Configuration) -> some View { Inner(c: c, selected: selected) }
    private struct Inner: View {
        let c: Configuration, selected: Bool
        @State private var hover = false
        var body: some View {
            c.label.frame(maxWidth: .infinity, alignment: .leading).padding(.horizontal, 12).padding(.vertical, 9)
                .background(RoundedRectangle(cornerRadius: 10).fill(Ink.fill).opacity(selected ? 1.6 : hover ? 1 : 0)).contentShape(RoundedRectangle(cornerRadius: 10)).onHover { hover = $0 }.animation(.quick, value: hover)
        }
    }
}

struct Tabs<T: Hashable>: View {
    let items: [(T, String)]
    @Binding var selection: T
    var size: CGFloat = 13
    @Namespace private var ns
    var body: some View {
        HStack(spacing: 18) {
            ForEach(items, id: \.0) { v, t in
                Button { withAnimation(.settle) { selection = v } } label: {
                    Text(t).font(Type.body(size, selection == v ? .semibold : .regular)).lineLimit(1).fixedSize().padding(.vertical, 6)
                        .overlay(alignment: .bottom) { if selection == v { Capsule(style: .circular).fill(Ink.ion).frame(height: 2).matchedGeometryEffect(id: "tab", in: ns) } }
                }.buttonStyle(BareButton(active: selection == v)).accessibilityAddTraits(selection == v ? .isSelected : [])
            }
        }
    }
}
/// A choice from a list, drawn like the other quiet buttons.
struct Choose<T: Hashable>: View {
    let label: String, items: [(T, String)]
    @Binding var selection: T
    var body: some View {
        Menu { Picker(label, selection: $selection) { ForEach(items, id: \.0) { v, t in Text(t).tag(v) } }.pickerStyle(.inline).labelsHidden() } label: {
            HStack(spacing: 7) { Text(items.first { $0.0 == selection }?.1 ?? label).lineLimit(1); Image(systemName: "chevron.up.chevron.down").font(.system(size: 8, weight: .semibold)).foregroundStyle(Ink.third) }
        }.menuStyle(.button).buttonStyle(QuietButton()).menuIndicator(.hidden).fixedSize().menuName(label).accessibilityValue(items.first { $0.0 == selection }?.1 ?? "")
    }
}
struct Key: View { let k: String; init(_ k: String) { self.k = k }; var body: some View { Text(k).font(Type.code(11, .medium)).foregroundStyle(Ink.second).padding(.horizontal, 6).padding(.vertical, 2).background(RoundedRectangle(cornerRadius: 5).fill(Ink.fill)).overlay(RoundedRectangle(cornerRadius: 5).strokeBorder(Ink.line)) } }

struct Glass: ViewModifier {
    var radius: CGFloat = 20
    func body(content: Content) -> some View {
        if #available(macOS 26.0, *) { content.glassEffect(.regular, in: RoundedRectangle(cornerRadius: radius, style: .continuous)) }
        else { content.background(.ultraThinMaterial, in: RoundedRectangle(cornerRadius: radius, style: .continuous)).overlay(RoundedRectangle(cornerRadius: radius, style: .continuous).strokeBorder(Ink.line)) }
    }
}
extension View {
    /// macOS drops the accessibility label of a menu drawn as a button, so its help text carries the name too.
    func menuName(_ n: String) -> some View { accessibilityLabel(n).help(n) }
    func glass(_ r: CGFloat = 20) -> some View { modifier(Glass(radius: r)) }
    func hairline(_ e: Edge) -> some View { overlay(alignment: Alignment(horizontal: e == .leading ? .leading : e == .trailing ? .trailing : .center, vertical: e == .top ? .top : e == .bottom ? .bottom : .center)) { (e == .top || e == .bottom ? AnyView(Ink.line.frame(height: 1)) : AnyView(Ink.line.frame(width: 1))).allowsHitTesting(false) } }
    /// Reading column used by every document-like screen.
    func page(_ w: CGFloat = 760) -> some View { frame(maxWidth: w, alignment: .leading).padding(.horizontal, 40).padding(.top, 28).padding(.bottom, 60).frame(maxWidth: .infinity) }
}
struct PageTitle: View {
    let title: String; var note: String = ""
    var body: some View { VStack(alignment: .leading, spacing: 8) { Text(title).font(Type.display(30)).foregroundStyle(Ink.text).accessibilityAddTraits(.isHeader); if !note.isEmpty { Text(note).font(Type.body(14)).foregroundStyle(Ink.second).fixedSize(horizontal: false, vertical: true) } } }
}
struct SectionTitle: View { let t: String; init(_ t: String) { self.t = t }; var body: some View { Text(t).font(Type.body(15, .semibold)).foregroundStyle(Ink.text).padding(.top, 22).padding(.bottom, 6).accessibilityAddTraits(.isHeader) } }
struct EmptyNote: View {
    let title: String, detail: String; var action: (String, () -> Void)?
    var body: some View { VStack(spacing: 10) { Text(title).font(Type.display(18, .regular)).multilineTextAlignment(.center); Text(detail).font(Type.body(13)).foregroundStyle(Ink.second).multilineTextAlignment(.center).frame(maxWidth: 380); if let a = action { Button(a.0, action: a.1).buttonStyle(QuietButton()).padding(.top, 6) } }.frame(maxWidth: .infinity, maxHeight: .infinity).padding(40) }
}
func clock(_ s: Double) -> String { let n = Int(max(0, s)); return n >= 3600 ? String(format: "%d:%02d:%02d", n / 3600, n / 60 % 60, n % 60) : String(format: "%d:%02d", n / 60, n % 60) }
func ms(_ s: Double) -> String { s < 1 ? "\(Int((s * 1000).rounded())) ms" : String(format: "%.2f s", s) }
func bytes(_ n: Int) -> String { ByteCountFormatter.string(fromByteCount: Int64(n), countStyle: .memory) }

/// Reduce Motion, from macOS or from a check. Everything that moves asks here first.
/// A hidden app does not animate either: macOS stops the display clock for it, and updates would wait behind a frozen animation.
enum Still { static let forced = ProcessInfo.processInfo.arguments.contains("--reduce-motion"); static var on: Bool { forced || NSWorkspace.shared.accessibilityDisplayShouldReduceMotion || !NSApplication.shared.occlusionState.contains(.visible) } }
