import MasteryCore
import SwiftUI

/// Where things are on screen, so light can find its way between the code and the values.
private struct Spots: PreferenceKey { static var defaultValue: [String: Anchor<CGRect>] { [:] }; static func reduce(value: inout [String: Anchor<CGRect>], nextValue: () -> [String: Anchor<CGRect>]) { value.merge(nextValue()) { _, b in b } } }
private extension View { func spot(_ id: String) -> some View { anchorPreference(key: Spots.self, value: .bounds) { [id: $0] } } }

struct VisualizerView: View {
    @Environment(AppModel.self) private var app
    @Bindable var v: Visualizer
    @State private var asking = false
    var body: some View {
        VStack(spacing: 0) {
            header
            GeometryReader { g in
                let tall = g.size.width < 760, lay = tall ? AnyLayout(VStackLayout(spacing: 0)) : AnyLayout(HStackLayout(spacing: 0))
                lay {
                    code.frame(width: tall ? nil : max(330, g.size.width * 0.4), height: tall ? g.size.height * 0.36 : nil)
                    stage.frame(maxWidth: .infinity, maxHeight: .infinity).hairline(tall ? .top : .leading)
                }
                .overlayPreferenceValue(Spots.self) { s in GeometryReader { q in
                    if !Still.on, v.trace != nil, v.lens != .path { Light(v: v, spots: s.mapValues { q[$0] }) }
                }.allowsHitTesting(false).accessibilityHidden(true) }
            }
            if let t = v.trace { VStack(spacing: 0) { Waveform(s: v, compact: true, trace: t) }.opacity(v.stale ? 0.35 : 1).allowsHitTesting(!v.stale) }
        }
        .onAppear { v.settingsChanged() }.onDisappear { v.stopPlaying() }
    }

    private var header: some View {
        HStack(spacing: 10) {
            LanguageChoice(v: v)
            Menu {
                ForEach(v.examples) { e in Button { v.open(v.language, e.key) } label: { if v.key == e.key { Label(e.title, systemImage: "checkmark") } else { Text(e.title) } } }
                Divider()
                Button("The program in the Playground") { let d = app.studio.doc; v.put(d.body, d.language, d.title, d.stdin, trusted: d.trusted) }
            } label: { HStack(spacing: 7) { Text(v.title).lineLimit(1); Image(systemName: "chevron.up.chevron.down").font(.system(size: 8, weight: .semibold)).foregroundStyle(Ink.third) } }.menuStyle(.button).buttonStyle(QuietButton()).menuIndicator(.hidden).fixedSize().menuName("Program to watch").accessibilityValue(v.title)
            Spacer(minLength: 8)
            if v.support == .recorded { Button { asking = true } label: { Text(v.stdin.isEmpty ? "Input" : "Input ✓").font(Type.body(12, .medium)).frame(minHeight: 28) }.buttonStyle(BareButton(active: !v.stdin.isEmpty)).help("What the program reads while it runs").popover(isPresented: $asking) { InputBox(v: v) } }
            Button { let s = app.studio!; app.route = .playground; s.activate(s.new(v.language, body: v.editor.text, title: v.title, stdin: v.stdin)) } label: { Text("Open in Playground").lineLimit(1).fixedSize().font(Type.body(12, .medium)).frame(minHeight: 28) }.buttonStyle(BareButton()).help("Opens a copy you can change and keep")
            Button { v.busy ? v.cancel() : v.record(andPlay: true) } label: { HStack(spacing: 7) { Image(systemName: v.busy ? "stop.fill" : "sparkle").font(.system(size: 10, weight: .bold)).contentTransition(.symbolEffect(.replace)); Text(v.busy ? "Stop" : "Visualize").lineLimit(1).fixedSize() }.frame(minWidth: 72) }.buttonStyle(PrimaryButton()).fixedSize().help("Run it and record every step  \(app.label("run"))")
        }.padding(.leading, app.lead(20)).padding(.trailing, 16).frame(height: 52)
    }
    private var code: some View {
        EditorHost(controller: v.editor).overlay(alignment: .topLeading) { Beam(v: v) }.clipped().spot("code")
    }
    private var stage: some View {
        VStack(alignment: .leading, spacing: 0) {
            if v.trace != nil {
                HStack(spacing: 14) {
                    Tabs(items: VizLens.allCases.filter { $0 != .calls || v.deep }.map { ($0, $0 == .calls && v.support == .structure ? "Shape" : $0.rawValue) }, selection: $v.lens)
                    Spacer(); if let t = v.trace { Text(t.provenance.label).font(Type.body(11)).foregroundStyle(t.provenance == .illustration ? Ink.warn : Ink.third).lineLimit(1).help(t.provenance == .illustration ? "Drawn by hand to teach the idea. It is not a recording of a run." : t.provenance == .structure ? "This kind of file does not run. These steps read its structure." : "Every value here came from a real run on this Mac.") }
                }.padding(.horizontal, 26).padding(.top, 8)
                Sentence(v: v).padding(.horizontal, 26).padding(.top, 14)
                Group {
                    switch v.lens {
                    case .values: ValuesLens(v: v)
                    case .path: PathLens(v: v)
                    case .calls: CallsLens(v: v)
                    }
                }.frame(maxWidth: .infinity, maxHeight: .infinity)
                Printed(v: v)
            } else if let p = v.problem {
                EmptyNote(title: p.title, detail: p.detail, action: p.way).frame(maxWidth: .infinity, maxHeight: .infinity)
            } else { Color.clear }
        }
        .opacity(v.stale || (v.busy && v.trace != nil) ? 0.35 : 1).animation(.quick, value: v.stale)
        .overlay { if v.busy { Recording(name: v.name) } else if v.stale { VStack(spacing: 12) { Text("The program changed").font(Type.display(18, .regular)); Button("Watch it again") { v.record(andPlay: true) }.buttonStyle(QuietButton()) }.padding(26).glass(22) } }
        .background(alignment: .top) { RadialGradient(colors: [Ink.ion.opacity(0.055), .clear], center: .init(x: 0.42, y: 0.34), startRadius: 0, endRadius: 520).allowsHitTesting(false) }
    }
}

/// Languages in three honest groups.
private struct LanguageChoice: View {
    @Bindable var v: Visualizer
    var body: some View {
        let all = LanguageRegistry.builtin.filter { a in VisualExample.all.contains { $0.language == a.id } }
        Menu {
            group("Recorded as they run", all, .recorded); group("Read from the file", all, .structure); group("Drawn examples", all, .example)
        } label: { HStack(spacing: 7) { Text(v.name).fontWeight(.semibold); Image(systemName: "chevron.up.chevron.down").font(.system(size: 8, weight: .semibold)).foregroundStyle(Ink.third) } }.menuStyle(.button).buttonStyle(QuietButton()).menuIndicator(.hidden).fixedSize().menuName("Language").accessibilityValue(v.name)
    }
    @ViewBuilder private func group(_ t: String, _ all: [LanguageAdapter], _ s: TraceEngine.Support) -> some View {
        Section(t) { ForEach(all.filter { TraceEngine.support($0.id) == s }, id: \.id) { a in Button { v.open(a.id, v.key) } label: { if a.id == v.language { Label(a.name, systemImage: "checkmark") } else { Text(a.name) } } } }
    }
}
private struct InputBox: View {
    @Bindable var v: Visualizer
    @State private var text = ""
    var body: some View {
        VStack(alignment: .leading, spacing: 8) { Text("Input").font(Type.body(13, .semibold)); TextEditor(text: $text).font(Type.code(13)).scrollContentBackground(.hidden).frame(width: 260, height: 120).padding(8).background(RoundedRectangle(cornerRadius: 10).fill(Ink.fill)).accessibilityLabel("Input for the program") }
            .padding(16).onAppear { text = v.stdin }.onDisappear { if text != v.stdin { v.setInput(text) } }
    }
}

// MARK: The line that is running
private struct Beam: View {
    let v: Visualizer
    var body: some View {
        let b = v.beam, bad = v.scene.failed, c = bad ? Ink.fail : Ink.ion
        if b != .zero {
            ZStack(alignment: .leading) {
                LinearGradient(colors: [c.opacity(0.26), c.opacity(0.10), c.opacity(0.02)], startPoint: .leading, endPoint: .trailing)
                Capsule(style: .circular).fill(c).frame(width: 3).shadow(color: c.opacity(0.9), radius: 7)
            }.frame(height: b.height + 2).offset(y: b.minY - 2).allowsHitTesting(false).accessibilityHidden(true)
        }
    }
}

/// Light leaves the values a line reads, meets at the line, and lands on what the line changed.
private struct Light: View {
    let v: Visualizer, spots: [String: CGRect]
    @State private var born = Date.distantPast
    @State private var on = false
    var body: some View {
        TimelineView(.animation(minimumInterval: 1 / 60, paused: !on)) { t in
            Canvas { c, _ in if on { draw(c, min(1, t.date.timeIntervalSince(born) / span)) } }
        }
        .task(id: v.flight) { guard v.flight > 0 else { return }; born = .now; on = true; try? await Task.sleep(for: .seconds(span + 0.05)); if !Task.isCancelled { on = false } }
    }
    private var span: Double { max(0.28, min(1.05, 0.9 / v.speed)) }
    private func draw(_ g: GraphicsContext, _ p: Double) {
        guard let code = spots["code"], v.beam != .zero else { return }
        let line = CGPoint(x: min(code.maxX - 14, code.minX + v.beam.width + 10), y: min(max(code.minY + 6, code.minY + v.beam.midY), code.maxY - 6))
        var from: [CGRect] = [], to: [CGRect] = []
        if v.lens == .values { from = v.scene.tiles.filter(\.read).compactMap { spots["tile." + $0.id] }; to = v.scene.tiles.filter(\.changed).compactMap { spots["tile." + $0.id] } }
        if !v.scene.prints.isEmpty, let o = spots["output"] { to.append(CGRect(x: o.minX, y: o.minY, width: 160, height: o.height)) }
        let first = from.isEmpty ? 0.0 : 0.46
        for (i, r) in from.prefix(4).enumerated() where p < first { stream(g, CGPoint(x: r.minX + 6, y: r.midY), line, ease(p / first), Ink.ice, i) }
        if p >= first { for (i, r) in to.prefix(6).enumerated() { stream(g, line, CGPoint(x: r.minX + 4, y: r.midY), ease((p - first) / (1 - first)), v.scene.failed ? Ink.fail : Ink.ion, i + 7) } }
    }
    private func ease(_ x: Double) -> Double { let k = min(1, max(0, x)); return k * k * (3 - 2 * k) }
    private func stream(_ g: GraphicsContext, _ a: CGPoint, _ b: CGPoint, _ p: Double, _ color: Color, _ seed: Int) {
        let bend = max(46, abs(b.x - a.x) * 0.42), out: CGFloat = b.x >= a.x ? 1 : -1, c1 = CGPoint(x: a.x + bend * out, y: a.y), c2 = CGPoint(x: b.x - bend * out, y: b.y)
        func at(_ t: Double) -> CGPoint { let u = 1 - t, x = u * u * u * a.x + 3 * u * u * t * c1.x + 3 * u * t * t * c2.x + t * t * t * b.x, y = u * u * u * a.y + 3 * u * u * t * c1.y + 3 * u * t * t * c2.y + t * t * t * b.y; return CGPoint(x: x, y: y) }
        let fade = p < 0.12 ? p / 0.12 : p > 0.86 ? max(0, (1 - p) / 0.14) : 1, tail = max(0, p - 0.34)
        var road = Path(); road.move(to: at(tail)); for k in 1...18 { road.addLine(to: at(tail + (p - tail) * Double(k) / 18)) }
        g.drawLayer { l in l.addFilter(.blur(radius: 6)); l.opacity = 0.7 * fade; l.stroke(road, with: .color(color), style: StrokeStyle(lineWidth: 5, lineCap: .round)) }
        g.stroke(road, with: .linearGradient(Gradient(colors: [color.opacity(0), color.opacity(0.95 * fade)]), startPoint: at(tail), endPoint: at(p)), style: StrokeStyle(lineWidth: 1.8, lineCap: .round))
        for k in 0..<14 {
            let h = Double((seed * 37 + k * 61) % 97) / 97, w = Double((seed * 17 + k * 29) % 89) / 89, t = p - h * 0.3; guard t > 0.01, t < 1 else { continue }
            let q = at(t), spread = sin(t * .pi) * 13, z = 1 + w * 1.8, y = q.y + (w - 0.5) * 2 * spread + sin(t * 9 + h * 6) * 2.5
            g.fill(Path(ellipseIn: CGRect(x: q.x - z / 2, y: y - z / 2, width: z, height: z)), with: .color(color.opacity((0.35 + 0.65 * (1 - h)) * fade)))
        }
        let q = at(p); g.fill(Path(ellipseIn: CGRect(x: q.x - 3, y: q.y - 3, width: 6, height: 6)), with: .color(Ink.text.opacity(fade)))
        if p > 0.86 { let r = (p - 0.86) / 0.14 * 26; g.stroke(Path(ellipseIn: CGRect(x: b.x - r, y: b.y - r, width: r * 2, height: r * 2)), with: .color(color.opacity(0.5 * (1 - (p - 0.86) / 0.14))), lineWidth: 1.2) }
    }
}

private struct Sentence: View {
    let v: Visualizer
    var body: some View {
        let s = v.trace?.narration(at: v.step) ?? "", long = s.count > 150
        Text(words(s, long ? 15 : 19)).font(Type.display(long ? 15 : 19, .light)).lineSpacing(3).lineLimit(3).truncationMode(.tail).foregroundStyle(v.scene.failed ? Ink.fail : Ink.text)
            .frame(maxWidth: 760, minHeight: 54, alignment: .topLeading).id(v.step).transition(.asymmetric(insertion: .opacity.combined(with: .offset(y: 6)), removal: .identity)).animation(.quick, value: v.step)
            .accessibilityLabel(spoken(s))
    }
    private func words(_ s: String, _ z: CGFloat) -> AttributedString {
        var out = AttributedString(); for (i, p) in s.components(separatedBy: "`").enumerated() { var a = AttributedString(p); if i % 2 == 1 { a.font = Type.code(z - 1, .medium); a.foregroundColor = v.scene.failed ? Ink.fail : Ink.ion }; out += a }; return out
    }
}
private struct Printed: View {
    let v: Visualizer
    var body: some View {
        let whole = v.scene.output, fresh = v.scene.prints, all = fresh.isEmpty && whole.hasSuffix("\n") ? String(whole.dropLast()) : whole
        HStack(alignment: .top, spacing: 14) {
            Text("Prints").font(Type.body(12)).foregroundStyle(Ink.third).frame(height: 18)
            ScrollViewReader { p in ScrollView { (Text(String(all.dropLast(fresh.count))).foregroundStyle(Ink.second) + Text(fresh.hasSuffix("\n") ? String(fresh.dropLast()) : fresh).foregroundStyle(Ink.text)).font(Type.code(13)).textSelection(.enabled).frame(maxWidth: .infinity, minHeight: 18, alignment: .topLeading).id("end") }.onChange(of: all) { p.scrollTo("end", anchor: .bottom) } }.frame(height: all.split(separator: "\n").count > 1 ? 54 : 22)
        }.padding(.horizontal, 26).padding(.vertical, 12).spot("output").hairline(.top).opacity(all.isEmpty ? 0.5 : 1).accessibilityElement(children: .combine).accessibilityLabel("Printed so far: \(all.isEmpty ? "nothing" : all)")
    }
}
private struct Recording: View {
    let name: String
    @State private var turn = false
    var body: some View {
        VStack(spacing: 16) {
            Circle().trim(from: 0, to: 0.72).stroke(AngularGradient(colors: [Ink.ion.opacity(0), Ink.ion, Ink.ice, Ink.peach], center: .center), style: StrokeStyle(lineWidth: 2.5, lineCap: .round)).frame(width: 44, height: 44).rotationEffect(.degrees(turn ? 360 : 0)).animation(Still.on ? nil : .linear(duration: 1.1).repeatForever(autoreverses: false), value: turn)
            Text("Running your \(name) and writing down every step").font(Type.body(13)).foregroundStyle(Ink.second)
        }.onAppear { turn = true }.transition(.opacity)
    }
}

// MARK: Values
private struct ValuesLens: View {
    let v: Visualizer
    var body: some View {
        GeometryReader { g in ScrollView {
            VStack(alignment: .leading, spacing: 16) {
                let o = v.scene.outer
                if !o.isEmpty { VStack(spacing: 5) {
                    if o.count > 4 { Text("\(o.count - 4) more waiting above").font(Type.body(11)).foregroundStyle(Ink.third).frame(maxWidth: .infinity, alignment: .leading) }
                    ForEach(o.suffix(4)) { f in let back = CGFloat(o.count - 1 - (o.firstIndex(of: f) ?? 0)); Waiting(v: v, f: f).scaleEffect(1 - back * 0.022, anchor: .bottom).opacity(1 - Double(back) * 0.2).transition(.move(edge: .bottom).combined(with: .opacity)) }
                } }
                if !o.isEmpty { Text("Inside `\(v.scene.function)`".replacing("`", with: "")).font(Type.body(12, .medium)).foregroundStyle(Ink.second).contentTransition(.opacity) }
                if v.scene.tiles.isEmpty { Text(v.support == .structure ? "Nothing inside yet." : v.trace?.steps.count == v.step + 1 ? "Nothing is left in memory here." : "No values yet. The first ones appear when a line makes them.").font(Type.body(13)).foregroundStyle(Ink.third).padding(.top, 20) }
                let w = g.size.width - 52, big = v.scene.tiles.count <= 6 && g.size.height > 330
                FlowMarksLayout(spacing: 14) { ForEach(v.scene.tiles) { t in TileView(v: v, t: t, width: w, big: big).spot("tile." + t.id).transition(Still.on ? .opacity : .scale(scale: 0.72, anchor: .leading).combined(with: .opacity)) } }
            }.padding(.horizontal, 26).padding(.vertical, 18).frame(maxWidth: .infinity, alignment: .topLeading)
        }.scrollIndicators(.never) }
    }
}
private struct Waiting: View {
    let v: Visualizer, f: TraceStory.Outer
    var body: some View {
        HStack(spacing: 12) { Text(f.name).font(Type.code(12, .medium)); Text(f.values).font(Type.code(11)).foregroundStyle(Ink.third).lineLimit(1).truncationMode(.tail); Spacer(minLength: 0); Text(v.support == .structure ? "from line \(f.line)" : "waits at line \(f.line)").font(Type.body(11)).foregroundStyle(Ink.third).fixedSize() }
            .foregroundStyle(Ink.second).padding(.horizontal, 14).frame(height: 32).background(RoundedRectangle(cornerRadius: 11, style: .continuous).fill(Ink.fill)).accessibilityElement(children: .combine)
    }
}
private struct TileView: View {
    let v: Visualizer, t: TraceStory.Tile, width: CGFloat; var big = false
    @State private var hover = false
    var body: some View {
        let lit = t.changed, c = t.value.isState ? Ink.warn : t.handed ? Ink.peach : Ink.ion
        VStack(alignment: .leading, spacing: 9) {
            HStack(spacing: 6) {
                ForEach(t.names, id: \.self) { n in Text(n).font(Type.code(big ? 13 : 12, .medium)).foregroundStyle(lit ? Ink.text : Ink.second).padding(.horizontal, t.names.count > 1 ? 8 : 0).padding(.vertical, t.names.count > 1 ? 3 : 0).background { if t.names.count > 1 { Capsule(style: .circular).fill(Ink.violet.opacity(0.2)) } } }
                if t.names.count > 1 { Text("same object").font(Type.body(11)).foregroundStyle(Ink.violet) }
                if !t.value.isState, !t.handed { Text(t.value.type).font(Type.body(11)).foregroundStyle(Ink.third).lineLimit(1) }
            }
            content
        }
        .padding(.horizontal, big ? 20 : 15).padding(.vertical, big ? 17 : 12).frame(minWidth: big ? 128 : 96, alignment: .leading)
        .background {
            let r = RoundedRectangle(cornerRadius: 17, style: .continuous)
            r.fill(Ink.raised).overlay(r.fill(LinearGradient(colors: [c.opacity(lit ? 0.15 : 0.0), .clear], startPoint: .topLeading, endPoint: .bottomTrailing)))
                .overlay(r.strokeBorder(lit ? AnyShapeStyle(LinearGradient(colors: [c, c.opacity(0.35)], startPoint: .topLeading, endPoint: .bottomTrailing)) : AnyShapeStyle(t.read ? Ink.ice.opacity(0.65) : Ink.line), style: StrokeStyle(lineWidth: lit ? 1.4 : 1, dash: t.value.isState ? [4, 4] : [])))
                .shadow(color: c.opacity(lit ? 0.34 : 0), radius: 20).shadow(color: .black.opacity(hover ? 0.22 : 0.10), radius: hover ? 14 : 6, y: hover ? 6 : 3)
        }
        .opacity(t.value.isState && !lit ? 0.6 : 1).scaleEffect(hover ? 1.012 : 1).animation(.quick, value: hover).onHover { hover = $0 }
        .contextMenu { Button("Go to its next change") { v.nextChange(of: t.id) }; Button("Go to its last change") { v.nextChange(of: t.id, back: true) } }
        .accessibilityElement(children: .ignore).accessibilityLabel("\(t.names.joined(separator: " and ")), \(t.value.type)").accessibilityValue("\(t.value.text)\(lit ? ", changed now" : "")").accessibilityAction(named: "Go to its next change") { v.nextChange(of: t.id) }
    }
    @ViewBuilder private var content: some View {
        let x = t.value, room = width - (big ? 40 : 30)
        if x.isState { Text(x.text).font(Type.body(15)).italic().foregroundStyle(Ink.warn) }
        else if let r = x.rows, !r.isEmpty { Grid2(rows: r, table: x.type.lowercased().contains("table") || x.type.lowercased().contains("row") || v.language == "sql", room: room) }
        else if let p = x.pairs, !p.isEmpty { Pairs(pairs: p, before: t.before?.pairs ?? [], fresh: t.changed, room: room, more: (x.count ?? 0) - p.count) }
        else if let c = x.cells { Row(t: t, cells: c, room: room, fresh: t.changed, big: big && c.count <= 12) }
        else if let n = Double(x.text), n.isFinite, x.text.count < 18 {
            HStack(alignment: .center, spacing: 14) {
                Text(x.text).font(Type.display(x.text.count > 9 ? 24 : big ? 46 : 34, .light)).monospacedDigit().contentTransition(.numericText(value: n)).fixedSize()
                if Set(t.history).count > 2 { Spark(h: t.history, lit: t.changed).frame(width: big ? 84 : 62, height: big ? 34 : 26) }
            }
        } else { let s = x.text; Text(s.count > 400 ? String(s.prefix(399)) + "…" : s).font(s.count < 16 ? Type.code(20) : Type.code(13)).lineLimit(8).frame(maxWidth: s.count < 60 ? nil : min(room, 520), alignment: .leading).fixedSize(horizontal: s.count < 60 && CGFloat(s.count) * 9 < room, vertical: true).contentTransition(.opacity) }
    }
}
/// How a number has moved so far.
private struct Spark: View {
    let h: [Double], lit: Bool
    var body: some View {
        Canvas { c, z in
            let lo = h.min()!, hi = max(h.max()!, lo + 1e-9), pts = h.enumerated().map { CGPoint(x: 3 + CGFloat($0) / CGFloat(max(1, h.count - 1)) * (z.width - 6), y: z.height - 3 - CGFloat(($1 - lo) / (hi - lo)) * (z.height - 6)) }
            var p = Path(); p.addLines(pts); c.stroke(p, with: .linearGradient(Gradient(colors: [Ink.ion.opacity(0.15), Ink.ion]), startPoint: .zero, endPoint: CGPoint(x: z.width, y: 0)), style: StrokeStyle(lineWidth: 1.6, lineCap: .round, lineJoin: .round))
            if let e = pts.last { c.fill(Path(ellipseIn: CGRect(x: e.x - 2.5, y: e.y - 2.5, width: 5, height: 5)), with: .color(Ink.text)) }
        }.accessibilityHidden(true)
    }
}

/// Moves on a curve instead of a straight line, so two cells trading places pass each other.
private struct Arc: ViewModifier, Animatable {
    var x: CGFloat, y: CGFloat
    let from: CGFloat, to: CGFloat
    nonisolated var animatableData: AnimatablePair<CGFloat, CGFloat> { get { .init(x, y) } set { x = newValue.first; y = newValue.second } }
    func body(content: Content) -> some View { let d = to - from, p = abs(d) < 1 ? 0 : min(1, max(0, (x - from) / d)); return content.offset(x: x, y: y - sin(p * .pi) * (d > 0 ? 30 : -30)) }
}
private struct Row: View {
    let t: TraceStory.Tile, cells: [String], room: CGFloat, fresh: Bool, big: Bool
    var body: some View {
        let longest = cells.prefix(400).map(\.count).max() ?? 1, w = min(max(big ? 58 : 40, CGFloat(longest) * (big ? 13 : 9.6) + 18), 190), step = w + 6, cols = max(1, min(cells.count, Int((room + 6) / step))), old0 = Set(t.was)
        let spot = t.pointers.first { $0.exact }?.at ?? t.cells.firstIndex { fresh && !t.was.isEmpty && !old0.contains($0) } ?? t.pointers.first?.at ?? 0
        let lines = max(1, 24 / cols + 1), top = cells.count <= cols * (lines + 1) ? 0 : max(0, min((cells.count - 1) / cols - lines + 1, spot / cols - 1)) * cols, shown = Array(cells.dropFirst(top).prefix(top == 0 && cells.count <= cols * (lines + 1) ? cells.count : cols * lines)), rows = (max(1, shown.count) + cols - 1) / cols
        let ptr = !t.pointers.isEmpty, h: CGFloat = big ? 58 : 40, line = h + 17 + (ptr ? 21 : 0) + 6
        let was = Dictionary(t.was.enumerated().map { ($1, $0 - top) }, uniquingKeysWith: { a, _ in a })
        func x(_ i: Int) -> CGFloat { CGFloat(i % cols) * step }; func y(_ i: Int) -> CGFloat { CGFloat(i / cols) * line }
        return VStack(alignment: .leading, spacing: 4) {
            if shown.isEmpty { Text("empty").font(Type.body(14)).foregroundStyle(Ink.third).frame(height: 30) }
            else {
                ZStack(alignment: .topLeading) {
                    ForEach(shown.indices, id: \.self) { i in
                        RoundedRectangle(cornerRadius: 10, style: .continuous).fill(Ink.fill).frame(width: w, height: h).offset(x: x(i), y: y(i))
                        Text("\(i + top + t.first)").font(Type.body(10)).monospacedDigit().foregroundStyle(Ink.third).frame(width: w).offset(x: x(i), y: y(i) + h + 2)
                    }
                    ForEach(Array(zip(t.cells.dropFirst(top), shown).enumerated()), id: \.element.0) { i, c in
                        let old = was[c.0], moved = fresh && old != nil && old != i, new = fresh && old == nil && !t.was.isEmpty || fresh && t.before == nil
                        Text(c.1.isEmpty ? "“ ”" : c.1).font(Type.code(big ? 21 : 15, moved || new ? .semibold : .regular)).lineLimit(1).truncationMode(.tail).padding(.horizontal, 6).frame(width: w, height: h)
                            .background(RoundedRectangle(cornerRadius: 10, style: .continuous).fill(moved ? Ink.peach.opacity(0.3) : new ? Ink.ion.opacity(0.26) : Ink.text.opacity(0.055))).overlay(RoundedRectangle(cornerRadius: 10, style: .continuous).strokeBorder(moved ? Ink.peach : new ? Ink.ion : .clear, lineWidth: 1.2))
                            .modifier(Arc(x: x(i), y: y(i), from: x(moved ? max(0, min(old!, shown.count - 1)) : i), to: x(i))).zIndex(moved ? 2 : 1)
                            .transition(Still.on ? .opacity : .asymmetric(insertion: .scale(scale: 0.4).combined(with: .opacity), removal: .opacity))
                    }
                    ForEach(t.pointers.filter { shown.indices.contains($0.at - top) }, id: \.label) { p in
                        let same = t.pointers.filter { $0.at == p.at }, k = same.firstIndex(of: p) ?? 0
                        HStack(spacing: 2) { if k == 0 { Image(systemName: "arrowtriangle.up.fill").font(.system(size: 6)) }; Text(k > 0 ? "· \(p.label)" : p.label).font(Type.code(11, .medium)) }.foregroundStyle(p.exact ? Ink.ion : Ink.third).fixedSize()
                            .offset(x: x(p.at - top) + 5 + CGFloat(same.prefix(k).reduce(0) { $0 + $1.label.count * 7 + 14 }), y: y(p.at - top) + h + 18)
                    }
                }.frame(width: CGFloat(cols) * step - 6, height: CGFloat(rows) * line - 6, alignment: .topLeading)
            }
            if let n = Optional(t.value.count ?? cells.count), n > shown.count, !shown.isEmpty { Text("Places \(top + t.first) to \(top + shown.count - 1 + t.first) of \(n)\(n > cells.count ? ". The first \(cells.count) are recorded." : "")").font(Type.body(11)).foregroundStyle(Ink.third) }
        }
    }
}
private struct Pairs: View {
    let pairs: [[String]], before: [[String]], fresh: Bool, room: CGFloat, more: Int
    var body: some View {
        let old = Dictionary(before.filter { $0.count > 1 }.map { ($0[0], $0[1]) }, uniquingKeysWith: { a, _ in a })
        VStack(alignment: .leading, spacing: 5) {
            ForEach(Array(pairs.prefix(24)), id: \.first) { p in
                let k = p.first ?? "", x = p.count > 1 ? p[1] : "", now = fresh && old[k] != x
                HStack(spacing: 9) {
                    Text(k).font(Type.code(13)).foregroundStyle(Ink.second).lineLimit(1)
                    Capsule(style: .circular).fill(now ? AnyShapeStyle(Ink.film) : AnyShapeStyle(Ink.line)).frame(width: now ? 26 : 16, height: now ? 2 : 1)
                    Text(x).font(Type.code(15, now ? .semibold : .regular)).lineLimit(2).contentTransition(Double(x) == nil ? .opacity : .numericText(value: Double(x)!))
                }.padding(.horizontal, 10).padding(.vertical, 6).background(RoundedRectangle(cornerRadius: 10, style: .continuous).fill(now ? Ink.ion.opacity(0.2) : Ink.fill)).frame(maxWidth: min(room, 460), alignment: .leading)
                    .transition(Still.on ? .opacity : .move(edge: .leading).combined(with: .opacity))
            }
            if more > 0 || pairs.count > 24 { Text("\(more + max(0, pairs.count - 24)) more").font(Type.body(11)).foregroundStyle(Ink.third) }
        }
    }
}
/// A table or a grid. Rows keep their identity, so filtering and sorting can be watched.
private struct Grid2: View {
    let rows: [[String]], table: Bool, room: CGFloat
    private struct Item: Identifiable { let id: String, cells: [String] }
    var body: some View {
        let head = table ? rows.first : nil, body = Array((table ? Array(rows.dropFirst()) : rows).prefix(40)), n = rows.map(\.count).max() ?? 0
        let w = (0..<n).map { c in min(200, CGFloat(rows.map { $0.indices.contains(c) ? $0[c].count : 0 }.max() ?? 1) * 8.4 + (table ? 26 : 18)) }, fit = min(1, room / max(1, w.reduce(0, +)))
        var seen: [String: Int] = [:]; let items = body.enumerated().map { i, r -> Item in if !table { return Item(id: "\(i)", cells: r) }; let k = r.joined(separator: "\u{1}"); seen[k, default: 0] += 1; return Item(id: "\(k)#\(seen[k]!)", cells: r) }
        return ScrollView(.horizontal) { VStack(alignment: .leading, spacing: table ? 3 : 4) {
            if let head { HStack(spacing: 0) { ForEach(head.indices, id: \.self) { c in Text(head[c]).font(Type.body(12, .semibold)).foregroundStyle(Ink.second).lineLimit(1).padding(.horizontal, 10).frame(width: w[c], alignment: .leading) } }.frame(height: 26) }
            ForEach(items) { r in HStack(spacing: table ? 0 : 4) { ForEach(r.cells.indices, id: \.self) { c in
                Text(r.cells[c]).font(Type.code(13)).lineLimit(1).padding(.horizontal, table ? 10 : 4).frame(width: w[c], height: 30, alignment: table ? .leading : .center).background { if !table { RoundedRectangle(cornerRadius: 8).fill(Ink.fill) } }.contentTransition(.opacity)
            } }.background { if table { RoundedRectangle(cornerRadius: 9, style: .continuous).fill(Ink.fill) } }.transition(Still.on ? .opacity : .asymmetric(insertion: .move(edge: .top).combined(with: .opacity), removal: .move(edge: .trailing).combined(with: .opacity))) }
            if items.isEmpty { Text("no rows").font(Type.body(13)).foregroundStyle(Ink.third).frame(height: 30) }
        } }.scrollIndicators(.never).scrollDisabled(fit == 1).frame(maxWidth: min(room, w.reduce(0, +) + (table ? 0 : CGFloat(n) * 4)))
    }
}

// MARK: Path
/// The program as a road: straight on, over a jump on the right, back round a loop on the left.
private struct PathLens: View {
    let v: Visualizer
    @State private var born = Date.distantPast
    @State private var on = false
    var body: some View {
        if let st = v.story {
            let lines = st.path(at: v.step), at = Dictionary(uniqueKeysWithValues: lines.enumerated().map { ($1, $0) }), heat = st.heat(upTo: v.step), jumps = st.jumps(upTo: v.step), h: CGFloat = lines.count > 14 ? 38 : 50
            ScrollViewReader { sp in ScrollView {
                ZStack(alignment: .topLeading) {
                    TimelineView(.animation(minimumInterval: 1 / 60, paused: !on)) { t in Canvas { c, z in roads(c, z, at, jumps, h, on ? min(1, t.date.timeIntervalSince(born) / span) : 1) } }.accessibilityHidden(true)
                    VStack(spacing: 0) { ForEach(lines, id: \.self) { n in stop(n, heat[n] ?? 0, st).frame(height: h).id(n) } }.padding(.leading, 118).padding(.trailing, 96)
                }.frame(height: CGFloat(lines.count) * h).padding(.vertical, 18)
            }.scrollIndicators(.never).onChange(of: v.scene.line) { if CGFloat(lines.count) * h > 380 { withAnimation(.settle) { sp.scrollTo(v.scene.line, anchor: .center) } } } }
            .task(id: v.flight) { guard v.flight > 0, !Still.on else { return }; born = .now; on = true; try? await Task.sleep(for: .seconds(span + 0.05)); if !Task.isCancelled { on = false } }
        }
    }
    private var span: Double { max(0.25, min(0.9, 0.8 / v.speed)) }
    private func stop(_ n: Int, _ k: Int, _ st: TraceStory) -> some View {
        let here = n == v.scene.line, text = st.trace.lines.indices.contains(n - 1) ? st.trace.lines[n - 1] : ""
        return Button { if let i = (st.trace.steps.indices.first { $0 > v.step && st.trace.steps[$0].line == n } ?? st.trace.steps.firstIndex { $0.line == n }) { v.jump(to: i) } } label: {
            HStack(spacing: 11) {
                Text("\(n)").font(Type.body(11)).monospacedDigit().foregroundStyle(here ? Ink.ion : Ink.third).frame(width: 22, alignment: .trailing)
                Color.clear.frame(height: 20).overlay(alignment: .leading) { CodeText(code: text, language: v.language, size: 13).fixedSize() }.clipped()
                if k > 0 { Text(k == 1 ? "once" : "\(k) times").font(Type.body(11)).monospacedDigit().foregroundStyle(here ? Ink.text : Ink.third).contentTransition(.numericText(value: Double(k))).fixedSize() }
            }.padding(.horizontal, 12).frame(height: 32).background(RoundedRectangle(cornerRadius: 11, style: .continuous).fill(here ? Ink.raised : Ink.fill.opacity(k > 0 ? 1 : 0.4)).shadow(color: Ink.ion.opacity(here ? 0.35 : 0), radius: 14)).overlay(RoundedRectangle(cornerRadius: 11, style: .continuous).strokeBorder(here ? Ink.ion : .clear, lineWidth: 1.3)).opacity(k > 0 || here ? 1 : 0.5).contentShape(Rectangle())
        }.buttonStyle(.plain).accessibilityLabel("Line \(n), \(text), ran \(k) times\(here ? ", running now" : "")").help("Go to the next time this line runs")
    }
    private func roads(_ g: GraphicsContext, _ z: CGSize, _ at: [Int: Int], _ jumps: [TraceStory.Jump: Int], _ h: CGFloat, _ p: Double) {
        func mid(_ n: Int) -> CGFloat { CGFloat(at[n]!) * h + h / 2 }
        func road(_ a: Int, _ b: Int) -> Path {
            var q = Path(); let ya = mid(a), yb = mid(b), d = at[b]! - at[a]!
            if d == 1 { q.move(to: CGPoint(x: 140, y: ya + 16)); q.addLine(to: CGPoint(x: 140, y: yb - 16)) }
            else if d > 1 { let x = z.width - 96, w = min(80, 22 + CGFloat(d) * 11); q.move(to: CGPoint(x: x, y: ya)); q.addCurve(to: CGPoint(x: x, y: yb), control1: CGPoint(x: x + w, y: ya), control2: CGPoint(x: x + w, y: yb)) }
            else if d == 0 { q.move(to: CGPoint(x: 118, y: ya + 7)); q.addCurve(to: CGPoint(x: 118, y: ya - 7), control1: CGPoint(x: 72, y: ya + 24), control2: CGPoint(x: 72, y: ya - 24)) }
            else { let w = min(104, 30 + CGFloat(-d) * 17); q.move(to: CGPoint(x: 118, y: ya)); q.addCurve(to: CGPoint(x: 118, y: yb), control1: CGPoint(x: 118 - w, y: ya), control2: CGPoint(x: 118 - w, y: yb)) }
            return q
        }
        let top = Double(jumps.values.max() ?? 1)
        for (j, k) in jumps where at[j.from] != nil && at[j.to] != nil { let back = j.to <= j.from, s = 0.25 + 0.5 * Double(k) / top; g.stroke(road(j.from, j.to), with: .color((back ? Ink.peach : Ink.ice).opacity(s)), style: StrokeStyle(lineWidth: 1.2 + 2.2 * Double(k) / top, lineCap: .round)) }
        guard let n = v.scene.next, v.scene.event == "line", at[v.scene.line] != nil, at[n] != nil else { return }
        let r = road(v.scene.line, n), c = n <= v.scene.line ? Ink.peach : Ink.ion
        g.drawLayer { l in l.addFilter(.blur(radius: 6)); l.opacity = 0.8; l.stroke(r.trimmedPath(from: max(0, p - 0.5), to: p), with: .color(c), style: StrokeStyle(lineWidth: 5, lineCap: .round)) }
        g.stroke(r.trimmedPath(from: 0, to: p), with: .color(c), style: StrokeStyle(lineWidth: 2.4, lineCap: .round))
        if let e = r.trimmedPath(from: 0, to: max(0.02, p)).currentPoint { g.fill(Path(ellipseIn: CGRect(x: e.x - 4, y: e.y - 4, width: 8, height: 8)), with: .color(Ink.text)); g.fill(Path(ellipseIn: CGRect(x: e.x - 2, y: e.y - 2, width: 4, height: 4)), with: .color(c)) }
    }
}

// MARK: Calls
/// Who called whom. Open calls glow; a finished one shows what it handed back.
private struct CallsLens: View {
    let v: Visualizer
    @State private var spot = ScrollPosition()
    private struct Placed: Identifiable { let c: TraceStory.Call, x: CGFloat, y: CGFloat, open: Bool, now: Bool; var id: Int { c.id } }
    var body: some View {
        if let st = v.story {
            let (cs, hidden) = st.tree(at: v.step), (flat, size) = place(cs)
            GeometryReader { g in
                let z = max(0.68, min(1, g.size.width / size.width, g.size.height / size.height)), dx = max(0, (g.size.width / z - size.width) / 2)
                let all = flat.map { Placed(c: $0.c, x: $0.x + dx, y: $0.y, open: $0.open, now: $0.now) }, live = all.last { $0.now }
                let goal = CGPoint(x: max(0, (live?.x ?? 0) * z - g.size.width / 2), y: max(0, (live?.y ?? 0) * z - g.size.height * 0.62))
                ScrollView([.horizontal, .vertical]) {
                    ZStack(alignment: .topLeading) {
                        ForEach(all) { n in if let p = n.c.parent, let q = all.first(where: { $0.id == p }) { Link(a: CGPoint(x: q.x, y: q.y + 24), b: CGPoint(x: n.x, y: n.y - 24)).stroke(n.open ? AnyShapeStyle(LinearGradient(colors: [Ink.ion, Ink.ice], startPoint: .top, endPoint: .bottom)) : AnyShapeStyle(n.c.failed ? Ink.fail.opacity(0.6) : Ink.peach.opacity(0.4)), style: StrokeStyle(lineWidth: n.open ? 2 : 1.4, lineCap: .round, dash: n.open ? [] : [3, 5])).transition(.opacity) } }
                        ForEach(all) { n in node(n).position(x: n.x, y: n.y).transition(Still.on ? .opacity : .scale(scale: 0.5).combined(with: .opacity)) }
                    }.frame(width: max(size.width, g.size.width / z - 2), height: max(size.height, g.size.height / z - 2), alignment: .topLeading).scaleEffect(z, anchor: .topLeading).frame(width: max(size.width * z, g.size.width - 2), height: max(size.height * z, g.size.height - 2), alignment: .topLeading)
                }.scrollIndicators(.never).scrollPosition($spot).onChange(of: goal, initial: true) { withAnimation(.settle) { spot.scrollTo(point: goal) } }
            }
            .overlay(alignment: .bottomLeading) { if hidden > 0 { Text("\(hidden) finished calls are folded away").font(Type.body(11)).foregroundStyle(Ink.third).padding(.leading, 26).padding(.bottom, 8) } }
        }
    }
    private func node(_ n: Placed) -> some View {
        let c = n.c, shape = v.support == .structure, back = !n.open && !shape ? c.back : nil
        return Button { v.jump(to: c.start) } label: {
            VStack(spacing: 2) {
                Text(c.id == 0 || shape ? c.name : "\(c.name)(\(c.given))").font(Type.code(12, n.now ? .semibold : .medium)).lineLimit(1).foregroundStyle(n.open ? Ink.text : Ink.second)
                if let back, !back.isEmpty { Text("gives \(back.count > 16 ? String(back.prefix(15)) + "…" : back)").font(Type.body(12, .medium)).foregroundStyle(Ink.peach).lineLimit(1) } else if c.id > 0 { Text(c.failed && !n.open ? "stopped by an error" : shape ? (n.open ? "open" : "closed") : n.open ? (n.now ? "running" : "waiting") : "done").font(Type.body(11)).foregroundStyle(c.failed && !n.open ? Ink.fail : n.now ? Ink.ion : Ink.third) }
            }.padding(.horizontal, 13).frame(minWidth: 84, minHeight: 46).background(RoundedRectangle(cornerRadius: 15, style: .continuous).fill(Ink.raised).shadow(color: Ink.ion.opacity(n.now ? 0.42 : 0), radius: 18)).overlay(RoundedRectangle(cornerRadius: 15, style: .continuous).strokeBorder(n.now ? Ink.ion : n.open ? Ink.ion.opacity(0.35) : Ink.line, lineWidth: n.now ? 1.5 : 1)).opacity(n.open ? 1 : 0.85)
        }.buttonStyle(.plain).fixedSize().accessibilityLabel("\(c.name) \(c.given), \(n.open ? (n.now ? "running" : "waiting") : "finished, gives \(c.back ?? "nothing")")").help("Go to the start of this call")
    }
    private func place(_ cs: [TraceStory.Call]) -> ([Placed], CGSize) {
        var kids: [Int: [TraceStory.Call]] = [:]; for c in cs { if let p = c.parent { kids[p, default: []].append(c) } }
        func width(_ c: TraceStory.Call) -> CGFloat { CGFloat(max(c.name.count + c.given.count + 2, 9)) * 7.6 + 44 }
        var out: [Placed] = [], x: CGFloat = 26, deep = 0; let i = v.step, live = cs.last { $0.start <= i && ($0.end.map { $0 >= i } ?? true) }?.id
        func go(_ c: TraceStory.Call, _ d: Int) -> CGFloat {
            deep = max(deep, d); let k = kids[c.id] ?? [], w = width(c), left = x; var mid: CGFloat
            if k.isEmpty { mid = x + w / 2; x += w } else { let m = k.map { go($0, d + 1) }; mid = (m.first! + m.last!) / 2; if mid - w / 2 < left { let s = left - (mid - w / 2); mid += s; x = max(x, mid + w / 2) } else { x = max(x, mid + w / 2) } }
            let open = c.start <= i && (c.end.map { $0 >= i } ?? true); out.append(Placed(c: c, x: mid, y: 46 + CGFloat(d) * 84, open: open, now: c.id == live)); return mid
        }
        if let r = cs.first { _ = go(r, 0) }
        return (out.sorted { $0.id < $1.id }, CGSize(width: x + 26, height: 92 + CGFloat(deep) * 84))
    }
    private struct Link: Shape {
        var a: CGPoint, b: CGPoint
        nonisolated var animatableData: AnimatablePair<CGPoint.AnimatableData, CGPoint.AnimatableData> { get { .init(a.animatableData, b.animatableData) } set { a.animatableData = newValue.first; b.animatableData = newValue.second } }
        nonisolated func path(in r: CGRect) -> Path { Path { $0.move(to: a); let m = (a.y + b.y) / 2; $0.addCurve(to: b, control1: CGPoint(x: a.x, y: m), control2: CGPoint(x: b.x, y: m)) } }
    }
}
