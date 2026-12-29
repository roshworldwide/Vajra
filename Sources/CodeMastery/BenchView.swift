import AppKit
import MasteryCore
import SwiftUI

struct LabView: View { @Environment(AppModel.self) private var app; let id: String
    var body: some View { if let l = app.content?.lab(id) { BenchView(m: app.workbench(id) { .lab(l) }).id(id) } else { EmptyNote(title: "Lab not found", detail: "\(id) is not in this content pack.", action: ("Back to Projects", { app.route = .projects })) } } }
struct ProjectView: View { @Environment(AppModel.self) private var app; let id: String
    var body: some View { if let p = app.content?.projects().first(where: { $0.id == id }) { BenchView(m: app.workbench(id) { .project(p) }).id(id) } else { EmptyNote(title: "Project not found", detail: "\(id) is not in this content pack.", action: ("Back to Projects", { app.route = .projects })) } } }

struct BenchView: View {
    @Environment(AppModel.self) private var app
    @Bindable var m: BenchModel
    enum Side: String, CaseIterable { case brief = "Brief", checks = "Checks", changes = "Changes", map = "Map", review = "Review" }
    @State private var side = Side.brief
    @State private var naming = ""
    @State private var adding = false
    var body: some View {
        VStack(spacing: 0) {
            HStack(spacing: 14) {
                Button { m.saveAll(); app.route = .projects } label: { Image(systemName: "chevron.left").font(.system(size: 12, weight: .semibold)) }.buttonStyle(BareButton()).accessibilityLabel("Back to Projects")
                Text(m.title).font(Type.body(13, .semibold)).lineLimit(1); Text("\(m.minutes) min").font(Type.body(12)).foregroundStyle(Ink.third); if m.st.passed { Label("Done", systemImage: "checkmark").font(Type.body(12)).foregroundStyle(Ink.pass) }; Spacer()
                if !m.busy.isEmpty { Text(m.busy).font(Type.body(12)).foregroundStyle(Ink.second) }
                Menu { Button("Show folder in Finder") { if let f = m.bench?.folder { NSWorkspace.shared.activateFileViewerSelecting([f]) } }; Button("Start over in a new copy") { Task { await m.fresh() } } } label: { Image(systemName: "ellipsis") }.menuStyle(.borderlessButton).menuIndicator(.hidden).fixedSize().accessibilityLabel("More")
                if !m.readsOnly { Button("Run file") { Task { await m.run() } }.buttonStyle(QuietButton()).keyboardShortcut("r").disabled(!m.busy.isEmpty) }
                Button(m.readsOnly ? "Check my answers" : m.project == nil ? "Submit" : "Check milestone") { side = m.readsOnly ? .brief : .checks; Task { await m.submit() } }.buttonStyle(PrimaryButton()).disabled(!m.busy.isEmpty)
            }.padding(.leading, app.lead(24)).padding(.trailing, 20).frame(height: 52)
            if let f = m.failure { Label(f, systemImage: "exclamationmark.triangle").font(Type.body(13)).foregroundStyle(Ink.fail).padding(8) }
            HStack(spacing: 0) {
                tree.frame(width: app.narrow ? 140 : 176)
                VStack(spacing: 0) {
                    if let f = m.file { HStack { Text(f).font(Type.body(12)).foregroundStyle(Ink.second); if !m.editable(f) { Text("Read only").font(Type.body(12)).foregroundStyle(Ink.third) }; Spacer() }.padding(.horizontal, 20).padding(.top, 4); EditorHost(controller: m.editor(f)).id(f) } else { Spacer() }
                    if let o = m.out { VStack(alignment: .leading, spacing: 6) { HStack { Text("Output").font(Type.body(12)).foregroundStyle(Ink.second); Spacer(); Button { m.out = nil } label: { Image(systemName: "xmark") }.buttonStyle(BareButton()).accessibilityLabel("Close output") }; ScrollView { Text(o).font(Type.code(12.5)).textSelection(.enabled).frame(maxWidth: .infinity, alignment: .leading) } }.padding(16).frame(height: 200).hairline(.top) }
                }.frame(maxWidth: .infinity).hairline(.leading)
                VStack(alignment: .leading, spacing: 0) { Tabs(items: Side.allCases.map { ($0, $0.rawValue) }, selection: $side).padding(.horizontal, 24).padding(.vertical, 10); pane }.frame(width: app.narrow ? 360 : 410).hairline(.leading)
            }
        }.task { await m.load() }.onDisappear { m.saveAll() }
    }
    private var tree: some View {
        ScrollView { VStack(alignment: .leading, spacing: 0) {
            ForEach(m.files, id: \.self) { f in Button { m.open(f) } label: { HStack(spacing: 6) { Text((f as NSString).lastPathComponent).font(Type.body(13)).foregroundStyle(m.editable(f) ? Ink.text : Ink.second).lineLimit(1); if f.contains("/") { Text((f as NSString).deletingLastPathComponent).font(Type.body(11)).foregroundStyle(Ink.third).lineLimit(1) }; Spacer(minLength: 0); if m.changed.contains(f) { Circle().fill(Ink.peach).frame(width: 6, height: 6).accessibilityLabel("Changed") } } }.buttonStyle(RowButton(selected: m.file == f)).help(f) }
            if adding { TextField("name.py", text: $naming).textFieldStyle(.plain).font(Type.body(13)).padding(10).onSubmit { m.create(naming); naming = ""; adding = false } } else if !m.readsOnly { Button { adding = true } label: { Label("New file", systemImage: "plus").font(Type.body(12)).foregroundStyle(Ink.third) }.buttonStyle(RowButton()) }
        }.padding(.horizontal, 8).padding(.top, 6) }
    }
    @ViewBuilder private var pane: some View {
        ScrollView { VStack(alignment: .leading, spacing: 16) { switch side { case .brief: BriefPane(m: m); case .checks: ChecksPane(m: m); case .changes: ChangesPane(m: m); case .map: MapPane(m: m); case .review: ReviewPane(m: m) } }.padding(.horizontal, 24).padding(.top, 12).padding(.bottom, 40).frame(maxWidth: .infinity, alignment: .leading) }.id(side)
    }
}

struct BriefPane: View {
    @Environment(AppModel.self) private var app
    @Bindable var m: BenchModel
    var body: some View {
        if let l = m.lab {
            Markdown(l.ticket, size: 14.5); if !m.sealed { Rich(l.objective, 13).foregroundStyle(Ink.second) }
            if !l.questions.isEmpty { ForEach(l.questions) { q in LabQuestion(q: q, pick: Binding(get: { m.st.answers[q.id] }, set: { m.st.answers[q.id] = $0; m.st.graded = false }), answer: m.st.graded ? m.secret?.answers.first { $0.id == q.id } : nil) } }
        } else if let p = m.project {
            Markdown(p.story, size: 14.5)
            VStack(alignment: .leading, spacing: 0) { ForEach(Array(p.milestones.enumerated()), id: \.offset) { i, x in
                VStack(alignment: .leading, spacing: 8) { HStack(spacing: 10) { Image(systemName: i < m.st.milestone ? "checkmark.circle.fill" : i == m.st.milestone ? "circle.inset.filled" : "circle").foregroundStyle(i < m.st.milestone ? Ink.pass : i == m.st.milestone ? Ink.ion : Ink.third); Text(x.title).font(Type.body(14, i == m.st.milestone ? .semibold : .regular)) }; if i == m.st.milestone { Markdown(x.brief, size: 14) } }.padding(.vertical, 8)
            } }
            if m.st.milestone >= p.milestones.count, let k = p.maintenance { VStack(alignment: .leading, spacing: 8) { Text("A later request").font(Type.body(15, .semibold)); Markdown(k.brief, size: 14) } }
            Disclosure(title: "Limits", text: p.constraints); Disclosure(title: "Design choices", text: p.design_choices); Disclosure(title: "When it breaks", text: p.debugging); Disclosure(title: "Make it easier to change", text: p.refactor)
            if !p.extensions.isEmpty { Disclosure(title: "Take it further", text: p.extensions.map { "- \($0)" }.joined(separator: "\n")) }
        }
        if !m.readsOnly {
            VStack(alignment: .leading, spacing: 10) {
                Text("Before you edit").font(Type.body(15, .semibold))
                field("What do you know?", $m.st.know); field("What are you unsure about?", $m.st.unsure); field("Which one cheap check would tell two explanations apart?", $m.st.test)
                Text("Which files will change?").font(Type.body(13)).foregroundStyle(Ink.second)
                FlowMarksLayout(spacing: 6) { ForEach(m.files.filter(m.editable), id: \.self) { f in Button((f as NSString).lastPathComponent) { if m.st.impact.remove(f) == nil { m.st.impact.insert(f) } }.buttonStyle(QuietButton(tint: m.st.impact.contains(f) ? Ink.ion : Ink.text)) } }
            }.padding(.top, 8)
        }
        if m.lab != nil {
            VStack(alignment: .leading, spacing: 10) {
                Text("Help, one step at a time").font(Type.body(15, .semibold))
                ForEach(Array(m.hints.enumerated()), id: \.offset) { i, h in HStack(alignment: .firstTextBaseline, spacing: 10) { Text("\(i + 1)").font(Type.code(12)).foregroundStyle(Ink.ion); Rich(h, 14) } }
                HStack(spacing: 12) { Button(m.hints.isEmpty ? "Give me one hint" : "Another hint") { m.hint() }.buttonStyle(QuietButton()); Button("Show the full solution") { m.reveal() }.buttonStyle(BareButton()).font(Type.body(13)) }
                Toggle("I had help outside the app", isOn: $m.st.outside).toggleStyle(.checkbox).font(Type.body(13)).foregroundStyle(Ink.second)
                if m.sealed { Text("This one is meant to be done alone. Help is still here if you want it, and it is recorded as help.").font(Type.body(12)).foregroundStyle(Ink.third).fixedSize(horizontal: false, vertical: true) }
                if m.st.revealed, let s = m.secret { Markdown(s.notes, size: 14); ForEach(s.solution.sorted { $0.key < $1.key }, id: \.key) { f, c in Disclosure2(title: f) { DiffView(old: m.start[f] ?? "", new: c).frame(height: 280) } } }
            }.padding(.top, 8)
        }
    }
    private func field(_ l: String, _ t: Binding<String>) -> some View { TextField(l, text: t, axis: .vertical).textFieldStyle(.plain).font(Type.body(14)).padding(11).background(RoundedRectangle(cornerRadius: 11).fill(Ink.fill)) }
}
struct Disclosure2<C: View>: View { let title: String; @ViewBuilder var content: () -> C; @State private var open = false; var body: some View { DisclosureGroup(title, isExpanded: $open) { content() }.font(Type.body(14, .medium)) } }
struct LabQuestion: View { let q: Question; @Binding var pick: Int?; let answer: SealedLab.Answer?
    var body: some View { VStack(alignment: .leading, spacing: 6) { Rich(q.q, 14.5).fontWeight(.medium).fixedSize(horizontal: false, vertical: true)
        ForEach(Array(q.options.enumerated()), id: \.offset) { i, o in Button { pick = i } label: { HStack(alignment: .firstTextBaseline, spacing: 10) { Image(systemName: answer.map { $0.answer == o ? "checkmark.circle.fill" : pick == i ? "xmark.circle.fill" : "circle" } ?? (pick == i ? "circle.inset.filled" : "circle")).foregroundStyle(answer.map { $0.answer == o ? Ink.pass : pick == i ? Ink.fail : Ink.third } ?? (pick == i ? Ink.ion : Ink.third)); Rich(o, 14).multilineTextAlignment(.leading) } }.buttonStyle(RowButton(selected: pick == i)) }.padding(.leading, -12)
        if let a = answer { Rich(a.why, 13).foregroundStyle(Ink.second).fixedSize(horizontal: false, vertical: true) } }.padding(.top, 8) } }

struct ChecksPane: View {
    @Bindable var m: BenchModel
    @State private var open: String?
    var body: some View {
        if m.visibleScript != nil { Button("Run the visible checks") { Task { await m.check() } }.buttonStyle(QuietButton()).disabled(!m.busy.isEmpty) }
        if let p = m.pipeline {
            HStack(spacing: 10) { Image(systemName: p.verdict == .passed ? "checkmark" : p.verdict == .waiting ? "circle.dotted" : "arrow.uturn.left"); Text(p.verdict == .passed ? "Ready to ship" : p.verdict == .waiting ? "Checking" : "Not ready yet") }.font(Type.display(24)).foregroundStyle(p.verdict == .passed ? Ink.pass : p.verdict == .waiting ? Ink.second : Ink.warn)
            VStack(alignment: .leading, spacing: 0) { ForEach(p.stages) { s in
                Button { withAnimation(.settle) { open = open == s.id ? nil : s.id } } label: { VStack(alignment: .leading, spacing: 8) {
                    HStack(spacing: 12) { Image(systemName: ["waiting": "circle", "running": "circle.dotted", "passed": "checkmark.circle.fill", "failed": "xmark.circle.fill", "skipped": "minus.circle", "blocked": "pause.circle"][s.state.rawValue] ?? "circle").foregroundStyle(s.state == .passed ? Ink.pass : s.state == .failed ? Ink.fail : s.state == .running ? Ink.ion : Ink.third); Text(s.title).font(Type.body(14)); if !s.required { Text("optional").font(Type.body(11.5)).foregroundStyle(Ink.third) }; Spacer(); if s.seconds > 0 { Text(ms(s.seconds)).font(Type.body(12)).monospacedDigit().foregroundStyle(Ink.third) } }
                    if open == s.id || s.state == .failed, !s.log.isEmpty { Text(s.log).font(Type.code(12)).foregroundStyle(Ink.second).textSelection(.enabled).multilineTextAlignment(.leading).fixedSize(horizontal: false, vertical: true) }
                } }.buttonStyle(RowButton(selected: open == s.id)) } }.padding(.leading, -12)
            if let a = m.outcome { Text(a.outcome == .passed ? (a.help == .none && !a.outsideHelp ? "Counted as done on your own." : "Counted as done with help.") : a.outcome == .toolFailure ? "A tool was missing, so this does not count against you." : "Counted as a try. Nothing is lost.").font(Type.body(13)).foregroundStyle(Ink.second) }
        } else if let v = m.visible {
            ForEach(v.lines) { l in HStack(alignment: .firstTextBaseline, spacing: 10) { Image(systemName: l.passed ? "checkmark" : "xmark").foregroundStyle(l.passed ? Ink.pass : Ink.fail); VStack(alignment: .leading, spacing: 3) { Text(l.name).font(Type.body(14)); if !l.reason.isEmpty { Text(l.reason).font(Type.code(12)).foregroundStyle(Ink.second).textSelection(.enabled) } } } }
            if v.lines.isEmpty { Text(v.log).font(Type.code(12)).textSelection(.enabled) }
        } else { Text(m.visibleScript == nil ? "There are no visible checks. Decide what should be true, then submit." : "Run the visible checks as often as you like. Submitting also runs held-out checks in a clean folder.").font(Type.body(14)).foregroundStyle(Ink.second).fixedSize(horizontal: false, vertical: true) }
        if m.st.passed, let c = m.lab == nil ? nil : (m.secret ?? (try? m.app.content?.sealed(lab: m.id, for: .review)))?.change_request, !c.isEmpty { VStack(alignment: .leading, spacing: 8) { Text("Then the request changed").font(Type.body(15, .semibold)); Markdown(c, size: 14) }.padding(.top, 14) }
    }
}
/// A unified diff with readable colour and signs.
struct PatchView: View { let text: String
    var body: some View { ScrollView(.horizontal) { VStack(alignment: .leading, spacing: 0) { ForEach(Array(text.components(separatedBy: "\n").prefix(1200).enumerated()), id: \.offset) { _, l in
        let add = l.hasPrefix("+") && !l.hasPrefix("+++"), cut = l.hasPrefix("-") && !l.hasPrefix("---"), head = l.hasPrefix("diff ")
        if l.hasPrefix("index ") || l.hasPrefix("---") || l.hasPrefix("+++") || l.hasPrefix("new file") { EmptyView() } else { Text(head ? String(l.split(separator: " ").last?.dropFirst(2) ?? "") : l.isEmpty ? " " : l).font(head ? Type.body(13, .semibold) : Type.code(12)).foregroundStyle(head || add || cut ? Ink.text : l.hasPrefix("@@") ? Ink.ice : Ink.second).padding(.top, head ? 12 : 0).padding(.horizontal, 8).padding(.vertical, 1.5).frame(minWidth: 350, alignment: .leading).background(add ? Ink.pass.opacity(0.12) : cut ? Ink.fail.opacity(0.12) : .clear) } } }.textSelection(.enabled) } } }
struct ChangesPane: View {
    @Bindable var m: BenchModel
    @State private var message = ""
    var body: some View {
        let extra = m.changed.subtracting(m.st.impact).sorted(), missed = m.st.impact.subtracting(m.changed).sorted()
        if m.diff.isEmpty { Text("Nothing has changed since the last saved point.").font(Type.body(14)).foregroundStyle(Ink.second) } else {
            HStack { TextField("What does this change do?", text: $message).textFieldStyle(.plain).font(Type.body(14)).padding(10).background(RoundedRectangle(cornerRadius: 10).fill(Ink.fill)); Button("Save point") { let t = message; message = ""; Task { await m.commit(t) } }.buttonStyle(QuietButton()).disabled(message.isEmpty) }
            if !m.st.impact.isEmpty { VStack(alignment: .leading, spacing: 4) { if !extra.isEmpty { Text("Changed but not predicted: \(extra.joined(separator: ", "))") }; if !missed.isEmpty { Text("Predicted but untouched: \(missed.joined(separator: ", "))") }; if extra.isEmpty && missed.isEmpty { Text("Exactly the files you predicted.") } }.font(Type.body(13)).foregroundStyle(Ink.second) }
            ForEach(flags, id: \.self) { Label($0, systemImage: "eye").font(Type.body(13)).foregroundStyle(Ink.warn) }
            PatchView(text: m.diff)
        }
        Text("History").font(Type.body(15, .semibold)).padding(.top, 10)
        ForEach(m.log) { l in Button { Task { m.shown = (l.message, await m.bench?.show(l.id) ?? "") } } label: { HStack { Text(l.message).font(Type.body(13)).lineLimit(1); Spacer(); Text(l.id).font(Type.code(11)).foregroundStyle(Ink.third) } }.buttonStyle(RowButton()).contextMenu { Button("Run the open file as it was here") { Task { await m.run(at: l) } } }.overlay(alignment: .trailing) { Button { Task { await m.run(at: l) } } label: { Image(systemName: "play") }.buttonStyle(BareButton()).help("Run the open file as it was here").accessibilityLabel("Run the open file at \(l.message)").padding(.trailing, 62) } }.padding(.leading, -12)
            .sheet(isPresented: Binding(get: { m.shown != nil }, set: { if !$0 { m.shown = nil } })) { VStack(alignment: .leading) { HStack { Text(m.shown?.title ?? "").font(Type.body(15, .semibold)); Spacer(); Button("Done") { m.shown = nil }.buttonStyle(QuietButton()).keyboardShortcut(.cancelAction) }; ScrollView { PatchView(text: m.shown?.text ?? "") } }.padding(20).frame(width: 760, height: 560) }
    }
    /// Things worth a second look. They are prompts, never a verdict.
    private var flags: [String] {
        let l = m.diff.components(separatedBy: "\n"), cut = l.filter { $0.hasPrefix("-") && !$0.hasPrefix("---") }, add = l.filter { $0.hasPrefix("+") && !$0.hasPrefix("+++") }; var o: [String] = []
        if cut.count(where: { $0.contains("assert") || $0.contains("def test") }) > add.count(where: { $0.contains("assert") || $0.contains("def test") }) { o.append("A test was removed. Is that intended?") }
        if add.count + cut.count > 150 { o.append("This is a large change. Could it be two?") }
        if cut.contains(where: { $0.firstMatch(of: /^-def ([a-z]\w*)\(/) != nil }) { o.append("A function signature changed. Check everyone who calls it.") }
        return o
    }
}
struct MapPane: View {
    @Bindable var m: BenchModel
    @State private var symbols: [BenchChecks.Symbol] = []
    var body: some View {
        Group { if symbols.isEmpty { Text("No functions or types were found.").font(Type.body(14)).foregroundStyle(Ink.second) }
            ForEach(symbols) { s in Disclosure2(title: s.name) { VStack(alignment: .leading, spacing: 2) { link("\(s.file):\(s.line)", "defined"); ForEach(s.uses, id: \.self) { link($0, "used") }; if s.uses.isEmpty { Text("Nothing here calls it.").font(Type.body(12)).foregroundStyle(Ink.third) } }.padding(.top, 4) } } }
            .task(id: m.files) { if let b = m.bench { symbols = BenchChecks.symbols(b, m.files) } }
    }
    private func link(_ p: String, _ k: String) -> some View { Button { let f = p.split(separator: ":"); m.open(String(f[0])); m.editor(String(f[0])).reveal(line: Int(f[1]) ?? 1) } label: { HStack { Text(p).font(Type.code(12)); Text(k).font(Type.body(12)).foregroundStyle(Ink.third) } }.buttonStyle(BareButton()) }
}

/// Reviewing someone else's patch, handing work over, and rating it honestly.
struct ReviewPane: View {
    @Environment(AppModel.self) private var app
    @Bindable var m: BenchModel
    @State private var patches: [(id: String, files: [String: String], good: Bool, label: String)] = []
    @State private var proof: [String: String] = [:]
    var body: some View {
        if m.lab != nil {
            Text("Someone else's patch").font(Type.body(15, .semibold))
            if !m.st.passed { Text("After your own change passes, you review patches from simulated teammates for the same request. Some are fine.").font(Type.body(13.5)).foregroundStyle(Ink.second).fixedSize(horizontal: false, vertical: true) }
            else { ForEach(patches, id: \.id) { p in VStack(alignment: .leading, spacing: 10) {
                Text("Patch \(p.id)").font(Type.body(14, .semibold)); ForEach(p.files.sorted { $0.key < $1.key }, id: \.key) { f, c in Text(f).font(Type.body(12)).foregroundStyle(Ink.second); DiffView(old: m.start[f] ?? "", new: c).frame(height: 190).background(RoundedRectangle(cornerRadius: 12).fill(Ink.fill.opacity(0.5))) }
                if let v = m.st.reviews[p.id] { Text(v == p.good ? (p.good ? "Right. This patch is sound." : "Right. \(p.label)") : p.good ? "This one was sound. Looking unusual is not a defect." : "This one has a problem. \(p.label)").font(Type.body(14)).foregroundStyle(v == p.good ? Ink.pass : Ink.warn).fixedSize(horizontal: false, vertical: true)
                    if let s = proof[p.id] { Text(s).font(Type.code(12)).foregroundStyle(Ink.second).textSelection(.enabled) } else { Button("Run the checks on it") { Task { await prove(p) } }.buttonStyle(QuietButton()) }
                } else { HStack { Button("Accept") { m.st.reviews[p.id] = true }.buttonStyle(QuietButton()); Button("Ask for changes") { m.st.reviews[p.id] = false }.buttonStyle(QuietButton()) } }
            }.padding(.bottom, 12) } }
        }
        Text("Hand it over").font(Type.body(15, .semibold)).padding(.top, 6)
        TextEditor(text: $m.st.handoff).font(Type.body(14)).scrollContentBackground(.hidden).padding(8).frame(height: 170).background(RoundedRectangle(cornerRadius: 12).fill(Ink.fill)).overlay(alignment: .topLeading) { if m.st.handoff.isEmpty { Text("What changed, how you know it works, and what you would warn the next person about.").font(Type.body(14)).foregroundStyle(Ink.third).padding(14).allowsHitTesting(false) } }
        Text("Rate the evidence").font(Type.body(15, .semibold)).padding(.top, 6)
        ForEach(dims, id: \.id) { d in HStack { Text(d.title).font(Type.body(13)); Spacer(); Picker(d.title, selection: Binding(get: { m.st.ratings[d.id] ?? -1 }, set: { m.st.ratings[d.id] = $0 < 0 ? nil : $0 })) { Text("Not rated").tag(-1); Text("0 Absent").tag(0); Text("1 Major gaps").tag(1); Text("2 Routine case only").tag(2); Text("3 Meets it, with evidence").tag(3); Text("4 Holds under change").tag(4) }.labelsHidden().fixedSize() } }
        if m.project != nil { let s = Rubric.score(Dictionary(uniqueKeysWithValues: Rubric.dimensions.map { ($0.id, m.st.ratings[$0.id]) }), critical: m.pipeline?.verdict == .failed ? [.correctness] : []); Text("\(s.points.formatted()) of 100, rated by you. \(s.passed ? "This meets the bar of 75." : s.reasons.first ?? "")").font(Type.body(13)).foregroundStyle(Ink.second) } else { Text("A lab covers only these dimensions, so there is no overall score.").font(Type.body(12)).foregroundStyle(Ink.third) }
        Button("Export as a portfolio folder") { export() }.buttonStyle(QuietButton()).padding(.top, 6)
            .task(id: m.st.passed) { if m.st.passed, m.lab != nil, patches.isEmpty, let s = try? app.content?.sealed(lab: m.id, for: .review) { var g = SplitMix(UInt64(m.lab?.seed ?? 1) &+ 99); var p = s.wrong.prefix(2).map { ($0.files, false, $0.label) }; if !s.solution.isEmpty { p.append((s.solution, true, "")) }; p.shuffle(using: &g); patches = p.enumerated().map { (String(UnicodeScalar(UInt8(65 + $0))), $1.0, $1.1, $1.2) } } }
    }
    private var dims: [(id: String, title: String, weight: Double)] { m.lab.map { l in Rubric.dimensions.filter { l.dims.contains($0.id) } } ?? Rubric.dimensions }
    private func prove(_ p: (id: String, files: [String: String], good: Bool, label: String)) async {
        guard let h = try? app.content?.sealed(lab: m.id, for: .judging).heldout else { proof[p.id] = "This lab has no held-out checks to run."; return }
        proof[p.id] = "Running"; guard let b = try? await LabBench(id: "review", files: m.start.merging(p.files) { $1 }, root: Paths.runs) else { return }
        let r = await b.check(h, timeout: m.timeout); proof[p.id] = r.ok ? "Every held-out check passes." : BenchModel.text(.init(lines: r.lines.filter { !$0.passed }, verdict: r.verdict, log: r.log, seconds: r.seconds)); try? FileManager.default.removeItem(at: b.folder)
    }
    private func export() {
        let p = NSOpenPanel(); p.canChooseDirectories = true; p.canChooseFiles = false; p.canCreateDirectories = true; p.prompt = "Export here"; guard p.runModal() == .OK, let u = p.url, let b = m.bench else { return }
        let d = u.appending(path: "\(m.id) \(m.title)".replacing("/", with: "-")); let fm = FileManager.default
        guard !fm.fileExists(atPath: d.path) else { app.toast = "A folder with that name is already there. Nothing was changed."; return }
        do { Paths.ensure(d); for f in b.files() { let t = d.appending(path: "work/\(f)"); Paths.ensure(t.deletingLastPathComponent()); try fm.copyItem(at: b.folder.appending(path: f), to: t) }
            let checks = m.pipeline.map { $0.stages.map { "- \($0.title): \($0.state.rawValue)\n" }.joined() } ?? "Not submitted in this session.\n"
            try "# \(m.title)\n\nStarting files were supplied by Code Mastery. The changes in `changes.patch` are mine.\n\n## Hand-off\n\n\(m.st.handoff)\n\n## Checks\n\n\(checks)\n## My ratings\n\n\(m.st.ratings.sorted { $0.key < $1.key }.map { "- \($0.key): \($0.value) of 4\n" }.joined())".write(to: d.appending(path: "README.md"), atomically: true, encoding: .utf8)
            Task { let root = await b.git(["rev-list", "--max-parents=0", "HEAD"]).out.trimmingCharacters(in: .whitespacesAndNewlines); try? await b.git(["diff", "--no-color", root]).out.write(to: d.appending(path: "changes.patch"), atomically: true, encoding: .utf8); NSWorkspace.shared.activateFileViewerSelecting([d]) }
        } catch { app.toast = "Export stopped. \(error.localizedDescription)" }
    }
}

struct ProjectsView: View {
    @Environment(AppModel.self) private var app
    @State private var strand = "E01"
    var body: some View {
        if let c = app.content {
            ScrollView { VStack(alignment: .leading, spacing: 0) {
                Color.clear.frame(height: app.sidebar ? 0 : 34)
                PageTitle(title: "Projects", note: "Build something whole, or fix one thing in code you have never seen.")
                if !c.index.projects.isEmpty { LazyVGrid(columns: [GridItem(.adaptive(minimum: 300), spacing: 14)], spacing: 14) { ForEach(c.index.projects) { p in
                    let s = app.profile.get("bench.\(p.id)", BenchState())
                    Button { app.open(p.id) } label: { VStack(alignment: .leading, spacing: 8) { Text(p.title).font(Type.body(17, .semibold)).multilineTextAlignment(.leading); Text(p.kind == "capstone" ? "Grows over several sessions" : "About \(p.minutes / 60 > 0 ? "\(p.minutes / 60) h" : "\(p.minutes) min")").font(Type.body(13)).foregroundStyle(Ink.second); Spacer(minLength: 8); Text(s.folder.isEmpty ? "Start" : s.passed ? "Milestone \(s.milestone) done" : "Continue").font(Type.body(13, .medium)).foregroundStyle(Ink.ion) }.frame(maxWidth: .infinity, minHeight: 104, alignment: .topLeading).padding(18).background(RoundedRectangle(cornerRadius: 18).fill(Ink.fill)) }.buttonStyle(.plain)
                } } }
                SectionTitle("Labs"); HStack(alignment: .top, spacing: 28) {
                    VStack(alignment: .leading, spacing: 0) { ForEach(Band.strands) { b in let xs = c.index.labs.filter { $0.group == b.id }; Button { withAnimation(.settle) { strand = b.id } } label: { HStack { Text(b.title).font(Type.body(13.5, strand == b.id ? .semibold : .regular)).lineLimit(1); Spacer(); let n = xs.count { app.solved($0.id) }; if n > 0 { Text("\(n)/\(xs.count)").font(Type.body(11)).foregroundStyle(Ink.second) } } }.buttonStyle(RowButton(selected: strand == b.id)) } }.frame(width: 240)
                    VStack(alignment: .leading, spacing: 0) { ForEach(c.index.labs.filter { $0.group == strand }) { x in Button { app.open(x.id) } label: { HStack(spacing: 12) { Image(systemName: app.solved(x.id) ? "checkmark" : "circle").font(.system(size: 10)).foregroundStyle(app.solved(x.id) ? Ink.pass : Ink.third); VStack(alignment: .leading, spacing: 2) { Text(x.sealed && !app.solved(x.id) ? (x.slot == "transfer" ? "A different codebase" : "On your own") : x.title).font(Type.body(14.5)); Text(labKind(x.slot)).font(Type.body(12)).foregroundStyle(Ink.third) }; Spacer(); Text("\(x.minutes) min").font(Type.body(12)).foregroundStyle(Ink.third) } }.buttonStyle(RowButton()) } }.frame(maxWidth: .infinity)
                }.padding(.leading, -12)
            }.page(980) }
        } else { MissingContent() }
    }
}
extension AppModel { func workbench(_ id: String, _ job: () -> BenchModel.Job) -> BenchModel { if let b = benches[id] { return b }; let b = BenchModel(app: self, job: job()); benches[id] = b; return b } }
