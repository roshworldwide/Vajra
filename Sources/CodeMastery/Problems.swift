import AppKit
import MasteryCore
import SwiftUI

/// One learner's work on one problem. Holds what help was used, so a result always means what it says.
@Observable final class Solver: Identifiable {
    @ObservationIgnored unowned let app: AppModel
    let e: Exercise
    var id: String { e.id }
    private(set) var saved = Draft()
    struct Draft: Codable { var help = 0, hints = 0, revealed = false, outside = false, confidence: Int?, active = 0.0, input = "", plan = [String: String]() }
    var suite: SuiteResult?
    var stress: StressLab.Report?
    var running = false
    var tried = 0
    var outcome: Attempt?
    var breaker: (ok: Bool, text: String, flawed: String, right: String)?
    var note = ""
    var noted = false
    @ObservationIgnored private var task: Task<Void, Never>?

    init(app: AppModel, e: Exercise) { self.app = app; self.e = e; saved = app.profile.get("solve.\(e.id)", Draft()) }
    func edit(_ f: (inout Draft) -> Void) { f(&saved); app.profile.set("solve.\(e.id)", saved) }
    var help: Help { Help(rawValue: saved.help) ?? .none }
    var hints: [String] { app.restricted ? [] : (try? app.content?.sealed(exercise: e.id, for: .hint).hints) ?? [] }
    var solution: SealedExercise? { saved.revealed ? try? app.content?.sealed(exercise: e.id, for: .reveal) : nil }
    var contrast: Bool { e.slot == "contrast" }
    func nextHint() { guard saved.hints < 6 else { return }; edit { $0.hints += 1; $0.help = max($0.help, $0.hints) }; app.expose(entry, "hint") }
    func reveal() { edit { $0.revealed = true; $0.help = Help.solution.rawValue }; app.expose(entry, "solution"); record(.failed, digest: "reveal-\(Date().timeIntervalSince1970)", help: .solution, language: app.studio.doc.language) }
    var entry: ContentIndex.E { app.content!.exerciseByID[e.id]! }
    /// Closing the answer and starting clean. The earlier exposure stays on record.
    func rebuild() { edit { $0 = Draft() }; suite = nil; stress = nil; outcome = nil; app.studio.editor.replaceAll(Studio.starter(e, app.studio.doc.language)) }

    func submit() async {
        if contrast { await tryBreak(); return }
        let s = app.studio!, d = s.doc; guard d.item == e.id, !running else { return }
        guard let k = try? app.content?.sealed(exercise: e.id, for: .judging) else { app.toast = "The tests for this problem could not be opened."; return }
        let cases = TestLab.cases(for: e, sealed: k)
        running = true; s.testing = true; s.tab = .tests; suite = nil; stress = nil; outcome = nil; tried = 0; s.wire.set(.running)
        try? app.profile.snapshot(d, label: "Submitted")
        let r = await TestLab.run(cases, language: d.language, source: d.body, document: "judge", checker: k.checker, tolerance: e.float_tol, trusted: d.trusted, stopAtFirstFailure: false) { _ in Task { @MainActor in self.tried += 1 } }
        running = false; s.testing = false; suite = r; s.wire.set(r.allPassed ? .pass : .fail)
        let tool = r.build?.verdict == .missingTool || r.results.contains { $0.verdict == .testerError }
        let cancelled = r.build?.verdict == .cancelled || (r.build == nil && r.results.count < cases.count)
        record(tool ? .toolFailure : cancelled ? .interrupted : r.allPassed ? .passed : r.build == nil && r.passed * 2 >= cases.count ? .partial : .failed, digest: digest(d.body), help: help, language: d.language)
        app.contestSubmit(e.id, r)
    }
    func runExamples() async {
        let s = app.studio!, d = s.doc; running = true; s.testing = true; s.tab = .tests; s.wire.set(.running); outcome = nil
        let checker = try? app.content?.sealed(exercise: e.id, for: .judging).checker
        let r = await TestLab.run(TestLab.cases(for: e, sealed: nil), language: d.language, source: d.body, document: "judge", checker: checker, tolerance: e.float_tol, trusted: d.trusted)
        running = false; s.testing = false; suite = r; s.wire.set(r.allPassed ? .pass : .fail)
    }
    private func record(_ o: AttemptOutcome, digest: String, help: Help, language: String) {
        let first = !app.attempts.contains { $0.item == e.id && $0.counts }
        var a = Attempt(item: e.id, family: e.family, skill: e.skill, slot: e.slot, language: language, at: app.now, session: app.contest.map { $0.running && $0.items.contains(e.id) ? $0.id : app.session } ?? app.session, outcome: o, help: help, exposed: app.answerSeen(entry) && help != .solution, firstTry: first, mode: app.settings.mode, confidence: saved.confidence, digest: digest, active: saved.active)
        a.outsideHelp = saved.outside; app.record(a); outcome = a
        if o == .passed { edit { $0.active = 0 } }
    }
    func runStress() async {
        guard let k = try? app.content?.sealed(exercise: e.id, for: .judging) else { return }
        let d = app.studio.doc; running = true; tried = 0; stress = nil; app.studio.wire.set(.running)
        stress = await StressLab.run(candidate: d.body, language: d.language, sealed: k, exercise: e, count: 80) { n in Task { @MainActor in self.tried = n } }
        running = false; app.studio.wire.set(stress?.failure == nil ? .pass : .fail)
    }
    /// The task is to find an input that separates a tempting program from a right one.
    func tryBreak() async {
        guard let k = try? app.content?.sealed(exercise: e.id, for: .judging), let bad = e.flawed else { return }
        let i = saved.input.hasSuffix("\n") ? saved.input : saved.input + "\n"; running = true; breaker = nil
        func run(_ src: String) async -> RunResult { await Runner.shared.execute(RunRequest(session: "judge", document: "break", language: "python", source: src, stdin: .text(i), kind: .test)) }
        if let v = k.valid { let r = await run(v); if r.stdout.trimmingCharacters(in: .whitespacesAndNewlines) != "valid" { running = false; let why = r.stdout.trimmingCharacters(in: .whitespacesAndNewlines); breaker = (false, "That input breaks the rules of the problem\(why.isEmpty || why == "invalid" ? "" : ": \(why)").", "", ""); return } }
        let a = await run(bad), b = await run(k.solution); running = false
        var same = Comparison.lines.matches(a.stdout, b.stdout) && a.verdict == .passed
        if a.verdict == .passed, let c = k.checker, case .success(let ok) = await TestLab.check(c, input: i, output: a.stdout, expected: b.stdout) { same = ok }
        breaker = (!same, same ? "Both programs agree here. Look for the step the tempting one skips." : "You found an input that separates them.", a.verdict == .passed ? a.stdout : a.verdict.title, b.stdout)
        app.studio.wire.set(same ? .fail : .pass); record(same ? .failed : .passed, digest: digest(i), help: help, language: "python")
    }
    func stop() { Task { await Runner.shared.stop(document: "judge"); await Runner.shared.stop(document: "stress"); await Runner.shared.stop(document: "break") } }
    func saveNote() {
        let t = note.trimmingCharacters(in: .whitespacesAndNewlines); guard !t.isEmpty else { return }
        let d = app.studio.doc
        try? app.profile.save(Note(title: "\(e.title): what I learned", body: "\(t)\n\nFrom \(e.id), version \(digest(d.body)).\n\n```\(d.language)\n\(d.body)\n```\n", folder: "Insights", tags: [e.skill])); noted = true; app.toast = "Saved to your notebook."
    }
    func saveMistake(belief: String, rule: String) {
        let f = suite?.results.first { $0.verdict != .passed }, d = app.studio.doc
        try? app.profile.save(MistakeRecord(title: e.title, category: "other", item: e.id, language: d.language, reproducer: d.body, input: f?.test.input ?? "", expected: f?.test.expected ?? "", actual: f?.actual ?? "", belief: belief, rule: rule, created: app.now))
        app.toast = "Saved to Mistakes."
    }
}

struct ProblemView: View {
    @Environment(AppModel.self) private var app
    let id: String
    var body: some View {
        if let v = app.solver(id) {
            StudioView(exercise: v.e).onAppear { prepare(v) }.onChange(of: id) { if let n = app.solver(id) { prepare(n) } }
                .task(id: id) { while !Task.isCancelled { try? await Task.sleep(for: .seconds(10)); if NSApp.isActive, !Task.isCancelled { v.edit { $0.active += 10 } } } }
        } else { EmptyNote(title: "Problem not found", detail: "\(id) is not in this content pack.", action: ("Back to Problems", { app.route = .problems })) }
    }
    private func prepare(_ v: Solver) {
        let s = app.studio!
        if s.doc.item == v.id { return }
        if let d = s.docs.first(where: { $0.item == v.id }) { s.activate(d.id); return }
        if var d = app.profile.documents().filter({ $0.item == v.id }).max(by: { $0.updated < $1.updated }) { d.open = true; s.adopt(d); return }
        let l = v.contrast || v.e.slot == "debug" ? "python" : app.profile.get("lastLanguage", "python")
        let n = s.new(LanguageRegistry.primary.contains(l) ? l : "python", body: v.contrast ? v.e.flawed : Studio.starter(v.e, l), title: app.title(v.e), item: v.id, stdin: v.e.cases.first?.i ?? "")
        s.setLive(n, false); s.activate(n); app.expose(v.entry, "opened")
    }
}

struct ProblemPane: View {
    @Environment(AppModel.self) private var app
    @Bindable var s: Studio
    let e: Exercise
    var body: some View {
        if let v = app.solver(e.id) {
            ScrollView {
                VStack(alignment: .leading, spacing: 18) {
                    Text(app.title(e)).font(Type.display(26)).fixedSize(horizontal: false, vertical: true).padding(.top, 6)
                    Markdown(e.statement, size: 14.5)
                    section("Input", e.input); section("Output", e.output); section("Limits", e.constraints)
                    ForEach(Array(e.cases.prefix(3).enumerated()), id: \.offset) { i, c in
                        HStack(alignment: .top, spacing: 12) { example("Input", c.i); example("Answer", c.o) }
                    }
                    HStack(spacing: 10) { Button("Use example as input") { s.setInput(e.cases.first?.i ?? ""); app.toast = "Loaded. Press Run to try it." }.buttonStyle(QuietButton()); if !v.contrast { CostButton(e: e) } }
                    if v.contrast { BreakPane(v: v) }
                    PlanPane(v: v)
                    if !app.restricted { HelpPane(v: v) }
                }.padding(.horizontal, 26).padding(.vertical, 16).frame(maxWidth: 640, alignment: .leading).frame(maxWidth: .infinity, alignment: .leading)
            }
            .safeAreaInset(edge: .bottom) {
                if !v.contrast { HStack(spacing: 10) { Button(v.running ? "Checking \(v.tried)" : "Check my answer") { Task { await v.submit() } }.buttonStyle(PrimaryButton()).fixedSize().disabled(v.running); Button("Try the examples") { Task { await v.runExamples() } }.buttonStyle(QuietButton()).fixedSize().disabled(v.running); Spacer(minLength: 0); if !app.narrow { Confidence(v: v).fixedSize() } }.padding(.horizontal, 26).padding(.vertical, 12).background(Ink.void) }
            }
        }
    }
    @ViewBuilder private func section(_ t: String, _ b: String) -> some View { if !b.isEmpty { VStack(alignment: .leading, spacing: 4) { Text(t).font(Type.body(12, .semibold)).foregroundStyle(Ink.second); Markdown(b, size: 14) } } }
    private func example(_ t: String, _ b: String) -> some View { VStack(alignment: .leading, spacing: 4) { Text(t).font(Type.body(12)).foregroundStyle(Ink.second); Text(b.hasSuffix("\n") ? String(b.dropLast()) : b).font(Type.code(13)).lineLimit(14).padding(10).frame(maxWidth: .infinity, alignment: .topLeading).background(RoundedRectangle(cornerRadius: 10).fill(Ink.fill)).textSelection(.enabled) } }
}
struct Confidence: View {
    @Bindable var v: Solver
    var body: some View { Menu { ForEach(1...5, id: \.self) { n in Button(["Guessing", "Unsure", "Even odds", "Fairly sure", "Certain"][n - 1]) { v.edit { $0.confidence = n } } }; if v.saved.confidence != nil { Button("Clear") { v.edit { $0.confidence = nil } } } } label: { Text(v.saved.confidence.map { ["Guessing", "Unsure", "Even odds", "Fairly sure", "Certain"][$0 - 1] } ?? "How sure are you?").font(Type.body(12)) }.menuStyle(.button).buttonStyle(BareButton()).menuIndicator(.hidden).menuName("How sure are you?") }
}
/// Reads the largest limit in the statement and shows how much work each growth rate would mean.
struct CostButton: View {
    let e: Exercise
    @State private var open = false
    static func largest(_ s: String) -> Double? {
        let t = s.replacingOccurrences(of: ",", with: "").replacingOccurrences(of: " ", with: "").replacingOccurrences(of: "\u{2009}", with: "")
        let sup: [Character: Character] = ["⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4", "⁵": "5", "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9"]
        var v: [Double] = t.matches(of: /[nmqkNMQ](?:,[a-zA-Z])*[≤<=]+(\d+)(?![·⁰¹²³⁴⁵⁶⁷⁸⁹\d])/).compactMap { Double($0.1) }
        v += t.matches(of: /[nmqkNMQ][≤<=]+(?:(\d+)·)?10([⁰¹²³⁴⁵⁶⁷⁸⁹]+)/).compactMap { m in Double(String(m.2.compactMap { sup[$0] })).map { pow(10, $0) * (m.1.flatMap { Double($0) } ?? 1) } }
        return v.max()
    }
    var body: some View {
        Button("What can I afford?") { open = true }.buttonStyle(QuietButton()).popover(isPresented: $open) {
            VStack(alignment: .leading, spacing: 12) {
                if let n = Self.largest(e.constraints) {
                    Text("If n is \(n.formatted())").font(Type.body(14, .semibold))
                    Grid(alignment: .leading, horizontalSpacing: 22, verticalSpacing: 7) {
                        ForEach([("log n", log2(max(2, n))), ("n", n), ("n log n", n * log2(max(2, n))), ("n²", n * n), ("n³", n * n * n), ("2ⁿ", pow(2, min(n, 1000)))], id: \.0) { t, c in GridRow { Text(t).font(Type.code(13)); Text(c > 1e15 ? "over a quadrillion steps" : "about \(c.formatted(.number.precision(.significantDigits(2)).notation(.compactName))) steps").foregroundStyle(Ink.second); Label(c <= 2e7 ? "fine" : c <= 5e8 ? "C++ or Rust only" : "too slow", systemImage: c <= 2e7 ? "checkmark" : c <= 5e8 ? "exclamationmark" : "xmark").foregroundStyle(c <= 2e7 ? Ink.pass : c <= 5e8 ? Ink.warn : Ink.fail) } }
                    }
                    Text("A rough guide: ten million simple steps a second in Python, a few hundred million in C++ or Rust.").font(Type.body(12)).foregroundStyle(Ink.third).fixedSize(horizontal: false, vertical: true)
                } else { Text("No size limit was found in this statement.").font(Type.body(13)) }
            }.font(Type.body(13)).padding(20).frame(width: 380)
        }
    }
}
/// Turning a story into a plan. Every field is optional and kept with the problem.
struct PlanPane: View {
    @Bindable var v: Solver
    @State private var open = false
    static let fields = [("given", "What am I given?"), ("find", "What must I print?"), ("tiny", "Smallest case, solved by hand"), ("repeat", "What work repeats?"), ("true", "What stays true at every step?")]
    var body: some View {
        DisclosureGroup(isExpanded: $open) {
            VStack(alignment: .leading, spacing: 12) { ForEach(Self.fields, id: \.0) { k, t in VStack(alignment: .leading, spacing: 4) { Text(t).font(Type.body(13)).foregroundStyle(Ink.second); TextField("I don't know yet", text: Binding(get: { v.saved.plan[k] ?? "" }, set: { x in v.edit { $0.plan[k] = x } }), axis: .vertical).textFieldStyle(.plain).font(Type.body(14)).padding(9).background(RoundedRectangle(cornerRadius: 8).fill(Ink.fill)) } } }.padding(.top, 10)
        } label: { Text("Plan it first").font(Type.body(14, .semibold)) }.onAppear { open = !v.saved.plan.isEmpty }
    }
}
struct HelpPane: View {
    @Environment(AppModel.self) private var app
    @Bindable var v: Solver
    @State private var sure = false
    var body: some View {
        let h = v.hints
        VStack(alignment: .leading, spacing: 12) {
            Text("Help, one step at a time").font(Type.body(14, .semibold))
            ForEach(0..<min(v.saved.hints, h.count), id: \.self) { i in VStack(alignment: .leading, spacing: 3) { Text((Help(rawValue: i + 1) ?? .none).title).font(Type.body(12)).foregroundStyle(Ink.ion); Markdown(h[i], size: 14) }.transition(.opacity.combined(with: .move(edge: .top))) }
            HStack(spacing: 10) {
                if v.saved.hints < h.count { Button(v.saved.hints == 0 ? "Give me one hint" : "Next hint: \((Help(rawValue: v.saved.hints + 1) ?? .none).title.lowercased())") { withAnimation(.settle) { v.nextHint() } }.buttonStyle(QuietButton()) }
                if !v.saved.revealed { Button("Show the full solution") { sure = true }.buttonStyle(BareButton()).font(Type.body(13)) }
            }
            if v.saved.help > 0 { Text("A pass now is recorded as assisted. A fresh version comes back later so you can do it alone.").font(Type.body(12)).foregroundStyle(Ink.third).fixedSize(horizontal: false, vertical: true) }
            Toggle("I had help outside the app", isOn: Binding(get: { v.saved.outside }, set: { x in v.edit { $0.outside = x } })).toggleStyle(.checkbox).font(Type.body(12)).foregroundStyle(Ink.second)
            if let k = v.solution { SolutionView(v: v, k: k) }
        }.confirmationDialog("Show the full solution?", isPresented: $sure) { Button("Show it") { withAnimation(.settle) { v.reveal() } }; Button("Keep trying", role: .cancel) {} } message: { Text("This problem will count as assisted. A different one on the same skill comes back tomorrow.") }
    }
}
struct SolutionView: View {
    @Environment(AppModel.self) private var app
    @Bindable var v: Solver
    let k: SealedExercise
    @State private var lang = "python"
    var body: some View {
        VStack(alignment: .leading, spacing: 14) {
            if k.cpp != nil || k.rust != nil { Tabs(items: [("python", "Python")] + (k.cpp != nil ? [("cpp", "C++")] : []) + (k.rust != nil ? [("rust", "Rust")] : []), selection: $lang, size: 12) }
            CodeBlock(code: lang == "cpp" ? k.cpp ?? "" : lang == "rust" ? k.rust ?? "" : k.solution, language: lang, numbered: true)
            part("Why it is right", k.proof); part("Cost", k.complexity); part("Where people slip", k.failure); part("Now change one thing", k.transfer_q)
            Button("Close it and rebuild from memory") { withAnimation(.settle) { v.rebuild() } }.buttonStyle(QuietButton(tint: Ink.ion))
        }.padding(.top, 6)
    }
    @ViewBuilder private func part(_ t: String, _ b: String) -> some View { if !b.isEmpty { VStack(alignment: .leading, spacing: 4) { Text(t).font(Type.body(13, .semibold)); Markdown(b, size: 14) } } }
}
struct BreakPane: View {
    @Bindable var v: Solver
    @State private var text = ""
    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            Text("Find an input that makes the program on the left wrong").font(Type.body(14, .semibold)).fixedSize(horizontal: false, vertical: true)
            TextEditor(text: $text).font(Type.code(14)).scrollContentBackground(.hidden).frame(minHeight: 90, maxHeight: 160).padding(10).background(RoundedRectangle(cornerRadius: 12).fill(Ink.fill)).accessibilityLabel("Your input")
            Button(v.running ? "Trying…" : "Try to break it") { v.edit { $0.input = text }; Task { await v.tryBreak() } }.buttonStyle(PrimaryButton()).disabled(text.isEmpty || v.running)
            if let b = v.breaker { VStack(alignment: .leading, spacing: 8) { Label(b.text, systemImage: b.ok ? "checkmark" : "arrow.uturn.left").foregroundStyle(b.ok ? Ink.pass : Ink.warn).font(Type.body(14, .medium)); if !b.right.isEmpty { Grid(alignment: .leading, horizontalSpacing: 18, verticalSpacing: 4) { GridRow { Text("It printed").foregroundStyle(Ink.second); Text(b.flawed.prefix(300)).font(Type.code(13)) }; GridRow { Text("Right answer").foregroundStyle(Ink.second); Text(b.right.prefix(300)).font(Type.code(13)) } }.font(Type.body(13)) }; if b.ok { AfterPass(v: v) } } }
        }.onAppear { text = v.saved.input }
    }
}

/// Results of checking an answer.
struct JudgePane: View {
    @Environment(AppModel.self) private var app
    @Bindable var s: Studio
    let e: Exercise
    @State private var open: String?
    var body: some View {
        if let v = app.solver(e.id) {
            if v.running { VStack(spacing: 14) { Text("\(v.tried)").font(Type.display(72, .ultraLight)).contentTransition(.numericText()).animation(.quick, value: v.tried); Text("cases checked").foregroundStyle(Ink.second); Button("Stop") { v.stop() }.buttonStyle(QuietButton()) }.frame(maxWidth: .infinity, maxHeight: .infinity) }
            else if let r = v.suite { results(v, r) }
            else { EmptyNote(title: "Not checked yet", detail: "Examples show the shape of the answer. The full check also tries the edges.", action: ("Check my answer", { Task { await v.submit() } })) }
        }
    }
    private func results(_ v: Solver, _ r: SuiteResult) -> some View {
        let total = max(r.results.count, 1), bad = r.results.filter { $0.verdict != .passed }, secret = app.restricted
        return ScrollView {
            VStack(alignment: .leading, spacing: 16) {
                if let b = r.build { VerdictBlock(s: s, r: b).padding(.horizontal, -28) }
                else {
                    HStack(alignment: .firstTextBaseline, spacing: 12) { Text("\(r.passed)").font(Type.display(72, .ultraLight)).foregroundStyle(r.allPassed ? Ink.pass : Ink.text); Text("of \(total) cases").font(Type.body(15)).foregroundStyle(Ink.second) }.accessibilityElement(children: .combine)
                    // One mark per case, in order, so the shape of a failure is visible.
                    FlowMarks(r: r.results) { open = $0 }
                    if let f = r.results.first(where: { $0.id == open }) ?? bad.min(by: { $0.test.input.count < $1.test.input.count }), f.verdict != .passed || open != nil {
                        VStack(alignment: .leading, spacing: 10) {
                            Label("\(f.test.name): \(f.verdict.title)", systemImage: f.verdict.symbol).font(Type.body(14, .semibold)).foregroundStyle(f.verdict == .passed ? Ink.pass : Ink.fail)
                            if secret && f.test.hidden { Text("Details stay closed until the session ends.").font(Type.body(13)).foregroundStyle(Ink.second) }
                            else {
                                block("Input", f.test.input); block("Expected", f.test.expected); block("Your answer", f.actual.isEmpty ? "(nothing)" : f.actual)
                                if !f.message.isEmpty { Text(f.message).font(Type.body(13)).foregroundStyle(Ink.second) }
                                if !f.stderr.isEmpty { Text(f.stderr.suffix(700)).font(Type.code(12)).foregroundStyle(Ink.fail).textSelection(.enabled) }
                                Button("Run this case step by step") { s.setInput(f.test.input); s.tab = .output; Task { await s.execute(.manual) } }.buttonStyle(QuietButton())
                            }
                        }
                    }
                    if r.allPassed { AfterPass(v: v) } else if !secret { AfterMiss(v: v) }
                }
            }.padding(.horizontal, 28).padding(.vertical, 14).frame(maxWidth: 620, alignment: .leading).frame(maxWidth: .infinity, alignment: .leading)
        }
    }
    private func block(_ t: String, _ b: String) -> some View { VStack(alignment: .leading, spacing: 3) { Text(t).font(Type.body(12)).foregroundStyle(Ink.second); Text(b.count > 600 ? b.prefix(600) + "…" : b).font(Type.code(13)).textSelection(.enabled) } }
}
struct FlowMarks: View { let r: [CaseResult]; let pick: (String) -> Void
    var body: some View { LazyVGrid(columns: [GridItem(.adaptive(minimum: 18), spacing: 4)], alignment: .leading, spacing: 4) { ForEach(r) { c in Button { pick(c.id) } label: { Image(systemName: c.verdict == .passed ? "circle.fill" : c.verdict == .timeout ? "clock.fill" : "xmark").font(.system(size: c.verdict == .passed ? 8 : 11, weight: .bold)).foregroundStyle(c.verdict == .passed ? Ink.pass : Ink.fail).frame(width: 18, height: 18) }.buttonStyle(.plain).help("\(c.test.name): \(c.verdict.title), \(ms(c.seconds))").accessibilityLabel("\(c.test.name): \(c.verdict.title)") } } } }
struct AfterPass: View {
    @Environment(AppModel.self) private var app
    @Bindable var v: Solver
    var body: some View {
        let full = v.outcome != nil, st = app.skills[v.e.skill]
        VStack(alignment: .leading, spacing: 14) {
            if full {
                Text(v.outcome?.independent == true ? "Solved on your own." : "Solved with help.").font(Type.display(22, .regular))
                if let d = st?.due { Text("This skill comes back \(relative(d, app.now)), with a problem you have not seen.").font(Type.body(14)).foregroundStyle(Ink.second) }
                if !v.noted { HStack { TextField("What clicked? One sentence for your notebook.", text: $v.note, axis: .vertical).textFieldStyle(.plain).font(Type.body(14)).onSubmit { v.saveNote() }; Button("Keep") { v.saveNote() }.buttonStyle(QuietButton()).disabled(v.note.isEmpty) }.padding(12).background(RoundedRectangle(cornerRadius: 12).fill(Ink.fill)) }
            } else { Text("The examples pass. The full check also tries the edges.").font(Type.body(14)); Button("Check my answer") { Task { await v.submit() } }.buttonStyle(PrimaryButton()) }
            HStack(spacing: 10) {
                if full, let n = app.next(after: v.e) { Button("Next: \(n.title)") { app.open(n.id) }.buttonStyle(PrimaryButton()) }
                if !v.contrast { Button("Try to break it") { Task { await v.runStress() } }.buttonStyle(QuietButton()) }
            }
            StressLine(v: v)
        }
    }
}
struct AfterMiss: View {
    @Environment(AppModel.self) private var app
    @Bindable var v: Solver
    @State private var saving = false
    @State private var belief = ""
    @State private var rule = ""
    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            let f = Diagnoser.classify(Evidence(verdict: v.suite?.verdict))
            if let row = f.row { VStack(alignment: .leading, spacing: 4) { Text(row.probe).font(Type.display(18, .regular)).fixedSize(horizontal: false, vertical: true); Text(row.drill).font(Type.body(13)).foregroundStyle(Ink.second).fixedSize(horizontal: false, vertical: true) } }
            HStack(spacing: 10) { Button("Find a smaller failing case") { Task { await v.runStress() } }.buttonStyle(QuietButton()); Button("Save this mistake") { saving.toggle() }.buttonStyle(QuietButton()) }
            StressLine(v: v)
            if saving { VStack(alignment: .leading, spacing: 8) { TextField("What did I believe that was not true?", text: $belief, axis: .vertical); TextField("Rule for next time", text: $rule, axis: .vertical); Button("Save") { v.saveMistake(belief: belief, rule: rule); saving = false }.buttonStyle(QuietButton(tint: Ink.ion)).disabled(belief.isEmpty && rule.isEmpty) }.textFieldStyle(.plain).font(Type.body(14)).padding(14).background(RoundedRectangle(cornerRadius: 12).fill(Ink.fill)) }
        }
    }
}
struct StressLine: View { @Bindable var v: Solver
    var body: some View { if let r = v.stress { VStack(alignment: .leading, spacing: 8) { Label(r.note.isEmpty ? r.summary : r.note, systemImage: r.failure == nil ? "checkmark" : "xmark").font(Type.body(13, .medium)).foregroundStyle(r.failure == nil ? Ink.second : Ink.fail); if let f = r.failure, !v.app.restricted { Grid(alignment: .topLeading, horizontalSpacing: 18, verticalSpacing: 5) { GridRow { Text("Input").foregroundStyle(Ink.second); Text(f.input.prefix(500)).font(Type.code(13)) }; GridRow { Text("Expected").foregroundStyle(Ink.second); Text(f.expected.prefix(300)).font(Type.code(13)) }; GridRow { Text("Yours").foregroundStyle(Ink.second); Text((f.actual.isEmpty ? f.verdict.title : f.actual).prefix(300)).font(Type.code(13)) } }.font(Type.body(13)).textSelection(.enabled); Button("Step through it") { v.app.studio.setInput(f.input); v.app.studio.tab = .output; Task { await v.app.studio.execute(.manual) } }.buttonStyle(QuietButton()) } } } } }
func relative(_ d: Date, _ now: Date) -> String { let n = Calendar.current.dateComponents([.day], from: Calendar.current.startOfDay(for: now), to: Calendar.current.startOfDay(for: d)).day ?? 0; return n <= 0 ? "today" : n == 1 ? "tomorrow" : "in \(n) days" }

extension AppModel {
    /// The next unsolved item on the same path.
    func next(after e: Exercise) -> ContentIndex.E? {
        guard let c = content else { return nil }
        if contest?.running == true { return nil }
        let done = Set(attempts.filter { $0.outcome == .passed }.map(\.item)), g = String(e.id.prefix(3)), all = c.index.exercises.filter { $0.id.hasPrefix(g) && !$0.sealed }
        return all.first { $0.id > e.id && !done.contains($0.id) } ?? all.first { !done.contains($0.id) && $0.id != e.id }
    }
    func contestSubmit(_ id: String, _ r: SuiteResult) {
        guard var c = contest, c.running, let i = c.items.firstIndex(of: id), r.build?.verdict != .missingTool else { return }
        let share = r.results.isEmpty ? 0 : Double(r.passed) / Double(r.results.count)
        c.events.append(ContestEvent(at: now, kind: .submit, problem: i, points: c.profile.scoring == .partial ? (share * 100).rounded() : nil, verdict: r.verdict)); contest = c
    }
}
extension Studio {
    func adopt(_ d: Doc) { if !docs.contains(where: { $0.id == d.id }) { insert(d) }; activate(d.id) }
    func setLive(_ id: String, _ on: Bool) { change(id) { $0.live = on } }
}

/// Every open practice item. Unseen assessment problems keep neutral names.
struct ProblemsView: View {
    @Environment(AppModel.self) private var app
    @State private var q = ""
    @State private var band = ""
    @State private var show = "open"
    @State private var blind = false
    var body: some View {
        if let c = app.content {
            let done = Set(app.attempts.filter { $0.outcome == .passed }.map(\.item)), tried = Set(app.attempts.map(\.item))
            let all = c.index.exercises.filter { e in (band.isEmpty || e.id.hasPrefix(band)) && (show == "all" || (show == "done") == done.contains(e.id)) && (q.isEmpty || (e.sealed || blind ? e.id : "\(e.id) \(e.title) \(e.skill)").localizedCaseInsensitiveContains(q)) }
            VStack(alignment: .leading, spacing: 0) {
                HStack(alignment: .firstTextBaseline) { PageTitle(title: "Problems"); Spacer(); Button("Surprise me") { if let e = all.filter({ !$0.sealed && !done.contains($0.id) }).randomElement() { app.open(e.id) } }.buttonStyle(QuietButton()) }.padding(.horizontal, 40).padding(.top, 60)
                HStack(spacing: 16) {
                    TextField("Search by idea or name", text: $q).textFieldStyle(.plain).font(Type.body(15)).frame(maxWidth: 260)
                    Choose(label: "Level", items: [("", "Every level")] + Band.all.map { ($0.id, $0.title) }, selection: $band)
                    Tabs(items: [("open", "To do"), ("done", "Solved"), ("all", "All")], selection: $show)
                    Toggle("Hide titles", isOn: $blind).toggleStyle(.checkbox).font(Type.body(13)).fixedSize(); Spacer()
                    Text("\(all.count)").font(Type.body(13)).monospacedDigit().foregroundStyle(Ink.third)
                }.padding(.horizontal, 40).padding(.vertical, 14).hairline(.bottom)
                ScrollView { LazyVStack(spacing: 0) { ForEach(all) { e in
                    Button { app.open(e.id) } label: {
                        HStack(spacing: 14) {
                            Image(systemName: done.contains(e.id) ? "checkmark" : tried.contains(e.id) ? "circle.lefthalf.filled" : "circle").font(.system(size: 11)).foregroundStyle(done.contains(e.id) ? Ink.pass : Ink.third).frame(width: 14).accessibilityLabel(done.contains(e.id) ? "Solved" : tried.contains(e.id) ? "Started" : "New")
                            Text(e.sealed && !done.contains(e.id) || blind ? "Unseen \(e.id)" : e.title).font(Type.body(14.5)).lineLimit(1)
                            Text(kind(e.slot)).font(Type.body(12)).foregroundStyle(Ink.third); Spacer()
                            if !e.verified { Text("Provisional").font(Type.body(12)).foregroundStyle(Ink.warn) }
                            Text("\(e.minutes) min").font(Type.body(12)).monospacedDigit().foregroundStyle(Ink.third)
                            Text(Band.all.first { $0.id == e.id.prefix(3) }?.target ?? "").font(Type.body(12)).foregroundStyle(Ink.second).frame(width: 110, alignment: .trailing)
                        }
                    }.buttonStyle(RowButton())
                } }.padding(.horizontal, 28).padding(.vertical, 10) }
            }
        } else { MissingContent() }
    }
    private func kind(_ s: String) -> String { ["debug": "Fix it", "contrast": "Break it", "checkpoint": "Checkpoint", "transfer": "New setting", "reserve": "Later check"][s] ?? "" }
}
struct MissingContent: View { var body: some View { EmptyNote(title: "Lessons are not installed", detail: "The content pack inside the app could not be read. The Playground still works. Reinstall the app to bring the lessons back.") } }
