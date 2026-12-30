import AppKit
import AVFoundation
import MasteryCore
import SwiftUI

struct LessonState: Codable, Equatable { var at = 0, predicted: String?, blanks: [String: String] = [:], order: [Int] = [], checks: [String: Int] = [:], sentence = "", recalled: String?, done: Set<String> = [] }

/// A small runnable surface used beside the words of a lesson.
@Observable final class Stage: TracePlayer {
    let editor: EditorController
    var result: RunResult?
    var trace: Trace?
    var busy = false
    var step = 0 { didSet { show() } }
    var playing = false
    var speed = 3.0
    var edited = false
    @ObservationIgnored let language: String
    @ObservationIgnored let stdin: String
    @ObservationIgnored private var player: Task<Void, Never>?
    init(code: String, language: String, stdin: String, editable: Bool, style: EditorStyle) {
        self.language = language; self.stdin = stdin
        editor = EditorController(text: code, language: language, style: style); editor.view.isEditable = editable; editor.view.completionEnabled = false
        editor.onChange = { [weak self] _ in self?.edited = true; self?.trace = nil }
    }
    func run() async {
        busy = true; let q = RunRequest(session: "lesson", document: "stage", language: language, source: editor.text, stdin: stdin.isEmpty ? .none : .text(stdin))
        if let t = await TraceEngine.record(q, maxEvents: 3000) { result = t.result; trace = t.steps.isEmpty ? nil : t; step = max(0, t.steps.count - 1); show(false) } else { result = await Runner.shared.execute(q) }
        editor.view.marks = Dictionary((result?.diagnostics ?? []).map { ($0.line, $0.severity) }, uniquingKeysWith: { a, _ in a }); edited = false; busy = false
    }
    private func show(_ hi: Bool = true) { guard let t = trace, t.steps.indices.contains(step) else { return }; editor.view.values = t.inline(upTo: step, source: editor.text); editor.view.active = hi ? t.steps[step].line : nil }
    func play() { if playing { stopPlaying(); return }; guard let t = trace else { return }; if step >= t.steps.count - 1 { step = 0 }; playing = true; player = Task { while !Task.isCancelled, let t = self.trace, self.step < t.steps.count - 1 { try? await Task.sleep(for: .seconds(1 / self.speed)); if Task.isCancelled { break }; self.step += 1 }; self.playing = false } }
    func stopPlaying() { player?.cancel(); playing = false }
    func move(_ d: Int) { guard let t = trace else { return }; stopPlaying(); step = min(t.steps.count - 1, max(0, step + d)) }
}

struct LessonView: View {
    @Environment(AppModel.self) private var app
    let id: String
    enum Part: String, CaseIterable { case recall = "Recall", meet = "Meet it", predict = "Predict", build = "Build it", why = "Why each line", fill = "Fill it in", order = "Put in order", repair = "Fix it", reason = "Reason", check = "Check", own = "On your own" }
    @State private var st = LessonState()
    @State private var stage: Stage?
    @State private var lang = ""
    @State private var speaking = false
    @State private var sky = SkyState()
    var body: some View {
        if let l = app.content?.lesson(id) {
            let parts = Part.allCases, p = parts[min(st.at, parts.count - 1)]
            VStack(spacing: 0) {
                HStack(spacing: 14) {
                    Button { app.route = .learn } label: { Image(systemName: "chevron.left").font(.system(size: 12, weight: .semibold)) }.buttonStyle(BareButton()).help("Back to Learn").accessibilityLabel("Back to Learn")
                    Text(l.title).font(Type.body(13, .semibold)); Text("\(l.minutes) min").font(Type.body(12)).foregroundStyle(Ink.third); Spacer()
                    if l.cpp != nil || l.rust != nil { Tabs(items: [("", LanguageRegistry.shared.adapter(l.lang)?.name ?? "Python")] + (l.cpp != nil ? [("cpp", "C++")] : []) + (l.rust != nil ? [("rust", "Rust")] : []), selection: $lang, size: 12) }
                    Button { speak(l, p) } label: { Image(systemName: speaking ? "stop.fill" : "speaker.wave.2") }.buttonStyle(BareButton()).help("Read aloud").accessibilityLabel(speaking ? "Stop reading" : "Read aloud")
                }.padding(.leading, app.lead(24)).padding(.trailing, 20).frame(height: 52)
                GeometryReader { g in
                    HStack(spacing: 0) {
                        ScrollView { words(l, p).frame(maxWidth: 600, alignment: .leading).padding(.horizontal, 40).padding(.top, 34).padding(.bottom, 40).frame(maxWidth: .infinity) }.id(p).frame(width: g.size.width * 0.5).transition(.opacity)
                        side(l, p).frame(maxWidth: .infinity, maxHeight: .infinity).hairline(.leading)
                    }
                }
                HStack(spacing: 0) {
                    ForEach(Array(parts.enumerated()), id: \.offset) { i, x in
                        Button { go(i) } label: { VStack(alignment: .leading, spacing: 7) { Capsule(style: .circular).fill(i < st.at || st.done.contains(x.rawValue) ? AnyShapeStyle(Ink.ion.opacity(0.75)) : i == st.at ? AnyShapeStyle(Ink.text) : AnyShapeStyle(Ink.fill)).frame(height: 3); Text(x.rawValue).font(Type.body(11, i == st.at ? .semibold : .regular)).lineLimit(1).minimumScaleFactor(0.8) } }.buttonStyle(BareButton(active: i == st.at)).padding(.trailing, 6).accessibilityLabel("Step \(i + 1): \(x.rawValue)").accessibilityAddTraits(i == st.at ? .isSelected : [])
                    }
                    Button(st.at == parts.count - 1 ? "Finish" : "Continue") { st.done.insert(p.rawValue); if st.at == parts.count - 1 { finish(l) } else { go(st.at + 1) } }.buttonStyle(PrimaryButton()).keyboardShortcut(.return, modifiers: [.command, .option]).fixedSize().padding(.leading, 14)
                }.padding(.horizontal, 24).padding(.vertical, 14).hairline(.top)
            }
            .onAppear { st = app.profile.get("lesson.\(id)", LessonState()); if let e = app.content?.lessonByID[id] { try? app.profile.record("lesson", subject: id, ["skill": e.skill, "event": "opened"]) }; set(l, Part.allCases[min(st.at, Part.allCases.count - 1)]) }
            .onChange(of: st) { app.profile.set("lesson.\(id)", st) }.onChange(of: lang) { set(l, p) }.onDisappear { voice.stopSpeaking(at: .immediate); speaking = false }
        } else { EmptyNote(title: "Lesson not found", detail: "\(id) is not in this content pack.", action: ("Back to Learn", { app.route = .learn })) }
    }
    private func go(_ i: Int) { stage?.stopPlaying(); withAnimation(.settle) { st.at = i }; if let l = app.content?.lesson(id) { set(l, Part.allCases[i]) } }
    private func finish(_ l: Lesson) { app.open(l.exit) }
    private func set(_ l: Lesson, _ p: Part) {
        let style = app.settings.editor
        switch p {
        case .repair: stage = Stage(code: l.mistake.code, language: l.lang, stdin: l.stdin, editable: true, style: style)
        case .fill, .order, .check: stage = nil
        default: let c = lang == "cpp" ? l.cpp : lang == "rust" ? l.rust : nil; stage = Stage(code: c ?? l.code, language: c == nil ? l.lang : lang, stdin: l.stdin, editable: p == .build || p == .reason, style: style)
        }
    }

    // MARK: Words
    @ViewBuilder private func words(_ l: Lesson, _ p: Part) -> some View {
        VStack(alignment: .leading, spacing: 18) {
            switch p {
            case .recall:
                Text("Before we start").font(Type.display(28)); Rich(l.retrieve.q, 17).fixedSize(horizontal: false, vertical: true)
                Reveal(prompt: "Say or type your answer. A guess is fine.", answer: l.retrieve.a, saved: $st.recalled)
                Rich("By the end: \(l.objective.lowercasedFirst)", 14).foregroundStyle(Ink.second).padding(.top, 14)
            case .meet: Text(l.title).font(Type.display(28)); Markdown(l.first, size: 16); Glossary(terms: l.glossary)
            case .predict:
                Text("What will it do?").font(Type.display(28)); Rich(l.predict.q, 17).fixedSize(horizontal: false, vertical: true)
                Predict(answer: l.predict.a, saved: $st.predicted) { Task { await stage?.run() } }
            case .build: Text("Build it").font(Type.display(28)); Markdown(l.build, size: 15.5)
            case .why:
                Text("Why each line").font(Type.display(28)); Text("Pick a line in the code.").font(Type.body(14)).foregroundStyle(Ink.second)
                ForEach(l.lines, id: \.line) { x in Button { stage?.editor.reveal(line: x.line); stage?.editor.view.active = x.line } label: { HStack(alignment: .firstTextBaseline, spacing: 14) { Text("\(x.line)").font(Type.code(13)).foregroundStyle(Ink.ion).frame(width: 22, alignment: .trailing); VStack(alignment: .leading, spacing: 4) { Text(line(l.code, x.line)).font(Type.code(13)); Rich(x.why, 14).foregroundStyle(Ink.second).multilineTextAlignment(.leading).fixedSize(horizontal: false, vertical: true) } } }.buttonStyle(RowButton(selected: stage?.editor.view.active == x.line)) }.padding(.leading, -12)
            case .fill: Text("Fill it in").font(Type.display(28)); Text("Complete the missing pieces, then run it. Any version that behaves the same is right.").font(Type.body(15)).foregroundStyle(Ink.second); BlankHints(l: l, answers: $st.blanks)
            case .order: Text("Put it in order").font(Type.display(28)); Text("Drag a line, or select it and press ⌥↑ or ⌥↓. More than one order can be right. The program decides.").font(Type.body(15)).foregroundStyle(Ink.second).fixedSize(horizontal: false, vertical: true)
            case .repair:
                Text("This one is nearly right").font(Type.display(28)); Text("Run it, find where it goes wrong, and fix it on the right.").font(Type.body(15)).foregroundStyle(Ink.second)
                if stage?.result?.verdict == .passed, stage?.edited == false, same(stage?.result?.stdout, l.expected) { Label("That behaves like the correct program.", systemImage: "checkmark").foregroundStyle(Ink.pass).font(Type.body(15, .medium)) }
                Disclosure(title: "What to look for", text: l.mistake.symptom); Disclosure(title: "The repair", text: l.mistake.repair)
            case .reason: Text("Reason about it").font(Type.display(28)); Markdown(l.reason, size: 15.5)
            case .check: Text("Check yourself").font(Type.display(28)); ForEach(Array(l.checks.enumerated()), id: \.offset) { i, c in CheckQuestion(c: c, pick: Binding(get: { st.checks["\(i)"] }, set: { v in st.checks["\(i)"] = v })) }
            case .own:
                Text("Now without help").font(Type.display(28)); Text("One problem, an empty editor, and what you just learned.").font(Type.body(16)).foregroundStyle(Ink.second)
                if let e = app.content?.exerciseByID[l.exit] { Button("Solve \(e.title)") { finish(l) }.buttonStyle(PrimaryButton()) }
                VStack(alignment: .leading, spacing: 6) { Text("In one sentence, what is the idea?").font(Type.body(14, .semibold)); TextField("In your own words", text: $st.sentence, axis: .vertical).textFieldStyle(.plain).font(Type.body(15)).padding(12).background(RoundedRectangle(cornerRadius: 12).fill(Ink.fill)); if !st.sentence.isEmpty { Button("Keep in Notebook") { try? app.profile.save(Note(title: l.title, body: st.sentence + "\n\n**\(l.card.front)**\n\n\(l.card.back)\n", folder: "Lessons", tags: [l.skill])); app.toast = "Saved to your notebook." }.buttonStyle(QuietButton()) } }.padding(.top, 16)
                Reveal(prompt: l.card.front, answer: l.card.back, saved: .constant(nil)).padding(.top, 10)
                if let t = l.transfer, let e = app.content?.exerciseByID[t] { Text("In about a week this returns in a setting you have not seen (\(e.id)).").font(Type.body(13)).foregroundStyle(Ink.third) }
            }
        }
    }
    private func line(_ s: String, _ n: Int) -> String { let a = s.components(separatedBy: "\n"); return a.indices.contains(n - 1) ? a[n - 1].trimmingCharacters(in: .whitespaces) : "" }

    // MARK: Side
    @ViewBuilder private func side(_ l: Lesson, _ p: Part) -> some View {
        switch p {
        case .fill: FillView(l: l, answers: $st.blanks)
        case .order: OrderView(l: l, order: $st.order)
        case .check: EmptyNote(title: "\(l.checks.indices.count { st.checks["\($0)"] == l.checks[$0].answer }) of \(l.checks.count)", detail: "Wrong answers are useful. Each one says which idea to look at again.")
        case .recall: if let c = app.content { SkyView(stars: SkyMap.stars(c.index, app: app), state: sky, center: CGPoint(x: 0.5, y: 0.5), scale: 0.62, focus: String(id.prefix(3))).allowsHitTesting(false) }
        default: if let s = stage { StageView(s: s, hideRun: p == .predict && st.predicted == nil).id(ObjectIdentifier(s)) }
        }
    }
    @State private var voice = AVSpeechSynthesizer()
    private func speak(_ l: Lesson, _ p: Part) { if speaking { voice.stopSpeaking(at: .immediate); speaking = false; return }; speaking = true; let text = [.meet: l.first, .build: l.build, .reason: l.reason, .recall: l.retrieve.q, .predict: l.predict.q][p]?.replacing(/[*`_|]/, with: "") ?? l.objective; voice.speak(AVSpeechUtterance(string: text)) }
}
func same(_ a: String?, _ b: String) -> Bool { a.map { Comparison.lines.matches($0, b) } ?? false }

struct StageView: View {
    @Environment(AppModel.self) private var app
    @Bindable var s: Stage
    var hideRun = false
    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            EditorHost(controller: s.editor).frame(maxHeight: .infinity)
            if !hideRun {
                VStack(alignment: .leading, spacing: 8) {
                    if let r = s.result {
                        let t = r.stdout.trimmingCharacters(in: .newlines)
                        if r.verdict != .passed { Text(r.diagnostics.first?.message ?? r.verdict.title).font(Type.body(14)).foregroundStyle(Ink.fail) }
                        if !t.isEmpty { ScrollView { Text(t).font(t.count <= 12 ? Type.display(44, .ultraLight) : Type.code(14)).textSelection(.enabled).contentTransition(.numericText()).animation(.settle, value: t).frame(maxWidth: .infinity, alignment: .leading) }.frame(maxHeight: t.count <= 12 ? 60 : 170) }
                    }
                    HStack(spacing: 12) { Button(s.busy ? "Running" : s.result == nil ? "Run it" : "Run again") { Task { await s.run() } }.buttonStyle(QuietButton(tint: Ink.ion)).disabled(s.busy); Button("Open in Playground") { app.route = .playground; app.studio.activate(app.studio.new(s.language, body: s.editor.text, title: "From a lesson", stdin: s.stdin)) }.buttonStyle(BareButton()).font(Type.body(13)); Spacer(); if s.edited { Text("Changed since the last run").font(Type.body(12)).foregroundStyle(Ink.third) } }
                }.padding(.horizontal, 22).padding(.vertical, 14).hairline(.top)
                if let t = s.trace, t.steps.count > 1 { Waveform(s: s, trace: t) }
            }
        }
    }
}
struct Reveal: View {
    let prompt: String, answer: String; @Binding var saved: String?
    @State private var text = ""
    @State private var open = false
    var body: some View { VStack(alignment: .leading, spacing: 12) {
        if open || saved != nil { if let s = saved, !s.isEmpty { Text("You said: \(s)").font(Type.body(14)).foregroundStyle(Ink.second) }; Markdown(answer, size: 16).padding(.leading, 14).overlay(alignment: .leading) { Capsule(style: .circular).fill(Ink.ion).frame(width: 2) } }
        else { Text(prompt).font(Type.body(14)).foregroundStyle(Ink.second).fixedSize(horizontal: false, vertical: true); HStack { TextField("Your answer", text: $text, axis: .vertical).textFieldStyle(.plain).font(Type.body(16)).padding(12).background(RoundedRectangle(cornerRadius: 12).fill(Ink.fill)); Button("Compare") { withAnimation(.settle) { open = true; saved = text } }.buttonStyle(QuietButton()) } }
    } } }
struct Predict: View {
    let answer: String; @Binding var saved: String?; let run: () -> Void
    @State private var text = ""
    var body: some View { VStack(alignment: .leading, spacing: 14) {
        if let s = saved { Text(s.isEmpty ? "You skipped the guess." : "You predicted \(s).").font(Type.body(15)); VStack(alignment: .leading, spacing: 4) { Text("What happens").font(Type.body(12, .semibold)).foregroundStyle(Ink.second); Markdown(answer, size: 16) }; Text("If they differ, step through on the right and find the first place your picture and the program part ways.").font(Type.body(13)).foregroundStyle(Ink.second).fixedSize(horizontal: false, vertical: true) }
        else { TextField("Your prediction", text: $text, axis: .vertical).textFieldStyle(.plain).font(Type.display(24)).foregroundStyle(Ink.ion).padding(.vertical, 8).hairline(.bottom).onSubmit { go(text) }; HStack { Button("Run and compare") { go(text) }.buttonStyle(QuietButton(tint: Ink.ion)).disabled(text.isEmpty); Button("Skip") { go("") }.buttonStyle(BareButton()).font(Type.body(13)) } }
    } }
    private func go(_ t: String) { withAnimation(.settle) { saved = t }; run() }
}
struct Disclosure: View { let title: String, text: String; @State private var open = false
    var body: some View { DisclosureGroup(title, isExpanded: $open) { Markdown(text, size: 15).padding(.top, 8) }.font(Type.body(14, .semibold)) } }
struct Glossary: View { let terms: [String: String]
    var body: some View { if !terms.isEmpty { VStack(alignment: .leading, spacing: 8) { Text("New words").font(Type.body(13, .semibold)); ForEach(terms.sorted { $0.key < $1.key }, id: \.key) { k, v in HStack(alignment: .firstTextBaseline, spacing: 12) { Text(k).font(Type.body(14, .medium)).foregroundStyle(Ink.ion).frame(width: 120, alignment: .leading); Rich(v, 14).foregroundStyle(Ink.second).fixedSize(horizontal: false, vertical: true) } } }.padding(.top, 8) } } }
struct CheckQuestion: View { let c: MasteryCore.Check; @Binding var pick: Int?
    var body: some View { VStack(alignment: .leading, spacing: 8) { Rich(c.q, 16).fontWeight(.medium).fixedSize(horizontal: false, vertical: true)
        ForEach(Array(c.options.enumerated()), id: \.offset) { i, o in Button { if pick == nil { withAnimation(.settle) { pick = i } } } label: { HStack(alignment: .firstTextBaseline, spacing: 12) { Image(systemName: pick == nil ? "circle" : i == c.answer ? "checkmark.circle.fill" : i == pick ? "xmark.circle.fill" : "circle").foregroundStyle(pick == nil ? Ink.third : i == c.answer ? Ink.pass : i == pick ? Ink.fail : Ink.third); Rich(o, 15).multilineTextAlignment(.leading) } }.buttonStyle(RowButton(selected: pick == i)) }.padding(.leading, -12)
        if pick != nil { Rich(c.why, 14).foregroundStyle(Ink.second).fixedSize(horizontal: false, vertical: true) } }.padding(.bottom, 14) } }
struct BlankHints: View { let l: Lesson; @Binding var answers: [String: String]
    var body: some View { VStack(alignment: .leading, spacing: 10) { ForEach(Array(l.blanks.enumerated()), id: \.offset) { i, b in Disclosure(title: "Hint for line \(b.line)", text: b.hint) } }.padding(.top, 6) } }

/// The program with a few pieces missing.
struct FillView: View {
    let l: Lesson; @Binding var answers: [String: String]
    @State private var out: RunResult?
    @State private var busy = false
    private func filled() -> String { var a = l.code.components(separatedBy: "\n"); for (i, b) in l.blanks.enumerated() where a.indices.contains(b.line - 1) { if let r = a[b.line - 1].range(of: b.hide) { a[b.line - 1].replaceSubrange(r, with: answers["\(i)"] ?? "") } }; return a.joined(separator: "\n") }
    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            ScrollView([.vertical, .horizontal]) { VStack(alignment: .leading, spacing: 7) { ForEach(Array(l.code.components(separatedBy: "\n").enumerated()), id: \.offset) { n, t in
                HStack(spacing: 0) { Text("\(n + 1)").foregroundStyle(Ink.third).frame(width: 26, alignment: .trailing).padding(.trailing, 16)
                    if let i = l.blanks.firstIndex(where: { $0.line == n + 1 }), let r = t.range(of: l.blanks[i].hide) {
                        Text(String(t[..<r.lowerBound])); TextField("?", text: Binding(get: { answers["\(i)"] ?? "" }, set: { answers["\(i)"] = $0; out = nil })).textFieldStyle(.plain).foregroundStyle(Ink.ion).padding(.horizontal, 8).frame(width: CGFloat(max(6, l.blanks[i].hide.count + 3)) * 9).background(RoundedRectangle(cornerRadius: 6).fill(Ink.ion.opacity(0.10))).accessibilityLabel("Missing piece on line \(n + 1)"); Text(String(t[r.upperBound...]))
                    } else { Text(CodeText.paint(t, l.lang).first ?? "").fixedSize() } }.font(Type.code(14)).frame(minHeight: 22) } }.padding(24) }.frame(maxHeight: .infinity)
            RunCompare(busy: busy, out: out, expected: l.expected) { busy = true; Task { out = await Runner.shared.execute(RunRequest(session: "lesson", document: "stage", language: l.lang, source: filled(), stdin: l.stdin.isEmpty ? .none : .text(l.stdin))); busy = false } }
        }
    }
}
/// Movable lines. The order is judged by running it, so every equivalent order passes.
struct OrderView: View {
    let l: Lesson; @Binding var order: [Int]
    @State private var pick: Int?
    @State private var out: RunResult?
    @State private var busy = false
    private var lines: [String] { l.code.components(separatedBy: "\n").filter { !$0.trimmingCharacters(in: .whitespaces).isEmpty } }
    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            List(selection: $pick) { ForEach(order.filter { lines.indices.contains($0) }, id: \.self) { i in Text(CodeText.paint(lines[i], l.lang).first ?? "").font(Type.code(14)).padding(.vertical, 3).listRowSeparator(.hidden).listRowBackground(RoundedRectangle(cornerRadius: 8).fill(Ink.fill).opacity(pick == i ? 1.8 : 0)) }.onMove { order.move(fromOffsets: $0, toOffset: $1); out = nil } }
                .listStyle(.plain).scrollContentBackground(.hidden).padding(.top, 14).padding(.horizontal, 10)
                .onKeyPress(keys: [.upArrow, .downArrow]) { k in guard k.modifiers.contains(.option), let p = pick, let at = order.firstIndex(of: p) else { return .ignored }; let to = k.key == .upArrow ? at - 1 : at + 1; if order.indices.contains(to) { withAnimation(.settle) { order.swapAt(at, to) }; out = nil }; return .handled }
            RunCompare(busy: busy, out: out, expected: l.expected) { busy = true; let s = order.map { lines[$0] }.joined(separator: "\n") + "\n"; Task { out = await Runner.shared.execute(RunRequest(session: "lesson", document: "stage", language: l.lang, source: s, stdin: l.stdin.isEmpty ? .none : .text(l.stdin))); busy = false } }
        }.onAppear { if order.count != lines.count { var g = SplitMix(UInt64(lines.count * 97 + 5)); order = Array(lines.indices).shuffled(using: &g) } }
    }
}
struct RunCompare: View { let busy: Bool, out: RunResult?, expected: String; let run: () -> Void
    var body: some View { VStack(alignment: .leading, spacing: 10) {
        if let r = out { let ok = r.verdict == .passed && same(r.stdout, expected); Label(ok ? "It does what the original does." : r.verdict == .passed ? "It runs, but prints something else." : r.diagnostics.first.map { "Line \($0.line): \($0.message)" } ?? r.verdict.title, systemImage: ok ? "checkmark" : "arrow.uturn.left").font(Type.body(14, .medium)).foregroundStyle(ok ? Ink.pass : Ink.warn); if !ok, r.verdict == .passed { HStack(alignment: .top, spacing: 24) { col("Yours", r.stdout); col("Expected", expected) } } }
        Button(busy ? "Running" : "Run it", action: run).buttonStyle(QuietButton(tint: Ink.ion)).disabled(busy)
    }.padding(22).frame(maxWidth: .infinity, alignment: .leading).hairline(.top) }
    private func col(_ t: String, _ s: String) -> some View { VStack(alignment: .leading, spacing: 3) { Text(t).font(Type.body(12)).foregroundStyle(Ink.second); Text(s.isEmpty ? "(nothing)" : String(s.prefix(400))).font(Type.code(13)) } } }
