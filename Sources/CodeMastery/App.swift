import AppKit
import MasteryCore
import SwiftUI

@main struct CodeMasteryApp: App {
    @NSApplicationDelegateAdaptor(Delegate.self) private var delegate
    @State private var app = AppModel.shared
    var body: some Scene {
        Window("Vajra", id: "main") { Shell().environment(app).frame(minWidth: 760, minHeight: 500).background(Ink.void).background(WindowStyle()).preferredColorScheme(app.settings.scheme) }
            .windowStyle(.hiddenTitleBar).defaultSize(width: 1360, height: 860)
            .commands { Menus(app: app) }
        SwiftUI.Settings { SettingsView().environment(app).frame(width: 760, height: 640).background(Ink.void).foregroundStyle(Ink.text).tint(Ink.ion).preferredColorScheme(app.settings.scheme) }
        WindowGroup("Program", id: "doc", for: String.self) { $docID in
            if let docID { DetachedDocView(docID: docID).environment(app).frame(minWidth: 640, minHeight: 420).background(Ink.void).foregroundStyle(Ink.text).tint(Ink.ion).preferredColorScheme(app.settings.scheme) }
        }.defaultSize(width: 960, height: 640)
    }
}
final class Delegate: NSObject, NSApplicationDelegate {
    private var ticker: Timer?, activity: Any?
    func applicationDidFinishLaunching(_ n: Notification) {
        NSApp.setActivationPolicy(.regular)
        if !ProcessInfo.processInfo.arguments.contains("--quiet") { NSApp.activate() }
        ticker = Timer.scheduledTimer(withTimeInterval: 10, repeats: true) { _ in MainActor.assumeIsolated { AppModel.shared.tick(active: NSApp.isActive && Date().timeIntervalSince(self.lastInput) < 90) } }
        ticker?.tolerance = 3
        activity = NSEvent.addLocalMonitorForEvents(matching: [.keyDown, .leftMouseDown, .scrollWheel]) { e in self.lastInput = Date(); return e }
        NSWorkspace.shared.notificationCenter.addObserver(forName: NSWorkspace.didWakeNotification, object: nil, queue: .main) { _ in MainActor.assumeIsolated { AppModel.shared.restoreRound() } }
        SelfCheck.start()
    }
    private var lastInput = Date()
    func application(_ a: NSApplication, open urls: [URL]) { for u in urls where u.isFileURL { AppModel.shared.studio.openFile(u) } }
    func applicationShouldTerminateAfterLastWindowClosed(_ a: NSApplication) -> Bool { true }
    /// Drafts are written first, then every process this app started is stopped and reaped.
    func applicationShouldTerminate(_ a: NSApplication) -> NSApplication.TerminateReply {
        AppModel.shared.studio.saveAll()
        Task { await Runner.shared.stopAll(); await AppModel.shared.studio.stopServers(); try? await Task.sleep(for: .milliseconds(60)); NSApp.reply(toApplicationShouldTerminate: true) }
        return .terminateLater
    }
}
/// Content runs under the title bar and the whole background moves the window.
struct WindowStyle: NSViewRepresentable {
    final class V: NSView { override func viewDidMoveToWindow() { guard let w = window else { return }; w.titlebarAppearsTransparent = true; w.titleVisibility = .hidden; w.styleMask.insert(.fullSizeContentView); w.isMovableByWindowBackground = false; w.backgroundColor = Ink.nsVoid; w.setFrameAutosaveName("main"); w.toolbar = nil; w.tabbingMode = .disallowed } }
    func makeNSView(context: Context) -> V { V() }
    func updateNSView(_ v: V, context: Context) {}
}

struct DetachedDocView: View {
    @Environment(AppModel.self) private var app
    @Environment(\.dismiss) private var dismiss
    let docID: String
    var body: some View {
        let s = app.studio!
        if let idx = s.docs.firstIndex(where: { $0.id == docID }) {
            let d = s.docs[idx], r = s.results[docID]
            VStack(spacing: 0) {
                HStack(spacing: 12) {
                    Text(d.title).font(Type.body(14, .semibold)).lineLimit(1)
                    Text(LanguageRegistry.shared.adapter(d.language)?.name ?? d.language).font(Type.body(12)).foregroundStyle(Ink.third)
                    Spacer()
                    Button("Save") { s.saveDoc(docID) }.buttonStyle(QuietButton())
                    Button("Put back") { app.reattach(docID); dismiss() }.buttonStyle(QuietButton())
                    Button("Run") { s.runDoc(docID) }.buttonStyle(PrimaryButton())
                }.padding(.horizontal, 18).frame(height: 50).hairline(.bottom)
                HStack(spacing: 0) {
                    EditorHost(controller: s.editor(docID)).frame(minWidth: 300, maxWidth: .infinity)
                    VStack(alignment: .leading, spacing: 10) {
                        Text("Output").font(Type.body(13, .semibold)).foregroundStyle(Ink.second)
                        if let r {
                            if r.verdict != .passed { Label(r.verdict.title, systemImage: r.verdict.symbol).font(Type.body(13, .semibold)).foregroundStyle(Ink.fail) }
                            ScrollView { Text(r.verdict == .compileError ? r.buildLog : r.stdout.isEmpty ? r.stderr : r.stdout).font(Type.code(app.settings.fontSize)).textSelection(.enabled).frame(maxWidth: .infinity, alignment: .leading) }
                        } else { EmptyNote(title: "Ready", detail: "Press Run to see output for this tab.") }
                        Divider()
                        Text("Input").font(Type.body(12, .semibold)).foregroundStyle(Ink.second)
                        TextEditor(text: Binding(get: { s.docs.first { $0.id == docID }?.stdin ?? "" }, set: { val in s.change(docID) { $0.stdin = val } })).font(Type.code(13)).scrollContentBackground(.hidden).frame(height: 76).padding(6).background(RoundedRectangle(cornerRadius: 8).fill(Ink.fill)).accessibilityLabel("Program input")
                    }.padding(16).frame(width: 300).hairline(.leading)
                }
            }
        } else {
            EmptyNote(title: "This tab was closed", detail: "Open another program from the main window.", action: ("Close window", { dismiss() }))
        }
    }
}

struct Menus: Commands {
    let app: AppModel
    private var s: Studio { app.studio }
    private func K(_ id: String) -> KeyboardShortcut { app.shortcut(id) }
    var body: some Commands {
        CommandGroup(replacing: .newItem) {
            Button("New Program") { app.route = .playground; s.activate(s.new(s.doc.language)) }.keyboardShortcut(K("new"))
            Button("Open…") { s.openPanel() }.keyboardShortcut(K("open"))
            Divider()
            Button("Close Tab") { app.route == .playground ? s.close(s.activeID) : NSApp.keyWindow?.performClose(nil) }.keyboardShortcut(K("close"))
        }
        CommandGroup(replacing: .saveItem) { Button("Save") { s.save() }.keyboardShortcut(K("save")) }
        CommandGroup(replacing: .appSettings) { SettingsLink { Text("Settings…") }.keyboardShortcut(",") }
        CommandGroup(after: .pasteboard) {
            Divider()
            Button("Find") { s.finding = true }.keyboardShortcut(K("find"))
            Button("Find in Workspace") { app.paletteScope = .files; app.palette = true }.keyboardShortcut(K("findAll"))
            Divider()
            Button("Comment Line") { s.editor.view.toggleComment() }.keyboardShortcut(K("comment"))
            Button("Duplicate Line") { s.editor.view.duplicateLine() }.keyboardShortcut(K("duplicate"))
            Button("Move Line Up") { s.editor.view.moveLine(true) }.keyboardShortcut(K("up"))
            Button("Move Line Down") { s.editor.view.moveLine(false) }.keyboardShortcut(K("down"))
            Button("Add Next Occurrence") { s.editor.view.addNextOccurrence() }.keyboardShortcut(K("next"))
            Button("Matching Bracket") { s.editor.view.jumpToBracket() }.keyboardShortcut(K("bracket"))
            Button("Fold or Unfold") { s.editor.toggleFold(s.cursor.line) }.keyboardShortcut(K("fold"))
            Button("Go to Line…") { app.paletteScope = .line; app.palette = true }.keyboardShortcut(K("line"))
        }
        CommandMenu("Run") {
            Button("Run") { app.route == .visualizer ? app.visualizer.record(andPlay: true) : s.run() }.keyboardShortcut(K("run"))
            Button("Run Tests") { app.runTests() }.keyboardShortcut(K("test"))
            Button("Stop") { app.route == .visualizer ? app.visualizer.cancel() : s.stop() }.keyboardShortcut(K("stop"))
            Divider()
            Button("Run Selection") { s.runSelection() }
            Button("Run in the Console") { s.tab = .output; Task { await s.execute(.manual, interactive: true) } }
            Button("Send Interrupt") { let id = s.activeID; Task { await Runner.shared.interrupt(document: id) } }
            Button("Clean Build") { Task { await Runner.shared.clearCaches(); await s.execute(.manual) } }
            Button(s.doc.live ? "Turn Live Off" : "Turn Live On") { s.toggleLive() }.keyboardShortcut(K("live"))
            Divider()
            Button("Visualize This Program") { app.visualize() }.keyboardShortcut(K("visualize"))
            Button("Play or Pause the Recording") { app.route == .visualizer ? app.visualizer.play() : s.play() }.keyboardShortcut(K("play"))
            Button("Step Back") { app.route == .visualizer ? app.visualizer.move(-1) : s.move(-1) }.keyboardShortcut(K("back"))
            Button("Step Forward") { app.route == .visualizer ? app.visualizer.move(1) : s.move(1) }.keyboardShortcut(K("forward"))
            Divider()
            Button("Explain Symbol") { s.tab = .explain; s.hover() }
            Button("Go to Definition") { s.definition() }.keyboardShortcut(K("definition"))
            Button("Find All Uses") { s.findReferences() }
            Button("Parameter Hints") { s.showSignature() }
            Button("Suggested Fixes") { s.loadFixes() }
            Button("Format") { s.format() }.keyboardShortcut(K("format"))
            Button("Debug") { s.debug() }
        }
        CommandGroup(replacing: .sidebar) {
            Button("Commands…") { app.paletteScope = .all; app.palette = true }.keyboardShortcut(K("palette"))
            Button(app.sidebar ? "Hide Sidebar" : "Show Sidebar") { withAnimation(.settle) { app.sidebar.toggle() } }.keyboardShortcut(K("sidebar"))
            Button(app.focus ? "Leave Focus" : "Focus on Code") { withAnimation(.settle) { app.focus.toggle() } }.keyboardShortcut(K("focus"))
            Divider()
            Button("Bigger Text") { app.settings.fontSize = min(32, app.settings.fontSize + 1) }.keyboardShortcut("+")
            Button("Smaller Text") { app.settings.fontSize = max(10, app.settings.fontSize - 1) }.keyboardShortcut("-")
            Button("Normal Text Size") { app.settings.fontSize = 14 }.keyboardShortcut("0")
            Divider()
            ForEach(Array(Shell.places.prefix(9).enumerated()), id: \.offset) { i, p in Button(p.1) { app.route = p.0 }.keyboardShortcut(KeyEquivalent(Character("\(i + 1)"))) }
            Divider()
        }
        CommandGroup(replacing: .help) {
            Button("First-Time Walkthrough…") { app.startTour(from: 0) }
            Button("Keyboard Shortcuts") { app.shortcuts = true }.keyboardShortcut("/", modifiers: [.command, .shift])
            Button("Languages on This Mac") { app.route = .languages }
            Button("Reference") { app.route = .reference }
        }
    }
}

struct Shortcut: Codable, Hashable { var key: String, mods: Int   // 1 ⌘ 2 ⇧ 4 ⌥ 8 ⌃
    var value: KeyboardShortcut { var m: EventModifiers = []; if mods & 1 > 0 { m.insert(.command) }; if mods & 2 > 0 { m.insert(.shift) }; if mods & 4 > 0 { m.insert(.option) }; if mods & 8 > 0 { m.insert(.control) }; return KeyboardShortcut(equivalent, modifiers: m) }
    private var equivalent: KeyEquivalent { switch key { case "↩": .return; case "↑": .upArrow; case "↓": .downArrow; case "←": .leftArrow; case "→": .rightArrow; case "space": .space; default: KeyEquivalent(key.first ?? " ") } }
    var label: String { (mods & 8 > 0 ? "⌃" : "") + (mods & 4 > 0 ? "⌥" : "") + (mods & 2 > 0 ? "⇧" : "") + (mods & 1 > 0 ? "⌘" : "") + (key == "space" ? "Space" : key.uppercased()) }
    static let standard: [(id: String, title: String, cut: Shortcut)] = [
        ("run", "Run", .init(key: "↩", mods: 1)), ("test", "Run tests", .init(key: "↩", mods: 3)), ("stop", "Stop", .init(key: ".", mods: 1)), ("live", "Live on or off", .init(key: "l", mods: 5)),
        ("visualize", "Visualize this program", .init(key: "v", mods: 5)), ("play", "Play or pause the recording", .init(key: "space", mods: 5)), ("back", "Step back", .init(key: "←", mods: 5)), ("forward", "Step forward", .init(key: "→", mods: 5)),
        ("palette", "Commands", .init(key: "p", mods: 3)), ("find", "Find", .init(key: "f", mods: 1)), ("findAll", "Find in workspace", .init(key: "f", mods: 3)), ("line", "Go to line", .init(key: "l", mods: 1)),
        ("new", "New program", .init(key: "n", mods: 1)), ("open", "Open", .init(key: "o", mods: 1)), ("save", "Save", .init(key: "s", mods: 1)), ("close", "Close tab", .init(key: "w", mods: 1)),
        ("comment", "Comment line", .init(key: "/", mods: 1)), ("duplicate", "Duplicate line", .init(key: "d", mods: 3)), ("up", "Move line up", .init(key: "↑", mods: 4)), ("down", "Move line down", .init(key: "↓", mods: 4)), ("next", "Add next occurrence", .init(key: "d", mods: 1)), ("bracket", "Matching bracket", .init(key: "m", mods: 3)), ("fold", "Fold or unfold", .init(key: "[", mods: 5)),
        ("definition", "Go to definition", .init(key: "j", mods: 9)), ("format", "Format", .init(key: "i", mods: 9)), ("sidebar", "Sidebar", .init(key: "b", mods: 1)), ("focus", "Focus on code", .init(key: "f", mods: 9)),
    ]
}
extension AppModel {
    static let shared = AppModel()
    var customKeys: [String: Shortcut] { get { profile.get("keys", [:]) } }
    func shortcut(_ id: String) -> KeyboardShortcut { _ = keysChanged; return (customKeys[id] ?? Shortcut.standard.first { $0.id == id }!.cut).value }
    func label(_ id: String) -> String { _ = keysChanged; return (customKeys[id] ?? Shortcut.standard.first { $0.id == id }!.cut).label }
    /// Returns the name of the command that already uses the keys, if any.
    func setShortcut(_ id: String, _ c: Shortcut?) -> String? {
        if let c, let o = Shortcut.standard.first(where: { $0.id != id && (customKeys[$0.id] ?? $0.cut) == c }) { return o.title }
        var k = customKeys; k[id] = c; profile.set("keys", k); keysChanged += 1; return nil
    }
    func runTests() { if case .problem(let id) = route { Task { await solver(id)?.submit() } } else { studio.runTests() } }
}
extension Settings { var scheme: ColorScheme? { appearance == "dark" ? .dark : appearance == "light" ? .light : nil } }
extension Studio { func stopServers() async { for s in allServers { await s.stop() }; await debugger?.stop() } }

/// Drives the real window for local checks: `--shot file.png --go route --do action`. Off unless asked for.
enum SelfCheck {
    /// A clock that can be moved forward. It exists only when a check asks for it, and its attempts are marked as simulated.
    static let clock: AheadClock? = ProcessInfo.processInfo.arguments.contains("--simulated-clock") ? AheadClock() : nil
    private static var shown = 0.0
    /// Seconds since this process was created.
    static var age: Double { var k = kinfo_proc(), n = MemoryLayout<kinfo_proc>.stride, m = [CTL_KERN, KERN_PROC, KERN_PROC_PID, getpid()]; sysctl(&m, 4, &k, &n, nil, 0); let t = k.kp_proc.p_starttime; return Date().timeIntervalSince1970 - Double(t.tv_sec) - Double(t.tv_usec) / 1e6 }
    static func start() {
        let a = ProcessInfo.processInfo.arguments
        guard let i = a.firstIndex(of: "--script"), i + 1 < a.count, let s = try? String(contentsOfFile: a[i + 1], encoding: .utf8) else { return }
        Task { while window == nil { try? await Task.sleep(for: .milliseconds(5)) }; if a.contains("--behind") { window?.orderBack(nil) }; window?.displayIfNeeded(); shown = age; try? await Task.sleep(for: .milliseconds(700)); for l in s.split(separator: "\n") where !l.hasPrefix("#") { await step(l.split(separator: " ", maxSplits: 1).map(String.init)) } }
    }
    /// Facts a check can compare. They come from the stored record, not from the screen.
    static func fact(_ k: String) -> String {
        let app = AppModel.shared, a = app.attempts, s = app.studio!, r = s.result
        switch k {
        case "output": return r?.stdout.trimmingCharacters(in: .whitespacesAndNewlines).replacing("\n", with: " ") ?? "none"
        case "verdict": return r?.verdict.rawValue ?? "none"
        case "attempts": return "\(a.count)"
        case "passes": return "\(a.count { $0.outcome == .passed })"
        case "independent": return "\(a.count(where: \.independent))"
        case "simulated": return "\(a.count(where: \.simulated))"
        case "tracks": return Set(a.map(\.track)).sorted().joined(separator: " ")
        case "solve skills": return "\(app.skills.values.count { $0.firstIndependent != nil })"
        case "build evidence": return "\(app.evidence.filter { ["Debugging", "Testing", "Reliability", "Systems reasoning"].contains($0.id) }.map(\.count).reduce(0, +))"
        case "minutes counted once": return abs(app.fortnight.minutes - a.map(\.activeSeconds).reduce(0, +) / 60) < 0.001 ? "yes" : "no"
        case "official results": return "\(app.profile.get("official", [ExternalResult]()).count)"
        case "contests": return "\(app.profile.contests().count) \(app.profile.contests().allSatisfy(\.practice) ? "practice" : "official")"
        case "drafts": return "\(app.profile.documents().count)"
        case "schema": return "\(app.profile.db.version) \(app.profile.db.integrity())"
        case "threads": return s.strands.isEmpty ? "none" : s.strands.values.map(\.line).sorted().map(String.init).joined(separator: " ")   // the lines that have a thread on screen
        case "threads meet": return s.strands.allSatisfy { _, k in s.leave(line: k.line).map { abs($0.y - k.from.y) < 1 && k.to.x > k.from.x } ?? false } ? "yes" : "no"
        case "bundle resources": return AppModel.resource("content/index.json")?.path.hasPrefix(Bundle.main.bundleURL.path) == true ? "inside" : "outside"
        case "guard": return SupervisedProcess.guardPath.hasPrefix(Bundle.main.bundleURL.path) ? "inside" : "outside"
        default: return "unknown"
        }
    }
    static func step(_ c: [String]) async {
        let app = AppModel.shared, arg = c.count > 1 ? c[1] : "", s = app.studio!
        let name = c[0]
        switch name {
        case "size": let p = arg.split(separator: "x").compactMap { Double($0) }; if let w = window, p.count == 2 { w.setContentSize(NSSize(width: p[0], height: p[1])); w.center() }
        case "wait": try? await Task.sleep(for: .milliseconds(Int(arg) ?? 300))
        case "sub": let p = arg.split(separator: " ", maxSplits: 1).map(String.init); if p.count == 2 { app.tabs[p[0]] = p[1] }
        case "window": title = arg.isEmpty ? nil : arg
        case "round": let p = arg.split(separator: " ").map(String.init); if let r = ContestProfile.all.first(where: { $0.id == p[0] }) { let i = app.draw(r, from: p.count > 1 ? p[1] : "B01", to: p.count > 2 ? p[2] : "B06"); app.startRound(r, i); print("round \(i.count)") }; fflush(stdout)
        case "problem": if let c = app.contest, let n = Int(arg), c.items.indices.contains(n) { app.event(.open, n); app.open(c.items[n]) }
        case "finish": app.finishRound(); app.route = .arena
        case "solve":   // types a stored answer into the open problem and submits it: "reference", or the number of a wrong one
            if case .problem(let id) = app.route, let v = app.solver(id), let k = try? app.content?.sealed(exercise: id, for: .judging) { s.editor.replaceAll(arg == "reference" ? k.solution : k.wrong[min(Int(arg) ?? 0, k.wrong.count - 1)].code); await v.submit(); print("\(id) \(v.suite.map { "\($0.verdict.rawValue) \($0.passed)/\($0.results.count)" } ?? "none") recorded=\(v.outcome?.outcome.rawValue ?? "none")"); fflush(stdout) }
        case "settings": app.showSettings()
        case "go": if let r = Shell.route(arg) { app.route = r }
        case "open": app.open(arg)
        case "run": await s.execute(.manual)
        case "press": s.run()
        case "predict": s.answer(arg)
        case "submit": if case .problem(let id) = app.route { await app.solver(id)?.submit() }
        case "answer-lab":   // puts a stored patch into the open lab and submits it: "reference", or the number of a wrong one
            if case .lab(let id) = app.route, let m = app.benches[id], let k = try? app.content?.sealed(lab: id, for: .judging) { let f = arg == "reference" ? k.solution : k.wrong[Int(arg) ?? 0].files; try? m.bench?.write(f); if let l = m.lab, arg == "reference" { for q in l.questions { m.st.answers[q.id] = k.answers.first { $0.id == q.id }.flatMap { a in q.options.firstIndex(of: a.answer) } } }; await m.submit(); print("\(id) \(arg): \(m.outcome?.outcome.rawValue ?? "none") \(m.pipeline?.stages.map { "\($0.id)=\($0.state.rawValue)" }.joined(separator: " ") ?? "questions only")"); fflush(stdout) }
        case "type": s.editor.replaceAll(arg.replacingOccurrences(of: "\\n", with: "\n"))
        case "replace": let p = arg.components(separatedBy: " => "); s.editor.replaceAll(s.doc.body.replacingOccurrences(of: p[0], with: p[1]))
        case "until": for _ in 0..<100 where s.busy || s.result?.revision != s.doc.revision { try? await Task.sleep(for: .milliseconds(50)) }
        case "step": s.step = Int(arg) ?? 0
        case "viz":   // viz rust special · viz step 12 · viz lens calls · viz play · viz program
            let v = app.visualizer, p = arg.split(separator: " ").map(String.init)
            switch p.first ?? "" {
            case "step": v.stopPlaying(); v.step = min((v.trace?.steps.count ?? 1) - 1, Int(p[1]) ?? 0)
            case "lens": v.lens = VizLens(rawValue: p[1].capitalized) ?? .values
            case "play": v.play()
            case "stop": v.stopPlaying()
            case "program": app.route = .playground; app.visualize()
            case "edit": v.editor.replaceAll(String(arg.dropFirst(5)).replacingOccurrences(of: "\\n", with: "\n"))
            case "wait": break
            case "verify":   // jumps about at random and compares what is readable on screen with the recorded moment
                var late = 0, wrong = 0; let n = v.trace?.steps.count ?? 1; var seed = 7
                for k in 0..<(Int(p.count > 1 ? p[1] : "") ?? 20) {
                    seed = (seed * 1103515245 + 12345) & 0x7fffffff; v.stopPlaying(); let from = v.step; v.step = k % 3 == 0 ? min(n - 1, v.step + 1) : seed % n
                    func right() -> Bool {
                        let all = Access.all().map { e in Access.name(e) + "|" + Access.value(e) }, o = v.scene.output.trimmingCharacters(in: .newlines), want = v.scene.tiles.map { "\($0.names.joined(separator: " and ")), \($0.value.type)|\($0.value.text)" }
                        return all.contains { $0.hasPrefix("Printed so far: \(o.isEmpty ? "nothing" : o)") } && want.allSatisfy { w in all.contains { $0.hasPrefix(w) } }
                    }
                    try? await Task.sleep(for: .milliseconds(120)); if right() { continue }; late += 1
                    try? await Task.sleep(for: .milliseconds(900)); if !right() { wrong += 1; print("   stale at step \(v.step), was \(from)", Access.all().map { Access.name($0) + "|" + Access.value($0) }.filter { $0.contains("Printed") || $0.contains(", int") || $0.contains(", list") }, "want", v.scene.tiles.map { "\($0.names) \($0.value.text)" }, v.scene.output.debugDescription) }
                }
                print("\(wrong == 0 ? "ok  " : "FAIL") screen follows the recording: \(late) late, \(wrong) stale; still \(Still.on), window visible \(window?.occlusionState.contains(.visible) == true)")
            case "flush": NSApp.windows.forEach { $0.contentView?.needsLayout = true; $0.contentView?.layoutSubtreeIfNeeded(); $0.displayIfNeeded() }; CATransaction.flush()
            case "where": let e = v.editor; print("doc \(e.view.frame) clip \(e.scroll.contentView.bounds) flipped \(e.scroll.contentView.isFlipped) scroll \(e.scroll.frame) insets \(e.scroll.contentInsets) beam \(v.beam) scene line \(v.scene.line) tiles \(v.scene.tiles.map(\.id)) output \(v.scene.output.debugDescription) origin \(e.view.textContainerOrigin)")
            default: app.route = .visualizer; v.open(p[0], p.count > 1 ? p[1] : nil)
            }
            for _ in 0..<200 where v.busy { try? await Task.sleep(for: .milliseconds(50)) }
            print("viz \(v.language) \(v.title): step \(v.step + 1) of \(v.trace?.steps.count ?? 0), \(v.trace?.provenance.label ?? v.problem?.title ?? "none"). \(v.trace?.narration(at: v.step) ?? "")"); fflush(stdout)
        case "tab": s.tab = LensTab(rawValue: arg) ?? .output
        case "lang": s.switchLanguage(arg)
        case "new": s.activate(s.new(arg))
        case "palette": app.palette.toggle()
        case "sidebar": app.sidebar.toggle()
        case "threads": app.settings.thread = arg != "off"
        case "uiscale": app.settings.uiScale = Double(arg) ?? 1.0
        case "detach": app.detach(arg.isEmpty ? s.doc.id : arg)
        case "appearance": app.settings.appearance = arg
        case "welcomed": app.profile.set("welcomed", true)
        case "print": print("output=\(s.result?.stdout.trimmingCharacters(in: .newlines) ?? "nil") verdict=\(s.result?.verdict.rawValue ?? "nil") current=\(s.current) steps=\(s.trace?.steps.count ?? 0) step=\(s.step) route=\(app.route)"); fflush(stdout)
        case "narrate": print(s.trace?.narration(at: s.step) ?? "none"); fflush(stdout)
        case "days": if let k = clock { k.advance(days: Double(arg) ?? 1); app.refresh() } else { print("FAIL no simulated clock") }
        case "measure":
            if arg == "open" {   // from process start to an editor that accepts text
                let t = ContinuousClock.now; app.route = .playground; while s.editor.view.window == nil || window?.makeFirstResponder(s.editor.view) != true { try? await Task.sleep(for: .milliseconds(4)) }
                s.editor.view.insertText(" ", replacementRange: NSRange(location: 0, length: 0)); window?.displayIfNeeded(); let d = t.duration(to: .now)
                print(String(format: "measure window %.3f s, editable %.3f s", shown, shown + Double(d.components.seconds) + Double(d.components.attoseconds) / 1e18))
            } else if arg.hasPrefix("typing"), let n = Int(arg.split(separator: " ").last ?? "") {   // edit to drawn, on a file of n lines
                s.editor.replaceAll((0..<n).map { "value_\($0) = sum(range(\($0))) + len('row \($0)')  # line \($0)" }.joined(separator: "\n")); s.doc.live = false; try? await Task.sleep(for: .milliseconds(1200))
                let v = s.editor.view; v.setSelectedRange(NSRange(location: (v.string as NSString).length / 2, length: 0)); v.scrollRangeToVisible(v.selectedRange()); var d: [Double] = []
                for c in String(repeating: "total = value_12 + 7\n", count: 12) {
                    let t = CACurrentMediaTime(); v.insertText(String(c), replacementRange: v.selectedRange()); window?.displayIfNeeded(); CATransaction.flush(); d.append((CACurrentMediaTime() - t) * 1000); try? await Task.sleep(for: .milliseconds(25))
                }
                d.sort(); print(String(format: "measure typing lines=%d keys=%d p50 %.2f ms p95 %.2f ms max %.2f ms", n, d.count, d[d.count / 2], d[d.count * 95 / 100], d.last!))
            } else if arg.hasPrefix("viz"), let n = Double(arg.split(separator: " ").last ?? "") {   // cost of a step, then of playing
                let z = app.visualizer; var d: [Double] = []; for k in 0..<min(300, z.trace?.steps.count ?? 0) { let t = CACurrentMediaTime(); z.step = k; window?.layoutIfNeeded(); CATransaction.flush(); d.append((CACurrentMediaTime() - t) * 1000); if k % 20 == 0 { try? await Task.sleep(for: .milliseconds(5)) } }
                d.sort(); let c = Metrics.cpu, t = CACurrentMediaTime(); z.step = 0; z.play(); try? await Task.sleep(for: .seconds(n)); z.stopPlaying()
                print(String(format: "measure visualizer steps=%d p50 %.1f ms p95 %.1f ms max %.1f ms, playing %.0f%% of one core, visible %@", d.count, d[d.count / 2], d[d.count * 95 / 100], d.last!, (Metrics.cpu - c) / (CACurrentMediaTime() - t) * 100, String(Still.on ? "no" : "yes")))
            } else if arg.hasPrefix("idle"), let n = Double(arg.split(separator: " ").last ?? "") {
                let c = Metrics.cpu, t = CACurrentMediaTime(); try? await Task.sleep(for: .seconds(n)); print(String(format: "measure idle %.2f%% of one core over %.0f s, footprint %.1f MiB", (Metrics.cpu - c) / (CACurrentMediaTime() - t) * 100, n, Double(footprint()) / 1048576))
            }
            fflush(stdout)
        case "metrics": print(Metrics.line()); fflush(stdout)
        case "shot": shot(arg)
        case "tap":   // presses a control by the name VoiceOver would read, as an assistive tool does
            let hit = await Access.find(arg); print(hit.map { Access.press($0) ? "tapped \(arg)" : "\(arg) cannot be pressed" } ?? "no control named \(arg)"); fflush(stdout); try? await Task.sleep(for: .milliseconds(450))
        case "audit": print(Access.audit(arg)); fflush(stdout)
        case "expect", "refuse":   // text that must, or must not, be readable on screen
            var seen = false; for _ in 0..<(name == "expect" ? 60 : 1) { seen = Access.reads(arg); if seen { break }; try? await Task.sleep(for: .milliseconds(100)) }
            print("\(seen == (name == "expect") ? "ok  " : "FAIL") \(name) \(arg)"); fflush(stdout)
        case "fill": let p = arg.components(separatedBy: " => "); _ = await Access.find(p[0]); print(Access.fill(p[1], into: p[0]) ? "filled \(p[0])" : "FAIL no field \(p[0])"); fflush(stdout); try? await Task.sleep(for: .milliseconds(250))
        case "mode": if let m = StudyMode(rawValue: arg) { app.setMode(m) }
        case "undo": s.editor.undo.undo()
        case "check":   // compares a fact about the learner or the last run
            let p = arg.components(separatedBy: " == "), v = fact(p[0]); print("\(v == p.last! ? "ok  " : "FAIL") \(p[0]) is \(v)\(v == p.last! ? "" : ", expected \(p.last!)")"); fflush(stdout)
        case "names": print(Access.all().compactMap { e in Access.name(e).isEmpty ? nil : "\(Access.role(e)): \(Access.name(e).prefix(90))" }.joined(separator: "\n")); fflush(stdout)
        case "windows": for w in NSApp.windows { print(w.windowNumber, type(of: w), w.title, w.frame, w.isVisible, w.level.rawValue, w.occlusionState.contains(.visible)) }; fflush(stdout)
        case "quit": NSApp.perform(#selector(NSApplication.terminate(_:)), with: nil, afterDelay: 0)   // from the run loop, so the quit path is the same as the menu
        default: print("unknown step \(c)")
        }
    }
    static var title: String?
    static var window: NSWindow? { NSApp.windows.filter { $0.isVisible && $0.level == .normal && (title == nil || $0.title.contains(title!)) }.max { $0.frame.width * $0.frame.height < $1.frame.width * $1.frame.height } }
    /// A picture of this app's own window. The window server includes Metal and glass; with the screen off,
    /// the views draw themselves instead, which leaves those two out.
    static func shot(_ path: String) {
        guard let w = window, let v = w.contentView else { print("no window"); return }
        typealias F = @convention(c) (CGRect, UInt32, UInt32, UInt32) -> Unmanaged<CGImage>?
        if w.occlusionState.contains(.visible), let h = dlopen(nil, RTLD_NOW), let p = dlsym(h, "CGWindowListCreateImage"), let i = unsafeBitCast(p, to: F.self)(.null, 8, UInt32(w.windowNumber), 1)?.takeRetainedValue(), i.width >= Int(w.frame.width) {
            try? NSBitmapImageRep(cgImage: i).representation(using: .png, properties: [:])?.write(to: URL(filePath: path)); print("shot \(path) \(i.width)x\(i.height)")
        } else if let r = v.bitmapImageRepForCachingDisplay(in: v.bounds) {
            v.layoutSubtreeIfNeeded(); v.cacheDisplay(in: v.bounds, to: r)
            func metal(_ x: NSView) -> [any Snapshotting] { ((x as? any Snapshotting).map { [$0] } ?? []) + x.subviews.flatMap(metal) }
            if let c = NSGraphicsContext(bitmapImageRep: r) { for m in metal(v) { if let i = m.snapshot(scale: w.backingScaleFactor) { var q = m.convert(m.bounds, to: v); if v.isFlipped { q.origin.y = v.bounds.height - q.maxY }; c.cgContext.setBlendMode(v.effectiveAppearance.bestMatch(from: [.aqua, .darkAqua]) == .darkAqua ? .plusLighter : .normal); c.cgContext.draw(i, in: q) } }; c.flushGraphics() }
            try? r.representation(using: .png, properties: [:])?.write(to: URL(filePath: path)); print("offscreen \(path) \(r.pixelsWide)x\(r.pixelsHigh)")
        }
        fflush(stdout)
    }
}
/// Memory the system charges to the app, in bytes.
func footprint() -> Int { var i = task_vm_info_data_t(), n = mach_msg_type_number_t(MemoryLayout<task_vm_info_data_t>.size / 4); _ = withUnsafeMutablePointer(to: &i) { $0.withMemoryRebound(to: integer_t.self, capacity: Int(n)) { task_info(mach_task_self_, task_flavor_t(TASK_VM_INFO), $0, &n) } }; return Int(i.phys_footprint) }
enum Metrics {
    static var cpu: Double { var u = rusage(); getrusage(RUSAGE_SELF, &u); return Double(u.ru_utime.tv_sec + u.ru_stime.tv_sec) + Double(u.ru_utime.tv_usec + u.ru_stime.tv_usec) / 1e6 }
    static func line() -> String {
        var i = task_vm_info_data_t(), n = mach_msg_type_number_t(MemoryLayout<task_vm_info_data_t>.size / 4)
        _ = withUnsafeMutablePointer(to: &i) { $0.withMemoryRebound(to: integer_t.self, capacity: Int(n)) { task_info(mach_task_self_, task_flavor_t(TASK_VM_INFO), $0, &n) } }
        var u = rusage(); getrusage(RUSAGE_SELF, &u)
        let cpu = Double(u.ru_utime.tv_sec + u.ru_stime.tv_sec) + Double(u.ru_utime.tv_usec + u.ru_stime.tv_usec) / 1e6
        return String(format: "footprint=%.1fMiB cpu=%.3fs uptime=%.2f", Double(i.phys_footprint) / 1048576, cpu, ProcessInfo.processInfo.systemUptime)
    }
}

/// The accessibility tree of the app's own windows, used by the scripted checks.
enum Access {
    /// SwiftUI builds the tree only when an assistive tool is present, so the app announces one to itself.
    static func wake() { let k = NSAccessibility.Attribute(rawValue: "AXEnhancedUserInterface"), sel = NSSelectorFromString("accessibilitySetValue:forAttribute:"); if NSApp.responds(to: sel) { NSApp.perform(sel, with: NSNumber(value: true), with: k.rawValue) } }
    /// SwiftUI's nodes answer the accessibility messages without declaring the protocol, so they are asked by name.
    private static func ask(_ e: AnyObject, _ m: String) -> Any? { let q = NSSelectorFromString(m); guard e.responds(to: q) else { return nil }; return e.perform(q)?.takeUnretainedValue() }
    static func kids(_ e: AnyObject) -> [AnyObject] {
        let c = (ask(e, "accessibilityChildren") as? [Any])?.map { $0 as AnyObject } ?? []
        if let w = e as? NSWindow { return c + [w.contentView].compactMap { $0 as AnyObject? } }
        return c.isEmpty ? ((e as? NSView)?.subviews ?? []) : c
    }
    static func role(_ e: AnyObject) -> String { ((ask(e, "accessibilityRole") as? String) ?? "none").replacing("AX", with: "") }
    static func name(_ e: AnyObject) -> String {
        for m in ["accessibilityLabel", "accessibilityTitle", "accessibilityValue", "accessibilityPlaceholderValue", "accessibilityHelp"] { if let s = ask(e, m) as? String, !s.isEmpty { return s } }
        return ask(e, "accessibilityTitleUIElement").map { name($0 as AnyObject) } ?? ""
    }
    static func value(_ e: AnyObject) -> String {
        for m in ["accessibilityValue", "accessibilityValueDescription"] { if let x = ask(e, m) { if let s = x as? String { return s }; if let s = x as? NSAttributedString { return s.string } } }
        let q = NSSelectorFromString("accessibilityAttributeValue:"); guard e.responds(to: q), let x = e.perform(q, with: "AXValueDescription")?.takeUnretainedValue() ?? e.perform(q, with: "AXValue")?.takeUnretainedValue() else { return "" }; return (x as? String) ?? (x as? NSAttributedString)?.string ?? "\(type(of: x))"
    }
    static func frame(_ e: AnyObject) -> CGRect { (e as? NSObject).flatMap { $0.responds(to: NSSelectorFromString("accessibilityFrame")) ? $0.value(forKey: "accessibilityFrame") as? NSRect : nil } ?? .zero }
    static func all() -> [AnyObject] {
        wake(); var out: [AnyObject] = [], queue: [AnyObject] = NSApp.windows.filter { $0.isVisible }.flatMap { w in ([w] + (w.sheets as [NSWindow])).map { $0 as AnyObject } }, seen: Set<ObjectIdentifier> = []
        while !queue.isEmpty, out.count < 6000 { let e = queue.removeFirst(); guard seen.insert(ObjectIdentifier(e)).inserted else { continue }; out.append(e); queue += kids(e) }
        return out
    }
    static let controls: Set<String> = ["Button", "CheckBox", "RadioButton", "PopUpButton", "MenuButton", "TextField", "TextArea", "Slider", "Incrementor", "Link", "DisclosureTriangle", "ComboBox", "Switch"]
    static func find(_ n: String) async -> AnyObject? { for _ in 0..<20 { if let e = all().first(where: { controls.contains(role($0)) && name($0) == n }) ?? all().first(where: { controls.contains(role($0)) && name($0).hasPrefix(n) }) { return e }; try? await Task.sleep(for: .milliseconds(100)) }; return nil }
    static func reads(_ t: String) -> Bool { all().contains { e in ["accessibilityLabel", "accessibilityTitle", "accessibilityValue"].contains { (ask(e, $0) as? String)?.localizedCaseInsensitiveContains(t) ?? false } } }
    /// Finds the drawn text field by its placeholder, focuses it, then types through the field editor as the keyboard does.
    static func fill(_ t: String, into hint: String) -> Bool {
        func look(_ v: NSView) -> NSTextField? { if let f = v as? NSTextField, f.isEditable, f.placeholderString == hint || f.placeholderAttributedString?.string == hint || f.accessibilityLabel() == hint { return f }; return v.subviews.lazy.compactMap(look).first }
        for w in NSApp.windows { guard let f = w.contentView.flatMap(look), w.makeFirstResponder(f), let v = f.currentEditor() as? NSTextView else { continue }; v.selectAll(nil); v.insertText(t, replacementRange: v.selectedRange()); return v.string == t }
        return false
    }
    static func press(_ e: AnyObject) -> Bool { let q = NSSelectorFromString("accessibilityPerformPress"); guard let o = e as? NSObject, o.responds(to: q) else { return false }; typealias Press = @convention(c) (AnyObject, Selector) -> Bool; return unsafeBitCast(o.method(for: q), to: Press.self)(o, q) }
    /// Controls without a name, too small to hit, or cut off by the window.
    static func audit(_ place: String) -> String {
        let c = all().filter { controls.contains(role($0)) }; let bare = c.filter { e in name(e).isEmpty && !String(describing: type(of: e)).contains("Stepper") && !(e is NSScroller) && !(String(describing: type(of: e)).contains("Theme") || String(describing: type(of: e)).contains("Scroller")) }
        return "audit \(place): \(c.count) controls, \(bare.count) without a name" + bare.prefix(8).map { e in "\n    \(role(e)) at \(frame(e))" }.joined()
    }
}
