import MasteryCore
import SwiftUI

extension VizFrame.Role {
    var tint: Color { switch self { case .idle: Ink.text; case .active: Ink.ion; case .compare: Ink.ice; case .done: Ink.pass; case .window: Ink.ion; case .rejected: Ink.third; case .pivot: Ink.peach; case .frontier: Ink.violet } }
    var wash: Double { switch self { case .idle, .rejected: 0; case .window: 0.10; case .done: 0.12; default: 0.20 } }
    var word: String { switch self { case .idle: ""; case .active: "current"; case .compare: "compared"; case .done: "finished"; case .window: "in range"; case .rejected: "ruled out"; case .pivot: "pivot"; case .frontier: "waiting" } }
}

/// Reference algorithms, one honest step at a time. Every frame is computed from the learner's own input.
struct VisualView: View {
    @Environment(AppModel.self) private var app
    @State private var id = ""
    @State private var input = VizInput()
    @State private var frames: [VizFrame] = []
    @State private var step = 0
    @State private var numbers = ""
    @State private var edges = ""
    @State private var problem: String?
    @State private var seed: UInt64 = 1
    @State private var playing = false
    @State private var speed = 2.0
    @State private var ask = false
    @State private var asking = false
    @State private var guess = ""
    @State private var said: String?
    @State private var asText = false
    @State private var linkFrom: Int?
    private var a: VizAlgorithm { VisualLab.all.first { $0.id == id } ?? VisualLab.all[0] }
    private var f: VizFrame? { frames.indices.contains(step) ? frames[step] : nil }
    var body: some View {
        HStack(spacing: 0) {
            ScrollView { VStack(alignment: .leading, spacing: 0) { ForEach(VisualLab.all) { x in Button { pick(x) } label: { Text(x.title).font(Type.body(13.5, x.id == id ? .semibold : .regular)).foregroundStyle(x.id == id ? Ink.text : Ink.second) }.buttonStyle(RowButton(selected: x.id == id)) } }.padding(.horizontal, 12).padding(.top, 54).padding(.bottom, 24) }.scrollIndicators(.never).frame(width: 200)
            VStack(alignment: .leading, spacing: 0) {
                HStack(alignment: .top, spacing: 30) {
                    VStack(alignment: .leading, spacing: 8) { Text(a.title).font(Type.display(30)); Text(a.idea).font(Type.body(14)).foregroundStyle(Ink.second).fixedSize(horizontal: false, vertical: true) }.frame(maxWidth: 420, alignment: .leading)
                    Spacer(minLength: 0); inputs
                }.padding(.top, 34).padding(.horizontal, 36)
                if let p = problem { Label(p, systemImage: "hand.raised").font(Type.body(13)).foregroundStyle(Ink.warn).padding(.horizontal, 36).padding(.top, 12).transition(.opacity) }
                HStack(alignment: .top, spacing: 0) {
                    ZStack { if asText { events } else if let f { VizStage(f: f, hidden: asking, onNode: node).padding(.horizontal, 36) } }.frame(maxWidth: .infinity, maxHeight: .infinity)
                    code.frame(width: 260)
                }.frame(maxHeight: .infinity)
                foot
            }.hairline(.leading)
        }
        .onAppear { if !app.visual.isEmpty { id = app.visual }; if frames.isEmpty { pick(a) } }.onChange(of: app.visual) { if let x = VisualLab.all.first(where: { $0.id == app.visual }) { pick(x) } }
        .task(id: playing) { while playing, !Task.isCancelled { try? await Task.sleep(for: .seconds(1 / speed)); if Task.isCancelled { return }; if asking { continue }; if step >= frames.count - 1 { playing = false } else { go(1) } } }
        .focusable().focusEffectDisabled().onKeyPress(.rightArrow) { go(1); return .handled }.onKeyPress(.leftArrow) { go(-1); return .handled }.onKeyPress(.space) { playing.toggle(); return .handled }
    }

    // MARK: Actions
    private func pick(_ x: VizAlgorithm) { id = x.id; app.visual = x.id; load(x.example) }
    private func load(_ i: VizInput) {
        input = i; numbers = i.numbers.map(String.init).joined(separator: " "); edges = i.edges.map { a.shape == .weighted ? "\($0.a)-\($0.b):\($0.w)" : "\($0.a)-\($0.b)" }.joined(separator: " "); refresh()
    }
    private func refresh() { playing = false; asking = false; said = nil; problem = a.problem(with: input); if problem == nil { withAnimation(.settle) { frames = a.run(input); step = 0 } } }
    private func parse() {
        let n = numbers.split(whereSeparator: { $0 == " " || $0 == "," }), v = n.compactMap { Int($0) }
        if v.count != n.count { problem = "Only whole numbers, separated by spaces."; return }
        input.numbers = v
        var e: [VizInput.Edge] = []
        for p in edges.split(whereSeparator: { $0 == " " || $0 == "," }) { guard let m = String(p).wholeMatch(of: /(\d+)-(\d+)(?::(-?\d+))?/), let x = Int(m.1), let y = Int(m.2) else { problem = "Write edges like 0-1 or 0-1:4."; return }; e.append(.init(x, y, m.3.flatMap { Int($0) } ?? 1)) }
        input.edges = e; if isGraph { input.n = max(input.n, (e.flatMap { [$0.a, $0.b] }.max() ?? 0) + 1); input.start = min(input.start, input.n - 1); input.goal = min(input.goal, input.n - 1) }
        refresh()
    }
    private func go(_ d: Int) {
        let to = min(frames.count - 1, max(0, step + d)); guard to != step else { return }
        if ask, d > 0, !asking { asking = true; guess = ""; said = nil; return }
        if asking { said = guess.isEmpty ? nil : guess; asking = false } else { said = nil }
        withAnimation(.settle) { step = to }
    }
    private var isGraph: Bool { [.graph, .weighted, .dag].contains(a.shape) }
    /// Click a node to start there. Drag from one to another to join or separate them.
    private func node(_ from: Int, _ to: Int?) {
        guard isGraph else { return }
        if let to, to != from { if let i = input.edges.firstIndex(where: { Set([$0.a, $0.b]) == Set([from, to]) }) { input.edges.remove(at: i) } else { input.edges.append(.init(from, to, a.shape == .weighted ? 3 : 1)) } } else { input.start = from }
        load(input)
    }

    // MARK: Parts
    @ViewBuilder private var inputs: some View {
        VStack(alignment: .trailing, spacing: 8) {
            HStack(spacing: 8) {
                switch a.shape {
                case .numbers, .numbersTarget: field("Values", $numbers, 190)
                case .graph, .weighted, .dag: field(a.shape == .weighted ? "Edges, from-to:weight" : "Edges", $edges, 230)
                case .single: EmptyView()
                }
                if a.shape == .single || a.shape == .numbersTarget { Stepper(value: Binding(get: { input.target }, set: { input.target = $0; refresh() }), in: -99...999) { Text("\(a.targetLabel.isEmpty ? "Target" : a.targetLabel) \(input.target)").font(Type.body(13)).monospacedDigit() } }
            }
            HStack(spacing: 4) {
                if isGraph { Stepper(value: Binding(get: { input.start }, set: { input.start = $0; refresh() }), in: 0...max(0, input.n - 1)) { Text("Start \(input.start)").font(Type.body(12)) }; if a.id == "bfs" || a.id == "dijkstra" { Stepper(value: Binding(get: { input.goal }, set: { input.goal = $0; refresh() }), in: 0...max(0, input.n - 1)) { Text("Goal \(input.goal)").font(Type.body(12)) } } }
                Button("Random") { seed += 1; load(a.random(seed: seed)) }.buttonStyle(BareButton()).help("Example number \(seed + 1)"); Button("Reset") { load(a.example) }.buttonStyle(BareButton())
            }.font(Type.body(13))
        }
    }
    private func field(_ l: String, _ t: Binding<String>, _ w: CGFloat) -> some View { TextField(l, text: t).textFieldStyle(.plain).font(Type.code(13)).padding(.horizontal, 12).frame(width: w, height: 32).background(RoundedRectangle(cornerRadius: 10).fill(Ink.fill)).onSubmit(parse).accessibilityLabel(l) }
    private var code: some View {
        VStack(alignment: .leading, spacing: 3) {
            ForEach(Array(a.pseudocode.enumerated()), id: \.offset) { i, l in Text(l).font(Type.code(12.5)).foregroundStyle(!asking && f?.line == i + 1 ? Ink.text : Ink.third).padding(.vertical, 3).padding(.horizontal, 10).frame(maxWidth: .infinity, alignment: .leading).background(RoundedRectangle(cornerRadius: 7).fill(Ink.ion.opacity(!asking && f?.line == i + 1 ? 0.12 : 0))) }
            if let f, !asking { ForEach(Array(f.lists.enumerated()), id: \.offset) { _, l in VStack(alignment: .leading, spacing: 6) { Text(l.name).font(Type.body(12)).foregroundStyle(Ink.second); FlowRow(items: l.items.isEmpty ? ["empty"] : l.items, dim: l.items.isEmpty) }.padding(.top, 14).padding(.leading, 10) } }
        }.padding(.trailing, 24).padding(.top, 34)
    }
    private var events: some View { ScrollViewReader { p in ScrollView { LazyVStack(alignment: .leading, spacing: 0) { ForEach(frames) { x in Button { step = x.id } label: { HStack(alignment: .firstTextBaseline, spacing: 12) { Text("\(x.id + 1)").font(Type.code(12)).foregroundStyle(Ink.third).frame(width: 28, alignment: .trailing); Text(x.caption).font(Type.body(13.5)).multilineTextAlignment(.leading) } }.buttonStyle(RowButton(selected: x.id == step)).id(x.id) } }.padding(24) }.onChange(of: step) { p.scrollTo(step, anchor: .center) } } }
    private var foot: some View {
        VStack(alignment: .leading, spacing: 12) {
            if asking {
                HStack(spacing: 12) { Text("What happens next?").font(Type.body(17, .medium)); TextField("Your guess", text: $guess).textFieldStyle(.plain).font(Type.body(16)).foregroundStyle(Ink.ion).onSubmit { go(1) }; Button("Show me") { go(1) }.buttonStyle(QuietButton()) }.frame(minHeight: 48)
            } else {
                VStack(alignment: .leading, spacing: 4) {
                    Text(f?.caption ?? "").font(Type.body(17, .medium)).contentTransition(.opacity).fixedSize(horizontal: false, vertical: true)
                    if let s = said { Text("You said: \(s)").font(Type.body(13)).foregroundStyle(Ink.ion) } else if let i = f?.invariant, !i.isEmpty { Text("Always true: \(i)").font(Type.body(13)).foregroundStyle(Ink.second) }
                }.frame(minHeight: 48, alignment: .topLeading)
            }
            HStack(spacing: 14) {
                Button { if step == frames.count - 1 { step = 0 }; playing.toggle() } label: { Image(systemName: playing ? "pause.fill" : "play.fill").frame(width: 28, height: 28).background(Circle().fill(Ink.fill)) }.buttonStyle(.plain).accessibilityLabel(playing ? "Pause" : "Play")
                Button { go(-1) } label: { Image(systemName: "chevron.left") }.buttonStyle(BareButton()).disabled(step == 0).accessibilityLabel("Back")
                Slider(value: Binding(get: { Double(step) }, set: { asking = false; said = nil; step = Int($0.rounded()) }), in: 0...Double(max(1, frames.count - 1))).tint(Ink.ion).accessibilityLabel("Step")
                Button { go(1) } label: { Image(systemName: "chevron.right") }.buttonStyle(BareButton()).disabled(step >= frames.count - 1).accessibilityLabel("Next")
                Text("\(step + 1) of \(frames.count)").font(Type.body(12)).monospacedDigit().foregroundStyle(Ink.second).frame(width: 74, alignment: .trailing)
                Menu("\(speed.formatted())×") { ForEach([0.5, 1, 2, 4, 8], id: \.self) { v in Button("\(v.formatted()) steps a second") { speed = v } } }.menuStyle(.borderlessButton).menuIndicator(.hidden).fixedSize().font(Type.body(12))
                Toggle("Ask me first", isOn: $ask).toggleStyle(.checkbox).font(Type.body(12)); Toggle("As text", isOn: $asText).toggleStyle(.checkbox).font(Type.body(12))
            }
            Text("Reference visualization. It follows this app's own algorithm, not your program.\(isGraph ? " Click a node to start there. Drag between nodes to add or remove an edge." : "")").font(Type.body(11.5)).foregroundStyle(Ink.third)
        }.padding(.horizontal, 36).padding(.vertical, 18).hairline(.top)
    }
}
struct FlowRow: View { let items: [String]; var dim = false
    var body: some View { FlowMarksLayout(spacing: 5) { ForEach(Array(items.enumerated()), id: \.offset) { _, t in Text(t).font(Type.code(12)).foregroundStyle(dim ? Ink.third : Ink.text).padding(.horizontal, dim ? 0 : 8).padding(.vertical, 3).background(Capsule(style: .circular).fill(dim ? .clear : Ink.fill)) } } } }
/// Wraps small items onto as many rows as they need.
struct FlowMarksLayout: Layout {
    var spacing: CGFloat = 6
    func sizeThatFits(proposal p: ProposedViewSize, subviews: Subviews, cache: inout ()) -> CGSize { lay(p.width ?? 400, subviews).0 }
    func placeSubviews(in b: CGRect, proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) { for (s, p) in zip(subviews, lay(b.width, subviews).1) { s.place(at: CGPoint(x: b.minX + p.x, y: b.minY + p.y), proposal: .unspecified) } }
    private func lay(_ w: CGFloat, _ v: Subviews) -> (CGSize, [CGPoint]) { var x: CGFloat = 0, y: CGFloat = 0, h: CGFloat = 0, m: CGFloat = 0, out: [CGPoint] = []; for s in v { let z = s.sizeThatFits(.unspecified); if x > 0, x + z.width > w { x = 0; y += h + spacing; h = 0 }; out.append(CGPoint(x: x, y: y)); x += z.width + spacing; h = max(h, z.height); m = max(m, x - spacing) }; return (CGSize(width: m, height: y + h), out) }
}

/// Draws one frame: cells, pointers, graph and table, with room to breathe.
struct VizStage: View {
    let f: VizFrame; var hidden = false; var onNode: (Int, Int?) -> Void = { _, _ in }
    @State private var drag: (from: Int, at: CGPoint)?
    var body: some View {
        GeometryReader { g in
            VStack(alignment: .leading, spacing: 30) {
                Spacer(minLength: 0)
                if !f.array.isEmpty { row(f.array, f.arrayLabel, g.size.width, pointers: true) }
                if !f.second.isEmpty { row(f.second, f.secondLabel, g.size.width, pointers: false) }
                if !f.nodes.isEmpty { graph.frame(height: min(g.size.height * (f.array.isEmpty && f.table == nil ? 0.92 : 0.55), 460)) }
                if let t = f.table { table(t, g.size) }
                if !f.result.isEmpty { HStack(alignment: .firstTextBaseline, spacing: 12) { Text("Result").font(Type.body(13)).foregroundStyle(Ink.second); Text(f.result).font(f.result.count < 14 ? Type.display(34) : Type.code(15)).contentTransition(.numericText()) } }
                Spacer(minLength: 0)
            }.frame(width: g.size.width, height: g.size.height, alignment: .leading).opacity(hidden ? 0.45 : 1)
        }
    }
    private func row(_ c: [VizFrame.Cell], _ label: String, _ w: CGFloat, pointers: Bool) -> some View {
        let s = min(58, max(26, (w - CGFloat(c.count - 1) * 7) / CGFloat(max(1, c.count))))
        return VStack(alignment: .leading, spacing: 9) {
            if !label.isEmpty { Text(label).font(Type.body(12)).foregroundStyle(Ink.second) }
            HStack(spacing: 7) { ForEach(Array(c.enumerated()), id: \.offset) { i, x in
                VStack(spacing: 7) {
                    Text(x.text).font(Type.code(s > 40 ? 17 : 12, .medium)).minimumScaleFactor(0.5).lineLimit(1).contentTransition(.numericText()).foregroundStyle(x.role.tint.opacity(x.role == .rejected ? 0.7 : 1)).frame(width: s, height: s)
                        .background(RoundedRectangle(cornerRadius: s * 0.26).fill(x.role == .idle ? Ink.fill : x.role.tint.opacity(x.role.wash))).overlay(RoundedRectangle(cornerRadius: s * 0.26).strokeBorder(x.role.tint.opacity([.active, .compare, .pivot].contains(x.role) ? 0.8 : 0), lineWidth: 1.4)).offset(y: x.role == .active ? -5 : 0)
                    if pointers { let p = f.pointers.filter { $0.value == i }.keys.sorted(); Text(p.isEmpty ? " " : p.joined(separator: " ")).font(Type.code(11, .medium)).foregroundStyle(Ink.ion).frame(height: 14).fixedSize(horizontal: true, vertical: false).frame(width: s) }
                }.accessibilityElement(children: .ignore).accessibilityLabel("Position \(i): \(x.text) \(x.role.word)")
            } }
        }
    }
    private var graph: some View {
        GeometryReader { g in
            let at: (Int) -> CGPoint = { id in f.nodes.first { $0.id == id }.map { CGPoint(x: 26 + $0.x * (g.size.width - 52), y: 26 + $0.y * (g.size.height - 52)) } ?? .zero }
            ZStack {
                Canvas { c, _ in
                    for e in f.edges { let p = at(e.a), q = at(e.b), d = max(1, hypot(q.x - p.x, q.y - p.y)), u = CGPoint(x: (q.x - p.x) / d, y: (q.y - p.y) / d), s = CGPoint(x: p.x + u.x * 23, y: p.y + u.y * 23), t = CGPoint(x: q.x - u.x * 24, y: q.y - u.y * 24)
                        var l = Path(); l.move(to: s); l.addLine(to: t); if e.directed { for k in [-0.45, 0.45] { let a = atan2(u.y, u.x) + .pi + k; l.move(to: t); l.addLine(to: CGPoint(x: t.x + cos(a) * 9, y: t.y + sin(a) * 9)) } }
                        c.stroke(l, with: .color(e.role == .idle ? Ink.third.opacity(0.45) : e.role.tint), style: StrokeStyle(lineWidth: e.role == .idle ? 1.2 : 2.4, lineCap: .round))
                        if !e.label.isEmpty { let m = CGPoint(x: (p.x + q.x) / 2 - u.y * 12, y: (p.y + q.y) / 2 + u.x * 12); c.draw(Text(e.label).font(Type.code(12, .medium)).foregroundStyle(e.role == .idle ? Ink.second : e.role.tint), at: m) } }
                    if let d = drag { var l = Path(); l.move(to: at(d.from)); l.addLine(to: d.at); c.stroke(l, with: .color(Ink.ion), style: StrokeStyle(lineWidth: 1.5, dash: [4, 4])) }
                }
                ForEach(f.nodes, id: \.id) { n in
                    VStack(spacing: 0) { Text(n.label).font(Type.code(15, .medium)) }.frame(width: 44, height: 44).foregroundStyle(n.role.tint)
                        .background(Circle().fill(Ink.void)).background(Circle().fill(n.role.tint.opacity(0.9)).padding(-1.2).opacity(n.role == .idle ? 0.25 : 1)).overlay(Circle().fill(n.role.tint.opacity(n.role.wash)))
                        .overlay(alignment: .bottom) { if !n.note.isEmpty { Text(n.note).font(Type.code(11)).foregroundStyle(Ink.second).fixedSize().offset(y: 17) } }
                        .shadow(color: n.role == .active ? Ink.ion.opacity(0.6) : .clear, radius: 14).scaleEffect(n.role == .active ? 1.12 : 1).position(at(n.id))
                        .gesture(DragGesture(minimumDistance: 0).onChanged { v in if hypot(v.translation.width, v.translation.height) > 8 { let p = at(n.id); drag = (n.id, CGPoint(x: p.x + v.translation.width, y: p.y + v.translation.height)) } }.onEnded { _ in
                            if let d = drag { let t = f.nodes.min { hypot(at($0.id).x - d.at.x, at($0.id).y - d.at.y) < hypot(at($1.id).x - d.at.x, at($1.id).y - d.at.y) }; if let t, hypot(at(t.id).x - d.at.x, at(t.id).y - d.at.y) < 34 { onNode(n.id, t.id) } } else { onNode(n.id, nil) }; drag = nil })
                        .accessibilityLabel("Node \(n.label) \(n.role.word) \(n.note)")
                }
            }
        }
    }
    private func table(_ t: VizFrame.Table, _ z: CGSize) -> some View {
        let w = min(46, max(20, (z.width - 60) / CGFloat(max(1, t.columns.count)) - 4)), h = min(34, max(18, (z.height - 90) / CGFloat(max(1, t.rows.count + 1)) - 4))
        return VStack(alignment: .leading, spacing: 4) {
            HStack(spacing: 4) { Color.clear.frame(width: 50, height: 14); ForEach(Array(t.columns.enumerated()), id: \.offset) { Text($1).font(Type.code(10)).foregroundStyle(Ink.third).frame(width: w) } }
            ForEach(Array(t.cells.enumerated()), id: \.offset) { r, row in HStack(spacing: 4) { Text(t.rows.indices.contains(r) ? t.rows[r] : "").font(Type.code(10)).foregroundStyle(Ink.third).frame(width: 50, alignment: .trailing).lineLimit(1); ForEach(Array(row.enumerated()), id: \.offset) { _, c in Text(c.text).font(Type.code(w > 30 ? 12 : 9, .medium)).minimumScaleFactor(0.5).foregroundStyle(c.role.tint).frame(width: w, height: h).background(RoundedRectangle(cornerRadius: 6).fill(c.role == .idle ? Ink.fill : c.role.tint.opacity(max(0.1, c.role.wash)))).contentTransition(.numericText()) } } }
        }
    }
}
