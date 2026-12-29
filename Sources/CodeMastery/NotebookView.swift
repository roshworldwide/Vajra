import AppKit
import MasteryCore
import SwiftUI
import UniformTypeIdentifiers

enum NoteTemplate: String, CaseIterable {
    case blank = "Blank", algorithm = "Algorithm", bug = "Bug", decision = "Decision", concept = "Concept card", week = "Weekly review"
    var body: String { switch self {
    case .blank: ""
    case .algorithm: "## When it fits\n\n\n## The step that always holds\n\n\n## Code\n\n```python\n\n```\n\n## Cost\n\n| Size | Time | Memory |\n|---|---|---|\n| n |  |  |\n\n## Where it stops working\n\n"
    case .bug: "## What I saw\n\n\n## Smallest case\n\n```python\n\n```\n\n## First wrong state\n\n\n## Cause\n\n\n## A test that would have caught it\n\n"
    case .decision: "## The problem\n\n\n## Options\n\n- \n- \n\n## What I chose, and why\n\n\n## What would change my mind\n\n"
    case .concept: "Q: \nA: \n\n## In my own words\n\n\n## A small example\n\n```python\n\n```\n"
    case .week: "## What I can do now\n\n\n## What surprised me\n\n\n## One experiment for next week\n\n- [ ] \n"
    } }
}
struct NotebookView: View {
    @Environment(AppModel.self) private var app
    @State private var all: [Note] = []
    @State private var note: Note?
    @State private var query = ""
    @State private var editing = false
    @State private var bin = false
    @State private var outputs: [String: String] = [:]
    @State private var old: [(Int, Date, String)] = []
    @State private var save: Task<Void, Never>?
    var body: some View {
        HStack(spacing: 0) {
            VStack(alignment: .leading, spacing: 0) {
                HStack { TextField("Search notes", text: $query).textFieldStyle(.plain).font(Type.body(13)).padding(.horizontal, 12).frame(height: 32).background(Capsule(style: .circular).fill(Ink.fill)); Menu { ForEach(NoteTemplate.allCases, id: \.self) { t in Button(t.rawValue) { create(t) } } } label: { Image(systemName: "plus") }.menuStyle(.borderlessButton).menuIndicator(.hidden).fixedSize().accessibilityLabel("New note") }.padding(.horizontal, 14).padding(.top, 54).padding(.bottom, 10)
                ScrollView { VStack(alignment: .leading, spacing: 0) {
                    ForEach(folders, id: \.self) { f in
                        if !f.isEmpty { Text(f).font(Type.body(12, .medium)).foregroundStyle(Ink.second).padding(.leading, 12).padding(.top, 14).padding(.bottom, 4) }
                        ForEach(shown.filter { $0.folder == f }) { n in Button { select(n) } label: { VStack(alignment: .leading, spacing: 2) { HStack(spacing: 5) { if n.pinned { Image(systemName: "pin.fill").font(.system(size: 9)).foregroundStyle(Ink.peach) }; Text(n.title.isEmpty ? "Untitled" : n.title).font(Type.body(13.5, note?.id == n.id ? .semibold : .regular)).lineLimit(1) }; Text(n.updated.formatted(.relative(presentation: .named))).font(Type.body(11)).foregroundStyle(Ink.third) } }.buttonStyle(RowButton(selected: note?.id == n.id)) }
                    }
                }.padding(.horizontal, 10) }
                Toggle("Deleted notes", isOn: $bin).toggleStyle(.checkbox).font(Type.body(12)).foregroundStyle(Ink.second).padding(16)
            }.frame(width: 240)
            Group { if note != nil { page } else { EmptyNote(title: all.isEmpty ? "Your notebook" : "Pick a note", detail: "Write about what surprised you. Code inside a note can run, but only when you ask it to.", action: ("New note", { create(.blank) })) } }.frame(maxWidth: .infinity, maxHeight: .infinity).hairline(.leading)
        }
        .onAppear { reload(); if let id = app.noteID, let n = all.first(where: { $0.id == id }) { select(n) } else if note == nil { note = all.first; loadOld() } }.onChange(of: bin) { note = nil; reload() }.onDisappear(perform: store)
    }
    private var shown: [Note] { let q = query.lowercased(); return all.filter { q.isEmpty || $0.title.lowercased().contains(q) || $0.body.lowercased().contains(q) || $0.tags.contains { $0.lowercased().contains(q) } } }
    private var folders: [String] { Array(Set(shown.map(\.folder))).sorted() }
    private func reload() { all = app.profile.notes(includeDeleted: bin).filter { $0.deleted == bin } }
    private func select(_ n: Note) { store(); note = n; editing = n.body.isEmpty; outputs = [:]; app.noteID = n.id; loadOld() }
    private func create(_ t: NoteTemplate) { store(); bin = false; var k = t == .blank ? "New note" : t.rawValue, i = 2; let used = Set(app.profile.notes(includeDeleted: true).map(\.title)), base = k; while used.contains(k) { k = "\(base) \(i)"; i += 1 }; let n = Note(title: k, body: t.body); try? app.profile.save(n); reload(); note = all.first { $0.id == n.id }; editing = true }
    private func store() { save?.cancel(); guard let n = note, let was = all.first(where: { $0.id == n.id }), was != n else { return }; do { if was.title != n.title { var o = n; o.title = was.title; try app.profile.save(o); try app.profile.rename(o, to: n.title) } else { try app.profile.save(n) }; reload() } catch { app.toast = "This note could not be saved. \(error)" } }
    private func soon() { save?.cancel(); save = Task { try? await Task.sleep(for: .seconds(1)); if !Task.isCancelled { store() } } }
    private func loadOld() { guard let n = note else { return }; old = ((try? app.profile.db.query("SELECT id, ts, body FROM note_revisions WHERE note_id=? ORDER BY id DESC", [.text(n.id)])) ?? []).map { ($0["id"]?.int ?? 0, Date(timeIntervalSince1970: $0["ts"]?.double ?? 0), $0["body"]?.string ?? "") } }

    @ViewBuilder private var page: some View {
        let n = Binding(get: { note ?? Note(title: "", body: "") }, set: { note = $0; soon() })
        VStack(alignment: .leading, spacing: 0) {
            HStack(spacing: 14) {
                TextField("Title", text: n.title).textFieldStyle(.plain).font(Type.display(26)); Spacer()
                if bin { Button("Restore") { var x = note!; x.deleted = false; try? app.profile.save(x); note = nil; reload() }.buttonStyle(QuietButton()) } else {
                    Tabs(items: [(false, "Read"), (true, "Write")], selection: $editing)
                    Menu {
                        Button(n.wrappedValue.pinned ? "Unpin" : "Pin") { note!.pinned.toggle(); store() }; Button("Attach an image…", action: attach); Button("Export as Markdown…", action: export)
                        Menu("Earlier versions") { ForEach(old.prefix(20), id: \.0) { r in Button(r.1.formatted(date: .abbreviated, time: .shortened)) { note!.body = r.2; store(); loadOld() } }; if old.isEmpty { Text("None yet") } }; Divider(); Button("Delete") { note!.deleted = true; store(); note = nil; reload() }
                    } label: { Image(systemName: "ellipsis") }.menuStyle(.borderlessButton).menuIndicator(.hidden).fixedSize().accessibilityLabel("Note actions")
                }
            }.padding(.horizontal, 36).padding(.top, 36)
            HStack(spacing: 8) { TextField("Folder", text: n.folder).frame(width: 120); TextField("Tags, separated by commas", text: Binding(get: { n.wrappedValue.tags.joined(separator: ", ") }, set: { note!.tags = $0.split(separator: ",").map { $0.trimmingCharacters(in: .whitespaces) }.filter { !$0.isEmpty }; soon() })) }.textFieldStyle(.plain).font(Type.body(12.5)).foregroundStyle(Ink.second).padding(.horizontal, 36).padding(.top, 6)
            if editing { TextEditor(text: n.body).font(Type.code(14)).lineSpacing(4).scrollContentBackground(.hidden).padding(.horizontal, 31).padding(.top, 18) }
            else { ScrollView { VStack(alignment: .leading, spacing: 18) {
                Markdown(n.wrappedValue.body, onLink: follow, onRun: { lang, code in run(lang, code) }).frame(maxWidth: 680, alignment: .leading)
                ForEach(outputs.sorted { $0.key < $1.key }, id: \.key) { k, o in VStack(alignment: .leading, spacing: 4) { Text("Output of \(k)").font(Type.body(12)).foregroundStyle(Ink.second); Text(o).font(Type.code(13)).textSelection(.enabled) }.padding(14).frame(maxWidth: 680, alignment: .leading).background(RoundedRectangle(cornerRadius: 12).fill(Ink.fill)) }
                let back = app.profile.backlinks(to: n.wrappedValue), broken = n.wrappedValue.links.filter { l in !all.contains { $0.title == l || $0.id == l } }
                if !back.isEmpty { Text("Linked from").font(Type.body(13, .semibold)); ForEach(back) { b in Button(b.title) { select(b) }.buttonStyle(BareButton()) } }
                if !broken.isEmpty { Text("Links that lead nowhere").font(Type.body(13, .semibold)); ForEach(broken, id: \.self) { l in Button("Create “\(l)”") { let x = Note(title: l, body: ""); try? app.profile.save(x); reload(); select(x) }.buttonStyle(QuietButton()) } }
            }.padding(.horizontal, 36).padding(.vertical, 22).frame(maxWidth: .infinity, alignment: .leading) } }
        }
    }
    private func follow(_ t: String) { if let n = all.first(where: { $0.title == t || $0.id == t }) { select(n) } else if app.content?.lessonByID[t] != nil || app.content?.exerciseByID[t] != nil { app.open(t) } else { let x = Note(title: t, body: ""); try? app.profile.save(x); reload(); select(x) } }
    /// Runs only when asked. Reading a note never starts anything.
    private func run(_ lang: String, _ code: String) {
        let l = LanguageRegistry.shared.adapter(lang)?.id ?? "python", k = "“\(code.split(separator: "\n").first.map(String.init)?.prefix(30) ?? "code")”"; outputs[k] = "Running"
        Task { let r = await Runner.shared.execute(RunRequest(session: "note", document: "note", language: l, source: code)); outputs[k] = r.stdout + (r.verdict == .passed ? "" : "\(r.diagnostics.first?.message ?? r.verdict.title)"); if let n = note { try? app.profile.record("noteRun", subject: n.id, ["source": digest(code), "output": digest(r.stdout), "language": l]) } }
    }
    private func attach() { let p = NSOpenPanel(); p.allowedContentTypes = [.image]; guard p.runModal() == .OK, let u = p.url else { return }; let d = Paths.ensure(app.profile.folder.appending(path: "Attachments")).appending(path: "\(UUID().uuidString.prefix(8))-\(u.lastPathComponent)"); do { try FileManager.default.copyItem(at: u, to: d); note!.body += "\n![\(u.deletingPathExtension().lastPathComponent)](\(d.path))\n"; store() } catch { app.toast = "The image could not be copied. \(error.localizedDescription)" } }
    private func export() { guard let n = note else { return }; let p = NSSavePanel(); p.nameFieldStringValue = n.title.replacing("/", with: "-") + ".md"; guard p.runModal() == .OK, let u = p.url else { return }; do { try "# \(n.title)\n\n\(n.body)".write(to: u, atomically: true, encoding: .utf8) } catch { app.toast = "Export stopped. \(error.localizedDescription)" } }
}

struct MistakesView: View {
    @Environment(AppModel.self) private var app
    @State private var all: [MistakeRecord] = []
    @State private var pick: MistakeRecord?
    var body: some View {
        HStack(spacing: 0) {
            ScrollView { VStack(alignment: .leading, spacing: 0) {
                HStack { Text("Mistakes").font(Type.display(24)); Spacer(); Button { let m = MistakeRecord(title: "New mistake", category: "other", language: "python", created: app.now); store(m); pick = m } label: { Image(systemName: "plus") }.buttonStyle(BareButton()).accessibilityLabel("New mistake") }.padding(.horizontal, 12).padding(.top, 54).padding(.bottom, 14)
                ForEach(groups, id: \.0) { k, v in Text("\(k.prefix(1).uppercased() + k.dropFirst())\(v.count > 1 ? ", \(v.count) times" : "")").font(Type.body(12, .medium)).foregroundStyle(v.count > 2 ? Ink.warn : Ink.second).padding(.leading, 12).padding(.top, 12).padding(.bottom, 3)
                    ForEach(v) { m in Button { flush(); pick = m } label: { HStack { Text(m.title).font(Type.body(13.5, pick?.id == m.id ? .semibold : .regular)).strikethrough(m.resolved).lineLimit(1); Spacer(); if let d = m.retest, !m.resolved, d <= app.now { Text("Retest").font(Type.body(11)).foregroundStyle(Ink.warn) } } }.buttonStyle(RowButton(selected: pick?.id == m.id)) } }
            }.padding(.horizontal, 12) }.frame(width: 280)
            Group { if pick != nil { detail } else { EmptyNote(title: all.isEmpty ? "Nothing here yet" : "Pick a mistake", detail: "When something fails, save the smallest version of it with the rule that would have prevented it.") } }.frame(maxWidth: .infinity, maxHeight: .infinity).hairline(.leading)
        }.onAppear { all = app.profile.mistakes(); pick = pick ?? all.first }.onDisappear(perform: flush)
    }
    private var groups: [(String, [MistakeRecord])] { Dictionary(grouping: all, by: \.category).sorted { ($1.value.count, $0.key) < ($0.value.count, $1.key) } }
    private func store(_ m: MistakeRecord) { try? app.profile.save(m); all = app.profile.mistakes() }
    private func flush() { if let p = pick, all.first(where: { $0.id == p.id }) != p { store(p) } }
    private var detail: some View {
        let m = Binding(get: { pick ?? MistakeRecord(title: "", category: "other", language: "python", created: app.now) }, set: { pick = $0 })
        return ScrollView { VStack(alignment: .leading, spacing: 16) {
            TextField("Title", text: m.title).textFieldStyle(.plain).font(Type.display(26))
            HStack(spacing: 14) { Picker("Kind", selection: m.category) { ForEach(MistakeRecord.categories, id: \.self) { Text($0).tag($0) } }.fixedSize(); DatePicker("Try again on", selection: Binding(get: { m.wrappedValue.retest ?? app.now }, set: { pick?.retest = $0 }), displayedComponents: .date).fixedSize(); if let i = m.wrappedValue.item { Button("Open the problem") { flush(); app.open(i) }.buttonStyle(QuietButton()) } }.font(Type.body(13))
            if !m.wrappedValue.expected.isEmpty || !m.wrappedValue.actual.isEmpty { HStack(alignment: .top, spacing: 26) { block("Input", m.wrappedValue.input); block("Expected", m.wrappedValue.expected); block("Got", m.wrappedValue.actual) } }
            field("What did you believe?", m.belief); field("What was really going on?", m.cause); field("What fixed it?", m.fix); field("The rule that prevents it", m.rule)
            if !m.wrappedValue.reproducer.isEmpty { CodeBlock(code: m.wrappedValue.reproducer, language: m.wrappedValue.language, onRun: nil); Button("Open as a debugging drill") { flush(); app.route = .playground; app.studio.activate(app.studio.new(m.wrappedValue.language, body: m.wrappedValue.reproducer, title: "Drill: \(m.wrappedValue.title)", stdin: m.wrappedValue.input)) }.buttonStyle(QuietButton()) }
            Toggle("This no longer catches me", isOn: m.resolved).toggleStyle(.checkbox).font(Type.body(13)); Text(m.wrappedValue.rule.isEmpty ? "Write a rule and it becomes a review card." : "The rule is in your review cards.").font(Type.body(12)).foregroundStyle(Ink.third)
        }.padding(36).padding(.top, 6).frame(maxWidth: 760, alignment: .leading).frame(maxWidth: .infinity, alignment: .leading) }
    }
    private func field(_ l: String, _ t: Binding<String>) -> some View { VStack(alignment: .leading, spacing: 6) { Text(l).font(Type.body(13)).foregroundStyle(Ink.second); TextField("", text: t, axis: .vertical).textFieldStyle(.plain).font(Type.body(15)).padding(12).background(RoundedRectangle(cornerRadius: 12).fill(Ink.fill)).accessibilityLabel(l) } }
    private func block(_ l: String, _ t: String) -> some View { VStack(alignment: .leading, spacing: 4) { Text(l).font(Type.body(12)).foregroundStyle(Ink.second); Text(t.isEmpty ? "(empty)" : String(t.prefix(600))).font(Type.code(12.5)).textSelection(.enabled) } }
}

// MARK: Review
struct Flash: Identifiable, Hashable { var id: String, front: String, back: String, from: String }
struct CardEvent: Codable { var id: String, grade: Int, at: Date }
extension AppModel {
    /// Cards come from lessons you opened, rules you wrote and notes with a “Q:” line.
    var cards: [Flash] {
        var o: [Flash] = []; if let c = content, !restricted { for l in c.index.lessons where studied(l.id) { if let k = c.lesson(l.id)?.card { o.append(.init(id: "L-\(l.id)", front: k.front, back: k.back, from: l.title)) } } }
        for m in profile.mistakes() where !m.rule.isEmpty && !m.resolved { o.append(.init(id: "M-\(m.id)", front: "What rule would have prevented this? \(m.title)", back: m.rule, from: "Your mistakes")) }
        for n in profile.notes() { var q: String?; for (i, l) in n.body.components(separatedBy: "\n").enumerated() { if l.hasPrefix("Q:") { q = String(l.dropFirst(2)).trimmingCharacters(in: .whitespaces) } else if l.hasPrefix("A:"), let k = q, !k.isEmpty { o.append(.init(id: "N-\(n.id)-\(i)", front: k, back: String(l.dropFirst(2)).trimmingCharacters(in: .whitespaces), from: n.title)); q = nil } } }
        return o
    }
    /// 1, 3, 7, 14 and 30 days. “Again” starts over, “Hard” keeps the same gap.
    func cardDue() -> [String: (due: Date, step: Int)] {
        var m: [String: (Date, Int)] = [:]; let gaps = settings.scheduler.intervals
        for e in profile.events("card", as: CardEvent.self) { let s = m[e.id]?.1 ?? -1, n = e.grade == 0 ? 0 : e.grade == 1 ? max(0, s) : min(gaps.count - 1, s + 1); m[e.id] = (e.grade == 0 ? e.at : Scheduler.due(after: e.at, days: gaps[n], zone: zone), n) }
        return m
    }
    func dueCards() -> [Flash] { let d = cardDue(); return cards.filter { c in d[c.id].map { Scheduler.daysOverdue($0.due, now: now, zone: zone) >= 0 } ?? true }.sorted { (d[$0.id]?.due ?? .distantPast, $0.id) < (d[$1.id]?.due ?? .distantPast, $1.id) } }
}
struct ReviewView: View {
    @Environment(AppModel.self) private var app
    @State private var queue: [Flash] = []
    @State private var turned = false
    @State private var done = 0
    @State private var answer = ""
    var body: some View {
        let due = app.dueSkills()
        VStack(spacing: 0) {
            if let c = queue.first, !app.restricted {
                Spacer()
                VStack(alignment: .leading, spacing: 22) {
                    Text(c.from).font(Type.body(13)).foregroundStyle(Ink.second); Text(Markdown.attributed(c.front, 28)).font(Type.display(28)).lineSpacing(5).fixedSize(horizontal: false, vertical: true)
                    if turned { if !answer.isEmpty { Text("You said: \(answer)").font(Type.body(15)).foregroundStyle(Ink.second) }; Rich(c.back, 18).lineSpacing(5).fixedSize(horizontal: false, vertical: true).padding(.leading, 16).overlay(alignment: .leading) { Capsule(style: .circular).fill(Ink.ion).frame(width: 2) }.transition(.opacity.combined(with: .offset(y: 8)))
                        HStack(spacing: 10) { grade("Again", 0, "1"); grade("Hard", 1, "2"); grade("I knew it", 2, "3") }
                    } else { HStack { TextField("Answer from memory", text: $answer).textFieldStyle(.plain).font(Type.body(18)).foregroundStyle(Ink.ion).onSubmit(turn); Button("Show") { turn() }.buttonStyle(QuietButton()).keyboardShortcut(.space, modifiers: []) }.padding(.bottom, 10).hairline(.bottom) }
                }.frame(maxWidth: 640).id(c.id).transition(.asymmetric(insertion: .move(edge: .trailing).combined(with: .opacity), removal: .move(edge: .leading).combined(with: .opacity)))
                Spacer(); Text("\(queue.count) left. Stop whenever you like.").font(Type.body(12)).foregroundStyle(Ink.third).padding(.bottom, 26)
            } else {
                ScrollView { VStack(alignment: .leading, spacing: 0) {
                    PageTitle(title: due.isEmpty ? (done > 0 ? "\(done) reviewed" : "Nothing is due") : "\(due.count) idea\(due.count == 1 ? "" : "s") to bring back", note: due.isEmpty ? "Ideas return here on the day they are about to fade." : "Each one opens a problem you have not solved, on something you have.")
                    ForEach(due, id: \.skill) { s in HStack { Button { app.practise(s.skill) } label: { HStack(spacing: 14) { StatusDot(s: s.status); VStack(alignment: .leading, spacing: 2) { Text(app.skillTitle(s.skill)).font(Type.body(15)); Text(s.log.last?.text ?? "").font(Type.body(12)).foregroundStyle(Ink.third).lineLimit(1) }; Spacer(); Text(s.due.map { let d = Scheduler.daysOverdue($0, now: app.now, zone: app.zone); return d <= 0 ? "Today" : "\(d) day\(d == 1 ? "" : "s") ago" } ?? "").font(Type.body(12)).foregroundStyle(Ink.second) } }.buttonStyle(RowButton()); Button("Later") { app.deferSkill(s.skill, days: 2) }.buttonStyle(BareButton()).font(Type.body(12)) } }.padding(.leading, -12)
                    if app.restricted { Text("Cards stay closed in this mode.").font(Type.body(13)).foregroundStyle(Ink.second) } else if !app.cards.isEmpty { Button("Go through the cards again") { queue = Array(app.cards.shuffled().prefix(10)) }.buttonStyle(QuietButton()).padding(.top, 20) }
                }.page() }
            }
        }.frame(maxWidth: .infinity, maxHeight: .infinity).padding(.horizontal, 40).onAppear { queue = Array(app.dueCards().prefix(max(5, app.settings.scheduler.routineReviewMinutes))) }
    }
    private func turn() { withAnimation(.settle) { turned = true } }
    private func grade(_ t: String, _ g: Int, _ k: Character) -> some View { Button(t) { if let c = queue.first { try? app.profile.record("card", subject: c.id, CardEvent(id: c.id, grade: g, at: app.now)); withAnimation(.settle) { queue.removeFirst(); if g == 0 { queue.append(c) } else { done += 1 }; turned = false; answer = "" } } }.buttonStyle(QuietButton(tint: g == 2 ? Ink.ion : Ink.text)).keyboardShortcut(KeyEquivalent(k), modifiers: []) }
}
extension AppModel {
    func skillTitle(_ s: String) -> String { content?.index.lessons.first { $0.skill == s }?.title ?? s.replacing("-", with: " ").capitalized }
    /// Opens an unseen problem on this skill, or the least recent one if all were solved.
    func practise(_ skill: String) {
        guard let c = content else { return }; let done = Dictionary(attempts.filter { $0.outcome == .passed }.map { ($0.item, $0.at) }, uniquingKeysWith: max), mine = c.index.exercises.filter { $0.skill == skill && (!$0.sealed || $0.slot == "transfer") }
        if let e = mine.first(where: { done[$0.id] == nil && !answerSeen($0) }) ?? mine.min(by: { (done[$0.id] ?? .distantPast) < (done[$1.id] ?? .distantPast) }) { if done[e.id] != nil { toast = "You have solved every problem on this idea, so this is a repeat. It counts as practice." }; open(e.id) }
        else if let b = c.index.labs.first(where: { $0.skill == skill }) { open(b.id) } else { toast = "There is no problem for this idea yet." }
    }
}
