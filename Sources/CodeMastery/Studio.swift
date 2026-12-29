import AppKit
import IOKit.ps
import MasteryCore
import SwiftUI

enum LensTab: String, CaseIterable { case output, input, tests, explain, trace
    var title: String { rawValue.capitalized } }

/// Editing, live execution and results for all open documents.
@Observable final class Studio {
    @ObservationIgnored unowned let app: AppModel
    private(set) var docs: [Doc] = []
    var activeID = ""
    var tab = LensTab.output
    var phase = RunPhase.finished
    var busy = false
    private(set) var results: [String: RunResult] = [:]
    private(set) var previous: [String: RunResult] = [:]
    private(set) var traces: [String: Trace] = [:]
    var step = 0 { didSet { if step != oldValue { showStep() } } }
    var playing = false
    var speed = 3.0
    var stream = ""
    var errStream = ""
    var suites: [String: SuiteResult] = [:]
    var testing = false
    var prediction: String?
    var awaitingPrediction = false
    var finding = false
    let wire = WireState()
    /// How far the open program is scrolled. Threads follow it.
    private(set) var codeTop: CGFloat = 0
    /// The threads on screen right now: the line each starts from, and both of its ends.
    @ObservationIgnored var strands: [String: (line: Int, from: CGPoint, to: CGPoint)] = [:]
    @ObservationIgnored private var editors: [String: EditorController] = [:]
    @ObservationIgnored private var live: Task<Void, Never>?
    @ObservationIgnored private var saver: Task<Void, Never>?
    @ObservationIgnored private var player: Task<Void, Never>?
    @ObservationIgnored private var servers: [String: LanguageServer] = [:]
    var allServers: [LanguageServer] { Array(servers.values) }
    var interactive = false
    var debugger: Debugger?
    var debugState = Debugger.State.idle
    var debugFrames: [Debugger.Frame] = []
    var debugVars: [Debugger.Variable] = []
    var cursor = (line: 1, column: 1)
    var conflict: String?
    var hoverText: String?
    var references: [LSPRef] = []
    var signature: SignatureInfo?
    var codeFixes: [CodeFix] = []
    var renamePreview: (old: String, new: String, edits: [LSPEdit], before: String, after: String)?
    private(set) var lowMemory = false
    @ObservationIgnored private var memorySource: DispatchSourceMemoryPressure?

    init(app: AppModel) {
        self.app = app; reload()
        let src = DispatchSource.makeMemoryPressureSource(eventMask: [.normal, .warning, .critical], queue: .main)
        src.setEventHandler { [weak self, weak src] in
            guard let src else { return }
            MainActor.assumeIsolated {
                guard let self else { return }
                let low = src.data.contains(.warning) || src.data.contains(.critical)
                self.setLowMemory(low)
            }
        }
        src.resume(); memorySource = src
    }
    func setLowMemory(_ low: Bool) {
        guard low != lowMemory else { return }
        lowMemory = low
        if low { live?.cancel() }
        else if doc.live && doc.trusted && adapter.isExecutable { scheduleLive(editor) }
    }
    func reload() {
        docs = app.profile.documents(openOnly: true); editors = [:]; results = [:]; traces = [:]
        if docs.isEmpty { var d = Doc(title: "Loop", language: "python", body: LanguageRegistry.shared.adapter("python")!.template); d.live = true; docs = [d]; try? app.profile.save(d) }
        activeID = app.profile.get("active", docs[0].id); if !docs.contains(where: { $0.id == activeID }) { activeID = docs[0].id }
    }
    var index: Int { docs.firstIndex { $0.id == activeID } ?? 0 }
    var doc: Doc { get { docs[index] } set { docs[index] = newValue } }
    var adapter: LanguageAdapter { LanguageRegistry.shared.adapter(doc.language) ?? LanguageRegistry.shared.adapter("text")! }
    var result: RunResult? { results[activeID] }
    private(set) var lastFailure: RunResult?
    var trace: Trace? { traces[activeID] }
    var current: Bool { result.map { $0.isCurrent(document: doc.id, revision: doc.revision, stdin: stdin(doc)) } ?? true }
    func stdin(_ d: Doc) -> StdinSource { d.stdin.isEmpty ? .none : .text(d.stdin) }
    /// Tabs shown in the playground; problem drafts live with their problem.
    var tabs: [Doc] { docs.filter { $0.item == nil } }

    func editor(_ id: String) -> EditorController {
        if let e = editors[id] { return e }
        let d = docs.first { $0.id == id } ?? doc
        let e = EditorController(text: d.body, language: d.language, style: app.settings.editor)
        e.view.setSelectedRange(NSRange(location: min(d.selection, (d.body as NSString).length), length: 0)); e.view.completionEnabled = app.settings.completion && !app.restricted
        e.onChange = { [weak self] in self?.edited(id, $0) }
        e.onSelect = { [weak self, weak e] in guard let self, let e, self.activeID == id else { return }; self.cursor = e.cursor }
        e.onScroll = { [weak self, weak e] in guard let self, let e, self.activeID == id else { return }; let y = e.scroll.contentView.bounds.minY; if self.codeTop != y { self.codeTop = y } }
        editors[id] = e; return e
    }
    var editor: EditorController { editor(activeID) }
    func settingsChanged() { for e in editors.values { e.style = app.settings.editor; e.view.completionEnabled = app.settings.completion && !app.restricted }; if !app.settings.inlineValues { editors.values.forEach { $0.view.values = [:] } } else { showStep() } }

    private func edited(_ id: String, _ text: String) {
        guard let i = docs.firstIndex(where: { $0.id == id }), docs[i].body != text else { return }
        docs[i].body = text; docs[i].revision += 1; prediction = nil; app.welcomed()
        let e = editor(id); e.view.active = nil; e.view.marks = [:]
        if traces[id] != nil { traces[id] = nil; stopPlaying() }
        if id == activeID { wire.set(.typing, at: e.fraction(ofLine: e.cursor.line)); cursor = e.cursor }
        saveSoon(); scheduleLive(e)
        if let s = servers[docs[i].language] { Task { await s.update(text) } }
    }
    func setInput(_ s: String) { doc.stdin = s; saveSoon(); scheduleLive(editor) }
    private func saveSoon() {
        saver?.cancel()
        saver = Task { try? await Task.sleep(for: .milliseconds(400)); guard !Task.isCancelled else { return }; self.persist() }
    }
    func persist() {
        for i in docs.indices { if let e = editors[docs[i].id] { let r = e.view.selectedRange(); docs[i].selection = r.location; docs[i].selectionLength = r.length }; docs[i].position = i
            do { try app.profile.save(docs[i]) } catch { app.toast = "Your draft is not saved yet: \(error)" } }
        app.profile.set("active", activeID)
    }
    func saveAll() { saver?.cancel(); persist() }

    // MARK: Live
    static var onBattery: Bool {
        guard let info = IOPSCopyPowerSourcesInfo()?.takeRetainedValue(),
              let source = IOPSGetProvidingPowerSourceType(info)?.takeUnretainedValue() as String? else { return false }
        return source == "Battery Power"
    }
    var livePaused: String? {
        LivePauseState.reason(
            thermalSerious: ProcessInfo.processInfo.thermalState.rawValue >= ProcessInfo.ThermalState.serious.rawValue,
            lowMemory: lowMemory,
            pauseOnBattery: app.settings.pauseOnBattery,
            onBattery: Self.onBattery
        )
    }
    private func scheduleLive(_ e: EditorController) {
        live?.cancel()
        guard doc.live, doc.trusted, adapter.isExecutable, app.settings.liveDefault, livePaused == nil, !e.view.hasMarkedText(), !(app.settings.mode == .exam) else { return }
        let id = activeID, rev = doc.revision, wait = adapter.quietMilliseconds * (app.settings.lowPower ? 3 : 1)
        guard Self.complete(doc.body, doc.language) else { return }
        live = Task { try? await Task.sleep(for: .milliseconds(wait)); guard !Task.isCancelled, self.activeID == id, self.doc.revision == rev else { return }; await self.execute(.live) }
    }
    /// Skips runs that cannot succeed yet, such as an open bracket or a line ending in an operator.
    static func complete(_ s: String, _ lang: String) -> Bool {
        var d = 0; for c in s.unicodeScalars { if "([{".unicodeScalars.contains(c) { d += 1 } else if ")]}".unicodeScalars.contains(c) { d -= 1 } }
        if d > 0 { return false }
        guard let l = s.split(separator: "\n").last?.trimmingCharacters(in: .whitespaces) else { return true }
        return !(["+", "-", "*", "/", "=", ",", "(", "and", "or"].contains { l.hasSuffix($0) } || (lang == "python" && l.hasSuffix(":")))
    }
    func toggleLive() { doc.live.toggle(); persist(); if doc.live { scheduleLive(editor) } else { live?.cancel() } }

    // MARK: Run
    func run() {
        live?.cancel()
        if app.settings.mode == .learn && app.settings.predict && prediction == nil && !awaitingPrediction && result == nil && doc.item == nil && !app.settings.simple && app.profile.get("askedPrediction", 0) < 3 {
            awaitingPrediction = true; tab = .output; app.profile.set("askedPrediction", app.profile.get("askedPrediction", 0) + 1); return
        }
        awaitingPrediction = false
        Task { await execute(.manual) }
    }
    func answer(_ s: String?) { prediction = s; awaitingPrediction = false; Task { await execute(.manual) } }
    func stop() { live?.cancel(); stopPlaying(); let id = activeID; Task { await Runner.shared.stop(document: id); await Runner.shared.stop(document: "tests"); await Runner.shared.stopAll() }; Task { await debugger?.stop() } }

    func execute(_ kind: RunKind, arguments: [String] = [], interactive: Bool = false) async {
        guard adapter.isExecutable else { if doc.language == "html" { tab = .output } ; return }
        let d = doc, e = editor
        if kind == .manual { try? app.profile.snapshot(d) }
        if app.settings.autoTrace && !app.settings.lowPower && kind != .build && kind != .check && !interactive && arguments.isEmpty && TraceEngine.recordsWhileTyping(d.language) && d.trusted { await executeTraced(d, kind); return }
        self.interactive = interactive
        begin(d)
        let q = RunRequest(session: app.session, document: d.id, revision: d.revision, language: d.language, source: d.body, fileName: d.path.map { ($0 as NSString).lastPathComponent }, workingDirectory: d.path.map { URL(filePath: $0).deletingLastPathComponent() },
                           arguments: arguments, stdin: interactive ? .interactive : stdin(d), policy: interactive ? .interactive : .scratch, kind: kind, trusted: d.trusted)
        let r = await Runner.shared.execute(q) { ev in Task { @MainActor in
            guard self.activeID == d.id, self.doc.revision == d.revision else { return }
            switch ev {
            case .phase(let p): self.phase = p; if p == .compiling { self.wire.set(.building) } else if p == .running { self.wire.set(.running) } else if p == .awaitingInput { self.wire.set(.waiting) }
            case .stdout(let s): self.stream = String((self.stream + s).suffix(200_000))
            case .stderr(let s): self.errStream = String((self.errStream + s).suffix(50_000))
            case .diagnostics: break
            }
        } }
        finish(r, d, e, interactive: interactive)
    }
    private func begin(_ d: Doc) { app.welcomed(); busy = true; phase = .preparing; stream = ""; errStream = ""; wire.set(.running) }
    private func finish(_ r: RunResult, _ d: Doc, _ e: EditorController, interactive: Bool = false) {
        // Stale results never reach the screen.
        guard let now = docs.first(where: { $0.id == d.id }), now.revision == d.revision, interactive || r.stdinDigest == digest(stdin(now).digestText) else { return }
        if activeID == d.id { busy = false; phase = .finished }
        if r.verdict == .cancelled && r.stdout.isEmpty { if activeID == d.id { wire.set(.rest) }; return }
        previous[d.id] = results[d.id]; results[d.id] = r; if r.verdict != .passed && r.verdict != .cancelled { lastFailure = r }
        e.view.marks = Dictionary(r.diagnostics.map { ($0.line, $0.severity) }, uniquingKeysWith: { a, b in a == .error ? a : b })
        guard activeID == d.id else { return }
        if r.verdict == .passed { wire.set(.pass, at: e.fraction(ofLine: e.cursor.line)); if tab == .explain { tab = .output } }
        else { wire.set(.fail, at: r.diagnostics.first.map { e.fraction(ofLine: $0.line) } ?? 0.5) }
        NSAccessibility.post(element: NSApp as Any, notification: .announcementRequested, userInfo: [.announcement: r.verdict == .passed ? "Run finished. Output: \(r.stdout.prefix(80))" : "\(r.verdict.title). \(r.diagnostics.first?.message ?? "")", .priority: NSAccessibilityPriorityLevel.medium.rawValue])
        if let i = docs.firstIndex(where: { $0.id == d.id }) { docs[i].lastResult = String(r.stdout.prefix(2000)) }
    }
    /// Python runs are recorded as they happen, so the values beside the code are the ones the program really had.
    private func executeTraced(_ d: Doc, _ kind: RunKind) async {
        begin(d)
        let q = RunRequest(session: app.session, document: d.id, revision: d.revision, language: d.language, source: d.body, fileName: d.path.map { ($0 as NSString).lastPathComponent }, workingDirectory: d.path.map { URL(filePath: $0).deletingLastPathComponent() }, stdin: stdin(d), kind: kind, trusted: d.trusted)
        traceTask?.cancel()
        let t = Task { await TraceEngine.record(q, maxEvents: 3000) }; traceTask = t
        guard let tr = await t.value else {
            if t.isCancelled { return }
            let r = await Runner.shared.execute(q); finish(r, d, editor(d.id)); return
        }
        guard !t.isCancelled else { return }
        guard let now = docs.first(where: { $0.id == d.id }), now.revision == d.revision else { return }
        var r = tr.result; if let c = r.diagnostics.first?.code, ["SyntaxError", "IndentationError", "TabError"].contains(c) { r.verdict = .compileError; r.buildLog = r.stderr }
        finish(r, d, editor(d.id))
        traces[d.id] = tr.steps.isEmpty ? nil : tr
        if activeID == d.id { step = max(0, tr.steps.count - 1); showStep(highlight: false) }
    }
    @ObservationIgnored private var traceTask: Task<Trace?, Never>?

    // MARK: Trace playback
    func showStep(highlight: Bool = true) {
        guard let t = trace, t.steps.indices.contains(step), t.matches(source: doc.body) else { return }
        let v = editor.view
        v.values = app.settings.inlineValues ? t.inline(upTo: step, source: doc.body) : [:]
        v.active = highlight ? t.steps[step].line : nil
        if highlight { wire.focusOnly(editor.fraction(ofLine: t.steps[step].line)) }
    }
    func play() {
        guard let t = trace else { return }
        if playing { stopPlaying(); return }
        if step >= t.steps.count - 1 { step = 0 }
        playing = true
        player = Task { while !Task.isCancelled, let t = self.trace, self.step < t.steps.count - 1 { try? await Task.sleep(for: .seconds(1 / self.speed)); if Task.isCancelled { break }; self.step += 1 }; self.playing = false }
    }
    func stopPlaying() { player?.cancel(); player = nil; playing = false }
    func move(_ d: Int) { guard let t = trace else { return }; stopPlaying(); let n = min(t.steps.count - 1, max(0, step + d)); if n != step { NSHapticFeedbackManager.defaultPerformer.perform(.alignment, performanceTime: .now); step = n } }

    // MARK: Tests
    var cases: [TestCase] { get { app.profile.cases(owner: doc.id) } }
    func setCases(_ c: [TestCase]) { try? app.profile.save(cases: c, owner: doc.id); suites[doc.id] = nil }
    func runTests() {
        let d = doc, c = cases; guard !c.isEmpty else { tab = .tests; return }
        tab = .tests; testing = true; wire.set(.running)
        Task { let s = await TestLab.run(c, language: d.language, source: d.body, document: "tests", trusted: d.trusted); testing = false; guard self.docs.first(where: { $0.id == d.id })?.revision == d.revision else { return }; suites[d.id] = s; wire.set(s.allPassed ? .pass : .fail) }
    }

    // MARK: Documents
    func new(_ language: String, body: String? = nil, title: String? = nil, item: String? = nil, stdin: String = "") -> String {
        let a = LanguageRegistry.shared.adapter(language)!
        let base = title ?? "\(a.name) \(docs.filter { $0.language == language && $0.item == nil }.count + 1)"
        var d = Doc(title: base, language: language, body: body ?? a.template, stdin: stdin, item: item); d.live = a.liveByDefault && a.isExecutable
        docs.append(d); try? app.profile.save(d); return d.id
    }
    func insert(_ d: Doc) { docs.append(d); try? app.profile.save(d) }
    func change(_ id: String, _ f: (inout Doc) -> Void) { if let i = docs.firstIndex(where: { $0.id == id }) { f(&docs[i]); try? app.profile.save(docs[i]) } }
    func activate(_ id: String) { guard docs.contains(where: { $0.id == id }) else { return }; stopPlaying(); activeID = id; prediction = nil; awaitingPrediction = false; busy = false; cursor = editor(id).cursor; step = max(0, (traces[id]?.steps.count ?? 1) - 1); wire.set(.rest); focusEditor() }
    func focusEditor() { DispatchQueue.main.async { let v = self.editor.view; v.window?.makeFirstResponder(v) } }
    func close(_ id: String) {
        guard let i = docs.firstIndex(where: { $0.id == id }) else { return }
        Task { await Runner.shared.stop(document: id) }
        docs[i].open = false; try? app.profile.save(docs[i]); docs.remove(at: i); editors[id] = nil
        if tabs.isEmpty { _ = new("python") }
        if activeID == id { activate(tabs[max(0, min(i - 1, tabs.count - 1))].id) }
    }
    /// Each language keeps its own version. Switching never translates or replaces your code.
    func switchLanguage(_ l: String) {
        guard l != doc.language else { return }
        let key = doc.item ?? "scratch:\(doc.title)"
        app.profile.set("lang.\(key).\(doc.language)", doc.id)
        let saved = app.profile.get("lang.\(key).\(l)", "")
        if docs.contains(where: { $0.id == saved }) { activate(saved); return }
        if let d = app.profile.documents().first(where: { $0.id == saved }) { var d = d; d.open = true; docs.append(d); activate(d.id); return }
        var body: String?
        if let it = doc.item, let e = app.content?.exercise(it) { body = Studio.starter(e, l) }
        let id = new(l, body: body, title: doc.item == nil ? doc.title : nil, item: doc.item, stdin: doc.stdin)
        app.profile.set("lang.\(key).\(l)", id); if doc.item != nil { app.profile.set("lastLanguage", l) }; activate(id)
    }
    static func starter(_ e: Exercise, _ l: String) -> String {
        if l == "python", let s = e.starter ?? e.flawed { return s }
        switch l {
        case "python": return AppModel.shared.restricted ? "" : "# \(e.title)\n\n"
        case "cpp": return "#include <iostream>\n\nint main() {\n    \n}\n"
        case "rust": return "use std::io::{self, Read};\n\nfn main() {\n    let mut input = String::new();\n    io::stdin().read_to_string(&mut input).unwrap();\n    \n}\n"
        default: return ""
        }
    }
    func openFile(_ u: URL, trusted: Bool = false) {
        if let d = docs.first(where: { $0.path == u.path }) { app.route = .playground; activate(d.id); return }
        guard let s = try? String(contentsOf: u, encoding: .utf8) else { app.toast = "\(u.lastPathComponent) is not readable text."; return }
        let l = LanguageRegistry.shared.adapter(forFile: u.lastPathComponent)?.id ?? "text"
        var d = Doc(title: u.lastPathComponent, language: l, path: u.path, body: s, trusted: trusted || u.path.hasPrefix(app.workspace.path + "/") && !u.path.contains("/Imported/"), live: false)
        d.live = false; docs.append(d); try? app.profile.save(d); app.route = .playground; activate(d.id)
    }
    func openPanel() { let p = NSOpenPanel(); p.allowsMultipleSelection = true; p.canChooseDirectories = false; p.directoryURL = app.workspace; if p.runModal() == .OK { p.urls.forEach { openFile($0) } } }
    func save() {
        var d = doc
        if d.path == nil {
            let p = NSSavePanel(); p.directoryURL = app.workspace; p.nameFieldStringValue = (d.title as NSString).pathExtension.isEmpty ? d.title.replacingOccurrences(of: " ", with: "_").lowercased() + "." + (adapter.extensions.first ?? "txt") : d.title
            guard p.runModal() == .OK, let u = p.url else { return }
            do { try Workspace.save(&d, to: u, force: true); doc = d; persist(); app.toast = "Saved \(u.lastPathComponent)." } catch { app.toast = "Not saved: \(error.localizedDescription). Your draft is safe here." }
            return
        }
        do { try Workspace.save(&d, to: URL(filePath: d.path!)); doc = d; persist(); app.toast = "Saved." }
        catch let c as Workspace.Conflict { conflict = c.disk } catch { app.toast = "Not saved: \(error.localizedDescription). Your draft is safe here." }
    }
    func resolve(_ choice: String) {
        guard let disk = conflict, var d = Optional(doc), let p = d.path else { return }; conflict = nil
        switch choice {
        case "mine": try? Workspace.save(&d, to: URL(filePath: p), force: true); doc = d
        case "disk": try? app.profile.snapshot(d, label: "Before reloading from disk"); editor.replaceAll(disk); doc.savedDigest = digest(disk)
        default: let u = URL(filePath: p), k = u.deletingLastPathComponent().appending(path: "\(u.deletingPathExtension().lastPathComponent) (my version).\(u.pathExtension)"); try? Workspace.save(&d, to: k); doc = d
        }
        persist()
    }

    // MARK: Language server and formatter
    func server() async -> LanguageServer? {
        guard !app.restricted, !AppModel.safe, adapter.server != nil else { return nil }
        let l = doc.language, s = servers[l] ?? LanguageServer(language: l); servers[l] = s
        await s.start(text: doc.body); await s.update(doc.body); return await s.state == .ready ? s : nil
    }
    func runDoc(_ id: String) {
        guard let d = docs.first(where: { $0.id == id }) else { return }
        let a = LanguageRegistry.shared.adapter(d.language) ?? LanguageRegistry.shared.adapter("text")!
        guard a.isExecutable else { return }
        try? app.profile.snapshot(d)
        let q = RunRequest(session: app.session, document: d.id, revision: d.revision, language: d.language, source: d.body, fileName: d.path.map { ($0 as NSString).lastPathComponent }, workingDirectory: d.path.map { URL(filePath: $0).deletingLastPathComponent() }, stdin: stdin(d), policy: .scratch, kind: .manual, trusted: d.trusted)
        Task {
            let r = await Runner.shared.execute(q)
            guard let now = self.docs.first(where: { $0.id == d.id }), now.revision == d.revision, r.stdinDigest == digest(self.stdin(now).digestText) else { return }
            self.previous[d.id] = self.results[d.id]; self.results[d.id] = r
            if let i = self.docs.firstIndex(where: { $0.id == d.id }) { self.docs[i].lastResult = String(r.stdout.prefix(2000)); try? self.app.profile.save(self.docs[i]) }
        }
    }
    func saveDoc(_ id: String) {
        guard let i = docs.firstIndex(where: { $0.id == id }) else { return }
        var d = docs[i]
        if let p = d.path {
            do { try Workspace.save(&d, to: URL(filePath: p)); docs[i] = d; persist(); app.toast = "Saved." }
            catch { app.toast = "Not saved: \(error.localizedDescription). Your draft is safe here." }
        } else {
            let p = NSSavePanel(); p.directoryURL = app.workspace; p.nameFieldStringValue = d.title.replacingOccurrences(of: " ", with: "_").lowercased() + "." + ((LanguageRegistry.shared.adapter(d.language)?.extensions.first) ?? "txt")
            guard p.runModal() == .OK, let u = p.url else { return }
            do { try Workspace.save(&d, to: u, force: true); docs[i] = d; persist(); app.toast = "Saved \(u.lastPathComponent)." }
            catch { app.toast = "Not saved: \(error.localizedDescription). Your draft is safe here." }
        }
    }
    func hover() { let o = editor.view.selectedRange().location; clearEditorHelp(); Task { if let s = await server() { hoverText = await s.hover(at: o) ?? "Nothing is known about this symbol." } else { hoverText = "No language server is running for \(adapter.name). Basic editing still works." } } }
    func definition() { let o = editor.view.selectedRange().location; Task { if let p = await server()?.definition(at: o) { editor.reveal(line: p.line) } else { app.toast = "No definition found in this file." } } }
    func findReferences() {
        let o = editor.view.selectedRange().location; clearEditorHelp(); tab = .explain
        Task {
            guard let s = await server() else { hoverText = "No language server is running for \(adapter.name)."; return }
            let refs = await s.references(at: o)
            references = refs
            if refs.isEmpty { hoverText = "No uses found in this file." }
        }
    }
    func showSignature() {
        let o = editor.view.selectedRange().location; clearEditorHelp(); tab = .explain
        Task {
            guard let s = await server() else { hoverText = "No language server is running for \(adapter.name)."; return }
            signature = await s.signatureHelp(at: o)
            if signature == nil { hoverText = "No parameter hint is available here. Put the cursor inside a function call's parentheses." }
        }
    }
    func loadFixes() {
        let o = editor.view.selectedRange().location; clearEditorHelp(); tab = .explain
        let diags = result?.diagnostics ?? []
        Task {
            guard let s = await server() else { hoverText = "No language server is running for \(adapter.name)."; return }
            codeFixes = await s.codeActions(at: o, diagnostics: diags)
            if codeFixes.isEmpty { hoverText = "No suggested fixes are available here." }
        }
    }
    func applyFix(_ fix: CodeFix) {
        let updated = LanguageServer.applyEdits(fix.edits, to: doc.body)
        editor.replaceAll(updated, undoable: true)
        codeFixes = []; app.toast = "Applied “\(fix.title)”. Undo brings it back."
    }
    func prepareRename(to newName: String) {
        let clean = newName.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !clean.isEmpty else { app.toast = "Enter a new name first."; return }
        let o = editor.view.selectedRange().location, word = editor.view.wordPrefix(), before = doc.body
        clearEditorHelp(); tab = .explain
        Task {
            guard let s = await server() else { hoverText = "No language server is running for \(adapter.name)."; return }
            let edits = await s.renameEdits(at: o, to: clean)
            guard !edits.isEmpty else { hoverText = "The language server cannot rename what is at the cursor."; return }
            renamePreview = (old: word.isEmpty ? "symbol" : word, new: clean, edits: edits, before: before, after: LanguageServer.applyEdits(edits, to: before))
        }
    }
    func applyRename() {
        guard let p = renamePreview, p.before == doc.body else { renamePreview = nil; app.toast = "The file changed while previewing. Run rename again."; return }
        editor.replaceAll(p.after, undoable: true)
        renamePreview = nil; app.toast = "Renamed to \(p.new). Undo brings the old name back."
    }
    func clearEditorHelp() { hoverText = nil; references = []; signature = nil; codeFixes = []; renamePreview = nil }
    func format() {
        guard var f = adapter.formatter else { app.toast = "No formatter is set up for \(adapter.name)."; return }
        let d = doc, name = f.removeFirst()
        Task {
            guard let t = await ToolLocator.shared.locate(ToolSpec(name)) else { app.toast = "`\(name)` is not installed."; return }
            let dir = Paths.ensure(Paths.runs.appending(path: UUID().uuidString)); defer { try? FileManager.default.removeItem(at: dir) }
            let u = dir.appending(path: adapter.fileName); try? d.body.write(to: u, atomically: true, encoding: .utf8)
            let direct = f.contains("{src}"), args = f.map { $0.replacingOccurrences(of: "{src}", with: u.path) } + (direct ? [] : [u.path])
            let o = await SupervisedProcess(ProcessSpec(t.path, args, environment: ToolLocator.baseEnvironment, directory: dir)).run()
            var s = o.out; if name == "rustfmt", let r = s.range(of: ":\n\n") { s = String(s[r.upperBound...]) }
            guard o.succeeded, !s.isEmpty, self.doc.revision == d.revision else { app.toast = "The formatter could not read this file yet."; return }
            editor.replaceAll(s); app.toast = "Formatted. Undo brings the old layout back."
        }
    }

    // MARK: Debugger
    func debug() {
        let d = doc; guard adapter.debugAdapter else { app.toast = d.language == "python" ? "Python steps are recorded on every run. Use the waveform below." : "Debugging covers C, C++, Rust and Swift."; return }
        let g = Debugger(); debugger = g; debugState = .launching; tab = .trace
        let bp = editor.view.breakpoints.isEmpty ? [editor.line(at: (d.body as NSString).range(of: "main").location == NSNotFound ? 0 : (d.body as NSString).range(of: "main").location) + 1] : editor.view.breakpoints.sorted()
        Task { await g.launch(language: d.language, source: d.body, breakpoints: bp, stdin: d.stdin); await poll(g) }
    }
    private func poll(_ g: Debugger) async {
        while debugger === g { debugState = await g.state; debugFrames = await g.frames; debugVars = await g.variables; stream = await g.output
            if case .stopped = debugState { editor.view.active = debugFrames.first?.line } else { editor.view.active = nil }
            if case .ended = debugState { debugger = nil; break }; if case .failed = debugState { debugger = nil; break }
            try? await Task.sleep(for: .milliseconds(120)) }
    }
    func debugStep(_ c: String) { Task { await debugger?.step(c) } }
}
extension WireState { func focusOnly(_ y: Float) { set(.typing, at: y) } }
