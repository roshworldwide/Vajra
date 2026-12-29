import AppKit
import MasteryCore
import SwiftUI
import UniformTypeIdentifiers

/// A shelf of titled choices on the left, one open on the right.
struct Shelf<T: Identifiable & Hashable, D: View>: View {
    let items: [T]; let title: (T) -> String; var note: (T) -> String = { _ in "" }; let empty: String; @ViewBuilder let detail: (T) -> D
    @State private var pick: T.ID?
    var body: some View {
        if items.isEmpty { EmptyNote(title: "Nothing here yet", detail: empty).frame(maxWidth: .infinity, maxHeight: .infinity) } else {
            HStack(spacing: 0) {
                ScrollView { VStack(alignment: .leading, spacing: 0) { ForEach(items) { x in Button { withAnimation(.quick) { pick = x.id } } label: { VStack(alignment: .leading, spacing: 2) { Text(title(x)).font(Type.body(13.5, x.id == (pick ?? items[0].id) ? .semibold : .regular)).multilineTextAlignment(.leading); if !note(x).isEmpty { Text(note(x)).font(Type.body(11.5)).foregroundStyle(Ink.third) } } }.buttonStyle(RowButton(selected: x.id == (pick ?? items[0].id))) } }.padding(.horizontal, 12).padding(.vertical, 14) }.frame(width: 240)
                if let x = items.first(where: { $0.id == pick }) ?? items.first { detail(x).id(x.id).frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading).hairline(.leading) }
            }.frame(maxHeight: .infinity)
        }
    }
}
struct Writing: View { let label: String; @Binding var text: String; var lines = 4; var mono = false
    var body: some View { VStack(alignment: .leading, spacing: 6) { Text(label).font(Type.body(13)).foregroundStyle(Ink.second); TextEditor(text: $text).font(mono ? Type.code(13) : Type.body(14.5)).lineSpacing(mono ? 2 : 4).scrollContentBackground(.hidden).padding(8).frame(height: CGFloat(lines) * 21 + 18).background(RoundedRectangle(cornerRadius: 12).fill(Ink.fill)).accessibilityLabel(label) } } }

// MARK: Proof studio
struct ProofState: Codable, Equatable { var says: Bool?, input = "", tried = 0, broke = false, argument = "", parts: Set<Int> = [], shown = false, counted = false }
struct ProofStudio: View { @Environment(AppModel.self) private var app
    var body: some View { Shelf(items: app.extras.claims, title: { String($0.claim.replacing("`", with: "").prefix(70)) }, note: { c in let s = app.profile.get("claim.\(c.id)", ProofState()); return s.counted ? "Settled" : s.tried > 0 ? "\(s.tried) cases tried" : (Band.all.first { $0.id == c.band }?.title ?? "") }, empty: "Claims to prove or break arrive with the extra library.") { ProofView(c: $0) } } }
struct ProofView: View {
    @Environment(AppModel.self) private var app
    let c: Extras.Claim
    @State private var s = ProofState()
    @State private var out: (String, String, String)?
    @State private var busy = false
    var body: some View {
        ScrollView { VStack(alignment: .leading, spacing: 18) {
            Text("True for every legal input?").font(Type.body(13)).foregroundStyle(Ink.second); Text(Markdown.attributed(c.claim, 24)).font(Type.display(24)).lineSpacing(4).fixedSize(horizontal: false, vertical: true)
            HStack { Button("It always holds") { s.says = true }.buttonStyle(QuietButton(tint: s.says == true ? Ink.ion : Ink.text)); Button("It can fail") { s.says = false }.buttonStyle(QuietButton(tint: s.says == false ? Ink.ion : Ink.text)) }
            if !c.candidate.isEmpty {
                Writing(label: "Try to break it. \(c.input_help)", text: $s.input, lines: 4, mono: true)
                HStack { Button(busy ? "Running both" : "Compare the two programs") { Task { await attack() } }.buttonStyle(QuietButton(tint: Ink.ion)).disabled(busy || s.input.isEmpty); if s.tried > 0 { Text("\(s.tried) tried").font(Type.body(12)).foregroundStyle(Ink.third) } }
                if let o = out { VStack(alignment: .leading, spacing: 8) { Text(o.0).font(Type.body(15, .medium)).foregroundStyle(s.broke ? Ink.pass : Ink.text).fixedSize(horizontal: false, vertical: true); if !o.1.isEmpty || !o.2.isEmpty { HStack(alignment: .top, spacing: 30) { col("The claim's method", o.1); col("Checked every way", o.2) } } } }
                Disclosure2(title: "Read both programs") { VStack(alignment: .leading, spacing: 10) { CodeBlock(code: c.candidate, language: "python", onRun: nil); CodeBlock(code: c.reference, language: "python", onRun: nil) }.padding(.top, 8) }
            }
            Writing(label: c.holds && s.says != false ? "Your argument" : "What went wrong, and what would be true instead?", text: $s.argument, lines: 7)
            Text("Read your own argument again. Does it cover these?").font(Type.body(13)).foregroundStyle(Ink.second)
            ForEach(Array(c.parts.enumerated()), id: \.offset) { i, p in Toggle(isOn: Binding(get: { s.parts.contains(i) }, set: { if $0 { s.parts.insert(i) } else { s.parts.remove(i) } })) { Rich(p, 14) }.toggleStyle(.checkbox) }
            HStack { Button("Settle it") { settle() }.buttonStyle(PrimaryButton()).disabled(s.says == nil || s.argument.count < 40 || s.parts.count < c.parts.count); Button("Show the argument") { withAnimation(.settle) { s.shown = true } }.buttonStyle(BareButton()).disabled(app.restricted) }
            if s.shown || s.counted { VStack(alignment: .leading, spacing: 10) { Text(s.says == c.holds ? "You called it." : c.holds ? "It does hold." : "It does not hold.").font(Type.body(15, .semibold)).foregroundStyle(s.says == c.holds ? Ink.pass : Ink.warn); Markdown(c.argument, size: 14.5); if !c.gap.isEmpty { Text("Where people leave a gap").font(Type.body(13, .semibold)); Markdown(c.gap, size: 14) }; Text("Judged by you against the list above. No program can check a written proof here.").font(Type.body(12)).foregroundStyle(Ink.third) } }
        }.padding(36).frame(maxWidth: 760, alignment: .leading).frame(maxWidth: .infinity, alignment: .leading) }
        .onAppear { s = app.profile.get("claim.\(c.id)", ProofState()) }.onChange(of: s) { app.profile.set("claim.\(c.id)", s) }
    }
    private func col(_ t: String, _ x: String) -> some View { VStack(alignment: .leading, spacing: 4) { Text(t).font(Type.body(12)).foregroundStyle(Ink.second); Text(x).font(Type.code(15)).textSelection(.enabled) } }
    private func attack() async {
        busy = true; defer { busy = false }; let i = s.input.hasSuffix("\n") ? s.input : s.input + "\n"; func go(_ p: String) async -> RunResult { await Runner.shared.execute(RunRequest(session: "proof-\(UUID().uuidString)", document: "proof", language: "python", source: p, stdin: .text(i))) }
        let v = await go(c.valid); guard v.verdict == .passed else { out = ("That input is not legal, so it proves nothing. \(v.stderr.split(separator: "\n").last.map(String.init) ?? "")", "", ""); return }
        async let x = go(c.candidate), y = go(c.reference); let a = await x, b = await y; s.tried += 1
        guard b.verdict == .passed else { out = ("The checking program could not finish on this input.", "", ""); return }
        if a.verdict == .passed, Comparison.tokens.matches(a.stdout, b.stdout) { out = ("They agree on this one. That is one more case, not a proof.", a.stdout, b.stdout) } else { s.broke = true; out = ("You broke it. One counterexample settles it.", a.verdict == .passed ? a.stdout : a.verdict.title, b.stdout) }
    }
    private func settle() {
        let right = s.says == c.holds && (c.holds || c.candidate.isEmpty || s.broke); if !right && !s.shown { app.toast = s.says == c.holds ? "Find an input that breaks it first." : "Look again before you settle it." ; return }
        if right, !s.shown, !s.counted { app.profile.set("proofs.\(c.band)", app.profile.get("proofs.\(c.band)", 0) + 1) }; try? app.profile.record("proof", subject: c.id, ["right": "\(right)", "shown": "\(s.shown)", "text": s.argument]); withAnimation(.settle) { s.counted = true }
    }
}

// MARK: Interactive judge
struct JudgeRoom: View { @Environment(AppModel.self) private var app
    var body: some View { Shelf(items: app.extras.interactive, title: \.title, note: \.limit, empty: "Interactive problems arrive with the extra library.") { JudgeTable(p: $0) } } }
struct JudgeTable: View {
    @Environment(AppModel.self) private var app
    let p: Extras.Interactive
    @State private var editor: EditorController?
    @State private var report: InteractiveJudge.Report?
    @State private var seed = 1
    @State private var busy = false
    @State private var stop: (@Sendable () -> Void)?
    var body: some View {
        HStack(spacing: 0) {
            VStack(spacing: 0) { if let e = editor { EditorHost(controller: e) }; HStack { Stepper("Hidden case \(seed)", value: $seed, in: 1...99).font(Type.body(13)); Spacer(); if busy { Button("Stop") { stop?() }.buttonStyle(QuietButton()) }; Button("Start the conversation") { Task { await go() } }.buttonStyle(PrimaryButton()).disabled(busy) }.padding(14).hairline(.top) }.frame(maxWidth: .infinity)
            ScrollView { VStack(alignment: .leading, spacing: 14) {
                Text(p.title).font(Type.display(22)); Markdown(p.statement, size: 14); if !app.restricted { Disclosure(title: "One hint", text: p.hint) }
                if let r = report { Text(verdict(r)).font(Type.body(15, .semibold)).foregroundStyle(r.end == .accepted ? Ink.pass : Ink.warn).fixedSize(horizontal: false, vertical: true)
                    ForEach(r.transcript.prefix(300)) { l in HStack { if !l.fromJudge { Spacer(minLength: 40) }; Text(l.text).font(Type.code(13)).padding(.horizontal, 11).padding(.vertical, 6).background(RoundedRectangle(cornerRadius: 11).fill(l.fromJudge ? AnyShapeStyle(Ink.fill) : AnyShapeStyle(Ink.ion.opacity(0.14)))).accessibilityLabel("\(l.fromJudge ? "Judge" : "You"): \(l.text)"); if l.fromJudge { Spacer(minLength: 40) } } } }
            }.padding(24) }.frame(width: 370).hairline(.leading)
        }.onAppear { if editor == nil { let e = EditorController(text: app.profile.get("judge.\(p.id)", p.starter), language: "python", style: app.settings.editor); e.onChange = { t in app.profile.set("judge.\(p.id)", t) }; editor = e } }.onDisappear { stop?() }
    }
    private func verdict(_ r: InteractiveJudge.Report) -> String { switch r.end { case .accepted: "Accepted, in \(r.transcript.count { !$0.fromJudge }) messages."; case .wrong: "Wrong. \(r.message)"; case .protocolError: "The judge did not understand a message. \(r.message)"; case .idle: r.message; case .cancelled: "Stopped. Both programs have ended."; case .crashed: "Your program ended early. \(r.message)"; case .unavailable: r.message } }
    private func go() async { busy = true; report = nil; let s = editor?.text ?? ""; report = await InteractiveJudge.run(interactor: p.interactor, seed: seed, language: "python", source: s) { f in Task { @MainActor in stop = f } }; busy = false; stop = nil; if let r = report { try? app.profile.record("interactive", subject: p.id, ["end": r.end.rawValue, "seed": "\(seed)", "source": digest(s)]) } }
}

// MARK: Problem author
struct Draft: Codable, Identifiable, Hashable { var id = UUID().uuidString, version = 1, title = "New problem", statement = "", input = "", output = "", limits = "", license = "Mine, shared only by me", example = "", validator = "import sys\nn = int(input())\nassert 1 <= n <= 100\nassert not sys.stdin.read().strip()\n", generator = "import random, sys\nrandom.seed(int(sys.argv[1]))\nprint(random.randint(1, 100))\n", oracle = "n = int(input())\nprint(sum(range(n + 1)))\n", fast = "n = int(input())\nprint(n * (n + 1) // 2)\n", wrong = "n = int(input())\nprint(n * n // 2)\n", proof = "", report = "" }
struct AuthorView: View {
    @Environment(AppModel.self) private var app
    @State private var all: [Draft] = []
    @State private var pick: String?
    @State private var busy = false
    var body: some View {
        HStack(spacing: 0) {
            VStack(alignment: .leading, spacing: 0) { Button { let d = Draft(); all.append(d); pick = d.id } label: { Label("New problem", systemImage: "plus").font(Type.body(13)) }.buttonStyle(RowButton()); ForEach(all) { d in Button { pick = d.id } label: { Text(d.title).font(Type.body(13.5, pick == d.id ? .semibold : .regular)) }.buttonStyle(RowButton(selected: pick == d.id)) }; Spacer() }.padding(12).frame(width: 220)
            if let i = all.firstIndex(where: { $0.id == pick }) { ScrollView { VStack(alignment: .leading, spacing: 16) {
                TextField("Title", text: $all[i].title).textFieldStyle(.plain).font(Type.display(26)); Writing(label: "Story and question", text: $all[i].statement, lines: 5)
                HStack(alignment: .top, spacing: 14) { Writing(label: "Input", text: $all[i].input, lines: 3); Writing(label: "Output", text: $all[i].output, lines: 3); Writing(label: "Limits", text: $all[i].limits, lines: 3) }
                Writing(label: "One example input", text: $all[i].example, lines: 2, mono: true)
                HStack(alignment: .top, spacing: 14) { Writing(label: "Is this input legal?", text: $all[i].validator, lines: 8, mono: true); Writing(label: "Make a small case from a seed", text: $all[i].generator, lines: 8, mono: true) }
                HStack(alignment: .top, spacing: 14) { Writing(label: "Slow and surely right", text: $all[i].oracle, lines: 8, mono: true); Writing(label: "Fast", text: $all[i].fast, lines: 8, mono: true); Writing(label: "Believable and wrong", text: $all[i].wrong, lines: 8, mono: true) }
                Writing(label: "Why the fast one is right", text: $all[i].proof, lines: 4)
                HStack { Button(busy ? "Testing 40 cases" : "Test the problem") { Task { await test(all[i].id) } }.buttonStyle(PrimaryButton()).disabled(busy); Button("Export a package…") { export(all[i]) }.buttonStyle(QuietButton()); Spacer(); Button("Delete") { all.remove(at: i); pick = all.first?.id }.buttonStyle(BareButton()) }
                if !all[i].report.isEmpty { Text(all[i].report).font(Type.body(14)).lineSpacing(5).textSelection(.enabled) }
            }.padding(32) }.hairline(.leading) } else { EmptyNote(title: "Setting a problem teaches you to read one", detail: "Write a statement, a slow answer you trust and a fast one. The app looks for a case where they disagree.").frame(maxWidth: .infinity, maxHeight: .infinity) }
        }.onAppear { all = app.profile.get("authored", [Draft]()); pick = pick ?? all.first?.id }.onChange(of: all) { app.profile.set("authored", all) }
    }
    private func test(_ id: String) async {
        guard let d = all.first(where: { $0.id == id }) else { return }; busy = true; defer { busy = false }; var lines: [String] = [], legal = 0, agree = 0, caught = 0, first: String?
        func go(_ s: String, _ i: String, args: [String] = []) async -> RunResult { await Runner.shared.execute(RunRequest(session: "author-\(UUID().uuidString)", document: "author", language: "python", source: s, arguments: args, stdin: .text(i))) }
        func fill() -> Bool { [d.statement, d.input, d.output, d.limits, d.proof].allSatisfy { !$0.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty } }
        await withTaskGroup(of: (Int, Bool, Bool, Bool, String).self) { g in
            for s in 1...40 { if s > 6 { if let r = await g.next() { take(r) } }; g.addTask { let i = await go(d.generator, "", args: ["\(s)"]); guard i.verdict == .passed else { return (s, false, false, false, i.stderr) }; let ok = await go(d.validator, i.stdout).verdict == .passed; let a = await go(d.oracle, i.stdout), b = await go(d.fast, i.stdout), c = await go(d.wrong, i.stdout); return (s, ok, a.verdict == .passed && b.verdict == .passed && Comparison.tokens.matches(b.stdout, a.stdout), c.verdict != .passed || !Comparison.tokens.matches(c.stdout, a.stdout), i.stdout) } }
            for await r in g { take(r) }
        }
        func take(_ r: (Int, Bool, Bool, Bool, String)) { if r.1 { legal += 1 }; if r.2 { agree += 1 } else if first == nil { first = "seed \(r.0): \(r.4.prefix(120))" }; if r.3 { caught += 1 } }
        lines.append("\(legal) of 40 generated cases are legal."); lines.append("The two answers agree on \(agree) of 40.\(first.map { " First difference, \($0)" } ?? "")"); lines.append(caught > 0 ? "The wrong program is caught \(caught) times." : "The wrong program is never caught. The cases are too easy.")
        let twin = app.content?.index.exercises.first { $0.title.lowercased() == d.title.lowercased() }?.title; if let t = twin { lines.append("There is already a problem called “\(t)”.") }; if !fill() { lines.append("The statement, limits or argument still has a gap.") }
        let ex = d.example.isEmpty ? nil : await go(d.validator, d.example + "\n"); if ex?.verdict != .passed { lines.append("The example input is missing or not legal.") }
        lines.append(legal == 40 && agree == 40 && caught > 0 && fill() && twin == nil && ex?.verdict == .passed ? "Ready to share. Ask someone else to read the statement without help from you." : "Not ready yet."); if let k = all.firstIndex(where: { $0.id == id }) { all[k].report = lines.joined(separator: "\n") }
    }
    private func export(_ d: Draft) { let p = NSSavePanel(); p.nameFieldStringValue = "\(d.title.replacing("/", with: "-")) v\(d.version).json"; guard p.runModal() == .OK, let u = p.url else { return }; let e = JSONEncoder(); e.outputFormatting = [.prettyPrinted, .sortedKeys]; do { try e.encode(d).write(to: u); if let k = all.firstIndex(where: { $0.id == d.id }) { all[k].version += 1 } } catch { app.toast = "Export stopped. \(error.localizedDescription)" } }
}

// MARK: Interviews and patch review
struct InterviewRoom: View { @Environment(AppModel.self) private var app
    enum Pick: Identifiable, Hashable { case talk(Extras.Interview), patch(Extras.AIPatch); var id: String { switch self { case .talk(let t): t.id; case .patch(let p): p.id } } }
    var body: some View { Shelf(items: app.extras.interviews.map(Pick.talk) + app.extras.patches.map(Pick.patch), title: { switch $0 { case .talk(let t): t.title; case .patch(let p): p.title } }, note: { switch $0 { case .talk(let t): t.kind; case .patch: "Review a generated patch" } }, empty: "Interviews and patch reviews arrive with the extra library.") { x in switch x { case .talk(let t): InterviewView(t: t); case .patch(let p): PatchReview(p: p) } } } }
struct InterviewView: View {
    @Environment(AppModel.self) private var app
    let t: Extras.Interview
    @State private var at: String?
    @State private var past: [(String, String, String)] = []
    @State private var said = ""
    @State private var marks: [Int: Int] = [:]
    var body: some View {
        ScrollView { VStack(alignment: .leading, spacing: 18) {
            Text(t.title).font(Type.display(26)); Text("A scripted conversation. The interviewer is not a real person, and nothing here predicts a hiring decision. Take the time you need, in any form that works for you.").font(Type.body(13)).foregroundStyle(Ink.second).fixedSize(horizontal: false, vertical: true)
            ForEach(Array(past.enumerated()), id: \.offset) { _, p in VStack(alignment: .leading, spacing: 5) { Markdown(p.0, size: 14).opacity(0.7); Text("You: \(p.1)").font(Type.body(14)).foregroundStyle(Ink.ion); if at == "end" { Rich(p.2, 13).foregroundStyle(Ink.second) } } }
            if let n = t.nodes.first(where: { $0.id == (at ?? t.start) }) { Markdown(n.say, size: 17); Writing(label: "Answer in your own words first", text: $said, lines: 4); Text("Then choose what is closest").font(Type.body(13)).foregroundStyle(Ink.second); ForEach(Array(n.options.enumerated()), id: \.offset) { _, o in Button { withAnimation(.settle) { past.append((n.say, said.isEmpty ? o.text : said, o.note)); said = ""; at = o.next } } label: { Rich(o.text, 14.5).multilineTextAlignment(.leading) }.buttonStyle(RowButton()) }.padding(.leading, -12) }
            if at == "end" { Text("How did it go?").font(Type.body(16, .semibold)); ForEach(Array(t.rubric.enumerated()), id: \.offset) { i, r in HStack { Rich(r, 14); Spacer(); Picker("Rating", selection: Binding(get: { marks[i] ?? -1 }, set: { marks[i] = $0 })) { Text("Not rated").tag(-1); ForEach(0..<5) { Text("\($0)").tag($0) } }.labelsHidden().fixedSize() } }
                HStack { Button("Keep in Notebook") { let b = past.map { "> \($0.0)\n\n\($0.1)\n\n*\($0.2)*" }.joined(separator: "\n\n") + "\n\n" + t.rubric.enumerated().map { "- \($1): \(marks[$0].map { $0 < 0 ? "not rated" : "\($0) of 4" } ?? "not rated")" }.joined(separator: "\n"); try? app.profile.save(Note(title: "\(t.title), \(app.now.formatted(date: .abbreviated, time: .shortened))", body: b, folder: "Interviews")); app.toast = "Saved to your notebook." }.buttonStyle(QuietButton()); Button("Again") { at = nil; past = []; marks = [:] }.buttonStyle(QuietButton()); if let e = t.exercise, !e.isEmpty { Button("Now do one alone") { app.open(e) }.buttonStyle(PrimaryButton()) } } }
        }.padding(36).frame(maxWidth: 740, alignment: .leading).frame(maxWidth: .infinity, alignment: .leading) }
    }
}
struct PatchReview: View {
    @Environment(AppModel.self) private var app
    let p: Extras.AIPatch
    @State private var call: String?
    @State private var out: String?
    @State private var why = ""
    var body: some View {
        ScrollView { VStack(alignment: .leading, spacing: 16) {
            Text(p.title).font(Type.display(26)); Markdown(p.request, size: 15); VStack(alignment: .leading, spacing: 4) { Text("The assistant says").font(Type.body(12)).foregroundStyle(Ink.second); Markdown(p.claim, size: 14.5) }.padding(14).background(RoundedRectangle(cornerRadius: 14).fill(Ink.fill))
            DiffView(old: p.before, new: p.after).frame(height: 300).background(RoundedRectangle(cornerRadius: 14).fill(Ink.fill.opacity(0.5)))
            Writing(label: "How could you check this yourself?", text: $why, lines: 3)
            HStack { ForEach(["Accept", "Edit it first", "Reject"], id: \.self) { k in Button(k) { withAnimation(.settle) { call = k }; try? app.profile.record("patchReview", subject: p.id, ["call": k, "why": why, "good": "\(p.good)"]) }.buttonStyle(QuietButton(tint: call == k ? Ink.ion : Ink.text)).disabled(call != nil) } }
            if let k = call { let right = (k == "Accept") == p.good; Text(right ? (p.good ? "Sound. Rejecting everything would be as wrong as accepting everything." : "Right to stop it.") : p.good ? "This one was sound." : "This one would have caused harm.").font(Type.body(16, .semibold)).foregroundStyle(right ? Ink.pass : Ink.warn); Markdown(p.why, size: 14.5)
                Button("Run the check on both versions") { Task { out = "Running"; let a = await prove(p.before), b = await prove(p.after); out = "Before\n\(a)\nAfter\n\(b)" } }.buttonStyle(QuietButton()); if let o = out { Text(o).font(Type.code(12.5)).textSelection(.enabled) }
                if !p.unseen.isEmpty { Text("Now without any help").font(Type.body(15, .semibold)); Markdown(p.unseen, size: 14.5) } }
        }.padding(36).frame(maxWidth: 860, alignment: .leading).frame(maxWidth: .infinity, alignment: .leading) }
    }
    private func prove(_ m: String) async -> String { guard let b = try? await LabBench(id: "patch", files: ["module.py": m], root: Paths.runs) else { return "Could not run." }; defer { try? FileManager.default.removeItem(at: b.folder) }; return BenchModel.text(await b.check(p.check, timeout: 15)) }
}

// MARK: Official results
struct OfficialView: View {
    @Environment(AppModel.self) private var app
    @State private var all: [ExternalResult] = []
    @State private var note: [String] = []
    var body: some View {
        ScrollView { VStack(alignment: .leading, spacing: 0) {
            PageTitle(title: "Official results", note: "Your own contest history from elsewhere. It stays on this Mac, it is never sent anywhere, and it is never mixed with practice.")
            ForEach(Array(Set(all.map(\.platform))).sorted(), id: \.self) { p in HStack(alignment: .firstTextBaseline, spacing: 14) { Text(ExternalHistory.current(all, platform: p)).font(Type.display(46, .ultraLight)); VStack(alignment: .leading) { Text(p.capitalized).font(Type.body(14, .medium)); Text("Latest rating in your file, \(all.filter { $0.platform == p }.map(\.date).max() ?? "")").font(Type.body(12)).foregroundStyle(Ink.second) } }.padding(.top, 18) }
            if all.isEmpty { Text("Unrated").font(Type.display(46, .ultraLight)).foregroundStyle(Ink.third).padding(.top, 18) }
            HStack { Button("Import a CSV…", action: load).buttonStyle(QuietButton()); if !all.isEmpty { Button("Remove all") { all = []; app.profile.set("official", all) }.buttonStyle(BareButton()) } }.padding(.top, 20)
            Text("Columns: platform, handle, event_id, name, date, rating, rank").font(Type.code(12)).foregroundStyle(Ink.third).padding(.top, 8); ForEach(note, id: \.self) { Text($0).font(Type.body(13)).foregroundStyle(Ink.second).padding(.top, 4) }
            ForEach(all.sorted { $0.date > $1.date }, id: \.self) { r in HStack { Text(r.date).font(Type.code(12)).foregroundStyle(Ink.third); Text(r.name).font(Type.body(14)); Spacer(); Text(r.rank.map { "Place \($0)" } ?? "").font(Type.body(12)).foregroundStyle(Ink.second); Text(r.rating.map(String.init) ?? "Unrated").font(Type.body(14, .medium)).monospacedDigit().frame(width: 80, alignment: .trailing) }.padding(.vertical, 6) }.padding(.top, 6)
        }.page(720) }.onAppear { all = app.profile.get("official", []) }
    }
    private func load() { let p = NSOpenPanel(); p.allowedContentTypes = [.commaSeparatedText, .plainText]; guard p.runModal() == .OK, let u = p.url, let t = try? String(contentsOf: u, encoding: .utf8) else { return }; let r = ExternalHistory.importCSV(t, existing: all); all += r.added; app.profile.set("official", all); note = ["\(r.added.count) added, \(r.duplicates) already here, \(r.unrated) unrated."] + r.changed + r.rejected }
}
