import AppKit
import AVFoundation
import MasteryCore
import SwiftUI

// MARK: Reference shelf
struct ReferenceView: View {
    @Environment(AppModel.self) private var app
    enum Tab: String, CaseIterable { case shelf = "Shelf", words = "Words", wrong = "Wrong ideas", compare = "Side by side", ask = "Ask" }
    private var tab: Binding<Tab> { app.tab("reference", .shelf) }
    @State private var q = ""
    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            HStack { Tabs(items: Tab.allCases.map { ($0, $0.rawValue) }, selection: tab); Spacer(); if tab.wrappedValue != .compare && tab.wrappedValue != .ask { TextField("Search", text: $q).textFieldStyle(.plain).font(Type.body(13)).padding(.horizontal, 12).padding(.vertical, 7).background(Capsule(style: .circular).fill(Ink.fill)).frame(width: 200) } }.padding(.leading, app.lead(40)).padding(.trailing, 24).padding(.top, 18).padding(.bottom, 6)
            switch tab.wrappedValue { case .shelf: shelf; case .words: words; case .wrong: wrong; case .compare: CompareView(); case .ask: AskView() }
        }.frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
    }
    private func hit(_ s: String...) -> Bool { q.isEmpty || s.contains { $0.localizedCaseInsensitiveContains(q) } }
    @ViewBuilder private var shelf: some View {
        let marks = Set(app.profile.get("bookmarks", [String]())); let list = app.extras.reference.filter { hit($0.title, $0.shelf, $0.body) }.sorted { (marks.contains($0.id) ? 0 : 1, $0.shelf, $0.title) < (marks.contains($1.id) ? 0 : 1, $1.shelf, $1.title) }
        if list.isEmpty && !q.isEmpty { EmptyNote(title: "Nothing matches", detail: "Try a shorter word, or ask in the Ask tab.").frame(maxWidth: .infinity, maxHeight: .infinity) } else { Shelf(items: list, title: \.title, note: { (marks.contains($0.id) ? "★ " : "") + $0.shelf }, empty: "Reference pages arrive with the extra library.") { RefPageView(p: $0) } }
    }
    private var words: some View { ScrollView { LazyVStack(alignment: .leading, spacing: 18) { ForEach(app.extras.glossary.filter { hit($0.term, $0.plain) }.sorted { $0.term.lowercased() < $1.term.lowercased() }) { t in VStack(alignment: .leading, spacing: 5) { Text(t.term).font(Type.display(18)); Rich(t.plain, 14.5).foregroundStyle(Ink.second); if !t.example.isEmpty { Markdown(t.example, size: 13.5) } } } }.page(700) } }
    private var wrong: some View { ScrollView { LazyVStack(alignment: .leading, spacing: 30) { ForEach(app.extras.misconceptions.filter { hit($0.claim, $0.truth, $0.skill) }) { MisconceptionCard(m: $0) } }.page(760) } }
}
struct RefPageView: View {
    @Environment(AppModel.self) private var app
    let p: Extras.RefPage
    @State private var on = false
    var body: some View { ScrollView { VStack(alignment: .leading, spacing: 16) {
        HStack(alignment: .firstTextBaseline) { Text(p.title).font(Type.display(28)); Spacer(); Button { on.toggle(); var b = app.profile.get("bookmarks", [String]()); if on { b.append(p.id) } else { b.removeAll { $0 == p.id } }; app.profile.set("bookmarks", b) } label: { Image(systemName: on ? "star.fill" : "star") }.buttonStyle(BareButton(active: on)).help("Bookmark").accessibilityLabel(on ? "Remove bookmark" : "Bookmark"); Button { app.speak(p.body) } label: { Image(systemName: "speaker.wave.2") }.buttonStyle(BareButton()).help("Read aloud").accessibilityLabel("Read aloud") }
        Markdown(p.body, size: 14.5, onRun: { l, c in app.tryCode(l, c, title: p.title) }); Text("Written for this app. Checked with the versions named on the page.").font(Type.body(12)).foregroundStyle(Ink.third)
    }.padding(36).frame(maxWidth: 780, alignment: .leading).frame(maxWidth: .infinity, alignment: .leading) }.onAppear { on = app.profile.get("bookmarks", [String]()).contains(p.id) } }
}
/// Commit to an answer before the program shows what really happens.
struct MisconceptionCard: View {
    let m: Extras.Misconception
    @State private var out: String?
    @State private var said: Bool?
    var body: some View { VStack(alignment: .leading, spacing: 10) {
        Rich("“\(m.claim)”", 18); CodeBlock(code: m.code, language: "python", onRun: nil)
        if said == nil { HStack { Button("I think that's true") { run(true) }.buttonStyle(QuietButton()); Button("I don't think so") { run(false) }.buttonStyle(QuietButton()) } }
        else { if let o = out { Text(o.isEmpty ? "Running" : o).font(Type.code(13)).foregroundStyle(Ink.ion).textSelection(.enabled) }; Rich(m.truth, 14.5).fixedSize(horizontal: false, vertical: true) }
    } }
    private func run(_ b: Bool) { withAnimation(.settle) { said = b; out = "" }; Task { let r = await Runner.shared.execute(RunRequest(session: "idea-\(m.id)", document: "idea-\(m.id)", language: "python", source: m.code)); out = r.verdict == .passed ? r.stdout.trimmingCharacters(in: .newlines) : r.stderr } }
}
extension AppModel {
    private static let voice = AVSpeechSynthesizer()
    /// Reads prose with the system voice. Pressing again stops it.
    func speak(_ s: String) { let v = Self.voice; if v.isSpeaking { v.stopSpeaking(at: .immediate); return }; v.speak(AVSpeechUtterance(string: s.replacing(/```[\s\S]*?```/, with: " There is a program here. ").replacing(/[`*_#>|]/, with: " "))) }
    func tryCode(_ l: String, _ c: String, title: String) { studio.adopt(Doc(title: title, language: l, body: c)); route = .playground; studio.run() }
}

// MARK: Languages side by side
struct Pair: Codable, Equatable { var input = "-7 2\n", source: [String: String] = Pair.presets[0].source
    struct Preset { var title: String, input: String, source: [String: String] }
    static let presets: [Preset] = [
        .init(title: "Dividing negative numbers", input: "-7 2\n", source: ["python": "a, b = map(int, input().split())\nprint(a // b, a % b)\n", "cpp": "#include <iostream>\n\nint main() {\n    int a, b;\n    std::cin >> a >> b;\n    std::cout << a / b << \" \" << a % b << \"\\n\";\n}\n", "rust": "use std::io;\n\nfn main() {\n    let mut s = String::new();\n    io::stdin().read_line(&mut s).unwrap();\n    let v: Vec<i32> = s.split_whitespace().map(|x| x.parse().unwrap()).collect();\n    println!(\"{} {}\", v[0] / v[1], v[0] % v[1]);\n}\n"]),
        .init(title: "How long is a word?", input: "naïve\n", source: ["python": "s = input()\nprint(len(s))\n", "cpp": "#include <iostream>\n#include <string>\n\nint main() {\n    std::string s;\n    std::getline(std::cin, s);\n    std::cout << s.size() << \"\\n\";\n}\n", "rust": "use std::io;\n\nfn main() {\n    let mut s = String::new();\n    io::stdin().read_line(&mut s).unwrap();\n    println!(\"{}\", s.trim_end().chars().count());\n}\n"]),
        .init(title: "One past the largest number", input: "2147483647\n", source: ["python": "n = int(input())\nprint(n + 1)\n", "cpp": "#include <iostream>\n\nint main() {\n    unsigned n;\n    std::cin >> n;\n    std::cout << static_cast<std::int32_t>(n + 1) << \"\\n\";\n}\n", "rust": "use std::io;\n\nfn main() {\n    let mut s = String::new();\n    io::stdin().read_line(&mut s).unwrap();\n    let n: i32 = s.trim().parse().unwrap();\n    println!(\"{}\", n.wrapping_add(1));\n}\n"])] }
struct CompareView: View {
    @Environment(AppModel.self) private var app
    static let langs = [("python", "Python"), ("cpp", "C++"), ("rust", "Rust")]
    @State private var p = Pair()
    @State private var ed: [String: EditorController] = [:]
    @State private var out: [String: RunResult] = [:]
    @State private var busy = false
    var body: some View {
        VStack(spacing: 0) {
            HStack(spacing: 14) { Menu("Start from") { ForEach(Array(Pair.presets.enumerated()), id: \.offset) { _, x in Button(x.title) { p.input = x.input; for (k, v) in x.source { ed[k]?.replaceAll(v) }; p.source = x.source; out = [:] } } }.menuStyle(.button).buttonStyle(QuietButton()).fixedSize().menuName("Start from an example"); Text("Input").font(Type.body(13)).foregroundStyle(Ink.second); TextField("Input", text: $p.input, axis: .vertical).textFieldStyle(.plain).font(Type.code(13)).lineLimit(1...4).padding(8).background(RoundedRectangle(cornerRadius: 9).fill(Ink.fill)); Button(busy ? "Running" : "Run all three") { Task { await go() } }.buttonStyle(PrimaryButton()).disabled(busy) }.padding(.horizontal, 24).padding(.vertical, 12)
            HStack(spacing: 0) { ForEach(Self.langs, id: \.0) { k, t in VStack(alignment: .leading, spacing: 0) { Text(t).font(Type.body(13, .semibold)).padding(.horizontal, 18).padding(.vertical, 8); if let e = ed[k] { EditorHost(controller: e) } else { Spacer() }; ScrollView { Text(out[k].map { $0.verdict == .passed ? $0.stdout : "\($0.verdict.title)\n\($0.stderr)" } ?? "").font(Type.code(13)).textSelection(.enabled).frame(maxWidth: .infinity, alignment: .leading).padding(14) }.frame(height: 110).hairline(.top) }.frame(maxWidth: .infinity).hairline(.trailing) } }
            if !out.isEmpty, !busy { Text(difference).font(Type.body(14)).foregroundStyle(Ink.second).padding(16).frame(maxWidth: .infinity, alignment: .leading).hairline(.top) }
        }.onAppear { p = app.profile.get("compare", Pair()); for (k, _) in Self.langs where ed[k] == nil { let e = EditorController(text: p.source[k] ?? "", language: k, style: app.settings.editor); e.onChange = { p.source[k] = $0 }; ed[k] = e } }.onChange(of: p) { app.profile.set("compare", p) }
    }
    private func go() async { busy = true; defer { busy = false }; let i = p.input.hasSuffix("\n") ? p.input : p.input + "\n"; await withTaskGroup(of: (String, RunResult).self) { g in for (k, _) in Self.langs { let s = p.source[k] ?? ""; g.addTask { (k, await Runner.shared.execute(RunRequest(session: "compare-\(k)", document: "compare-\(k)", language: k, source: s, stdin: .text(i)))) } }; for await (k, r) in g { out[k] = r } } }
    private var difference: String {
        let r = Self.langs.compactMap { l in out[l.0].map { (l.1, $0) } }; if let b = r.first(where: { $0.1.verdict != .passed }) { return "\(b.0) did not finish, so there is nothing to compare yet." }
        let l = r.map { ($0.0, $0.1.stdout.split(separator: "\n", omittingEmptySubsequences: false).map(String.init)) }; for i in 0..<(l.map(\.1.count).max() ?? 0) { let v = l.map { ($0.0, i < $0.1.count ? $0.1[i] : "nothing") }; if Set(v.map(\.1)).count > 1 { return "First difference on line \(i + 1): " + v.map { "\($0.0) printed \($0.1)" }.joined(separator: ", ") + "." } }
        return "All three printed the same thing for this input."
    }
}

// MARK: Ask, answered only from checked material on this Mac
struct AskView: View {
    @Environment(AppModel.self) private var app
    @State private var q = ""
    @State private var asked = ""
    var body: some View {
        ScrollView { VStack(alignment: .leading, spacing: 18) {
            PageTitle(title: "Ask the library", note: "Answers come word for word from checked pages on this Mac, or from your own run. There is no model guessing behind this.")
            if app.restricted { Text("Closed during an exam or a round.").font(Type.body(15)).foregroundStyle(Ink.warn) } else {
                TextField("What is a hash collision?", text: $q).textFieldStyle(.plain).font(Type.display(22)).padding(.vertical, 10).hairline(.bottom).onSubmit { asked = q }
                FlowMarksLayout(spacing: 8) { ForEach(["Why did my last run fail?", "Quiz me", "What should I practise next?"], id: \.self) { s in Button(s) { q = s; asked = s }.buttonStyle(QuietButton()) } }
                if !asked.isEmpty { answer }
            }
        }.page(720) }
    }
    @ViewBuilder private var answer: some View {
        if asked.hasPrefix("Why did") { lastRun } else if asked == "Quiz me" { let m = app.extras.misconceptions.filter { app.skills[$0.skill] != nil }.randomElement() ?? app.extras.misconceptions.randomElement(); if let m { MisconceptionCard(m: m).id(m.id) } else { none } } else if asked.hasPrefix("What should") { if let r = app.plan(app.settings.minutes).first { source("From your record", r.candidate.title, app.reason(r)) { app.open(r.candidate.id) } } else { Text("Nothing is due. The next lesson is the best use of your time.").font(Type.body(15)) } }
        else { let r = found; if r.isEmpty { none } else { ForEach(r.indices, id: \.self) { i in source(r[i].0, r[i].1, r[i].2, go: r[i].3) } } }
    }
    private var none: some View { VStack(alignment: .leading, spacing: 6) { Text("I can't answer that from the library.").font(Type.body(16, .medium)); Text("Try the exact name of an idea, search the lessons, or write a tiny program and watch it run.").font(Type.body(14)).foregroundStyle(Ink.second); Button("Search everything") { app.palette = true }.buttonStyle(QuietButton()) } }
    @ViewBuilder private var lastRun: some View {
        if let r = app.studio.lastFailure { let l = app.studio.docs.first { $0.id == r.document }?.language ?? "python"; if let e = r.diagnostics.first.flatMap({ Explanation.explain($0, language: l) }) ?? Explanation.forVerdict(r.verdict, r, language: l) { source("Seen in your last failed run", e.what, "\(e.why)\n\n**Check:** \(e.check)") { app.route = .playground } } else { source("Your last failed run, in the tool's own words", r.verdict.title, "```text\n\(r.stderr.prefix(1200))\n```\n\nThe library has no checked explanation for this one.") { app.route = .playground } } } else { Text("No failed run in this session. Run something first, then ask again.").font(Type.body(15)) }
    }
    private func source(_ from: String, _ t: String, _ b: String, go: (() -> Void)?) -> some View { VStack(alignment: .leading, spacing: 7) { Text(from).font(Type.body(12)).foregroundStyle(Ink.ion); Rich(t, 17).fontWeight(.medium); Markdown(b, size: 14.5); if let go { Button("Open", action: go).buttonStyle(BareButton()).font(Type.body(13)) } }.padding(.vertical, 8) }
    private var found: [(String, String, String, (() -> Void)?)] {
        let stop: Set<String> = ["what", "is", "a", "an", "the", "how", "do", "does", "i", "why", "in", "of", "to", "my", "and", "or", "are", "can", "when", "should", "mean", "explain", "me", "it", "use", "this", "that", "for", "with"]
        let w = asked.lowercased().split { !$0.isLetter && !$0.isNumber && $0 != "+" }.map(String.init).filter { !stop.contains($0) && $0.count > 1 }; guard !w.isEmpty else { return [] }
        func score(_ head: String, _ body: String) -> Double { let h = head.lowercased(), b = body.lowercased(); return w.reduce(0) { $0 + (h.contains($1) ? 3 : b.contains($1) ? 1 : 0) } / Double(w.count) }
        var o: [(Double, (String, String, String, (() -> Void)?))] = []
        for t in app.extras.glossary { let s = score(t.term, ""); if s >= 2 { o.append((s + 1, ("From the word list", t.term, t.plain + (t.example.isEmpty ? "" : "\n\n" + t.example), nil))) } }
        for m in app.extras.misconceptions { let s = score(m.claim, m.truth); if s >= 2 { o.append((s, ("A common wrong idea", m.claim, m.truth + "\n\n```python\n\(m.code)\n```", nil))) } }
        for p in app.extras.reference { let s = score(p.title, p.body); if s >= 1.5 { o.append((s, ("From the reference shelf", p.title, String(p.body.prefix(900)), nil))) } }
        for l in app.content?.index.lessons ?? [] { let s = score(l.title, l.objective); if s >= 2 { o.append((s - 0.5, ("A lesson about this", l.title, l.objective, { app.open(l.id) }))) } }
        return o.sorted { $0.0 > $1.0 }.prefix(4).map(\.1)
    }
}

// MARK: Languages
struct LanguagesView: View {
    @Environment(AppModel.self) private var app
    @State private var tools: Set<String> = []
    @State private var info: [String: ResolvedTool] = [:]
    @State private var probes: [String: AdapterProbe] = [:]
    @State private var busy: Set<String> = []
    @State private var pick = "python"
    @State private var plans: [ProjectPlan] = []
    var body: some View {
        let all = LanguageRegistry.shared.adapters, a = LanguageRegistry.shared.adapter(pick) ?? all[0]
        HStack(spacing: 0) {
            ScrollView { VStack(alignment: .leading, spacing: 0) {
                Color.clear.frame(height: app.sidebar ? 0 : 34)
                HStack { VStack(alignment: .leading, spacing: 4) { Text("Languages").font(Type.display(28)); Text("\(probes.values.count(where: \.passed)) of \(all.count) ran their sample on this Mac.").font(Type.body(13)).foregroundStyle(Ink.second) }; Spacer(); Button(busy.isEmpty ? "Test everything" : "Testing \(busy.count)") { Task { await test(all) } }.buttonStyle(QuietButton(tint: Ink.ion)).disabled(!busy.isEmpty) }.padding(.top, 26).padding(.bottom, 14)
                HStack(spacing: 0) { Text("").frame(maxWidth: .infinity); ForEach(Capability.allCases, id: \.self) { Text(Self.short[$0] ?? "").font(Type.body(10.5)).foregroundStyle(Ink.third).frame(width: app.narrow ? 36 : 44) } }
                ForEach(all) { x in Button { pick = x.id } label: { HStack(spacing: 0) { Text(x.name).font(Type.body(13.5, x.id == pick ? .semibold : .regular)).frame(maxWidth: .infinity, alignment: .leading); ForEach(Capability.allCases, id: \.self) { c in let k = cell(x, c); Image(systemName: Self.symbol[k.state]!).font(.system(size: 9.5, weight: .semibold)).foregroundStyle(Self.color[k.state]!).frame(width: app.narrow ? 36 : 44).help(k.reason).accessibilityLabel("\(c.rawValue): \(k.reason)") } } }.buttonStyle(RowButton(selected: x.id == pick)) }.padding(.horizontal, -12)
                HStack(spacing: 18) { ForEach([CapabilityCell.State.works, .ready, .missing, .no], id: \.self) { s in Label([.works: "Works here", .ready: "Not tested yet", .missing: "Needs something", .no: "Not offered"][s]!, systemImage: Self.symbol[s]!).font(Type.body(11.5)).foregroundStyle(Ink.second) } }.padding(.top, 14)
                Folder(plans: $plans).padding(.top, 26)
                HStack { Button("Add a language from a file…", action: add).buttonStyle(QuietButton()); if all.count > LanguageRegistry.builtin.count { Button("Remove added languages") { app.profile.set("adapters", [LanguageAdapter]()); LanguageRegistry.activate([]) }.buttonStyle(BareButton()) } }.padding(.vertical, 20)
            }.padding(.horizontal, 32).padding(.bottom, 40) }.frame(minWidth: app.narrow ? 560 : 780)
            ScrollView { VStack(alignment: .leading, spacing: 14) {
                Text(a.name).font(Type.display(24)); if let p = probes[a.id] { Label(p.detail, systemImage: p.passed ? "checkmark.circle.fill" : "exclamationmark.triangle").foregroundStyle(p.passed ? Ink.pass : Ink.warn).font(Type.body(13)).fixedSize(horizontal: false, vertical: true); Text("Tested \(p.at.formatted(date: .abbreviated, time: .shortened))").font(Type.body(11.5)).foregroundStyle(Ink.third) } else { Text("Not tested on this Mac yet.").font(Type.body(13)).foregroundStyle(Ink.second) }
                Button(busy.contains(a.id) ? "Testing" : "Run its sample") { Task { await test([a]) } }.buttonStyle(QuietButton(tint: Ink.ion)).disabled(busy.contains(a.id))
                ForEach(a.tools, id: \.name) { t in VStack(alignment: .leading, spacing: 3) { Text(t.name).font(Type.code(13, .medium)); if let r = info[t.name] { Text(r.version.isEmpty ? "Version not reported" : r.version).font(Type.body(12)).foregroundStyle(Ink.second); Text(r.path.replacing(NSHomeDirectory(), with: "~")).font(Type.code(11)).foregroundStyle(Ink.third).textSelection(.enabled) } else { Text("Not found").font(Type.body(12)).foregroundStyle(Ink.warn) }; Button("Choose another…") { choose(t) }.buttonStyle(BareButton()).font(Type.body(12)) } }
                if a.tools.contains(where: { info[$0.name] == nil }) { Text(a.install).font(Type.body(12.5)).textSelection(.enabled).fixedSize(horizontal: false, vertical: true); Text("Nothing is installed for you.").font(Type.body(12)).foregroundStyle(Ink.third) }
                if !a.note.isEmpty { Text(a.note).font(Type.body(12.5)).foregroundStyle(Ink.second).fixedSize(horizontal: false, vertical: true) }
                ForEach(Capability.allCases, id: \.self) { c in let k = cell(a, c); HStack(alignment: .firstTextBaseline, spacing: 9) { Image(systemName: Self.symbol[k.state]!).font(.system(size: 9)).foregroundStyle(Self.color[k.state]!).frame(width: 12); VStack(alignment: .leading, spacing: 1) { Text(Self.long[c] ?? "").font(Type.body(12.5, .medium)); Rich(k.reason, 12).foregroundStyle(Ink.second) } } }
                if a.isExecutable { Button("Start a program") { _ = app.studio.new(a.id); app.route = .playground }.buttonStyle(QuietButton()) }
            }.padding(24) }.frame(width: app.narrow ? 250 : 300).hairline(.leading)
        }.task { probes = app.profile.get("probes", [:]); await look() }
    }
    static let short: [Capability: String] = [.edit: "Edit", .highlight: "Color", .run: "Run", .live: "Live", .stdin: "Input", .project: "Folder", .packages: "Packs", .tests: "Tests", .formatter: "Tidy", .lsp: "Hints", .debugger: "Debug", .trace: "Record", .lessons: "Learn"]
    static let long: [Capability: String] = [.edit: "Editing", .highlight: "Color", .run: "Running", .live: "Live", .stdin: "Input", .project: "Whole folders", .packages: "Packages", .tests: "Tests", .formatter: "Formatting", .lsp: "Hints and definitions", .debugger: "Debugger", .trace: "Recording", .lessons: "Lessons"]
    static let symbol: [CapabilityCell.State: String] = [.works: "checkmark", .ready: "circle.dotted", .missing: "wrench.adjustable", .no: "minus"]
    static let color: [CapabilityCell.State: Color] = [.works: Ink.pass, .ready: Ink.second, .missing: Ink.warn, .no: Ink.third]
    private func cell(_ a: LanguageAdapter, _ c: Capability) -> CapabilityCell { LanguageHealth.cell(a, c, probe: probes[a.id], tools: tools, lessons: ["python", "cpp", "rust"].contains(a.id) ? app.content?.index.lessons.count ?? 0 : 0) }
    private func look() async { var s: [ToolSpec] = []; for a in LanguageRegistry.shared.adapters { s += a.tools; for x in [a.formatter?.first, a.server?.first].compactMap(\.self) { s.append(ToolSpec(x)) } }; s.append(ToolSpec("lldb-dap")); await withTaskGroup(of: ResolvedTool?.self) { g in for t in Set(s) { g.addTask { await ToolLocator.shared.locate(t) } }; for await r in g { if let r { info[r.name] = r; tools.insert(r.name) } } } }
    private func test(_ list: [LanguageAdapter]) async { busy = Set(list.map(\.id)); await ToolLocator.shared.refresh(); await withTaskGroup(of: (String, AdapterProbe).self) { g in for (i, a) in list.enumerated() { if i > 2, let r = await g.next() { done(r) }; g.addTask { (a.id, await LanguageHealth.probe(a)) } }; for await r in g { done(r) } }; await look() }
    private func done(_ r: (String, AdapterProbe)) { probes[r.0] = r.1; busy.remove(r.0); app.profile.set("probes", probes) }
    private func choose(_ t: ToolSpec) { let p = NSOpenPanel(); p.treatsFilePackagesAsDirectories = true; p.message = "Choose the \(t.name) program. It will be started once to read its version."; guard p.runModal() == .OK, let u = p.url else { return }; var o = app.profile.get("tools", [String: String]()); o[t.name] = u.path; app.profile.set("tools", o); Task { await ToolLocator.shared.setOverride(t.name, path: u.path); info[t.name] = await ToolLocator.shared.locate(t) } }
    private func add() {
        let p = NSOpenPanel(); p.allowedContentTypes = [.json]; guard p.runModal() == .OK, let u = p.url, let d = try? Data(contentsOf: u) else { return }
        do { let (a, bad) = try LanguageRegistry.decodeManifest(d); guard bad.isEmpty else { app.toast = "This file was not added: \(bad.joined(separator: ", "))."; return }
            let q = NSAlert(); q.messageText = "Trust \(a.name)?"; q.informativeText = "It will start these programs with your permissions:\n\n\(((a.build.map { [$0] } ?? []) + [a.run]).map { $0.joined(separator: " ") }.joined(separator: "\n"))\n\nTools: \(a.tools.map(\.name).joined(separator: ", "))"; q.addButton(withTitle: "Cancel"); q.addButton(withTitle: "Trust and Add"); guard q.runModal() == .alertSecondButtonReturn else { return }
            var l = app.profile.get("adapters", [LanguageAdapter]()); l.removeAll { $0.id == a.id }; l.append(a); app.profile.set("adapters", l); LanguageRegistry.activate(l); pick = a.id
        } catch { app.toast = "This is not a language file. \(error.localizedDescription)" }
    }
}
/// A whole project, run only after you have seen what it can do.
struct Folder: View {
    @Environment(AppModel.self) private var app
    @Binding var plans: [ProjectPlan]
    @State private var out = ""
    @State private var live: SupervisedProcess?
    @State private var asked: (ProjectPlan, ProjectPlan.Action)?
    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            HStack { Text("Run a whole folder").font(Type.body(16, .semibold)); Spacer(); Button("Choose a folder…") { let p = NSOpenPanel(); p.canChooseDirectories = true; p.canChooseFiles = false; if p.runModal() == .OK, let u = p.url { plans = ProjectPlan.detect(u); out = plans.isEmpty ? "No project file was found there. The app looks for \(ProjectPlan.markers.map(\.file).joined(separator: ", "))." : "" } }.buttonStyle(QuietButton()) }
            ForEach(plans) { p in HStack { VStack(alignment: .leading, spacing: 2) { Text(p.folder.lastPathComponent + ", " + p.marker).font(Type.body(14)); Text(p.warning).font(Type.body(12)).foregroundStyle(Ink.second) }; Spacer(); ForEach(p.actions, id: \.self) { a in Button(a.title) { if app.profile.get("trusted", [String]()).contains(p.fingerprint) { go(p, a) } else { asked = (p, a) } }.buttonStyle(QuietButton()).disabled(live != nil) }; if live != nil { Button("Stop") { live?.stop() }.buttonStyle(QuietButton()) } } }
            if !out.isEmpty { ScrollView { Text(out).font(Type.code(12.5)).textSelection(.enabled).frame(maxWidth: .infinity, alignment: .leading).padding(12) }.frame(maxHeight: 220).background(RoundedRectangle(cornerRadius: 12).fill(Ink.fill)) }
        }.confirmationDialog("Trust this folder?", isPresented: Binding(get: { asked != nil }, set: { if !$0 { asked = nil } }), presenting: asked) { x in Button("Trust and \(x.1.title)") { app.profile.set("trusted", app.profile.get("trusted", [String]()) + [x.0.fingerprint]); go(x.0, x.1) }; Button("Cancel", role: .cancel) {} } message: { x in Text("\(x.0.warning) It runs with your permissions. You will be asked again if \(x.0.marker) changes.") }
    }
    private func go(_ p: ProjectPlan, _ a: ProjectPlan.Action) { Task { guard let t = await ToolLocator.shared.locate(ToolSpec(p.tool, p.tool == "go" ? ["version"] : ["--version"])) else { out = "`\(p.tool)` was not found."; return }; var pt: String? = nil; if p.tool == "python3", a.arguments == ["-m", "pytest"] { let hasMod = await SupervisedProcess(ProcessSpec(p.executable(t.path), ["-m", "pytest", "--version"], environment: ToolLocator.baseEnvironment, directory: p.folder, wall: 10)).run().succeeded; if !hasMod { pt = await ToolLocator.shared.locate(ToolSpec("pytest"))?.path } }; out = "Running"; let s = p.process(a, tool: t.path, pytest: pt); live = s; let r = await s.run(); live = nil; out = [r.out, r.err].filter { !$0.isEmpty }.joined(separator: "\n") + "\n" + (r.cancelled ? "Stopped." : r.timedOut ? "Stopped after five minutes." : r.exitCode == 0 ? "Finished in \(ms(r.wall))." : "Ended with code \(r.exitCode ?? -1).") } }
}
