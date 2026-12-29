import AppKit
import MasteryCore
import SwiftUI

enum VizLens: String, CaseIterable { case values = "Values", path = "Path", calls = "Calls" }

/// One program being watched: its code, its recording, and the moment on screen.
@Observable final class Visualizer: TracePlayer {
    struct Saved: Codable { var language = "python", key = "count", source: String?, stdin = "", title: String? }
    @ObservationIgnored unowned let app: AppModel
    let editor: EditorController
    var language = "python"
    var key: String?
    var title = ""
    var stdin = ""
    var trace: Trace?
    @ObservationIgnored private(set) var story: TraceStory?
    var scene = TraceStory.Scene()
    var busy = false
    var stale = false
    /// Why there is nothing to watch, in plain words.
    var problem: (title: String, detail: String, way: (String, () -> Void)?)?
    var playing = false
    var speed = 1.5
    var lens = VizLens.values
    var step = 0 { didSet { if step != oldValue { show(from: oldValue) } } }
    /// Where the running line is drawn, inside the editor.
    var beam = CGRect.zero
    /// Changes whenever light should travel.
    var flight = 0
    @ObservationIgnored private var player: Task<Void, Never>?
    @ObservationIgnored private var job: Task<Void, Never>?
    @ObservationIgnored private var soon: Task<Void, Never>?
    @ObservationIgnored private var watcher: Any?
    @ObservationIgnored private var trusted = true

    init(_ app: AppModel) {
        self.app = app; let s = app.profile.get("visualizer", Saved())
        editor = EditorController(text: "", language: s.language, style: app.settings.editor); editor.view.completionEnabled = false; editor.view.setAccessibilityLabel("Program to watch")
        editor.onChange = { [weak self] _ in self?.edited() }
        watcher = NotificationCenter.default.addObserver(forName: NSView.boundsDidChangeNotification, object: editor.scroll.contentView, queue: .main) { [weak self] _ in MainActor.assumeIsolated { self?.aim() } }
        if let src = s.source { put(src, s.language, s.title ?? "My program", s.stdin) } else { open(s.language, s.key) }
    }
    var name: String { LanguageRegistry.shared.adapter(language)?.name ?? language }
    var examples: [VisualExample] { VisualExample.list(language) }
    var support: TraceEngine.Support { TraceEngine.support(language) }
    var deep: Bool { (story?.calls.count ?? 0) > 1 }
    var moving: Double { min(0.7, 0.85 / speed) }

    // MARK: Choosing
    func open(_ lang: String, _ k: String? = nil) {
        guard let e = VisualExample.list(lang).first(where: { $0.key == k }) ?? VisualExample.list(lang).first else { return }
        key = e.key; trusted = true; load(e.source, lang, e.title, ""); record(andPlay: true)
    }
    /// A copy of a program from somewhere else. The original stays as it is.
    func put(_ src: String, _ lang: String, _ t: String, _ input: String, trusted ok: Bool = true) { key = nil; trusted = ok; load(src, lang, t, input); record(andPlay: true) }
    private func load(_ src: String, _ lang: String, _ t: String, _ input: String) {
        stopPlaying(); soon?.cancel(); language = lang; title = t; stdin = input; editor.setLanguage(lang); editor.replaceAll(src, undoable: false); soon?.cancel(); clear(); keep()
    }
    private func clear() { trace = nil; story = nil; scene = .init(); step = 0; stale = false; problem = nil; editor.view.heat = [:]; editor.view.marks = [:]; beam = .zero }
    private func keep() { let own = key == nil || examples.first { $0.key == key }?.source != editor.text; app.profile.set("visualizer", Saved(language: language, key: key ?? "count", source: own ? editor.text : nil, stdin: stdin, title: own ? title : nil)) }
    func settingsChanged() { editor.style = app.settings.editor; aim() }

    private func edited() {
        guard trace != nil || problem != nil || busy else { return }
        stopPlaying(); stale = true; beam = .zero; editor.view.heat = [:]; editor.view.marks = [:]; soon?.cancel()
        // Languages that need no building answer on their own. The others wait for the button.
        guard app.settings.liveDefault, support == .structure || support == .recorded && LanguageRegistry.shared.adapter(language)?.isExecutable == true && !["c", "cpp", "objc", "rust", "swift", "go", "java"].contains(language) else { keep(); return }
        soon = Task { try? await Task.sleep(for: .milliseconds(900)); if !Task.isCancelled, !editor.view.hasMarkedText() { record() } }
    }
    func setInput(_ s: String) { stdin = s; edited() }

    // MARK: Recording
    func record(andPlay: Bool = false) {
        job?.cancel(); soon?.cancel(); stopPlaying(); keep(); editor.view.marks = [:]
        let src = editor.text, lang = language, input = stdin, ok = trusted, at = step, had = trace != nil
        if support == .example {
            guard let e = examples.first(where: { $0.key == key }), e.source == src, let t = e.illustration() else { clear(); problem = ("\(name) cannot be recorded here", "The \(name) examples are drawn by hand and play as they are. A changed program cannot be recorded on this Mac yet, so there is nothing true to show. Pick an example to go on.", ("Show the example", { [weak self] in self.map { $0.open($0.language, $0.key) } })); return }
            use(t, andPlay ? 0 : at, andPlay); return
        }
        busy = true
        job = Task { [weak self] in
            let t = await TraceEngine.record(RunRequest(session: "visualizer", document: "visualizer", language: lang, source: src, stdin: input.isEmpty ? .none : .text(input), trusted: ok), maxEvents: 3000)
            guard !Task.isCancelled, let me = self else { return }; me.busy = false
            guard let t else { me.clear(); me.problem = ok ? ("\(me.name) is not on this Mac", "Its compiler or runtime was not found, so the program cannot run. Languages shows what to add.", ("See languages", { [weak self] in self?.app.route = .languages })) : ("This program has not been trusted yet", "Run it once in the Playground and say yes there. Then it can be recorded.", ("Go to the Playground", { [weak self] in self?.app.route = .playground })); return }
            if t.steps.isEmpty {
                let d = t.result.diagnostics.first { $0.severity == .error } ?? t.result.diagnostics.first; me.clear()
                me.editor.view.marks = Dictionary(t.result.diagnostics.map { ($0.line, $0.severity) }, uniquingKeysWith: { a, _ in a })
                let said = d.map { "Line \($0.line): \($0.message)" } ?? (t.result.note.isEmpty ? String(t.result.stderr.prefix(300)) : t.result.note)
                // The program worked and only the recording is empty, so the way out is to record it again.
                if t.result.verdict == .passed { me.problem = ("No steps were recorded", said, ("Try again", { [weak self] in self?.record(andPlay: true) })) }
                else { me.problem = (t.result.verdict == .compileError ? "It does not build yet" : "Nothing ran", said, nil) }
                return
            }
            me.use(t, andPlay || !had ? 0 : at, andPlay)
        }
    }
    func cancel() { job?.cancel(); busy = false }
    private func use(_ t: Trace, _ at: Int, _ go: Bool) {
        story = TraceStory(t, language: language); trace = t; stale = false; problem = nil; if !deep, lens == .calls { lens = .values }
        let k = min(at, t.steps.count - 1); if step == k { show(from: k) } else { step = k }
        if go, !Still.on { play() }
    }

    // MARK: Moments
    private func show(from old: Int) {
        guard let story, let t = trace, t.steps.indices.contains(step) else { return }
        let one = abs(step - old) == 1 || old == step, seen = !Still.on
        let next = story.scene(at: step), put = { [self] in scene = next; reveal(); aim() }
        withAnimation(!seen ? nil : one ? .spring(response: moving, dampingFraction: 0.82) : .quick, put)
        editor.view.heat = story.heat(upTo: step)
        if step == old + 1 || step == old, seen { flight += 1 }
        if NSWorkspace.shared.isVoiceOverEnabled, !playing { AccessibilityNotification.Announcement(spoken(t.narration(at: step))).post() }
    }
    private func reveal() {
        guard let r = editor.view.lineRect(scene.line) else { return }; let c = editor.scroll.contentView, v = c.bounds
        if r.minY < v.minY + 20 || r.maxY > v.maxY - 40 { let y = max(0, min(editor.view.frame.height - v.height, r.midY - v.height / 2)); c.scroll(to: NSPoint(x: 0, y: y)); editor.scroll.reflectScrolledClipView(c) }
    }
    func aim() { guard trace != nil, !stale, let r = editor.view.lineRect(scene.line) else { if beam != .zero { beam = .zero }; return }; let b = r.offsetBy(dx: 0, dy: -editor.scroll.contentView.bounds.minY); if b != beam { beam = b } }
    func play() {
        if playing { stopPlaying(); return }; guard let n = trace?.steps.count, n > 1 else { return }
        if step >= n - 1 { step = 0 }; playing = true
        player = Task { while !Task.isCancelled, let t = trace, step < t.steps.count - 1 { try? await Task.sleep(for: .seconds(1 / speed)); if Task.isCancelled { return }; step += 1 }; if !Task.isCancelled { playing = false } }
    }
    func stopPlaying() { player?.cancel(); player = nil; if playing { playing = false } }
    func move(_ d: Int) { guard let n = trace?.steps.count else { return }; stopPlaying(); step = min(n - 1, max(0, step + d)) }
    /// The next time this line, value or call changes: what a finger on a tile asks for.
    func jump(to s: Int) { stopPlaying(); step = s }
    func nextChange(of id: String, back: Bool = false) {
        guard let story, let n = trace?.steps.count else { return }
        let r: [Int] = back ? Array((0..<step).reversed()) : Array((step + 1)..<max(step + 1, n)); if let k = r.first(where: { story.scene(at: $0).tiles.contains { $0.id == id && $0.changed } }) { jump(to: k) }
    }
}
func spoken(_ s: String) -> String { s.replacing("`", with: "") }

extension AppModel {
    /// Watch the program that is open in the Playground.
    func visualize() { let d = studio.doc; if route.root == .playground || route.root == .problems { studio.stopPlaying(); visualizer.put(d.body, d.language, d.title, d.stdin, trusted: d.trusted) }; route = .visualizer }
}
