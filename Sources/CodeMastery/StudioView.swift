import AppKit
import MasteryCore
import SwiftUI

/// Code on one side, what it does on the other, one light between them.
struct StudioView: View {
    @Environment(AppModel.self) private var app
    var exercise: Exercise?
    @State private var wide = true
    var body: some View {
        let s = app.studio!, told = exercise == nil && wide && app.settings.thread && app.settings.inspectorRight && s.tab == .output && s.doc.language != "sql"
        VStack(spacing: 0) {
            StudioHeader(s: s, exercise: exercise)
            if s.finding { FindBar(s: s).transition(.move(edge: .top).combined(with: .opacity)) }
            if let _ = s.conflict { ConflictBar(s: s) }
            if !s.doc.trusted { TrustBar(s: s) }
            StudioSplit(s: s, exercise: exercise)
            if let t = s.trace, !t.steps.isEmpty { Waveform(s: s, compact: told, trace: t).transition(.move(edge: .bottom).combined(with: .opacity)) }
            StudioFooter(s: s)
        }
        .animation(.settle, value: s.trace == nil).animation(.quick, value: s.finding)
        .onGeometryChange(for: Bool.self) { $0.size.width > StudioSplit.side } action: { wide = $0 }
        .overlay(alignment: .bottom) { if app.route == .playground && app.greeting && app.tourStep == nil && !app.focus { Welcome(s: s).padding(.horizontal, 20).padding(.bottom, 52) } }
    }
}

struct StudioSplit: View {
    @Environment(AppModel.self) private var app
    @Bindable var s: Studio
    var exercise: Exercise?
    /// Narrower than this, the result goes below the code.
    nonisolated static let side: CGFloat = 720
    @State private var drag: Double?
    var body: some View {
        GeometryReader { g in
            let side = app.settings.inspectorRight && g.size.width > Self.side
            let f = drag ?? app.settings.split, code = max(280, (g.size.width - 30) * f)
            if side {
                HStack(spacing: 0) {
                    EditorHost(controller: s.editor).frame(width: code)
                    WireView(state: s.wire).frame(width: 30).contentShape(Rectangle())
                        .overlay { Color.clear.contentShape(Rectangle()).pointerStyle(.columnResize).gesture(DragGesture(coordinateSpace: .named("split")).onChanged { drag = min(0.76, max(0.3, $0.location.x / g.size.width)) }.onEnded { _ in if let d = drag { app.settings.split = d }; drag = nil }).onTapGesture(count: 2) { withAnimation(.settle) { app.settings.split = 0.58 } } }
                        .accessibilityLabel("Resize editor and result").accessibilityAdjustableAction { app.settings.split = min(0.76, max(0.3, app.settings.split + ($0 == .increment ? 0.04 : -0.04))) }
                    Lens(s: s, exercise: exercise, beside: true).frame(maxWidth: .infinity, maxHeight: .infinity)
                }.overlayPreferenceValue(ThreadEnds.self) { e in GeometryReader { q in if !e.isEmpty { ThreadLines(s: s, ends: e, q: q, edge: code) } } }
            } else {
                VStack(spacing: 0) {
                    EditorHost(controller: s.editor).frame(height: g.size.height * 0.56)
                    Lens(s: s, exercise: exercise).frame(maxWidth: .infinity, maxHeight: .infinity).hairline(.top)
                }
            }
        }.coordinateSpace(.named("split"))
    }
}

// MARK: Header
struct StudioHeader: View {
    @Environment(AppModel.self) private var app
    @Bindable var s: Studio
    var exercise: Exercise?
    @State private var arguments = ""
    @State private var asking = false
    @State private var versions = false
    @State private var naming = false
    @State private var name = ""
    @State private var renamingSymbol = false
    @State private var newSymbol = ""
    var body: some View {
        HStack(spacing: 14) {
            if let e = exercise {
                Button { app.route = .problems } label: { Image(systemName: "chevron.left").font(.system(size: 12, weight: .semibold)).frame(width: 20, height: 28) }.buttonStyle(BareButton()).accessibilityLabel("Back to Problems").help("Back to Problems")
                Text(app.title(e)).font(Type.body(13, .semibold)).lineLimit(1)
                Text("\(e.minutes) min").font(Type.body(12)).foregroundStyle(Ink.third)
            } else { DocTabs(s: s) }
            Spacer(minLength: 8)
            LanguageMenu(s: s)
            if s.adapter.isExecutable {
                Button { s.toggleLive() } label: {
                    HStack(spacing: 6) { Circle().fill(s.doc.live ? Ink.ion : Ink.third.opacity(0.5)).frame(width: 6, height: 6); Text("Live").font(Type.body(12, .medium)) }.frame(minHeight: 28)
                }.buttonStyle(BareButton(active: s.doc.live)).help(s.livePaused ?? (s.doc.live ? "Runs a moment after you stop typing. Click to turn off." : "Turn on to run as you type.")).accessibilityLabel("Live").accessibilityValue(s.doc.live ? "On" : "Off")
            }
            Menu {
                Button("Run with arguments…") { asking = true }
                Button("Run in the console") { s.tab = .output; Task { await s.execute(.manual, interactive: true) } }
                Button("Run selection") { s.runSelection() }
                if s.adapter.check != nil { Button("Run with memory check") { s.tab = .output; Task { await s.execute(.check) } } }
                Button("Clean build") { Task { await Runner.shared.clearCaches(); await s.execute(.manual) } }
                Divider()
                Button("Visualize  \(app.label("visualize"))") { app.visualize() }
                Button("Compare languages") { app.tabs["reference"] = "Side by side"; app.route = .reference }
                Button("Format") { s.format() }
                Button("Debug") { s.debug() }
                Divider()
                Button("Find all uses") { s.findReferences() }
                Button("Parameter hints") { s.showSignature() }
                Button("Suggested fixes") { s.loadFixes() }
                Button("Rename symbol…") { newSymbol = s.editor.view.wordPrefix(); renamingSymbol = true }
                Divider()
                Button("Versions…") { versions = true }
                if exercise == nil {
                    Button("Rename…") { name = s.doc.title; naming = true }
                    Button("Move tab to its own window") { app.detach(s.doc.id) }
                }
                Divider()
                Button(app.settings.inspectorRight ? "Put result below" : "Put result on the right") { app.settings.inspectorRight.toggle() }
                if let p = s.doc.path { Button("Reveal in Finder") { NSWorkspace.shared.activateFileViewerSelecting([URL(filePath: p)]) } }
            } label: { Image(systemName: "ellipsis").font(.system(size: 13, weight: .semibold)).frame(width: 26, height: 28)}.menuStyle(.button).buttonStyle(BareButton()).menuIndicator(.hidden).fixedSize().menuName("More actions")
            RunButton(s: s)
        }
        .padding(.leading, app.lead(20)).padding(.trailing, 16).frame(height: 52)
        .sheet(isPresented: $versions) { VersionsSheet(s: s) }
        .alert("Run with arguments", isPresented: $asking) { TextField("First second \"third one\"", text: $arguments); Button("Run") { Task { await s.execute(.manual, arguments: splitArguments(arguments)) } }; Button("Cancel", role: .cancel) {} } message: { Text("Quotes keep words together. Nothing is sent through a shell.") }
        .alert("Rename", isPresented: $naming) { TextField("Name", text: $name); Button("Rename") { if !name.isEmpty { s.doc.title = name; s.persist() } }; Button("Cancel", role: .cancel) {} }
        .alert("Rename symbol", isPresented: $renamingSymbol) { TextField("New name", text: $newSymbol); Button("Preview") { s.prepareRename(to: newSymbol) }; Button("Cancel", role: .cancel) {} } message: { Text("Shows a diff before changing your code.") }
    }
}
/// Splits on spaces outside quotes. The pieces go to the program as an array.
func splitArguments(_ s: String) -> [String] {
    var out: [String] = [], cur = "", q: Character?, any = false
    for c in s { if let k = q { if c == k { q = nil } else { cur.append(c) } } else if c == "\"" || c == "'" { q = c; any = true } else if c == " " { if !cur.isEmpty || any { out.append(cur); cur = ""; any = false } } else { cur.append(c) } }
    if !cur.isEmpty || any { out.append(cur) }; return out
}
struct RunButton: View {
    @Bindable var s: Studio
    var body: some View {
        Button { s.busy ? s.stop() : s.run() } label: {
            HStack(spacing: 7) { Image(systemName: s.busy ? "stop.fill" : "play.fill").font(.system(size: 10, weight: .bold)).contentTransition(.symbolEffect(.replace)); Text(s.busy ? "Stop" : "Run") }.frame(minWidth: 46)
        }.buttonStyle(PrimaryButton()).disabled(!s.adapter.isExecutable && s.doc.language != "html").help(s.busy ? "Stop (⌘.)" : "Run (⌘↩)").animation(.quick, value: s.busy)
    }
}
struct DocTabs: View {
    @Environment(AppModel.self) private var app
    @Bindable var s: Studio
    var body: some View {
        ScrollView(.horizontal) {
            HStack(spacing: 20) {
                ForEach(s.tabs) { d in DocTab(s: s, d: d) }
                Menu {
                    ForEach(LanguageRegistry.primary + ["swift", "c", "javascript", "sql", "html", "markdown"], id: \.self) { l in if let a = LanguageRegistry.shared.adapter(l) { Button(a.name) { s.activate(s.new(l)) } } }
                } label: { Image(systemName: "plus").font(.system(size: 12, weight: .medium)).frame(width: 22, height: 28) }.menuStyle(.button).buttonStyle(BareButton()).menuIndicator(.hidden).fixedSize().menuName("New program")
            }
        }.scrollIndicators(.never).scrollClipDisabled(false)
    }
    struct DocTab: View {
        @Environment(AppModel.self) private var app
        @Bindable var s: Studio; let d: Doc
        @State private var hover = false
        var body: some View {
            let on = s.activeID == d.id
            HStack(spacing: 6) {
                Button { s.activate(d.id) } label: {
                    HStack(spacing: 5) { Text(d.title).font(Type.body(13, on ? .semibold : .regular)).lineLimit(1); if d.dirty { Circle().fill(Ink.warn).frame(width: 5, height: 5).accessibilityLabel("Edited") } }.frame(minHeight: 28)
                }.buttonStyle(BareButton(active: on))
                if hover && s.tabs.count > 1 { Button { s.close(d.id) } label: { Image(systemName: "xmark").font(.system(size: 9, weight: .bold)).frame(width: 16, height: 20) }.buttonStyle(BareButton()).accessibilityLabel("Close \(d.title)") }
            }.onHover { hover = $0 }.accessibilityAddTraits(on ? .isSelected : [])
                .contextMenu {
                    Button("Move to its own window") { app.detach(d.id) }
                    if s.tabs.count > 1 { Button("Close") { s.close(d.id) } }
                }
        }
    }
}
struct LanguageMenu: View {
    @Environment(AppModel.self) private var app
    @Bindable var s: Studio
    var body: some View {
        Menu {
            Section("Main") { ForEach(LanguageRegistry.primary, id: \.self) { pick($0) } }
            if s.doc.item == nil { Menu("All languages") { ForEach(LanguageRegistry.shared.adapters.filter { !LanguageRegistry.primary.contains($0.id) }.sorted { $0.name < $1.name }) { a in pick(a.id) } }
                Button("Languages on this Mac…") { app.route = .languages } }
        } label: { Text(s.adapter.name).font(Type.body(12, .medium)).frame(minHeight: 28) }.menuStyle(.button).buttonStyle(BareButton()).menuIndicator(.hidden).fixedSize().menuName("Language").accessibilityValue(s.adapter.name)
    }
    @ViewBuilder private func pick(_ id: String) -> some View { if let a = LanguageRegistry.shared.adapter(id) { Button { s.switchLanguage(id) } label: { if s.doc.language == id { Label(a.name, systemImage: "checkmark") } else { Text(a.name) } } } }
}

// MARK: Bars
struct FindBar: View {
    @Bindable var s: Studio
    @State private var q = ""
    @State private var r = ""
    @State private var regex = false
    @State private var cased = false
    @State private var info = ""
    @State private var replacing = false
    @FocusState private var on: Bool
    var body: some View {
        HStack(spacing: 12) {
            Image(systemName: "magnifyingglass").foregroundStyle(Ink.third)
            TextField("Find", text: $q).textFieldStyle(.plain).font(Type.code(13)).frame(minWidth: 120, maxWidth: 240).focused($on).onSubmit { go(1) }
            if replacing { TextField("Replace with", text: $r).textFieldStyle(.plain).font(Type.code(13)).frame(minWidth: 120, maxWidth: 220).onSubmit { one() } }
            Button { cased.toggle() } label: { Text("Aa").font(Type.code(12, .semibold)) }.buttonStyle(BareButton(active: cased)).help("Match case")
            Button { regex.toggle() } label: { Text(".*").font(Type.code(12, .semibold)) }.buttonStyle(BareButton(active: regex)).help("Regular expression")
            Text(info).font(Type.body(12)).foregroundStyle(Ink.third).monospacedDigit()
            Spacer()
            if replacing { Button("Replace") { one() }.buttonStyle(QuietButton()); Button("All \(count)") { all() }.buttonStyle(QuietButton()).disabled(count == 0) } else { Button("Replace…") { replacing = true }.buttonStyle(BareButton()) }
            Button { go(-1) } label: { Image(systemName: "chevron.up") }.buttonStyle(BareButton()).accessibilityLabel("Previous match")
            Button { go(1) } label: { Image(systemName: "chevron.down") }.buttonStyle(BareButton()).accessibilityLabel("Next match")
            Button { close() } label: { Image(systemName: "xmark") }.buttonStyle(BareButton()).keyboardShortcut(.cancelAction).accessibilityLabel("Close find")
        }.font(Type.body(12)).padding(.horizontal, 20).frame(height: 44).background(Ink.fill)
        .onAppear { on = true; let v = s.editor.view, t = (v.string as NSString).substring(with: v.selectedRange()); if !t.isEmpty, !t.contains("\n") { q = t }; refresh() }
        .onChange(of: q) { refresh() }.onChange(of: regex) { refresh() }.onChange(of: cased) { refresh() }.onDisappear { s.editor.highlight([]) }
    }
    private var found: [NSRange] { s.editor.find(q, regex: regex, cased: cased) }
    private var count: Int { found.count }
    private func refresh() { let f = found; s.editor.highlight(f); info = q.isEmpty ? "" : f.isEmpty ? (regex && s.editor.badPattern(q) ? "Pattern not finished" : "No matches") : "\(f.count) match\(f.count == 1 ? "" : "es")" }
    private func go(_ d: Int) {
        let f = found, at = s.editor.view.selectedRange(); guard !f.isEmpty else { return }
        let n = d > 0 ? f.first { $0.location > at.location || ($0.location == at.location && at.length == 0) } ?? f[0] : f.last { $0.location < at.location } ?? f.last!
        s.editor.view.setSelectedRange(n); s.editor.view.scrollRangeToVisible(n); s.editor.view.showFindIndicator(for: n); info = "\(f.firstIndex(of: n)! + 1) of \(f.count)"
    }
    private func one() { let at = s.editor.view.selectedRange(); if found.contains(at) { s.editor.replace([at], pattern: q, with: r, regex: regex, cased: cased) }; refresh(); go(1) }
    private func all() { let n = count; s.editor.replace(found, pattern: q, with: r, regex: regex, cased: cased); refresh(); info = "Replaced \(n). Undo brings them back." }
    private func close() { s.finding = false; s.focusEditor() }
}
struct ConflictBar: View {
    @Bindable var s: Studio
    var body: some View {
        HStack(spacing: 12) {
            Text("This file changed on disk while you were editing.").font(Type.body(13, .medium)); Spacer()
            Button("Keep both") { s.resolve("both") }.buttonStyle(PrimaryButton()); Button("Use mine") { s.resolve("mine") }.buttonStyle(QuietButton()); Button("Use disk") { s.resolve("disk") }.buttonStyle(QuietButton())
        }.padding(.horizontal, 20).frame(height: 50).background(Ink.warn.opacity(0.10))
    }
}
struct TrustBar: View {
    @Bindable var s: Studio
    var body: some View {
        HStack(spacing: 12) {
            Image(systemName: "lock").foregroundStyle(Ink.warn)
            Text("Read this code before you run it. Programs can read and change your files.").font(Type.body(13)).lineLimit(2); Spacer()
            Button("Trust and allow runs") { s.doc.trusted = true; s.persist() }.buttonStyle(QuietButton())
        }.padding(.horizontal, 20).padding(.vertical, 8).background(Ink.warn.opacity(0.08))
    }
}
struct StudioFooter: View {
    @Environment(AppModel.self) private var app
    @Bindable var s: Studio
    var body: some View {
        HStack(spacing: 16) {
            Text("Ln \(s.cursor.line), Col \(s.cursor.column)")
            Text(app.settings.spaces ? "\(app.settings.tabWidth) spaces" : "Tabs")
            if let r = s.result, !r.diagnostics.isEmpty { Text("\(r.diagnostics.count) \(r.diagnostics.count == 1 ? "problem" : "problems")").foregroundStyle(Ink.fail) }
            Spacer()
            Text(status)
            if app.settings.mode != .learn { Text(app.settings.mode.rawValue.capitalized).foregroundStyle(app.settings.mode == .exam ? Ink.warn : Ink.second) }
        }.font(Type.body(11)).monospacedDigit().foregroundStyle(Ink.third).padding(.horizontal, 20).frame(height: 28)
    }
    private var status: String {
        if s.busy { return switch s.phase { case .waiting, .preparing: "Preparing"; case .compiling: "Compiling"; case .running: "Running"; case .awaitingInput: "Waiting for input"; case .finished: "" } }
        if let p = s.livePaused, s.doc.live { return p }
        if s.doc.path == nil { return "Draft kept safely" }; return s.doc.dirty ? "Unsaved changes" : "Saved"
    }
}
struct Welcome: View {
    @Environment(AppModel.self) private var app
    @Bindable var s: Studio
    var body: some View {
        VStack(alignment: .leading, spacing: 11) {
            TourProgressBar(current: 0, total: Walkthrough.steps.count)
            VStack(alignment: .leading, spacing: 3) {
                Text("Change a number. Watch what happens.").font(Type.body(14, .semibold))
                Text("Everything runs on this Mac. Nothing leaves it.").font(Type.body(12)).foregroundStyle(Ink.second)
            }
            HStack(spacing: 10) {
                Button("Try a loop") { app.welcomed(); s.run() }.buttonStyle(PrimaryButton())
                Button("Take the tour") { app.startTour(from: 1) }.buttonStyle(QuietButton(tint: Ink.ion))
                Button("Open my code") { app.welcomed(); s.openPanel() }.buttonStyle(QuietButton())
                Spacer(minLength: 4)
                Button("Skip") { app.welcomed() }.buttonStyle(BareButton()).font(Type.body(13))
            }
        }
        .padding(.horizontal, 22).padding(.vertical, 16)
        .frame(maxWidth: 580)
        .background(RoundedRectangle(cornerRadius: 24, style: .continuous).fill(Ink.raised.opacity(0.97)))
        .overlay(RoundedRectangle(cornerRadius: 24, style: .continuous).strokeBorder(Ink.line))
        .shadow(color: .black.opacity(0.34), radius: 26, y: 10)
        .transition(.move(edge: .bottom).combined(with: .opacity))
    }
}
struct VersionsSheet: View {
    @Environment(\.dismiss) private var dismiss
    @Bindable var s: Studio
    @State private var pick: Int?
    var body: some View {
        let revs = s.versions
        VStack(alignment: .leading, spacing: 0) {
            HStack { Text("Versions").font(Type.display(20)); Spacer(); Button("Done") { dismiss() }.buttonStyle(QuietButton()).keyboardShortcut(.cancelAction) }.padding(20)
            HStack(spacing: 0) {
                ScrollView { VStack(alignment: .leading, spacing: 2) { ForEach(revs) { r in Button { pick = r.id } label: { VStack(alignment: .leading, spacing: 2) { Text(r.at.formatted(date: .abbreviated, time: .shortened)).font(Type.body(13)); if !r.label.isEmpty { Text(r.label).font(Type.body(11)).foregroundStyle(Ink.third) } } }.buttonStyle(RowButton(selected: pick == r.id)) } }.padding(8) }.frame(width: 210)
                Group {
                    if let r = revs.first(where: { $0.id == pick }) {
                        VStack(alignment: .leading, spacing: 0) { DiffView(old: r.body, new: s.doc.body); HStack { Text("Green lines are in the current version.").font(Type.body(12)).foregroundStyle(Ink.third); Spacer(); Button("Bring this version back") { s.editor.replaceAll(r.body); dismiss() }.buttonStyle(PrimaryButton()) }.padding(14) }
                    } else { EmptyNote(title: revs.isEmpty ? "No versions yet" : "Pick a version", detail: "A version is kept each time you press Run.") }
                }.frame(maxWidth: .infinity, maxHeight: .infinity).hairline(.leading)
            }.hairline(.top)
        }.frame(width: 860, height: 560).background(Ink.surface)
    }
}
struct DiffView: View {
    let old: String, new: String
    var body: some View {
        ScrollView([.vertical, .horizontal]) {
            LazyVStack(alignment: .leading, spacing: 0) {
                ForEach(Diff.lines(old, new)) { l in
                    HStack(spacing: 10) { Text(l.kind == .added ? "+" : l.kind == .removed ? "−" : " ").foregroundStyle(l.kind == .added ? Ink.pass : Ink.fail).frame(width: 12); Text(l.text.isEmpty ? " " : l.text).foregroundStyle(l.kind == .same ? Ink.second : Ink.text) }
                        .font(Type.code(12)).padding(.horizontal, 14).padding(.vertical, 2).frame(minWidth: 560, alignment: .leading).background(l.kind == .added ? Ink.pass.opacity(0.10) : l.kind == .removed ? Ink.fail.opacity(0.10) : .clear)
                }
            }.padding(.vertical, 10).textSelection(.enabled)
        }
    }
}

// MARK: Waveform
protocol TracePlayer: AnyObject, Observable { var step: Int { get set }; var playing: Bool { get }; var speed: Double { get set }; func play(); func stopPlaying(); func move(_ d: Int) }
extension Studio: TracePlayer {}
/// The shape of the run: time goes right, line numbers go down. A loop looks like a loop.
struct Waveform<S: TracePlayer>: View {
    let s: S
    var compact = false
    let trace: Trace
    @FocusState private var focused: Bool
    @State private var hover: Int?
    var body: some View {
        let n = trace.steps.count
        VStack(spacing: 4) {
            HStack(spacing: 12) {
                Button { s.play() } label: { Image(systemName: s.playing ? "pause.fill" : "play.fill").font(.system(size: 11, weight: .bold)).frame(width: 28, height: 28).background(Circle().fill(Ink.fill)).contentTransition(.symbolEffect(.replace)) }.buttonStyle(BareButton(active: true)).help(s.playing ? "Pause" : "Play the recorded run").accessibilityLabel(s.playing ? "Pause" : "Play the recorded run")
                if compact { Spacer() } else { Text(.init(trace.narration(at: s.step))).font(Type.body(13)).foregroundStyle(Ink.text).lineLimit(1).truncationMode(.tail).frame(maxWidth: .infinity, alignment: .leading) }
                Button { s.move(-1) } label: { Image(systemName: "chevron.left").frame(width: 22, height: 24) }.buttonStyle(BareButton()).disabled(s.step == 0).accessibilityLabel("Step back")
                Text("\(s.step + 1) of \(n)").font(Type.body(12)).monospacedDigit().foregroundStyle(Ink.second)
                Button { s.move(1) } label: { Image(systemName: "chevron.right").frame(width: 22, height: 24) }.buttonStyle(BareButton()).disabled(s.step >= n - 1).accessibilityLabel("Step forward")
                Menu { ForEach(compact ? [0.5, 1, 1.5, 3, 6, 12] : [1.0, 2, 3, 6, 12], id: \.self) { v in Button("\(v.formatted()) steps a second") { s.speed = v } } } label: { Text("\(s.speed.formatted())×").font(Type.body(12)).monospacedDigit() }.menuStyle(.button).buttonStyle(BareButton()).menuIndicator(.hidden).fixedSize().menuName("Playback speed")
            }
            GeometryReader { g in
                Canvas { c, size in draw(c, size) }
                    .contentShape(Rectangle())
                    .gesture(DragGesture(minimumDistance: 0).onChanged { v in s.stopPlaying(); go(Int((v.location.x / max(1, g.size.width) * Double(n - 1)).rounded())) })
                    .onContinuousHover { p in if case .active(let q) = p { hover = min(n - 1, max(0, Int((q.x / max(1, g.size.width) * Double(n - 1)).rounded()))) } else { hover = nil } }
            }.frame(height: 48)
                .focusable().focusEffectDisabled().focused($focused).onMoveCommand { s.move($0 == .left || $0 == .up ? -1 : 1) }
                .accessibilityElement().accessibilityLabel("Recorded run").accessibilityValue("Step \(s.step + 1) of \(n). \(trace.narration(at: s.step))").accessibilityAdjustableAction { s.move($0 == .increment ? 1 : -1) }
            if let t = trace.truncated { Text(t).font(Type.body(11)).foregroundStyle(Ink.warn).frame(maxWidth: .infinity, alignment: .leading) }
        }.padding(.horizontal, 20).padding(.top, 10).padding(.bottom, 4).hairline(.top)
    }
    private func go(_ i: Int) { let k = min(trace.steps.count - 1, max(0, i)); if k != s.step { NSHapticFeedbackManager.defaultPerformer.perform(.alignment, performanceTime: .now); s.step = k } }
    private func draw(_ c: GraphicsContext, _ z: CGSize) {
        let st = trace.steps, n = st.count; guard n > 0 else { return }
        let rows = Array(Set(st.map(\.line))).sorted(), rank = Dictionary(uniqueKeysWithValues: rows.enumerated().map { ($1, $0) }), top = max(1, rows.count - 1), deep = max(1, st.map(\.depth).max()!)
        func x(_ i: Int) -> CGFloat { n == 1 ? z.width / 2 : 5 + CGFloat(i) / CGFloat(n - 1) * (z.width - 10) }
        func y(_ i: Int) -> CGFloat { 7 + CGFloat(rank[st[i].line]!) / CGFloat(top) * (z.height - 14) - CGFloat(st[i].depth) / CGFloat(deep) * (deep > 2 ? 4 : 0) }
        let every = max(1, n / 1400)
        func path(_ a: Int, _ b: Int) -> Path { var p = Path(); guard a <= b else { return p }; p.move(to: CGPoint(x: x(a), y: y(a))); var last = a
            for i in stride(from: a + every, through: b, by: every) { let mx = (x(last) + x(i)) / 2; p.addCurve(to: CGPoint(x: x(i), y: y(i)), control1: CGPoint(x: mx, y: y(last)), control2: CGPoint(x: mx, y: y(i))); last = i }
            if last != b { p.addLine(to: CGPoint(x: x(b), y: y(b))) }; return p }
        let k = min(s.step, n - 1)
        c.stroke(path(k, n - 1), with: .color(Ink.third.opacity(0.45)), lineWidth: 1.5)
        let done = path(0, k), film = GraphicsContext.Shading.linearGradient(Gradient(colors: [Ink.ion.opacity(0.35), Ink.ion]), startPoint: CGPoint(x: x(0), y: 0), endPoint: CGPoint(x: max(x(0) + 1, x(k)), y: 0))
        c.drawLayer { l in l.addFilter(.blur(radius: 5)); l.opacity = 0.55; l.stroke(done, with: film, lineWidth: 3) }
        c.stroke(done, with: film, style: StrokeStyle(lineWidth: 1.8, lineCap: .round, lineJoin: .round))
        for i in 0..<n where st[i].output?.isEmpty == false || st[i].event == "exception" { let bad = st[i].event == "exception"; c.fill(Path(ellipseIn: CGRect(x: x(i) - 2, y: bad ? y(i) - 2 : z.height - 4, width: 4, height: 4)), with: .color(bad ? Ink.fail : Ink.text.opacity(0.7))) }
        if let h = hover, h != k { c.stroke(Path { $0.move(to: CGPoint(x: x(h), y: 2)); $0.addLine(to: CGPoint(x: x(h), y: z.height - 2)) }, with: .color(Ink.line), lineWidth: 1) }
        c.stroke(Path { $0.move(to: CGPoint(x: x(k), y: 0)); $0.addLine(to: CGPoint(x: x(k), y: z.height)) }, with: .color(Ink.text.opacity(0.35)), lineWidth: 1)
        c.fill(Path(ellipseIn: CGRect(x: x(k) - 5, y: y(k) - 5, width: 10, height: 10)), with: .color(Ink.text)); c.fill(Path(ellipseIn: CGRect(x: x(k) - 2.5, y: y(k) - 2.5, width: 5, height: 5)), with: .color(Ink.void))
        if focused { c.stroke(Path(roundedRect: CGRect(origin: .zero, size: z).insetBy(dx: 1, dy: 1), cornerRadius: 8), with: .color(Ink.ion.opacity(0.5)), lineWidth: 1) }
    }
}

extension EditorController {
    private func pattern(_ q: String, _ regex: Bool, _ cased: Bool) -> NSRegularExpression? { q.isEmpty ? nil : try? NSRegularExpression(pattern: regex ? q : NSRegularExpression.escapedPattern(for: q), options: cased ? [.anchorsMatchLines] : [.caseInsensitive, .anchorsMatchLines]) }
    func badPattern(_ q: String) -> Bool { (try? NSRegularExpression(pattern: q)) == nil }
    func find(_ q: String, regex: Bool, cased: Bool) -> [NSRange] { guard let p = pattern(q, regex, cased) else { return [] }; return p.matches(in: view.string, range: NSRange(location: 0, length: (view.string as NSString).length)).map(\.range).filter { $0.length > 0 } }
    func highlight(_ r: [NSRange]) {
        guard let lm = view.layoutManager else { return }
        lm.removeTemporaryAttribute(.backgroundColor, forCharacterRange: NSRange(location: 0, length: (view.string as NSString).length))
        for x in r.prefix(2000) { lm.addTemporaryAttribute(.backgroundColor, value: Ink.nsWarn.withAlphaComponent(0.28), forCharacterRange: x) }
    }
    /// Every replacement is one undo step.
    func replace(_ r: [NSRange], pattern q: String, with t: String, regex: Bool, cased: Bool) {
        guard let p = pattern(q, regex, cased), !r.isEmpty else { return }
        let s = view.string as NSString
        if r.count == 1 { let new = regex ? p.stringByReplacingMatches(in: s.substring(with: r[0]), range: NSRange(location: 0, length: r[0].length), withTemplate: t) : t; if view.shouldChangeText(in: r[0], replacementString: new) { view.textStorage?.replaceCharacters(in: r[0], with: NSAttributedString(string: new, attributes: view.typingAttributes)); view.didChangeText() }; return }
        replaceAll(p.stringByReplacingMatches(in: s as String, range: NSRange(location: 0, length: s.length), withTemplate: regex ? t : NSRegularExpression.escapedTemplate(for: t)))
    }
}
extension Studio {
    var versions: [Profile.Revision] { app.profile.revisions(document: doc.id) }
    func runSelection() {
        let v = editor.view, r = v.selectedRange(); guard r.length > 0 else { app.toast = "Select some code first."; return }
        guard ["python", "javascript", "typescript", "ruby", "bash", "zsh", "sql", "perl", "lua", "swift", "r", "julia"].contains(doc.language) else { app.toast = "A piece of \(adapter.name) cannot run alone. Run the whole file."; return }
        let part = (v.string as NSString).substring(with: r), pad = part.split(separator: "\n").filter { !$0.allSatisfy(\.isWhitespace) }.map { $0.prefix { $0 == " " }.count }.min() ?? 0
        let body = part.components(separatedBy: "\n").map { String($0.dropFirst(min(pad, $0.prefix { $0 == " " }.count))) }.joined(separator: "\n")
        activate(new(doc.language, body: body, title: "Selection", stdin: doc.stdin)); Task { await execute(.manual) }
    }
}
