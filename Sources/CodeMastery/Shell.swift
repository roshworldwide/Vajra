import MasteryCore
import SwiftUI

struct Shell: View {
    @Environment(AppModel.self) private var app
    @Environment(\.openSettings) private var openSettings
    @Environment(\.openWindow) private var openWindow
    static let places: [(Route, String)] = [(.today, "Today"), (.playground, "Playground"), (.visualizer, "Visualizer"), (.learn, "Learn"), (.problems, "Problems"), (.visual, "Visual Lab"), (.projects, "Projects"), (.notebook, "Notebook"), (.mistakes, "Mistakes"), (.review, "Review"), (.progress, "Progress"), (.arena, "Arena"), (.design, "Design"), (.reference, "Reference"), (.languages, "Languages")]
    static func route(_ s: String) -> Route? { places.first { $0.1.lowercased().replacingOccurrences(of: " ", with: "") == s.lowercased() }?.0 ?? ["visual": .visual][s] }
    static func symbol(_ r: Route) -> String {
        switch r {
        case .today: "sun.max"; case .playground: "chevron.left.forwardslash.chevron.right"; case .visualizer: "waveform.path"; case .learn, .lesson: "book"; case .problems, .problem: "puzzlepiece"
        case .visual: "circle.hexagongrid"; case .projects, .lab, .project: "shippingbox"; case .notebook: "note.text"; case .mistakes: "exclamationmark.arrow.circlepath"; case .review: "arrow.triangle.2.circlepath"
        case .progress: "chart.line.uptrend.xyaxis"; case .arena: "flag.checkered"; case .design: "square.on.square.dashed"; case .reference: "books.vertical"; case .languages: "globe"
        }
    }
    var body: some View {
        @Bindable var app = app
        HStack(spacing: 0) {
            if app.sidebar && !app.focus { Color.clear.frame(width: app.slim ? SideRail.thin : SideRail.full) }
            screen.frame(maxWidth: .infinity, maxHeight: .infinity).id(app.route.root == .playground || isStudio ? "studio-\(isStudio)" : "\(app.route)").transition(.opacity)
        }
        .animation(.quick, value: app.route)
        .overlay(alignment: .leading) { if app.sidebar && !app.focus { SideRail().transition(.move(edge: .leading).combined(with: .opacity)) } }
        .overlay(alignment: .topLeading) { if !app.sidebar && !app.focus { Button { withAnimation(.settle) { app.sidebar = true } } label: { Image(systemName: "sidebar.left").font(.system(size: 13)).frame(width: 28, height: 28) }.buttonStyle(BareButton()).accessibilityLabel("Show sidebar").help("Show sidebar  \(app.label("sidebar"))").padding(.leading, 84).padding(.top, 12) } }
        .onGeometryChange(for: Bool.self) { $0.size.width < 1010 } action: { n in withAnimation(.settle) { app.narrow = n } }
        .ignoresSafeArea(.container, edges: .top)
        .overlay { if app.palette { Palette().transition(.opacity.combined(with: .scale(scale: 0.98, anchor: .top))) } }
        .overlay(alignment: app.route == .today ? .bottomTrailing : .bottom) {
            if let step = app.tourStep, !app.shut {
                let clearStrip = (app.route == .playground && app.studio.trace != nil) || (app.route == .visualizer && app.visualizer.trace != nil)
                TourCard(step: step)
                    .padding(.horizontal, 28)
                    .padding(.bottom, clearStrip ? 124 : 32)
            }
        }
        .overlay(alignment: .bottom) { if let t = app.toast { Text(t).font(Type.body(13, .medium)).padding(.horizontal, 18).padding(.vertical, 11).glass(20).padding(.bottom, 40).transition(.move(edge: .bottom).combined(with: .opacity)).task(id: t) { try? await Task.sleep(for: .seconds(3.2)); if !Task.isCancelled { app.toast = nil } }.accessibilityAddTraits(.updatesFrequently) } }
        .overlay(alignment: .top) { RoundPill().padding(.top, 8) }
        .animation(.settle, value: app.toast).animation(.quick, value: app.palette).animation(.settle, value: app.tourStep)
        .foregroundStyle(Ink.text).tint(Ink.ion)
        .onAppear {
            app.showSettings = { openSettings() }
            app.openDocWindow = { openWindow(id: "doc", value: $0) }
            for id in app.detachedIDs.sorted() { openWindow(id: "doc", value: id) }
        }
        .sheet(isPresented: $app.shortcuts) { ShortcutSheet().environment(app) }
        .dropDestination(for: URL.self) { u, _ in u.filter(\.isFileURL).forEach { app.studio.openFile($0) }; return true }
        .onChange(of: app.route) { if app.route == .playground, app.studio.doc.item != nil, let d = app.studio.tabs.last { app.studio.activate(d.id) } }
    }
    private var isStudio: Bool { if case .problem = app.route { return true }; return false }
    @ViewBuilder private var screen: some View {
        if app.shut { EmptyNote(title: "Closed until you finish", detail: "Lessons, notes and demonstrations come back when the \(app.contest?.running == true ? "round" : "exam") ends.", action: app.contest?.running == true ? ("Back to the round", { app.route = .arena }) : nil).frame(maxWidth: .infinity, maxHeight: .infinity) } else { place }
    }
    @ViewBuilder private var place: some View {
        switch app.route {
        case .playground: StudioView()
        case .visualizer: VisualizerView(v: app.visualizer)
        case .today: TodayView()
        case .learn: LearnView()
        case .lesson(let id): LessonView(id: id)
        case .problems: ProblemsView()
        case .problem(let id): ProblemView(id: id)
        case .visual: VisualView()
        case .projects: ProjectsView()
        case .lab(let id): LabView(id: id)
        case .project(let id): ProjectView(id: id)
        case .notebook: NotebookView()
        case .mistakes: MistakesView()
        case .review: ReviewView()
        case .progress: ProgressScreen()
        case .arena: ArenaView()
        case .design: DesignView()
        case .reference: ReferenceView()
        case .languages: LanguagesView()
        }
    }
}

/// The sidebar, or its spine. Under the pointer the spine opens over the work and never pushes it aside.
struct SideRail: View {
    static let full: CGFloat = 204, thin: CGFloat = 56
    @Environment(AppModel.self) private var app
    @State private var near = false
    @State private var wait: Task<Void, Never>?
    var body: some View {
        let slim = app.slim && !near
        Sidebar(slim: slim, rule: !app.slim || near).frame(width: slim ? Self.thin : Self.full)
            .background { if app.slim && near { Ink.surface.shadow(color: .black.opacity(0.28), radius: 28, x: 6) } }
            .contentShape(Rectangle())
            .onHover { h in
                wait?.cancel()
                // A pointer that only passes by should not open anything.
                wait = Task { try? await Task.sleep(for: .milliseconds(h ? 160 : 240)); if !Task.isCancelled { withAnimation(.settle) { near = h } } }
            }
            .onChange(of: app.route) { wait?.cancel(); withAnimation(.settle) { near = false } }
    }
}
struct Sidebar: View {
    var slim = false, rule = true
    @Environment(AppModel.self) private var app
    @Namespace private var ns
    var body: some View {
        let due = app.dueSkills().count
        VStack(alignment: .leading, spacing: 1) {
            Color.clear.frame(height: 52)
            ScrollView { VStack(alignment: .leading, spacing: 1) { ForEach(Array(Shell.places.enumerated()).filter { !app.settings.simple || ![.visual, .projects, .mistakes, .arena, .design, .languages].contains($0.element.0) }, id: \.offset) { i, p in
                if i == 7 || i == 11 { Color.clear.frame(height: 14) }
                let on = app.route.root == p.0
                Button { withAnimation(.settle) { app.route = p.0 } } label: {
                    HStack(spacing: 11) {
                        ZStack { if on { Capsule(style: .circular).fill(Ink.film).frame(width: 3, height: 15).matchedGeometryEffect(id: "here", in: ns) } }.frame(width: 3)
                        if slim { Image(systemName: Shell.symbol(p.0)).font(.system(size: 14, weight: on ? .medium : .regular)).frame(width: 22).overlay(alignment: .topTrailing) { if p.0 == .review, due > 0 { Circle().fill(Ink.ion).frame(width: 5, height: 5) } } }
                        else {
                            Text(p.1).font(Type.body(14, on ? .semibold : .regular)).lineLimit(1).fixedSize(); Spacer(minLength: 0)
                            if p.0 == .review, due > 0 { Text("\(due)").font(Type.body(12)).monospacedDigit().foregroundStyle(Ink.ion) }
                        }
                    }.frame(height: 32).padding(.trailing, slim ? 0 : 14)
                }.buttonStyle(BareButton(active: on)).help(slim ? p.1 : "").accessibilityLabel(p.0 == .review && due > 0 ? "\(p.1), \(due) due" : p.1).accessibilityAddTraits(on ? .isSelected : [])
            } } }.scrollIndicators(.never).scrollBounceBehavior(.basedOnSize)
            let foot = slim ? AnyLayout(VStackLayout(spacing: 4)) : AnyLayout(HStackLayout(spacing: 4))
            foot {
                ModeMenu(slim: slim); if !slim { Spacer(minLength: 0) }
                SettingsLink { Image(systemName: "gearshape").font(.system(size: 13)).frame(width: 28, height: 28) }.buttonStyle(BareButton()).accessibilityLabel("Settings").help("Settings")
            }.padding(.leading, slim ? 11 : 14).padding(.trailing, slim ? 0 : 10).padding(.bottom, 10)
        }.padding(.leading, 8).overlay(alignment: .trailing) { if rule { Ink.line.frame(width: 1).allowsHitTesting(false) } }
    }
}
struct ModeMenu: View {
    var slim = false
    @Environment(AppModel.self) private var app
    var body: some View {
        Menu {
            ForEach([StudyMode.learn, .practice, .exam, .project], id: \.self) { m in Button { app.setMode(m) } label: { if app.settings.mode == m { Label(m.title, systemImage: "checkmark") } else { Text(m.title) } } }
            Divider()
            Text(app.settings.mode == .learn ? "Predictions and explanations are on." : app.settings.mode == .practice ? "Answers stay hidden until you ask." : app.settings.mode == .exam ? "Hints, answers and suggestions are closed." : "Files, tests and tools are open.")
        } label: { if slim { Image(systemName: symbol).font(.system(size: 13)).frame(width: 28, height: 28) } else { Text("\(app.settings.mode.title) mode").font(Type.body(12, .medium)).frame(height: 28) } }.menuStyle(.button).buttonStyle(BareButton()).menuIndicator(.hidden).fixedSize().accessibilityLabel("\(app.settings.mode.title) mode").help(slim ? "\(app.settings.mode.title) mode" : "How much help the app gives")
    }
}

extension ModeMenu { private var symbol: String { switch app.settings.mode { case .learn: "lightbulb"; case .practice: "dumbbell"; case .exam: "timer"; case .project: "hammer"; default: "dial.medium" } } }

enum PaletteScope: String, CaseIterable { case all, files, line }
struct Palette: View {
    @Environment(AppModel.self) private var app
    @State private var q = ""
    @State private var pick = 0
    @State private var items: [Item] = []
    @FocusState private var on: Bool
    struct Item: Identifiable { let id = UUID(); let title: String, detail: String, keys: String; let act: () -> Void }
    var body: some View {
        ZStack(alignment: .top) {
            Color.black.opacity(0.28).ignoresSafeArea().onTapGesture { app.palette = false }
            VStack(spacing: 0) {
                TextField(app.paletteScope == .files ? "Find in your files" : app.paletteScope == .line ? "Line number" : "Go anywhere or do anything", text: $q).textFieldStyle(.plain).font(Type.display(19, .regular)).padding(.horizontal, 22).frame(height: 60).focused($on)
                    .onSubmit { fire() }.onKeyPress(.upArrow) { pick = max(0, pick - 1); return .handled }.onKeyPress(.downArrow) { pick = min(items.count - 1, pick + 1); return .handled }.onKeyPress(.escape) { app.palette = false; return .handled }
                if !items.isEmpty {
                    ScrollViewReader { p in ScrollView { LazyVStack(spacing: 0) { ForEach(Array(items.enumerated()), id: \.element.id) { i, x in
                        Button { pick = i; fire() } label: { HStack(spacing: 10) { Text(x.title).font(Type.body(14)).lineLimit(1); Text(x.detail).font(Type.body(12)).foregroundStyle(Ink.third).lineLimit(1); Spacer(); if !x.keys.isEmpty { Key(x.keys) } } }.buttonStyle(RowButton(selected: i == pick)).id(i)
                    } }.padding(8) }.frame(maxHeight: 380).hairline(.top).onChange(of: pick) { p.scrollTo(pick) } }
                } else if !q.isEmpty { Text("Nothing found.").font(Type.body(13)).foregroundStyle(Ink.second).padding(20).frame(maxWidth: .infinity).hairline(.top) }
            }.frame(width: 620).glass(22).shadow(color: .black.opacity(0.35), radius: 40, y: 18).padding(.top, 110)
        }.onAppear { on = true; fill() }.onChange(of: q) { pick = 0; fill() }
    }
    private func fire() {
        if app.paletteScope == .line { if let n = Int(q) { app.studio.editor.reveal(line: n) }; app.palette = false; app.studio.focusEditor(); return }
        guard items.indices.contains(pick) else { return }; app.palette = false; items[pick].act()
    }
    private func fill() {
        let t = q.trimmingCharacters(in: .whitespaces), s = app.studio!
        if app.paletteScope == .line { items = []; return }
        if app.paletteScope == .files { items = t.count < 2 ? [] : app.searchFiles(t).map { h in Item(title: h.text, detail: "\(h.name), line \(h.line)", keys: "") { if let d = h.doc { app.route = .playground; s.activate(d) } else { s.openFile(h.url!) }; s.editor.reveal(line: h.line) } }; return }
        func C(_ t: String, _ id: String = "", _ f: @escaping () -> Void) -> Item { Item(title: t, detail: "", keys: id.isEmpty ? "" : app.label(id), act: f) }
        var c: [Item] = Shell.places.map { p in C("Go to \(p.1)") { app.route = p.0 } }
        c += [C("Run", "run") { if app.route == .visualizer { app.visualizer.record(andPlay: true); return }; app.route = app.route.root == .problems ? app.route : .playground; s.run() }, C("Run tests", "test") { app.runTests() }, C("Visualize this program", "visualize") { app.visualize() }, C("Stop", "stop") { s.stop() }, C("New Python program", "new") { app.route = .playground; s.activate(s.new("python")) }, C("New C++ program") { app.route = .playground; s.activate(s.new("cpp")) }, C("New Rust program") { app.route = .playground; s.activate(s.new("rust")) }, C("New web page") { app.route = .playground; s.activate(s.new("html")) }, C("New SQL query") { app.route = .playground; s.activate(s.new("sql")) }, C("Open a file", "open") { s.openPanel() }, C("Save", "save") { s.save() },
              C("Find in this file", "find") { s.finding = true }, C("Find in workspace", "findAll") { app.paletteScope = .files; app.palette = true }, C("Format code", "format") { s.format() }, C("Focus on code", "focus") { app.focus.toggle() }, C("Hide or show sidebar", "sidebar") { app.sidebar.toggle() }, C("Live on or off", "live") { s.toggleLive() }, C("Play the recording", "play") { s.play() },
              C("Compare languages") { app.route = .languages }, C("Languages on this Mac") { app.route = .languages }, C("Reference shelf") { app.route = .reference }, C("Take the walkthrough") { app.startTour(from: 0) }, C("Keyboard shortcuts") { app.shortcuts = true }, C("Dark appearance") { app.settings.appearance = "dark" }, C("Light appearance") { app.settings.appearance = "light" }, C("Match system appearance") { app.settings.appearance = "system" },
              C("Learn mode") { app.setMode(.learn) }, C("Practice mode") { app.setMode(.practice) }, C("Exam mode") { app.setMode(.exam) }, C("Clean build cache") { Task { await Runner.shared.clearCaches(); app.toast = "Build cache cleared." } }, C("Reveal workspace in Finder") { NSWorkspace.shared.open(app.workspace) }]
        guard !t.isEmpty else { items = Array(c.prefix(14)); return }
        let w = t.lowercased().split(separator: " ")
        var out = c.filter { x in w.allSatisfy { x.title.lowercased().contains($0) } }
        out += s.tabs.filter { $0.title.localizedCaseInsensitiveContains(t) }.map { d in Item(title: d.title, detail: "Open program", keys: "") { app.route = .playground; s.activate(d.id) } }
        if !app.restricted { out += app.profile.notes().filter { $0.title.localizedCaseInsensitiveContains(t) }.prefix(6).map { n in Item(title: n.title, detail: "Note", keys: "") { app.noteID = n.id; app.route = .notebook } } }
        out += (app.content?.search(t, limit: 24) ?? []).map { h in Item(title: h.title, detail: "\(h.kind) \(h.id)", keys: "") { app.open(h.id) } }
        items = Array(out.prefix(40))
    }
}
struct ShortcutSheet: View {
    @Environment(AppModel.self) private var app
    @Environment(\.dismiss) private var dismiss
    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            HStack { Text("Keyboard shortcuts").font(Type.display(20)); Spacer(); Button("Done") { dismiss() }.buttonStyle(QuietButton()).keyboardShortcut(.cancelAction) }.padding(22)
            ScrollView { LazyVGrid(columns: [GridItem(.flexible(), spacing: 40), GridItem(.flexible())], spacing: 10) { ForEach(Shortcut.standard, id: \.id) { x in HStack { Text(x.title).font(Type.body(13)); Spacer(); Key(app.label(x.id)) } } }.padding(.horizontal, 22).padding(.bottom, 22) }
            Text("Change any of these in Settings.").font(Type.body(12)).foregroundStyle(Ink.third).padding(22)
        }.frame(width: 640, height: 520).background(Ink.surface).foregroundStyle(Ink.text)
    }
}
struct FileHit: Identifiable { let id = UUID(); let name: String, line: Int, text: String, url: URL?, doc: String? }
extension AppModel {
    /// Plain-text search over open programs and the workspace, skipping build products and dependencies.
    func searchFiles(_ q: String) -> [FileHit] {
        var out: [FileHit] = []
        func scan(_ s: String, _ name: String, _ u: URL?, _ d: String?) { for (i, l) in s.components(separatedBy: "\n").enumerated() where l.localizedCaseInsensitiveContains(q) { out.append(FileHit(name: name, line: i + 1, text: l.trimmingCharacters(in: .whitespaces), url: u, doc: d)); if out.count > 120 { return } } }
        for d in studio.tabs { scan(d.body, d.title, nil, d.id) }
        let open = Set(studio.tabs.compactMap(\.path)), skip: Set<String> = ["node_modules", "target", "build", "dist", "venv", "__pycache__"]
        if let e = FileManager.default.enumerator(at: workspace, includingPropertiesForKeys: [.isDirectoryKey, .fileSizeKey], options: [.skipsHiddenFiles]) {
            for case let u as URL in e { let v = try? u.resourceValues(forKeys: [.isDirectoryKey, .fileSizeKey]); if v?.isDirectory == true { if skip.contains(u.lastPathComponent) { e.skipDescendants() }; continue }
                if out.count > 120 { break }; if (v?.fileSize ?? 0) < 1_000_000, !open.contains(u.path), let s = try? String(contentsOf: u, encoding: .utf8) { scan(s, u.lastPathComponent, u, nil) } }
        }
        return out
    }
}
