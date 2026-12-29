import AppKit
import MasteryCore
import SwiftUI

struct BenchState: Codable, Equatable {
    var folder = "", know = "", unsure = "", test = "", impact: Set<String> = [], answers: [String: Int] = [:], graded = false, hints = 0, revealed = false
    var handoff = "", ratings: [String: Int] = [:], milestone = 0, reviews: [String: Bool] = [:], outside = false, passed = false, note = ""
}
/// One disposable working copy of a lab or project, with its own private version history.
@Observable final class BenchModel {
    enum Job { case lab(Lab), project(Project) }
    @ObservationIgnored let app: AppModel
    @ObservationIgnored let job: Job
    @ObservationIgnored let id: String
    var bench: LabBench?
    var files: [String] = []
    var file: String?
    var changed: Set<String> = []
    var st = BenchState() { didSet { if st != oldValue { app.profile.set("bench.\(id)", st) } } }
    var visible: CheckReport?
    var pipeline: Pipeline?
    var outcome: Attempt?
    var busy = ""
    var out: String?
    var diff = ""
    var log: [LabBench.LogEntry] = []
    var shown: (title: String, text: String)?
    var hints: [String] = []
    var secret: SealedLab?
    var failure: String?
    @ObservationIgnored private var editors: [String: EditorController] = [:]
    @ObservationIgnored private var saves: [String: Task<Void, Never>] = [:]
    /// Files edited here and not yet written. Only these may overwrite what is on disk.
    @ObservationIgnored private var dirty: Set<String> = []
    @ObservationIgnored private let opened = Date()

    init(app: AppModel, job: Job) { self.app = app; self.job = job; switch job { case .lab(let l): id = l.id; case .project(let p): id = p.id }; st = app.profile.get("bench.\(id)", BenchState()) }
    var title: String { switch job { case .lab(let l): l.title; case .project(let p): p.title } }
    var minutes: Int { switch job { case .lab(let l): l.minutes; case .project(let p): p.minutes } }
    var start: [String: String] { switch job { case .lab(let l): l.files; case .project(let p): p.files } }
    var lab: Lab? { if case .lab(let l) = job { l } else { nil } }
    var project: Project? { if case .project(let p) = job { p } else { nil } }
    var sealed: Bool { lab.map { $0.slot == "unassisted" || $0.slot == "transfer" } ?? false }
    func editable(_ f: String) -> Bool { lab.map { $0.editable.contains(f) || start[f] == nil } ?? true }
    var readsOnly: Bool { lab.map { $0.editable.isEmpty } ?? false }

    func load() async {
        guard bench == nil else { return }
        if !st.folder.isEmpty, FileManager.default.fileExists(atPath: st.folder) { bench = LabBench(existing: URL(fileURLWithPath: st.folder)) } else { await fresh() }
        await refresh(); if file == nil { open(lab?.editable.first { files.contains($0) } ?? files.first { $0.hasSuffix(".py") } ?? files.first) }
        if st.hints > 0 || st.revealed { reload() }
    }
    /// Starts again in a new folder. The previous attempt stays on disk.
    func fresh() async {
        do { let b = try await LabBench(id: id, files: start, history: lab?.history ?? []); bench = b; st.folder = b.folder.path; editors = [:]; visible = nil; pipeline = nil; outcome = nil; out = nil; st.graded = false; st.answers = [:]; failure = nil } catch { failure = "The working copy could not be created. \(error)" }
        await refresh(); if let f = file { open(files.contains(f) ? f : files.first) }
    }
    func open(_ f: String?) { file = f; out = nil }
    func editor(_ f: String) -> EditorController {
        if let e = editors[f] { return e }
        let e = EditorController(text: bench?.read(f) ?? "", language: LanguageRegistry.shared.adapter(forFile: f)?.id ?? "text", style: app.settings.editor); e.view.isEditable = editable(f); e.view.completionEnabled = false
        e.onChange = { [weak self] t in self?.write(f, t) }; editors[f] = e; return e
    }
    private func write(_ f: String, _ t: String) { guard !reloading else { return }; dirty.insert(f); saves[f]?.cancel(); saves[f] = Task { try? await Task.sleep(for: .milliseconds(250)); if Task.isCancelled { return }; self.flush(f, t); await self.refresh() } }
    private func flush(_ f: String, _ t: String) { do { try bench?.write([f: t]); dirty.remove(f) } catch { failure = "\(f) could not be saved. \(error)" } }
    func saveAll() { for f in dirty where editable(f) { saves[f]?.cancel(); if let e = editors[f] { flush(f, e.text) } } }
    @ObservationIgnored private var reloading = false
    private func reloadEditors() { guard let b = bench else { return }; reloading = true; for (f, e) in editors where !dirty.contains(f) { let t = b.read(f); if t != e.text { e.replaceAll(t, undoable: false) } }; reloading = false }
    func refresh() async { guard let b = bench else { return }; files = b.files(); changed = Set(await b.git(["status", "--porcelain", "-uall"]).out.split(separator: "\n").map { String($0.dropFirst(3)) }); diff = await b.diff(); log = await b.log(); reloadEditors() }
    func create(_ n: String) { let f = n.trimmingCharacters(in: .whitespaces); guard !f.isEmpty, !files.contains(f) else { return }; flush(f, ""); Task { await refresh(); open(f) } }
    func commit(_ m: String) async { saveAll(); if await bench?.commit(m) == true { app.toast = "Saved to this lab's history." }; await refresh() }

    // MARK: Running
    func run() async {
        guard let b = bench, let f = file else { return }; saveAll(); busy = "Running"; defer { busy = "" }
        let lang = LanguageRegistry.shared.adapter(forFile: f)?.id ?? ""
        if lang == "python" {
            guard let py = await ToolLocator.shared.locate(ToolSpec("python3")) else { out = "Python 3 was not found."; return }
            let o = await SupervisedProcess(ProcessSpec(py.path, ["-B", f], environment: ToolLocator.baseEnvironment, directory: b.folder, wall: 15)).run(); out = o.out + o.err + (o.timedOut ? "\nStopped after 15 seconds." : "")
        } else { let r = await Runner.shared.execute(RunRequest(session: "bench", document: f, language: lang, source: b.read(f))); out = r.stdout + r.stderr + (r.verdict == .passed ? "" : "\n\(r.verdict.title). \(r.note)\n\(r.buildLog)") }
        if out?.isEmpty == true { out = "It finished and printed nothing." }
        await refresh()
    }
    /// Runs the open file as it was at an earlier point. The working copy is not touched.
    func run(at rev: LabBench.LogEntry) async {
        guard let b = bench, let f = file, f.hasSuffix(".py"), let py = await ToolLocator.shared.locate(ToolSpec("python3")) else { app.toast = "Open a Python file first."; return }
        busy = "Running"; defer { busy = "" }; guard let d = await b.checkout(rev.id) else { return }; defer { try? FileManager.default.removeItem(at: d) }
        guard FileManager.default.fileExists(atPath: d.appending(path: f).path) else { out = "\(f) did not exist yet at “\(rev.message)”."; return }
        let o = await SupervisedProcess(ProcessSpec(py.path, ["-B", f], environment: ToolLocator.baseEnvironment, directory: d, wall: 15)).run(); out = "\(f) at “\(rev.message)”\n\n" + o.out + o.err
    }
    func check() async { guard let s = visibleScript else { return }; saveAll(); busy = "Checking"; visible = await bench?.check(s, timeout: timeout); busy = ""; await refresh() }
    var timeout: Double { switch job { case .lab(let l): l.timeout; case .project(let p): p.timeout } }
    var visibleScript: String? { switch job { case .lab(let l): l.visible; case .project(let p): p.milestones.indices.contains(st.milestone) ? p.milestones[st.milestone].check : p.maintenance?.check } }

    /// Build, format, static, visible, held-out and clean-folder stages, each with its own evidence.
    func submit() async {
        guard let b = bench, busy.isEmpty else { return }; saveAll(); busy = "Submitting"; defer { busy = "" }
        let first = !app.attempts.contains { $0.item == id && $0.counts }
        if let l = lab, readsOnly {
            guard l.questions.allSatisfy({ st.answers[$0.id] != nil }) else { app.toast = "Answer every question first."; return }
            reload(.judging); st.graded = true; let n = right; record(n == l.questions.count ? .passed : n * 2 >= l.questions.count ? .partial : .failed, first); return
        }
        let held = lab.flatMap { try? app.content?.sealed(lab: $0.id, for: .judging).heldout } ?? project.map { p in p.milestones.indices.contains(st.milestone) ? p.milestones[st.milestone].check : p.maintenance?.check ?? "" }
        let names = b.files(), base = start, t = timeout, vis = lab?.visible
        var p = Pipeline(Pipeline.standard.stages.filter { $0.id != "unit" || vis != nil }.map { s in var s = s; if vis == nil, s.id == "integration" { s.needs = ["build"] }; return s }); pipeline = p
        var results: [String: CheckReport] = [:]
        await p.run { s in
            let t0 = Date(); func took() -> Double { Date().timeIntervalSince(t0) }
            switch s {
            case "build": let r = await BenchChecks.build(b.folder, names); return (r.isEmpty, took(), r.isEmpty ? "Every source file parses." : r)
            case "format": let r = BenchChecks.format(b, names.filter(self.editable)); return (r.isEmpty, took(), r.isEmpty ? "No stray whitespace." : r)
            case "static": let r = await BenchChecks.lint(b, names, base); return (r.isEmpty, took(), r.isEmpty ? "No new warnings compared with the starting code." : r)
            case "unit": let r = await b.check(vis!, timeout: t); results[s] = r; self.visible = r; return (r.ok, r.seconds, Self.text(r))
            default: guard let h = held else { return (nil, 0, "This lab has no held-out checks.") }; let r = await b.check(h, timeout: t); results[s] = r; return (r.verdict == .missingTool ? nil : r.ok, r.seconds, Self.text(r))
            }
        } update: { self.pipeline = $0 }
        pipeline = p; await refresh()
        if let q = lab?.questions, !q.isEmpty { reload(.judging); st.graded = q.allSatisfy { st.answers[$0.id] != nil } }
        let tool = results.values.contains { $0.verdict == .missingTool }, asked = lab?.questions.count ?? 0, green = p.verdict == .passed
        record(tool ? .toolFailure : green && (asked == 0 || right == asked) ? .passed : green || (results["integration"].map { r in r.lines.count { $0.passed } * 2 >= max(1, r.lines.count) } ?? false) ? .partial : .failed, first)
        if green, let pr = project { app.toast = st.milestone < pr.milestones.count ? "Milestone \(st.milestone + 1) holds." : "The later request holds too."; if st.milestone < pr.milestones.count { _ = await b.commit("Milestone \(st.milestone + 1)"); st.milestone += 1 } }
        if green { st.passed = true }
    }
    static func text(_ r: CheckReport) -> String { r.lines.isEmpty ? r.log : r.lines.map { ($0.passed ? "✓ " : "✗ ") + $0.name + ($0.reason.isEmpty ? "" : "\n   " + $0.reason) }.joined(separator: "\n") }
    var right: Int { lab?.questions.count { q in secret?.answers.first { $0.id == q.id }.map { a in st.answers[q.id].map { q.options[$0] == a.answer } ?? false } ?? false } ?? 0 }
    private func record(_ o: AttemptOutcome, _ first: Bool) {
        let fam = lab?.family ?? id, exp = app.exposures.contains { $0.kind == "solution" && ($0.item == id || $0.family == fam) }
        let h: Help = st.revealed ? .solution : [Help.none, .goal, .example, .structure, .partial][min(4, st.hints)]
        var a = Attempt(item: project.map { "\($0.id)#\(st.milestone + 1)" } ?? id, family: fam, skill: lab?.skill ?? id, slot: lab?.slot ?? "project", language: "python", at: app.now, session: app.session, outcome: o, help: h, exposed: exp && !st.revealed, firstTry: first, mode: app.settings.mode, digest: digest(diff), active: Date().timeIntervalSince(opened), track: "build")
        a.outsideHelp = st.outside; app.record(a); outcome = a; if o == .passed { st.passed = true }
    }

    // MARK: Help
    private func reload(_ r: ContentStore.Reason = .hint) { guard lab != nil else { return }; do { secret = try app.content?.sealed(lab: id, for: r); hints = Array((secret?.hints ?? []).prefix(st.hints)) } catch let e as ContentStore.Refused { app.toast = e.message } catch { app.toast = "\(error)" } }
    func hint() { guard !app.restricted else { app.toast = "Hints stay closed in this mode."; return }; st.hints += 1; reload(); st.hints = min(st.hints, secret?.hints.count ?? 0) }
    func reveal() { guard !app.restricted else { app.toast = "Answers stay closed in this mode."; return }; st.revealed = true; reload(.reveal); if let e = lab { try? app.profile.expose(e.id, family: e.family, kind: "solution"); app.refresh() } }
}

enum BenchChecks {
    static func python(_ script: String, _ args: [String], in d: URL) async -> String {
        guard let py = await ToolLocator.shared.locate(ToolSpec("python3")) else { return "Python 3 was not found." }
        let o = await SupervisedProcess(ProcessSpec(py.path, ["-B", "-I", "-c", script] + args, environment: ToolLocator.baseEnvironment, directory: d, wall: 15)).run(); return (o.out + o.err).trimmingCharacters(in: .whitespacesAndNewlines)
    }
    static func build(_ d: URL, _ files: [String]) async -> String {
        var r = "", py = files.filter { $0.hasSuffix(".py") }, cc = files.filter { $0.hasSuffix(".cpp") || $0.hasSuffix(".cc") }
        if !py.isEmpty { py.sort(); r += await python("import sys\nfor f in sys.argv[1:]:\n    try: compile(open(f, encoding='utf-8').read(), f, 'exec')\n    except SyntaxError as e: print(f'{f}:{e.lineno}: {e.msg}')", py, in: d) }
        if !cc.isEmpty { cc.sort(); let o = await SupervisedProcess(ProcessSpec("/usr/bin/clang++", ["-std=c++20", "-fsyntax-only"] + cc, environment: ToolLocator.baseEnvironment, directory: d, wall: 30)).run(); if o.exitCode != 0 { r += o.err } }
        return r
    }
    static func format(_ b: LabBench, _ files: [String]) -> String {
        files.filter { f in [".py", ".cpp", ".h", ".rs", ".swift", ".js", ".sql"].contains { f.hasSuffix($0) } }.flatMap { f in b.read(f).components(separatedBy: "\n").enumerated().compactMap { $1.last == " " || $1.last == "\t" ? "\(f):\($0 + 1): spaces at the end of the line" : nil } }.prefix(20).joined(separator: "\n")
    }
    private static let lintScript = """
    import ast, sys, json
    out = []
    for f in sys.argv[1:]:
        try: t = ast.parse(open(f, encoding='utf-8').read())
        except Exception: continue
        used = {n.id for n in ast.walk(t) if isinstance(n, ast.Name)} | {n.value.id for n in ast.walk(t) if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name)}
        for n in ast.walk(t):
            if isinstance(n, (ast.Import, ast.ImportFrom)) and not f.endswith('__init__.py'):
                for a in n.names:
                    k = (a.asname or a.name).split('.')[0]
                    if k not in used and k != '*' and k != 'annotations': out.append(f'{f}: {k} is imported but never used')
            elif isinstance(n, ast.ExceptHandler) and n.type is None: out.append(f'{f}: except without a type hides every error')
            elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and any(isinstance(d, (ast.List, ast.Dict, ast.Set)) for d in n.args.defaults): out.append(f'{f}: {n.name} shares a changeable default value between calls')
    print(chr(10).join(out))
    """
    /// Only warnings that the change introduced count. Old code is not the learner's fault.
    static func lint(_ b: LabBench, _ files: [String], _ base: [String: String]) async -> String {
        let now = await python(lintScript, files.filter { $0.hasSuffix(".py") }.sorted(), in: b.folder).split(separator: "\n").map(String.init)
        let d = Paths.ensure(Paths.runs.appending(path: UUID().uuidString)); defer { try? FileManager.default.removeItem(at: d) }
        for (f, s) in base where f.hasSuffix(".py") { let u = d.appending(path: f); Paths.ensure(u.deletingLastPathComponent()); try? s.write(to: u, atomically: true, encoding: .utf8) }
        let old = Set(await python(lintScript, base.keys.filter { $0.hasSuffix(".py") }.sorted(), in: d).split(separator: "\n").map(String.init))
        return now.filter { !old.contains($0) }.joined(separator: "\n")
    }
    struct Symbol: Identifiable, Hashable { var id: String { "\(file):\(line)" }; var name: String, file: String, line: Int, uses: [String] }
    static func symbols(_ b: LabBench, _ files: [String]) -> [Symbol] {
        let src = files.filter { f in [".py", ".cpp", ".h", ".rs", ".swift", ".js"].contains { f.hasSuffix($0) } }.map { ($0, b.read($0).components(separatedBy: "\n")) }; var out: [Symbol] = []
        for (f, l) in src { for (i, t) in l.enumerated() { if let m = t.firstMatch(of: /^\s*(?:async\s+)?(?:def|class|fn|func|struct|enum|function)\s+([A-Za-z_]\w*)/) { let n = String(m.1); if n.hasPrefix("__") { continue }
            var u: [String] = []; for (g, k) in src { for (j, x) in k.enumerated() where !(g == f && j == i) && x.contains(n) && x.range(of: "\\b\(n)\\b", options: .regularExpression) != nil { u.append("\(g):\(j + 1)") } }; out.append(Symbol(name: n, file: f, line: i + 1, uses: u)) } } }
        return out
    }
}
