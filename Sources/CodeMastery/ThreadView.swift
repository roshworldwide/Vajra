import AppKit
import MasteryCore
import SwiftUI

/// Where a note meets its thread: the line it is about, and the note's own box on screen.
struct ThreadEnd { var id: String, line: Int, kind: ThreadNote.Kind, eye: CGFloat, box: Anchor<CGRect> }
struct ThreadEnds: PreferenceKey {
    static var defaultValue: [ThreadEnd] { [] }
    static func reduce(value: inout [ThreadEnd], nextValue: () -> [ThreadEnd]) { value += nextValue() }
}

extension Studio {
    /// Where a thread leaves a line, measured inside the visible editor. Reading `codeTop` keeps the caller right while the code scrolls.
    func leave(line n: Int) -> CGPoint? {
        _ = codeTop
        guard let r = editor.view.lineRect(n), let x = editor.view.tail(n) else { return nil }
        let f = editor.style.nsFont
        return CGPoint(x: x, y: r.minY + (f.ascender - f.descender) / 2 - editor.scroll.contentView.bounds.minY)
    }
}

// MARK: Notes

/// What the program did, written beside the lines that did it.
struct ThreadPane: View {
    @Environment(AppModel.self) private var app
    let s: Studio, notes: [ThreadNote]
    /// Shows everything that was printed, in one place.
    let whole: () -> Void
    var body: some View {
        let stale = !s.current, solo = notes.count == 1, last = s.scrubValue
        GeometryReader { g in
            let from = g.frame(in: .named("split")).minY
            ScrollView {
                Beside(want: wants(from, solo, last != nil), firm: notes.map { $0.id == "now" ? 6 : 1 }, room: Double(g.size.height)) {
                    ForEach(notes) { n in
                        NoteView(s: s, n: n, solo: solo, last: last, whole: whole)
                            .anchorPreference(key: ThreadEnds.self, value: .bounds) { box in
                                if let l = n.line, !stale { return [ThreadEnd(id: n.id, line: l, kind: n.kind, eye: NoteView.eye(n, solo: solo, value: last != nil), box: box)] }
                                return []
                            }
                    }
                }.padding(.leading, 34).padding(.trailing, 24)
            }.scrollIndicators(.never).scrollBounceBehavior(.basedOnSize)
        }
        .opacity(stale ? 0.45 : 1).animation(.settle, value: s.step).animation(.quick, value: stale)
    }
    /// Each note would like its first words at the height of its line. One without a line follows the others.
    private func wants(_ from: CGFloat, _ solo: Bool, _ value: Bool) -> [Double] {
        var out: [Double] = []
        for n in notes {
            if let l = n.line, let p = s.leave(line: l) { out.append(Double(p.y - from - NoteView.eye(n, solo: solo, value: value))) }
            else { out.append((out.last ?? 24) + 24) }
        }
        return out
    }
}

/// Puts each note as near to its line as the others allow.
private struct Beside: Layout {
    let want: [Double], firm: [Double], room: Double
    private static let gap = 22.0, top = 14.0
    private func heights(_ v: Subviews, _ w: CGFloat) -> [Double] { v.map { Double($0.sizeThatFits(ProposedViewSize(width: w, height: nil)).height) } }
    func sizeThatFits(proposal p: ProposedViewSize, subviews: Subviews, cache: inout ()) -> CGSize {
        let w = p.width ?? 320, h = heights(subviews, w)
        return CGSize(width: w, height: max(CGFloat(room), CGFloat(Self.top + h.reduce(0, +) + Self.gap * Double(max(0, h.count - 1)))))
    }
    func placeSubviews(in b: CGRect, proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) {
        let h = heights(subviews, b.width), y = ThreadLayout.place(want, heights: h, firm: firm, gap: Self.gap, within: Self.top...max(Self.top, Double(b.height)))
        for (i, v) in subviews.enumerated() where y.indices.contains(i) { v.place(at: CGPoint(x: b.minX, y: b.minY + CGFloat(y[i])), anchor: .topLeading, proposal: ProposedViewSize(width: b.width, height: CGFloat(h[i]))) }
    }
}

private struct NoteView: View {
    @Environment(AppModel.self) private var app
    let s: Studio, n: ThreadNote, solo: Bool, last: (name: String, value: String)?, whole: () -> Void

    /// One short answer with nothing else to say gets the room it deserves.
    private static func large(_ t: String, _ solo: Bool) -> Bool { solo && !t.isEmpty && !t.contains("\n") && t.count <= 14 }
    private static func size(_ t: String) -> CGFloat { t.count <= 4 ? 84 : t.count <= 8 ? 56 : 36 }
    /// How far below the top of a note its thread arrives: the middle of its first line.
    static func eye(_ n: ThreadNote, solo: Bool, value: Bool) -> CGFloat {
        switch n.kind {
        case .now, .stop: value || !n.value.isEmpty ? 27 : 9
        case .problem: 9
        case .output: large(n.text, solo) && n.hidden == 0 ? size(n.text) * 0.6 : 9
        }
    }
    var body: some View {
        Group {
            switch n.kind {
            case .now, .stop: moment
            case .problem: problem
            case .output: output
            }
        }.frame(maxWidth: .infinity, alignment: .leading).transition(.opacity)
    }
    /// The step on screen. The value that changed last stays in place, and is bright only when this step changed it.
    private var moment: some View {
        let fresh = !n.value.isEmpty, v = fresh ? (name: n.name, value: n.value) : last
        return VStack(alignment: .leading, spacing: 4) {
            if let v {
                HStack(alignment: .firstTextBaseline, spacing: 12) {
                    Text(v.value).font(Type.display(44, .ultraLight)).foregroundStyle(fresh ? Ink.text : Ink.third).lineLimit(1).minimumScaleFactor(0.4).contentTransition(.numericText())
                    Text(v.name).font(Type.code(13)).foregroundStyle(fresh ? Ink.ion : Ink.third).lineLimit(1)
                }.frame(height: 54).accessibilityElement(children: .ignore).accessibilityLabel("\(v.name) is \(v.value)")
            }
            Text(.init(n.text)).font(Type.body(14)).foregroundStyle(n.kind == .stop ? Ink.fail : Ink.second).fixedSize(horizontal: false, vertical: true).accessibilityLabel(spoken(n.text))
        }
    }
    /// A thread cannot be heard, so the words name the line it would lead to.
    private func spoken(_ t: String) -> String { n.line.map { "Line \($0). \(t)" } ?? t }
    private var problem: some View {
        VStack(alignment: .leading, spacing: 10) {
            Label(n.name, systemImage: (s.result?.verdict ?? .runtimeError).symbol).font(Type.body(13, .semibold)).foregroundStyle(Ink.fail)
            Text(.init(n.text)).font(Type.display(19, .regular)).fixedSize(horizontal: false, vertical: true)
            if !n.detail.isEmpty { Text(.init(n.detail)).font(Type.body(13)).foregroundStyle(Ink.second).fixedSize(horizontal: false, vertical: true) }
            if !n.source.isEmpty { Text(n.source).font(Type.code(11.5)).foregroundStyle(Ink.third).lineLimit(3).textSelection(.enabled) }
            HStack(spacing: 14) {
                if let l = n.line { Button("Go to line \(l)") { s.editor.reveal(line: l); s.focusEditor() }.buttonStyle(QuietButton()) }
                if !n.detail.isEmpty { Button("Why this happens") { s.tab = .explain }.buttonStyle(BareButton()).font(Type.body(13)) }
            }.padding(.top, 2)
            if n.hidden > 0 { Text("\(n.hidden) more after this one. Fix this first, then run again.").font(Type.body(12)).foregroundStyle(Ink.third) }
        }
    }
    @ViewBuilder private var output: some View {
        if Self.large(n.text, solo) && n.hidden == 0 {
            Button { s.tab = .trace } label: {
                Text(n.text).font(Type.display(Self.size(n.text), .ultraLight)).foregroundStyle(Ink.text).lineLimit(1).minimumScaleFactor(0.4).contentTransition(.numericText()).animation(.settle, value: n.text)
            }.buttonStyle(.plain).help("See how this value was built").accessibilityLabel(n.line.map { "Line \($0) printed \(n.text)" } ?? "Output: \(n.text)")
        } else {
            VStack(alignment: .leading, spacing: 5) {
                if n.hidden > 0 {
                    Button(n.text.isEmpty ? "\(n.hidden) more \(n.hidden == 1 ? "line" : "lines") printed by other lines" : "\(n.hidden) earlier \(n.hidden == 1 ? "line" : "lines")", action: whole).buttonStyle(BareButton()).font(Type.body(12)).help("Show everything that was printed")
                }
                if !n.text.isEmpty { Text(n.text).font(Type.code(app.settings.fontSize)).lineSpacing(4).foregroundStyle(Ink.text).lineLimit(14).textSelection(.enabled).fixedSize(horizontal: false, vertical: true).accessibilityLabel(n.line.map { "Line \($0) printed \(n.text)" } ?? "Output: \(n.text)") }
            }
        }
    }
}

// MARK: Threads

/// Thin light from the end of a line to the note about it. A line that has scrolled away keeps a faint thread to the edge it left by.
struct ThreadLines: View {
    let s: Studio, ends: [ThreadEnd], q: GeometryProxy
    /// Where the code ends and the space between the two sides begins.
    let edge: CGFloat
    @State private var drawn: CGFloat = 1
    private struct Run: Identifiable { let id: String, line: Int, a: CGPoint, b: CGPoint, lit: Bool, away: Bool, tint: Color }
    var body: some View {
        let all = runs()
        // What was really drawn, for the scripted checks.
        let _ = (s.strands = Dictionary(all.map { ($0.id, ($0.line, $0.a, $0.b)) }, uniquingKeysWith: { a, _ in a }))
        ZStack(alignment: .topLeading) {
            ForEach(all) { r in
                let path = Strand(a: r.a, b: r.b, edge: edge).trim(from: 0, to: drawn)
                ZStack(alignment: .topLeading) {
                    if r.lit { path.stroke(r.tint.opacity(0.6), style: StrokeStyle(lineWidth: 4, lineCap: .round)).blur(radius: 5) }
                    path.stroke(r.tint.opacity(r.lit ? 0.95 : 0.5), style: StrokeStyle(lineWidth: r.lit ? 1.4 : 1, lineCap: .round))
                    Circle().fill(r.tint).frame(width: 5, height: 5).position(r.b).opacity(drawn < 1 ? 0 : 1)
                }.opacity(r.away ? 0.35 : 1).transition(.opacity)
            }
        }
        .animation(.settle, value: s.step)
        .allowsHitTesting(false).accessibilityHidden(true)
        // A new answer arrives along its thread.
        .task(id: s.result?.requestID) {
            guard !Still.on else { drawn = 1; return }
            drawn = 0; try? await Task.sleep(for: .milliseconds(30)); withAnimation(.easeOut(duration: 0.5)) { drawn = 1 }
        }
        .onDisappear { s.strands = [:] }
    }
    private func runs() -> [Run] {
        let h = q.size.height
        return ends.compactMap { e in
            guard let p = s.leave(line: e.line) else { return nil }
            let box = q[e.box], away = p.y < 4 || p.y > h - 4, bad = e.kind == .problem || e.kind == .stop
            func inside(_ y: CGFloat) -> CGFloat { min(h - 6, max(6, y)) }
            return Run(id: e.id, line: e.line, a: CGPoint(x: away ? edge - 16 : min(p.x, edge - 16), y: inside(p.y)), b: CGPoint(x: box.minX - 11, y: inside(box.minY + e.eye)), lit: e.kind != .output, away: away, tint: bad ? Ink.fail : Ink.ion)
        }
    }
}
/// Level along its own line, then one soft bend to the note.
private struct Strand: Shape {
    var a: CGPoint, b: CGPoint
    let edge: CGFloat
    nonisolated var animatableData: AnimatablePair<CGPoint.AnimatableData, CGPoint.AnimatableData> { get { .init(a.animatableData, b.animatableData) } set { a.animatableData = newValue.first; b.animatableData = newValue.second } }
    nonisolated func path(in r: CGRect) -> Path {
        Path { p in
            let turn = max(a.x, edge - 6), w = max(0, b.x - turn)
            p.move(to: a); p.addLine(to: CGPoint(x: turn, y: a.y))
            p.addCurve(to: b, control1: CGPoint(x: turn + w * 0.55, y: a.y), control2: CGPoint(x: turn + w * 0.45, y: b.y))
        }
    }
}
