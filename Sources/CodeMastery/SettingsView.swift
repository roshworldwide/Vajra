import AppKit
import MasteryCore
import SwiftUI

struct SettingsView: View {
    @Environment(AppModel.self) private var app
    enum Tab: String, CaseIterable { case look = "Look", run = "Running", study = "Study", keys = "Keys", data = "Your data", health = "Health" }
    private var tab: Binding<Tab> { app.tab("settings", .look) }
    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            Tabs(items: Tab.allCases.map { ($0, $0.rawValue) }, selection: tab).padding(.leading, app.lead(40)).padding(.top, 18).padding(.bottom, 6)
            ScrollView { VStack(alignment: .leading, spacing: 0) { switch tab.wrappedValue { case .look: look; case .run: run; case .study: study; case .keys: KeysPane(); case .data: DataPane(); case .health: HealthPane() } }.page(680) }
        }.frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
    }
    @ViewBuilder private var look: some View {
        @Bindable var app = app
        Line("Appearance") { Picker("Appearance", selection: $app.settings.appearance) { Text("Dark").tag("dark"); Text("Light").tag("light"); Text("Match the Mac").tag("system") }.pickerStyle(.segmented).labelsHidden().fixedSize() }
        Line("Code size", "\(Int(app.settings.fontSize)) points") { Stepper("Code size", value: $app.settings.fontSize, in: 10...32).labelsHidden() }
        Line("Interface text", "\(Int((app.settings.uiScale * 100).rounded()))%") { Picker("Interface text", selection: $app.settings.uiScale) { Text("100%").tag(1.0); Text("115%").tag(1.15); Text("130%").tag(1.3); Text("145%").tag(1.45) }.pickerStyle(.segmented).labelsHidden().fixedSize() }
        Line("Space between lines") { Slider(value: $app.settings.spacing, in: 0...14).frame(width: 170).accessibilityLabel("Space between lines") }
        Line("Code font", "Try a wider one if letters are easy to mix up.") { Picker("Code font", selection: $app.settings.font) { Text("System").tag(""); ForEach(["Menlo", "Monaco", "Courier New", "Andale Mono", "OpenDyslexicMono-Regular", "AtkinsonHyperlegibleMono-Regular", "JetBrainsMono-Regular"].filter { NSFont(name: $0, size: 12) != nil }, id: \.self) { Text($0.replacing("-Regular", with: "")).tag($0) } }.labelsHidden().fixedSize() }
        Text("for item in basket:\n    total += item.price  # l1I O0").font(app.settings.font.isEmpty ? .system(size: app.settings.fontSize, design: .monospaced) : .custom(app.settings.font, size: app.settings.fontSize)).lineSpacing(app.settings.spacing).padding(16).frame(maxWidth: .infinity, alignment: .leading).background(RoundedRectangle(cornerRadius: 14).fill(Ink.fill)).padding(.vertical, 10)
        Switch("Wrap long lines", $app.settings.wrap); Switch("Show spaces and tabs", $app.settings.whitespace); Switch("Show indent guides", $app.settings.guides); Switch("Close brackets and quotes for me", $app.settings.pairs); Switch("Suggest words while typing", $app.settings.completion); Switch("Vivid code colors", $app.settings.vivid, "Off keeps the code quiet, so what the program did stands out.")
        Line("Indent with") { Picker("Indent with", selection: $app.settings.tabWidth) { Text("2 spaces").tag(2); Text("4 spaces").tag(4); Text("8 spaces").tag(8) }.labelsHidden().fixedSize() }
        Switch("Tie results to their lines", $app.settings.thread, "A thin thread leads from each line to what it did. Off shows one large result instead."); Switch("Side panel on the right", $app.settings.inspectorRight); Switch("Fold the sidebar while I work", $app.settings.spine, "It opens again under the pointer."); Switch("Fewer places in the sidebar", $app.settings.simple, "Hides Arena, Design and other advanced places. Everything stays reachable with \(app.label("palette")).")
        Line("First-time walkthrough", "A short guided tour through Live Threads, Visualizer, Today, and Languages.") { Button("Replay walkthrough") { app.startTour(from: 0) }.buttonStyle(QuietButton(tint: Ink.ion)) }
    }
    @ViewBuilder private var run: some View {
        @Bindable var app = app
        Switch("Run while I type", $app.settings.liveDefault, "New programs start with Live on. Shell programs never do."); Switch("Record each Python run", $app.settings.autoTrace, "Lets you play the run back, line by line."); Switch("Show values beside the code", $app.settings.inlineValues); Switch("Ask me to predict first", $app.settings.predict); Switch("Pause Live on battery", $app.settings.pauseOnBattery)
        Switch("Save energy", $app.settings.lowPower, "Slower Live runs, no automatic recording and a still background.")
        Text("Programs run with your permissions. The app limits their time, output and processor use, but it is not a sandbox. They can read your files and use the network.").font(Type.body(13)).foregroundStyle(Ink.second).fixedSize(horizontal: false, vertical: true).padding(.top, 16)
    }
    @ViewBuilder private var study: some View {
        @Bindable var app = app
        Line("Time for a normal day", "\(app.settings.minutes) minutes. A plan, never a target you can fail.") { Stepper("Minutes", value: $app.settings.minutes, in: 10...240, step: 5).labelsHidden() }
        Line("This week leans towards") { Picker("Emphasis", selection: $app.settings.emphasis) { Text("Balanced").tag("balanced"); Text("Contests").tag("contest"); Text("Engineering").tag("engineering"); Text("Interview").tag("interview") }.pickerStyle(.segmented).labelsHidden().fixedSize() }
        Line("Start the path at", "Not sure? Find your level under Progress, Plan.") { Picker("Start", selection: Binding(get: { app.startBand }, set: { app.profile.set("startBand", $0); app.refresh() })) { ForEach(Band.all) { Text($0.title).tag($0.id) } }.labelsHidden().fixedSize() }
        SectionTitle("When things come back"); Text("After an unaided pass, a skill returns after these many days. A miss brings it back sooner.").font(Type.body(13)).foregroundStyle(Ink.second)
        HStack(spacing: 14) { ForEach(app.settings.scheduler.intervals.indices, id: \.self) { i in TextField("Days", value: Binding(get: { app.settings.scheduler.intervals[i] }, set: { v in app.settings.scheduler.intervals[i] = min(365, max(1, v)); app.refresh() }), format: .number).textFieldStyle(.plain).font(Type.display(22)).multilineTextAlignment(.center).frame(width: 58).padding(.vertical, 6).background(RoundedRectangle(cornerRadius: 10).fill(Ink.fill)) } }.padding(.top, 10)
        SectionTitle("What Today cares about"); ForEach(Array(Recommendation.names.enumerated()), id: \.offset) { i, n in HStack { Text(["Due": "Reviews that are due", "Gap": "Skills with recent misses", "Transfer": "Trying a skill somewhere new", "Goal": "Your path", "Variety": "Variety"][n] ?? n).font(Type.body(14)); Spacer(); Slider(value: Binding(get: { app.settings.scheduler.weights[i] }, set: { app.settings.scheduler.weights[i] = $0.rounded() }), in: 0...50).frame(width: 200).accessibilityLabel(n); Text("\(Int(app.settings.scheduler.weights[i]))").font(Type.body(13)).monospacedDigit().foregroundStyle(Ink.second).frame(width: 28, alignment: .trailing) }.padding(.vertical, 4) }
        Button("Back to the original timing") { app.settings.scheduler = .init(); app.refresh() }.buttonStyle(BareButton()).font(Type.body(13)).padding(.top, 8)
    }
}
struct Line<C: View>: View { let t: String, n: String; @ViewBuilder let c: C; init(_ t: String, _ n: String = "", @ViewBuilder c: () -> C) { self.t = t; self.n = n; self.c = c() }
    var body: some View { HStack(alignment: .center, spacing: 20) { VStack(alignment: .leading, spacing: 2) { Text(t).font(Type.body(14.5)); if !n.isEmpty { Text(n).font(Type.body(12.5)).foregroundStyle(Ink.second).fixedSize(horizontal: false, vertical: true) } }; Spacer(); c }.padding(.vertical, 9) } }
struct Switch: View { let t: String, n: String; @Binding var on: Bool; init(_ t: String, _ on: Binding<Bool>, _ n: String = "") { self.t = t; self.n = n; _on = on }
    var body: some View { Line(t, n) { Toggle(t, isOn: $on).toggleStyle(.switch).labelsHidden().controlSize(.small) } } }

struct KeysPane: View {
    @Environment(AppModel.self) private var app
    @State private var waiting: String?
    @State private var note = ""
    @State private var monitor: Any?
    var body: some View { VStack(alignment: .leading, spacing: 0) {
        Text(note.isEmpty ? "Click a shortcut, then press the keys you want. Escape cancels." : note).font(Type.body(13)).foregroundStyle(note.isEmpty ? Ink.second : Ink.warn).padding(.bottom, 10)
        ForEach(Shortcut.standard, id: \.id) { x in HStack { Text(x.title).font(Type.body(14)); Spacer(); if app.customKeys[x.id] != nil { Button("Reset") { note = app.setShortcut(x.id, nil).map { "Already used by \($0)." } ?? "" }.buttonStyle(BareButton()).font(Type.body(12)) }; Button { listen(x.id) } label: { if waiting == x.id { Text("Press keys").font(Type.body(12)).foregroundStyle(Ink.ion) } else { Key(app.label(x.id)) } }.buttonStyle(BareButton()).accessibilityLabel("Change shortcut for \(x.title), now \(app.label(x.id))") }.padding(.vertical, 6) }
    }.onDisappear { stop() } }
    private func stop() { if let m = monitor { NSEvent.removeMonitor(m) }; monitor = nil; waiting = nil }
    private func listen(_ id: String) {
        stop(); waiting = id; note = ""
        monitor = NSEvent.addLocalMonitorForEvents(matching: .keyDown) { e in
            if e.keyCode == 53 { stop(); return nil }; let f = e.modifierFlags, m = (f.contains(.command) ? 1 : 0) | (f.contains(.shift) ? 2 : 0) | (f.contains(.option) ? 4 : 0) | (f.contains(.control) ? 8 : 0)
            guard m & 13 > 0 else { note = "Add ⌘, ⌥ or ⌃ so it does not type a letter."; return nil }
            let k = [36: "↩", 126: "↑", 125: "↓", 123: "←", 124: "→", 49: "space"][Int(e.keyCode)] ?? e.charactersIgnoringModifiers?.lowercased() ?? ""; guard k.count == 1 || k == "space" else { return nil }
            if ["q", "h", "m", "c", "v", "x", "z", "a", ","].contains(k), m == 1 { note = "macOS already uses ⌘\(k.uppercased())."; stop(); return nil }
            if let o = app.setShortcut(id, Shortcut(key: k, mods: m)) { note = "Already used by \(o)." }; stop(); return nil
        }
    }
}

struct DataPane: View {
    @Environment(AppModel.self) private var app
    @State private var name = ""
    @State private var pass = ""
    @State private var items: [Workspace.ImportItem] = []
    @State private var from: URL?
    @State private var note = ""
    @State private var erase: String?
    var body: some View { VStack(alignment: .leading, spacing: 0) {
        if !note.isEmpty { Text(note).font(Type.body(14)).foregroundStyle(Ink.ion).fixedSize(horizontal: false, vertical: true).textSelection(.enabled).padding(.bottom, 10) }
        SectionTitle("Learners"); Text("Each learner has a separate record. Anyone who uses this Mac account can still open the files.").font(Type.body(13)).foregroundStyle(Ink.second)
        ForEach(Profile.names(), id: \.self) { n in HStack { Text(n).font(Type.body(14.5, n == app.profile.name ? .semibold : .regular)); Spacer(); if n == app.profile.name { Text("In use").font(Type.body(12)).foregroundStyle(Ink.second) } else { Button("Switch") { app.switchProfile(n) }.buttonStyle(QuietButton()) } }.padding(.vertical, 5) }
        HStack { TextField("New learner", text: $name).textFieldStyle(.roundedBorder).frame(width: 200); Button("Add") { let n = name.trimmingCharacters(in: .whitespaces); if !n.isEmpty, !Profile.names().contains(n) { app.switchProfile(n); name = "" } }.buttonStyle(QuietButton()); Button("Guest") { app.guest() }.buttonStyle(QuietButton()).help("Everything a guest does is forgotten when the app closes.") }.padding(.top, 6)
        SectionTitle("Backup"); Text("A backup holds your record, notes and program history, with a checksum for every file. It is checked before the app says it worked.").font(Type.body(13)).foregroundStyle(Ink.second).fixedSize(horizontal: false, vertical: true)
        HStack { Button("Back up…", action: backup).buttonStyle(QuietButton(tint: Ink.ion)); Button("Restore as a new learner…", action: restore).buttonStyle(QuietButton()) }.padding(.top, 8)
        HStack { SecureField("Password for a locked copy", text: $pass).textFieldStyle(.roundedBorder).frame(width: 240); Button("Back up, locked…", action: locked).buttonStyle(QuietButton()).disabled(pass.count < 8) }.padding(.top, 8); Text("Locked copies are encrypted disk images made by macOS. Nobody can open one without the password, including you. Use at least 8 characters.").font(Type.body(12)).foregroundStyle(Ink.third).fixedSize(horizontal: false, vertical: true).padding(.top, 4)
        SectionTitle("Bring programs in"); Text("Copies program files into your workspace. The originals are never changed. Hidden files, editor tasks, links that lead elsewhere and downloaded packages are left out.").font(Type.body(13)).foregroundStyle(Ink.second).fixedSize(horizontal: false, vertical: true)
        HStack { if let old { Button("From LiveCompiler") { look(old) }.buttonStyle(QuietButton(tint: Ink.ion)) }; Button("Choose a folder…") { let p = NSOpenPanel(); p.canChooseDirectories = true; p.canChooseFiles = false; if p.runModal() == .OK, let u = p.url { look(u) } }.buttonStyle(QuietButton()); if let m = app.profile.get("import", Optional<String>.none) { Button("Undo the last import") { do { let r = try Workspace.undo(URL(filePath: m)); note = "Removed \(r.removed). Kept \(r.kept) that you changed."; app.profile.set("import", Optional<String>.none) } catch { note = "Undo stopped. \(error.localizedDescription)" } }.buttonStyle(BareButton()) } }.padding(.top, 8)
        if let from { let n = items.count { $0.status.hasPrefix("copy") }; Text("\(n) files would be copied from \(from.lastPathComponent). \(items.count - n) would be left out.").font(Type.body(14)).padding(.top, 10); ScrollView { VStack(alignment: .leading, spacing: 3) { ForEach(Array(items.enumerated()), id: \.offset) { _, i in HStack { Text(i.from).font(Type.code(12)); Spacer(); Text(i.status).font(Type.body(11.5)).foregroundStyle(i.status.hasPrefix("copy") ? Ink.ion : Ink.third) } } }.padding(10) }.frame(maxHeight: 200).background(RoundedRectangle(cornerRadius: 12).fill(Ink.fill)); HStack { Button("Copy \(n) files") { do { let m = try Workspace.perform(items, from: from, to: app.workspace); app.profile.set("import", Optional(m.path)); note = "Copied \(n) files. The originals are where they were."; self.from = nil } catch { note = "The import stopped. \(error)" } }.buttonStyle(PrimaryButton()).disabled(n == 0); Button("Cancel") { self.from = nil }.buttonStyle(BareButton()) }.padding(.top, 6) }
        SectionTitle("Clear"); Text("Study days, notes and programs are separate. A safety backup is made first.").font(Type.body(13)).foregroundStyle(Ink.second)
        HStack { Button("Learning record…") { erase = "progress" }; Button("Notes…") { erase = "notes" }; Button("Program history…") { erase = "programs" } }.buttonStyle(QuietButton()).padding(.top, 8)
    }.confirmationDialog(erase == "notes" ? "Delete all notes?" : erase == "programs" ? "Delete all program tabs and their history?" : "Delete all attempts, reviews and mistakes?", isPresented: Binding(get: { erase != nil }, set: { if !$0 { erase = nil } }), presenting: erase) { k in Button("Back up, then delete", role: .destructive) { do { let u = try app.clear(k); note = "Deleted. A copy is at \(u.path.replacing(NSHomeDirectory(), with: "~"))." } catch { note = "Nothing was deleted. \(error)" } }; Button("Keep everything", role: .cancel) {} } message: { k in Text("\(app.amount(k)) will be removed from \(app.profile.name). Files in your workspace folder stay.") } }
    private var old: URL? { let u = app.workspace.deletingLastPathComponent().appending(path: "LiveCompiler"); return FileManager.default.fileExists(atPath: u.path) ? u : nil }
    private func look(_ u: URL) { items = Workspace.preview(from: u, to: app.workspace); from = u }
    private func stamp() -> String { "\(app.profile.name) \(app.now.formatted(.iso8601.year().month().day()))" }
    private func backup() { let p = NSSavePanel(); p.nameFieldStringValue = "\(stamp()).codemastery"; guard p.runModal() == .OK, let u = p.url else { return }; app.studio.saveAll(); do { let m = try Backup.export(app.profile, to: u); note = "Backed up and checked: \(m.counts["events"] ?? 0) study events, \(m.counts["notes"] ?? 0) notes, \(m.counts["documents"] ?? 0) programs." } catch { note = "The backup did not finish. \(error)" } }
    private func restore() { let p = NSOpenPanel(); p.canChooseDirectories = true; p.treatsFilePackagesAsDirectories = false; p.message = "Choose a backup"; guard p.runModal() == .OK, let u = p.url else { return }; do { let m = try Backup.verify(u); var n = "\(m.profile) restored", i = 2; while Profile.names().contains(n) { n = "\(m.profile) restored \(i)"; i += 1 }; _ = try Backup.restore(u, as: n); note = "Restored as “\(n)”. Nothing you had was replaced. Switch to it above when you are ready." } catch { note = "Nothing was restored. \(error)" } }
    private func locked() { let p = NSSavePanel(); p.nameFieldStringValue = "\(stamp()) locked.dmg"; guard p.runModal() == .OK, let u = p.url else { return }; app.studio.saveAll(); let w = pass; pass = ""; Task { note = "Making the locked copy"; do { try await app.lockedBackup(to: u, password: w); note = "Made and opened once to check it. To restore, open the image and choose the backup inside." } catch { note = "The locked copy was not made. \(error)" } } }
}
extension AppModel {
    func guest() { let u = Paths.caches.appending(path: "Guest-\(UUID().uuidString)"); if let p = try? Profile(name: "Guest", root: u) { use(p, remember: false); toast = "You are a guest. Nothing you do is kept after the app closes." } }
    func amount(_ k: String) -> String { switch k { case "notes": "\(profile.notes().count) notes"; case "programs": "\(studio.docs.count) programs"; default: "\(attempts.count) attempts and \(profile.mistakes().count) mistakes" } }
    /// Always leaves a verified copy behind before anything goes.
    func clear(_ k: String) throws -> URL {
        studio.saveAll(); let u = Paths.ensure(Paths.support.appending(path: "Safety copies")).appending(path: "\(profile.name) before clearing \(Int(now.timeIntervalSince1970)).codemastery"); _ = try Backup.export(profile, to: u); try profile.clear(k)
        if k == "programs" { studio.reload() }; benches = [:]; refresh(); return u
    }
    func lockedBackup(to dst: URL, password: String) async throws {
        let fm = FileManager.default, tmp = Paths.ensure(Paths.caches.appending(path: "lock-\(UUID().uuidString)")); defer { try? fm.removeItem(at: tmp) }; guard !fm.fileExists(atPath: dst.path) else { throw DBError(description: "A file already has that name.") }
        _ = try Backup.export(profile, to: tmp.appending(path: "\(profile.name).codemastery"))
        func hd(_ a: [String]) async -> ProcessOutcome { await SupervisedProcess(ProcessSpec("/usr/bin/hdiutil", a, environment: ToolLocator.baseEnvironment, directory: Paths.caches, input: .data(Data(password.utf8)), wall: 120)).run() }
        let r = await hd(["create", "-encryption", "AES-256", "-stdinpass", "-srcfolder", tmp.path, "-volname", "Vajra backup", "-format", "UDZO", dst.path]); guard r.exitCode == 0 else { throw DBError(description: String(r.err.prefix(200))) }
        let v = await hd(["verify", "-stdinpass", dst.path]); guard v.exitCode == 0 else { try? fm.removeItem(at: dst); throw DBError(description: "The image did not pass its check.") }
    }
}

struct HealthPane: View {
    @Environment(AppModel.self) private var app
    @State private var sizes: [(String, Int)] = []
    @State private var report = ""
    var body: some View { VStack(alignment: .leading, spacing: 0) {
        row("App", "\(Bundle.main.infoDictionary?["CFBundleShortVersionString"] as? String ?? "development build")"); row("Memory used by the app", bytes(footprint())); row("Learning record", app.profile.db.integrity() == "ok" ? "Healthy, version \(app.profile.db.version)" : "Damaged. Restore a backup."); row("Lessons and problems", app.content.map { "\($0.index.lessons.count) lessons, \($0.index.exercises.count) problems, \($0.index.labs.count) labs" } ?? "Not found"); row("Not yet checked by a machine", "\(app.content?.index.exercises.count { !$0.verified } ?? 0)"); row("Network", "The app never connects to anything."); row("Workspace", app.workspace.path.replacing(NSHomeDirectory(), with: "~"))
        SectionTitle("Space"); ForEach(sizes, id: \.0) { row($0.0, bytes($0.1)) }; Button("Empty the build and run caches") { for u in [Paths.builds, Paths.runs] { for f in (try? FileManager.default.contentsOfDirectory(at: u, includingPropertiesForKeys: nil)) ?? [] { try? FileManager.default.removeItem(at: f) } }; measure() }.buttonStyle(QuietButton()).padding(.top, 8).disabled(app.studio.busy).help("Your programs and record are not touched.")
        SectionTitle("Report a problem"); Text("This is everything the report contains. Your programs, input, notes and name are left out. It goes nowhere unless you send it.").font(Type.body(13)).foregroundStyle(Ink.second).fixedSize(horizontal: false, vertical: true); Text(report).font(Type.code(12)).textSelection(.enabled).padding(12).frame(maxWidth: .infinity, alignment: .leading).background(RoundedRectangle(cornerRadius: 12).fill(Ink.fill)).padding(.vertical, 8); Button("Copy the report") { NSPasteboard.general.clearContents(); NSPasteboard.general.setString(report, forType: .string) }.buttonStyle(QuietButton())
        SectionTitle("Safe start"); Text("Hold ⌥ while opening the app to start with added languages, language servers and Live switched off.").font(Type.body(13)).foregroundStyle(Ink.second)
    }.onAppear(perform: measure) }
    private func row(_ a: String, _ b: String) -> some View { HStack(alignment: .firstTextBaseline) { Text(a).font(Type.body(14)); Spacer(); Text(b).font(Type.body(13.5)).foregroundStyle(Ink.second).multilineTextAlignment(.trailing).textSelection(.enabled) }.padding(.vertical, 6) }
    private func measure() {
        func size(_ u: URL) -> Int { var n = 0; if let e = FileManager.default.enumerator(at: u, includingPropertiesForKeys: [.totalFileAllocatedSizeKey]) { for case let f as URL in e { n += (try? f.resourceValues(forKeys: [.totalFileAllocatedSizeKey]).totalFileAllocatedSize) ?? 0 } }; return n }
        sizes = [("Built programs", size(Paths.builds)), ("Run folders", size(Paths.runs)), ("Learning records", size(Paths.support))]
        let v = ProcessInfo.processInfo; report = "Vajra \(Bundle.main.infoDictionary?["CFBundleShortVersionString"] as? String ?? "development")\nmacOS \(v.operatingSystemVersionString)\nMemory \(bytes(Int(v.physicalMemory))), \(v.processorCount) cores\nApp memory \(bytes(footprint()))\nRecord \(app.profile.db.integrity()), schema \(app.profile.db.version)\nScheduler version \(SchedulerSettings.version)\nContent \(app.content?.index.exercises.count ?? 0) problems, \(app.content?.index.lessons.count ?? 0) lessons\n" + app.profile.get("probes", [String: AdapterProbe]()).sorted { $0.key < $1.key }.map { "\($0.key): \($0.value.passed ? "works" : "does not work")" }.joined(separator: "\n")
    }
}
