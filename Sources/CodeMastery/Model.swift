import AppKit
import MasteryCore
import SwiftUI

enum Route: Hashable {
    case today, playground, visualizer, learn, lesson(String), problems, problem(String), visual, projects, lab(String), project(String), notebook, mistakes, review, progress, arena, design, reference, languages
    var root: Route { switch self { case .lesson: .learn; case .problem: .problems; case .lab, .project: .projects; default: self } }
}

/// Preferences that persist with the learner.
struct Settings: Codable, Equatable {
    var appearance = "dark", fontSize = 14.0, uiScale = 1.0, spacing = 5.0, font = "", wrap = true, whitespace = false, guides = true, tabWidth = 4, spaces = true, pairs = true, completion = true
    var predict = true, inlineValues = true, autoTrace = true, liveDefault = true, pauseOnBattery = false, minutes = 30, emphasis = "balanced", inspectorRight = true, split = 0.58
    var mode = StudyMode.learn, scheduler = SchedulerSettings(), simple = false, lowPower = false
    /// Results tied to their lines, a sidebar that folds away while you work, and louder code colors.
    var thread = true, spine = true, vivid = false
    init() {}
    init(from d: Decoder) throws {   // tolerate older saved settings
        self.init(); let c = try d.container(keyedBy: CodingKeys.self)
        func g<T: Decodable>(_ k: CodingKeys, _ v: inout T) { if let x = try? c.decodeIfPresent(T.self, forKey: k) { v = x } }
        g(.appearance, &appearance); g(.fontSize, &fontSize); g(.uiScale, &uiScale); g(.spacing, &spacing); g(.font, &font); g(.wrap, &wrap); g(.whitespace, &whitespace); g(.guides, &guides); g(.tabWidth, &tabWidth); g(.spaces, &spaces); g(.pairs, &pairs); g(.completion, &completion)
        g(.predict, &predict); g(.inlineValues, &inlineValues); g(.autoTrace, &autoTrace); g(.liveDefault, &liveDefault); g(.pauseOnBattery, &pauseOnBattery); g(.minutes, &minutes); g(.emphasis, &emphasis); g(.inspectorRight, &inspectorRight); g(.split, &split)
        g(.mode, &mode); g(.scheduler, &scheduler); g(.simple, &simple); g(.lowPower, &lowPower)
        g(.thread, &thread); g(.spine, &spine); g(.vivid, &vivid)
    }
    var editor: EditorStyle { EditorStyle(size: fontSize, spacing: spacing, font: font, wrap: wrap, whitespace: whitespace, guides: guides, tabWidth: tabWidth, spaces: spaces, pairs: pairs, vivid: vivid) }
}

@Observable final class AppModel {
    var route = Route.playground { didSet { if route != oldValue { profile.set("route", String(describing: route.root)) } } }
    var settings: Settings { didSet { profile.set("settings", settings); applyAppearance(); studio?.settingsChanged(); if route == .visualizer { visualizer.settingsChanged() } } }
    var palette = false
    @ObservationIgnored lazy var visualizer = Visualizer(self)
    var shortcuts = false
    var sidebar = true
    /// Below this width the sidebar steps aside before any working panel gets smaller.
    var narrow = false { didSet { if narrow != oldValue { if narrow { wide = sidebar; sidebar = false } else if wide { sidebar = true } } } }
    @ObservationIgnored private var wide = true
    /// Room for the window buttons and the sidebar button when no sidebar covers them.
    func lead(_ x: CGFloat) -> CGFloat { sidebar && !focus ? (slim ? max(x, 46) : x) : 122 }
    /// Where the work needs the room, the sidebar folds to a thin spine and opens again under the pointer.
    var slim: Bool { guard settings.spine, sidebar, !focus else { return false }; switch route { case .playground, .visualizer, .problem, .lab, .lesson: return true; default: return false } }
    var focus = false
    var toast: String?
    @ObservationIgnored var showSettings: () -> Void = {}
    @ObservationIgnored var openDocWindow: (String) -> Void = { _ in }
    var detachedIDs: Set<String> = []
    func detach(_ id: String) {
        guard studio.docs.contains(where: { $0.id == id }) else { return }
        detachedIDs.insert(id); profile.set("detached", Array(detachedIDs).sorted())
        openDocWindow(id)
    }
    func reattach(_ id: String) {
        detachedIDs.remove(id); profile.set("detached", Array(detachedIDs).sorted())
        studio.activate(id); route = .playground
    }
    var paletteScope = PaletteScope.all
    var greeting = false
    var tourStep: Int?
    func welcomed() { if greeting { withAnimation(.settle) { greeting = false }; profile.set("welcomed", true) } }
    func startTour(from step: Int = 1) {
        palette = false; shortcuts = false; greeting = false; focus = false
        if !narrow { sidebar = true }
        withAnimation(.settle) { tourStep = max(0, min(Walkthrough.steps.count - 1, step)) }
        applyTourStep()
        NSApp.windows.first { $0.isVisible && $0.level == .normal && $0.title == "Vajra" }?.makeKeyAndOrderFront(nil)
    }
    func moveTour(_ delta: Int) {
        guard let s = tourStep else { return }
        let next = s + delta
        if next >= Walkthrough.steps.count { finishTour(); return }
        withAnimation(.settle) { tourStep = max(0, next) }
        applyTourStep()
    }
    func finishTour() {
        withAnimation(.settle) { tourStep = nil; greeting = false; route = .playground }
        profile.set("welcomed", true)
    }
    private func applyTourStep() {
        guard let s = tourStep else { return }
        switch s {
        case 0: route = .playground
        case 1:
            route = .playground
            if studio.result == nil && !studio.busy && studio.doc.language == "python" {
                studio.awaitingPrediction = false
                Task { await studio.execute(.manual) }
            }
        case 2:
            route = .visualizer
            if visualizer.trace == nil && !visualizer.busy { visualizer.open("python", "sort") }
        case 3: route = .today
        case 4: route = .languages
        default: break
        }
    }
    var keysChanged = 0
    var noteID: String?
    @ObservationIgnored private var solvers: [String: Solver] = [:]
    func solver(_ id: String) -> Solver? { if let s = solvers[id] { return s }; guard let e = content?.exercise(id) else { return nil }; let s = Solver(app: self, e: e); solvers[id] = s; return s }
    func resetSolver(_ id: String) { solvers[id] = nil }
    private(set) var profile: Profile
    let content: ContentStore?
    private(set) var skills: [String: SkillState] = [:]
    private(set) var attempts: [Attempt] = []
    private(set) var exposures: [Profile.Exposure] = []
    @ObservationIgnored var studio: Studio!
    let session = UUID().uuidString
    let workspace: URL
    var contest: Contest? { didSet { syncRestriction(); if let c = contest { profile.save(c) } } }
    @ObservationIgnored private var activeStart: Date?
    private(set) var focusedSeconds = 0.0
    @ObservationIgnored var bankedFocus = 0.0
    @ObservationIgnored private var lastBeat = Date.distantPast
    @ObservationIgnored private(set) var extras = Extras()
    var now: Date { profile.clock.now() }
    var zone: String { TimeZone.current.identifier }

    init() {
        let args = ProcessInfo.processInfo.arguments
        if let i = args.firstIndex(of: "--profile-root"), i + 1 < args.count { Paths.overrideRoot = URL(filePath: args[i + 1]) }
        signal(SIGPIPE, SIG_IGN)
        TraceEngine.scriptURL = Self.resource("python/tracer.py")
        TraceEngine.toolsURL = Self.resource("tracers")
        Runner.sweepRunFolders()
        let name = UserDefaults.standard.string(forKey: "profile") ?? Profile.names().first ?? NSFullUserName().split(separator: " ").first.map(String.init) ?? "Learner"
        // A damaged or newer database must never block the app: fall back to a clearly named recovery profile.
        let (opened, recovered) = (try? Profile(name: name, clock: SelfCheck.clock ?? SystemClock())).map { ($0, false) } ?? (try! Profile(name: "Recovery \(Int(Date().timeIntervalSince1970))"), true)
        profile = opened
        settings = opened.get("settings", Settings())
        content = Self.resource("content").flatMap { try? ContentStore(root: $0) }
        extras = Self.resource("content").map { Extras.load($0).0 } ?? Extras()
        workspace = Self.findWorkspace()
        applyAppearance()
        studio = Studio(app: self)
        loadTools()
        refresh()
        contest = profile.contests().last { !$0.finished }
        syncRestriction()
        restoreRound()
        greeting = !profile.get("welcomed", false)
        detachedIDs = Set(profile.get("detached", [String]()).filter { id in studio.docs.contains { $0.id == id } })
        if greeting { route = .playground } else { route = ["today": .today, "learn": .learn, "problems": .problems, "visual": .visual, "projects": .projects, "notebook": .notebook, "mistakes": .mistakes, "review": .review, "progress": .progress, "arena": .arena, "design": .design][profile.get("route", "playground")] ?? .playground }
        if recovered { toast = "Your profile could not be opened, so a recovery profile is in use. Nothing was deleted." }
    }
    static func resource(_ p: String) -> URL? {
        let here = Bundle.main.resourceURL?.appending(path: p)
        if let here, FileManager.default.fileExists(atPath: here.path) { return here }
        #if DEBUG
        let dev = URL(filePath: #filePath).deletingLastPathComponent().deletingLastPathComponent().deletingLastPathComponent().appending(path: "Resources/\(p)")
        return FileManager.default.fileExists(atPath: dev.path) ? dev : nil
        #else
        return nil   // a shipped copy uses only what is inside it
        #endif
    }
    /// The workspace sits beside the app. A copy moved elsewhere falls back to Application Support.
    static func findWorkspace() -> URL {
        if Paths.overrideRoot != nil { return Paths.ensure(Paths.support.appending(path: "Workspace")) }
        if let s = UserDefaults.standard.string(forKey: "workspace"), FileManager.default.isWritableFile(atPath: s) { return URL(filePath: s) }
        let beside = Bundle.main.bundleURL.deletingLastPathComponent()
        if Bundle.main.bundleURL.pathExtension == "app", beside.lastPathComponent == "Code Mastery" { return Paths.ensure(beside.appending(path: "Workspace")) }
        return Paths.ensure(Paths.support.appending(path: "Workspace"))
    }
    /// Opens another record and puts every screen back to its first state.
    func applyAppearance() {
        NSApp.appearance = settings.appearance == "dark" ? NSAppearance(named: .darkAqua) : settings.appearance == "light" ? NSAppearance(named: .aqua) : nil
        TypeScale.shared.factor = CGFloat(min(1.5, max(0.85, settings.uiScale)))
    }
    func use(_ p: Profile, remember: Bool) {
        studio.saveAll(); if remember { UserDefaults.standard.set(p.name, forKey: "profile") }
        solvers = [:]; benches = [:]; profile = p; settings = p.get("settings", Settings()); loadTools(); studio.reload(); refresh(); contest = p.contests().last { !$0.finished }; route = .today
    }
    /// Only tools and languages this learner chose and trusted. A safe start leaves them all out.
    func loadTools() {
        LanguageRegistry.activate(Self.safe ? [] : profile.get("adapters", [LanguageAdapter]())); if Self.safe { settings.liveDefault = false; return }
        for (n, u) in profile.get("tools", [String: String]()) { Task { await ToolLocator.shared.setOverride(n, path: u) } }
    }
    static let safe = NSEvent.modifierFlags.contains(.option) || ProcessInfo.processInfo.arguments.contains("--safe")
    /// Minutes of real work in the last fourteen days, and the share that was building.
    var fortnight: (minutes: Double, build: Double) {
        let from = now.addingTimeInterval(-14 * 86400), a = attempts.filter { $0.at >= from }, m = { (x: [Attempt]) in x.map(\.activeSeconds).reduce(0, +) / 60 }, all = m(a)
        return (all, all > 0 ? m(a.filter { !$0.item.hasPrefix("B") }) / all : 0)
    }
    var buildGoal: Double { ["engineering": 0.7, "contest": 0.25, "interview": 0.4][settings.emphasis] ?? 0.5 }
    /// Building leads when it has fallen behind the balance you chose. Nothing changes until there is an hour to judge by.
    var buildFirst: Bool { let f = fortnight; return f.minutes >= 60 && f.build + 0.1 < buildGoal }
    func switchProfile(_ n: String) { if let p = try? Profile(name: n) { use(p, remember: true); toast = "Now using \(n)." } else { toast = "That record could not be opened. Nothing was changed." } }

    func refresh() { attempts = profile.attempts(); exposures = profile.exposures(); skills = profile.skillStates(settings: settings.scheduler) }
    func record(_ a: Attempt) { var a = a; a.simulated = a.simulated || SelfCheck.clock != nil; do { try profile.save(a); refresh() } catch { toast = "This attempt could not be saved: \(error)" } }
    func expose(_ e: ContentIndex.E, _ kind: String) { try? profile.expose(e.id, family: e.family, kind: kind); exposures = profile.exposures() }
    func answerSeen(_ e: ContentIndex.E) -> Bool { exposures.contains { $0.kind == "solution" && ($0.item == e.id || $0.family == e.family) } }

    var restricted: Bool { settings.mode == .exam || contest?.running ?? false }
    func syncRestriction() { content?.setRestricted(restricted) }
    /// A letter during a round, so the title cannot give the topic away.
    func title(_ e: Exercise) -> String { if let c = contest, c.running, let i = c.items.firstIndex(of: e.id) { return "Problem \(c.letter(i))" }; return settings.mode == .exam ? "Problem \(e.id)" : e.title }
    /// Places that could answer a question for you stay shut until the round or exam ends.
    var shut: Bool { guard restricted else { return false }; switch route { case .lesson, .visual, .visualizer, .notebook, .mistakes, .reference: return true; default: return false } }
    func setMode(_ m: StudyMode) { settings.mode = m; syncRestriction(); studio.settingsChanged() }

    func tick(active: Bool) { let n = Date(); if contest?.running == true, n.timeIntervalSince(lastBeat) > 10 { lastBeat = n; profile.set("beat", now.timeIntervalSince1970) }; if active { if let s = activeStart, n.timeIntervalSince(s) < 30 { focusedSeconds += n.timeIntervalSince(s) }; activeStart = n; if focusedSeconds - bankedFocus > 30 { bankFocus() } } else { activeStart = nil; bankFocus() } }
    @ObservationIgnored var benches: [String: BenchModel] = [:]
    /// The demonstration the Visual Lab should show next.
    var visual = ""
    /// Each screen reopens on the tab you left it on.
    var tabs: [String: String] = [:]
    func tab<T: RawRepresentable>(_ k: String, _ d: T) -> Binding<T> where T.RawValue == String { Binding(get: { T(rawValue: self.tabs[k] ?? "") ?? d }, set: { self.tabs[k] = $0.rawValue }) }
    func open(_ id: String) {
        if id.hasPrefix("viz:") { visual = String(id.dropFirst(4)); route = .visual; return }
        palette = false
        if content?.lessonByID[id] != nil { route = .lesson(id) } else if content?.exerciseByID[id] != nil { route = .problem(id) } else if content?.labByID[id] != nil { route = .lab(id) } else if content?.index.projects.contains(where: { $0.id == id }) == true { route = .project(id) }
    }

    // MARK: Recommendations
    func candidates() -> [Candidate] {
        guard let c = content else { return [] }
        var out: [Candidate] = []
        let done = Set(attempts.filter { $0.outcome == .passed }.map(\.item)), last3 = attempts.suffix(3).map(\.slot), seen = familiesSeen, tried = Dictionary(grouping: attempts, by: \.item)
        func add(_ e: ContentIndex.E, _ s: Candidate.Slot, due: Date?, need: Double, rel: Double) {
            let st = skills[e.skill]
            out.append(Candidate(id: e.id, title: e.title, skill: e.skill, slot: s, minutes: s == .recall ? min(5, e.minutes) : e.minutes, due: due, gap: st.map { $0.recentScores.isEmpty ? nil : $0.gap } ?? nil, transferNeed: need, relevance: rel, variety: Recommender.variety(e.slot, last: last3), exposures: tried[e.id]?.count ?? 0, lastAttempt: tried[e.id]?.last?.at, revealed: answerSeen(e)))
        }
        for (k, s) in skills where s.due != nil {
            let pool = c.index.exercises.filter { $0.skill == k && !done.contains($0.id) && $0.slot != "checkpoint" && $0.verified }
            let needs = s.transferSuccess == nil && s.firstIndependent != nil
            if let e = pool.first(where: { $0.slot == (needs ? "transfer" : "guided") }) ?? pool.first(where: { $0.slot != "reserve" }) ?? pool.first { add(e, s.status == .needsReview ? .repair : needs && s.due! <= now ? .transfer : .recall, due: s.due, need: s.status == .assisted ? 1 : needs ? 0.5 : 0, rel: 0.5) }
        }
        // The next lesson exit along the path: first untouched skill whose prerequisites were met.
        let untouched = c.index.lessons.filter { !seen.contains($0.id) && $0.id.hasPrefix("B") && $0.id >= startBand && !done.contains($0.exit) && skills[$0.skill]?.firstIndependent == nil }
        for (i, l) in untouched.prefix(3).enumerated() { if let e = c.exerciseByID[l.exit] { var x = Candidate(id: l.id, title: l.title, skill: l.skill, slot: .new, minutes: l.minutes, gap: nil, transferNeed: nil, relevance: i == 0 ? 1 : 0.5, variety: Recommender.variety("lesson", last: last3)); x.exposures = tried[e.id]?.count ?? 0; out.append(x) } }
        return out
    }
    /// The first lesson on the path without an unaided pass, starting from the chosen band.
    var nextLesson: String? { content?.index.lessons.first { l in l.id.hasPrefix("B") && l.id >= startBand && !attempts.contains { $0.item == l.exit && $0.outcome == .passed } && skills[l.skill]?.firstIndependent == nil }?.id }
    var startBand: String { profile.get("startBand", "B00") }
    var familiesSeen: Set<String> { Set(exposures.map(\.family)).union(attempts.map(\.family)).union(exposures.map(\.item)) }
    func plan(_ minutes: Int) -> [Recommendation] { Recommender.plan(candidates(), now: now, zone: zone, minutes: minutes, languages: Set(LanguageRegistry.shared.adapters.map(\.id)), settings: settings.scheduler) }
    func dueSkills() -> [SkillState] { skills.values.filter { $0.due.map { Scheduler.daysOverdue($0, now: now, zone: zone) >= 0 } ?? false }.sorted { ($0.due!, $0.skill) < ($1.due!, $1.skill) } }
    func nextBuild() -> ContentIndex.B? { let done = Set(attempts.filter { $0.outcome == .passed }.map(\.item)); return content?.index.labs.filter { !done.contains($0.id) && !$0.sealed }.min { (order($0.slot), $0.id) < (order($1.slot), $1.id) } }
    private func order(_ s: String) -> Int { ["reading": 0, "implement": 1, "repair": 2, "testdesign": 3][s] ?? 4 }
    func lessonDone(_ id: String) -> Bool { content?.lessonByID[id].map { l in attempts.contains { $0.item == l.exit && $0.outcome == .passed } } ?? false }
}
