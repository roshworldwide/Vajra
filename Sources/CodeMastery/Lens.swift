import AppKit
import MasteryCore
import SwiftUI
import WebKit

/// What the code did: the result first, everything else one step away.
struct Lens: View {
    @Environment(AppModel.self) private var app
    @Bindable var s: Studio
    var exercise: Exercise?
    /// True when the code is right beside this panel, so threads can reach it.
    var beside = false
    @State private var problem = true
    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            let tabSel = Binding<LensTab?>(get: { problem && exercise != nil ? nil : s.tab }, set: { if let t = $0 { s.tab = t }; problem = false })
            let items = (exercise != nil ? [(Optional<LensTab>.none, "Problem")] : []) + LensTab.allCases.map { (Optional($0), $0.title) }
            ViewThatFits(in: .horizontal) {
                HStack(spacing: 18) {
                    if exercise != nil {
                        Button { withAnimation(.settle) { problem = true } } label: { Text("Problem").font(Type.body(13, problem ? .semibold : .regular)).lineLimit(1).fixedSize().padding(.vertical, 6).overlay(alignment: .bottom) { if problem { Capsule(style: .circular).fill(Ink.ion).frame(height: 2) } } }.buttonStyle(BareButton(active: problem))
                    }
                    HStack(spacing: Type.scale > 1.1 ? 12 : 18) {
                        ForEach(LensTab.allCases, id: \.self) { t in
                            let on = !(problem && exercise != nil) && s.tab == t
                            Button { withAnimation(.settle) { s.tab = t; problem = false } } label: {
                                Text(t.title).font(Type.body(13, on ? .semibold : .regular)).lineLimit(1).fixedSize().padding(.vertical, 6)
                                    .overlay(alignment: .bottom) { if on { Capsule(style: .circular).fill(Ink.ion).frame(height: 2) } }
                            }.buttonStyle(BareButton(active: on)).accessibilityAddTraits(on ? .isSelected : [])
                        }
                    }
                    Spacer(minLength: 0)
                }
                HStack {
                    Choose(label: "Panel", items: items, selection: tabSel)
                    Spacer(minLength: 0)
                }
            }.padding(.horizontal, 18).padding(.top, 2)
            Group {
                if let e = exercise, problem { ProblemPane(s: s, e: e) }
                else {
                    switch s.tab {
                    case .output: OutputPane(s: s, beside: beside)
                    case .input: InputPane(s: s)
                    case .tests: if let e = exercise { JudgePane(s: s, e: e) } else { TestsPane(s: s) }
                    case .explain: ExplainPane(s: s)
                    case .trace: TracePane(s: s)
                    }
                }
            }.frame(maxWidth: .infinity, maxHeight: .infinity)
        }
        .onChange(of: s.busy) { if s.busy { problem = false } }.onChange(of: s.testing) { if s.testing { problem = false } }.onChange(of: exercise?.id) { problem = true }.onChange(of: s.tab) { problem = false }
    }
}

struct OutputPane: View {
    @Environment(AppModel.self) private var app
    @Bindable var s: Studio
    var beside = false
    @State private var line = ""
    @State private var guess = ""
    /// Everything that was printed, instead of the notes.
    @State private var whole = false
    /// The notes of the last run, so an edit dims them instead of replacing them.
    @State private var kept: (run: UUID, notes: [ThreadNote])?
    @State private var filter = ""
    @State private var wrap = true
    @FocusState private var typing: Bool
    var body: some View {
        if s.doc.language == "html" { WebPreview(html: s.doc.body).clipShape(RoundedRectangle(cornerRadius: 12)).padding(16) }
        else if s.doc.language == "markdown" { ScrollView { Markdown(s.doc.body).padding(20).frame(maxWidth: .infinity, alignment: .leading) } }
        else if s.awaitingPrediction { predict }
        else if s.busy && (s.result == nil || s.phase == .awaitingInput || !s.stream.isEmpty && s.previousText == nil) { running }
        else if let r = s.result { finished(r) }
        else { EmptyNote(title: s.adapter.isExecutable ? "Run it to see the result" : "\(s.adapter.name) is for reading and editing", detail: s.adapter.isExecutable ? "Press ⌘↩. Then change something and watch the answer move." : "There is nothing to run in this kind of file.") }
    }
    private var predict: some View {
        VStack(alignment: .leading, spacing: 18) {
            Text(question).font(Type.display(24)).fixedSize(horizontal: false, vertical: true)
            TextField("Your guess", text: $guess).textFieldStyle(.plain).font(Type.display(34)).foregroundStyle(Ink.ion).focused($typing).onSubmit { s.answer(guess) }.padding(.vertical, 6).hairline(.bottom)
            HStack(spacing: 12) { Button("See the result") { s.answer(guess) }.buttonStyle(PrimaryButton()).disabled(guess.isEmpty); Button("Skip") { s.answer(nil) }.buttonStyle(QuietButton()); Spacer(); Button("Stop asking") { app.settings.predict = false; s.answer(nil) }.buttonStyle(BareButton()).font(Type.body(12)) }
            Text("Guessing first makes the answer easier to remember, even when the guess is wrong.").font(Type.body(12)).foregroundStyle(Ink.third)
        }.padding(28).frame(maxWidth: 460, maxHeight: .infinity, alignment: .leading).frame(maxWidth: .infinity).onAppear { typing = true; guess = "" }
    }
    private var question: String { if let m = s.doc.body.firstMatch(of: /limit\s*=\s*(\d+)/), s.doc.body.contains("total") { return "If the limit is \(m.1), what will the total be?" }; return "What will this print?" }
    private var running: some View {
        VStack(alignment: .leading, spacing: 12) {
            LogView(text: s.stream + (s.errStream.isEmpty ? "" : "\n" + s.errStream), size: app.settings.fontSize).frame(maxHeight: .infinity)
            if s.interactive {
                HStack(spacing: 10) {
                    Image(systemName: "chevron.right").foregroundStyle(Ink.ion)
                    TextField("Type a line for your program", text: $line).textFieldStyle(.plain).font(Type.code(14)).focused($typing).onSubmit { s.sendLine(line); line = "" }
                    Button("End input") { s.endInput() }.buttonStyle(QuietButton())
                }.padding(14).background(RoundedRectangle(cornerRadius: 12).fill(Ink.fill)).onAppear { typing = true }
            }
        }.padding(20)
    }
    private func finished(_ r: RunResult) -> some View {
        let ok = r.verdict == .passed, stale = !s.current, text = ok || r.verdict != .compileError ? r.stdout : ""
        let fresh = notes(r), notes = !fresh.isEmpty ? fresh : stale && kept?.run == r.requestID ? kept?.notes ?? [] : []
        return VStack(alignment: .leading, spacing: 0) {
            if whole, !notes.isEmpty { HStack { Text("Everything it printed").font(Type.body(13)).foregroundStyle(Ink.second); Spacer(); Button("Back to the notes") { withAnimation(.settle) { whole = false } }.buttonStyle(QuietButton()) }.padding(.horizontal, 26).padding(.top, 14); longOutput(text).opacity(stale ? 0.45 : 1) }
            else if !notes.isEmpty { ThreadPane(s: s, notes: notes) { withAnimation(.settle) { whole = true } } }
            else if let h = s.scrubValue { hero(h.value, label: h.name, stale: false) }
            else if ok, let t = short(text) { hero(t, label: stale ? "From your previous version" : "Output", stale: stale) }
            else {
                if !ok { VerdictBlock(s: s, r: r).opacity(stale ? 0.45 : 1) }
                if s.doc.language == "sql", ok { SQLGrids(sql: s.doc.body, key: r.requestID.uuidString) }
                else if !text.isEmpty { longOutput(text).opacity(stale ? 0.45 : 1) }
                else if ok { EmptyNote(title: "It ran and printed nothing", detail: "Add a print to see a value.") }
            }
            if ok, let p = s.prediction, !p.isEmpty, !stale, s.scrubValue == nil { Text(p.trimmingCharacters(in: .whitespaces) == text.trimmingCharacters(in: .whitespacesAndNewlines) ? "You predicted this." : "You predicted \(p). What did the program do that you did not expect?").font(Type.body(13)).foregroundStyle(Ink.second).padding(.horizontal, 28).padding(.bottom, 10) }
            if s.scrubValue == nil || !ok || !notes.isEmpty { footer(r, stale) }
        }.animation(.settle, value: s.scrubValue?.name)
        .onChange(of: fresh, initial: true) { if !fresh.isEmpty { kept = (r.requestID, fresh) } }.onChange(of: r.requestID) { whole = false }
    }
    /// Notes need the code beside them and at least one line to point at. Everything else keeps the large result.
    private func notes(_ r: RunResult) -> [ThreadNote] {
        guard beside, app.settings.thread, s.doc.language != "sql" else { return [] }
        let n = ThreadBuilder.notes(result: r, trace: s.trace, step: s.step, language: s.doc.language, explain: !app.restricted)
        return n.contains { $0.line != nil } ? n : []
    }
    private func short(_ t: String) -> String? { let l = t.trimmingCharacters(in: .newlines); return !l.isEmpty && !l.contains("\n") && l.count <= 14 ? l : nil }
    private func hero(_ v: String, label: String, stale: Bool) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            Spacer()
            Text(label).font(Type.body(13)).foregroundStyle(Ink.second).contentTransition(.opacity)
            Button { s.tab = .trace } label: {
                Text(v).font(Type.display(v.count <= 4 ? 112 : v.count <= 8 ? 72 : 44, .ultraLight)).foregroundStyle(stale ? AnyShapeStyle(Ink.third) : AnyShapeStyle(Ink.text)).lineLimit(1).minimumScaleFactor(0.4)
                    .contentTransition(.numericText()).animation(.settle, value: v)
            }.buttonStyle(.plain).help(s.trace == nil ? "" : "See how this value was built").accessibilityLabel("\(label): \(v)")
            Spacer(); Spacer()
        }.padding(.horizontal, 28).frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .leading)
    }
    @ViewBuilder private func longOutput(_ t: String) -> some View {
        let lines = t.components(separatedBy: "\n"), shown = filter.isEmpty ? t : lines.filter { $0.localizedCaseInsensitiveContains(filter) }.joined(separator: "\n")
        VStack(alignment: .leading, spacing: 0) {
            LogView(text: shown, size: app.settings.fontSize, wrap: wrap)
            if lines.count > 30 { HStack { TextField("Filter lines", text: $filter).textFieldStyle(.plain).font(Type.body(12)); Toggle("Wrap", isOn: $wrap).toggleStyle(.checkbox).font(Type.body(12)) }.padding(.top, 8) }
        }.padding(.horizontal, 26).padding(.top, 18).frame(maxHeight: .infinity)
    }
    private func footer(_ r: RunResult, _ stale: Bool) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            if r.truncated { Text("The output was cut at the limit.").foregroundStyle(Ink.warn) }
            if r.verdict == .passed, !r.stderr.isEmpty { Text(r.stderr.prefix(400)).font(Type.code(12)).foregroundStyle(Ink.warn).textSelection(.enabled) }
            ViewThatFits(in: .horizontal) {
                HStack(spacing: 12) {
                    footerStatus(stale)
                    if beside, app.settings.thread, !stale, let t = s.trace { Text(t.provenance.label).fixedSize() }
                    footerTiming(r)
                    Spacer(minLength: 4)
                    footerPrev(r)
                    copyButton(r)
                }
                VStack(alignment: .leading, spacing: 4) {
                    HStack(spacing: 10) {
                        footerStatus(stale)
                        footerTiming(r)
                        Spacer(minLength: 4)
                        copyButton(r)
                    }
                    if beside, app.settings.thread, !stale, let t = s.trace { Text(t.provenance.label).lineLimit(1) }
                }
            }
        }.font(Type.body(12)).monospacedDigit().foregroundStyle(Ink.third).padding(.horizontal, 28).padding(.vertical, 12)
    }
    @ViewBuilder private func footerStatus(_ stale: Bool) -> some View {
        if stale { Label("Earlier version", systemImage: "clock.arrow.circlepath").fixedSize() }
        else if s.result?.verdict == .passed { Label("Finished", systemImage: "checkmark").foregroundStyle(Ink.pass).fixedSize() }
    }
    private func footerTiming(_ r: RunResult) -> some View {
        Text("\(r.buildSeconds > 0.005 ? "Build \(ms(r.buildSeconds)) · " : r.usedCachedBuild ? "Reused build · " : "")Run \(ms(r.runSeconds))\(r.peakMemory > 0 ? " · \(bytes(r.peakMemory)) peak" : "")").fixedSize()
    }
    @ViewBuilder private func footerPrev(_ r: RunResult) -> some View {
        if let p = s.previousResult, p.stdout != r.stdout, !p.stdout.isEmpty, p.stdout.count < 40 { Text("Before: \(p.stdout.trimmingCharacters(in: .whitespacesAndNewlines))").lineLimit(1) }
    }
    private func copyButton(_ r: RunResult) -> some View {
        Button { NSPasteboard.general.clearContents(); NSPasteboard.general.setString(r.stdout, forType: .string); app.toast = "Output copied." } label: { Image(systemName: "doc.on.doc") }.buttonStyle(BareButton()).accessibilityLabel("Copy output").help("Copy output")
    }
}

struct VerdictBlock: View {
    @Environment(AppModel.self) private var app
    @Bindable var s: Studio; let r: RunResult
    var body: some View {
        let d = r.diagnostics.first { $0.severity == .error } ?? r.diagnostics.first
        let e = d.flatMap { Explanation.explain($0, language: s.doc.language) } ?? Explanation.forVerdict(r.verdict, r, language: s.doc.language)
        VStack(alignment: .leading, spacing: 12) {
            Label(r.verdict.title, systemImage: r.verdict.symbol).font(Type.body(13, .semibold)).foregroundStyle(r.verdict == .cancelled ? Ink.second : Ink.fail)
            Text(e?.what ?? d?.message ?? r.note).font(Type.display(20, .regular)).fixedSize(horizontal: false, vertical: true)
            if let d { Button { s.editor.reveal(line: d.line); s.focusEditor() } label: { Text("Line \(d.line)\(d.column > 0 ? ", column \(d.column)" : "")").font(Type.body(13, .medium)).foregroundStyle(Ink.ion) }.buttonStyle(.plain) }
            if let e, !app.restricted { Text(e.check).font(Type.body(13)).foregroundStyle(Ink.second).fixedSize(horizontal: false, vertical: true) }
            HStack(spacing: 10) {
                if e != nil && !app.restricted { Button("Why this happens") { s.tab = .explain }.buttonStyle(QuietButton()) }
                if r.verdict == .missingTool { Button("Open Languages") { app.route = .languages }.buttonStyle(QuietButton()) }
            }
        }.padding(.horizontal, 28).padding(.top, 26).padding(.bottom, 12).frame(maxWidth: .infinity, alignment: .leading)
    }
}
struct SQLGrids: View {
    let sql: String, key: String
    @State private var out: (grids: [SQLRunner.Grid], error: String?, line: Int)?
    var body: some View {
        ScrollView([.vertical, .horizontal]) {
            VStack(alignment: .leading, spacing: 22) {
                ForEach(Array((out?.grids ?? []).enumerated()), id: \.offset) { _, g in
                    Grid(alignment: .leading, horizontalSpacing: 26, verticalSpacing: 7) {
                        GridRow { ForEach(Array(g.columns.enumerated()), id: \.offset) { Text($1).font(Type.body(12, .semibold)).foregroundStyle(Ink.second) } }
                        Divider()
                        ForEach(Array(g.rows.prefix(200).enumerated()), id: \.offset) { _, r in GridRow { ForEach(Array(r.enumerated()), id: \.offset) { Text($1).font(Type.code(13)) } } }
                    }
                    if g.capped { Text("Only the first \(SQLRunner.rowCap) rows are shown.").font(Type.body(12)).foregroundStyle(Ink.warn) }
                }
            }.padding(26).textSelection(.enabled)
        }.task(id: key) { let q = sql; out = await Task.detached { SQLRunner.evaluate(q) }.value }
    }
}

struct InputPane: View {
    @Bindable var s: Studio
    @State private var text = ""
    @State private var loadNote = ""
    @State private var loadBad = false
    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            Text("What the program reads").font(Type.body(13)).foregroundStyle(Ink.second)
            TextEditor(text: $text).font(Type.code(14)).scrollContentBackground(.hidden).padding(12).background(RoundedRectangle(cornerRadius: 12).fill(Ink.fill)).accessibilityLabel("Program input")
            HStack(spacing: 10) {
                Button("Load a file…") {
                    let p = NSOpenPanel()
                    guard p.runModal() == .OK, let u = p.url else { return }
                    switch InputLoader.load(u) {
                    case .success(let got): text = got.text; loadNote = got.note; loadBad = false
                    case .failure(let err): loadNote = err.localizedDescription; loadBad = true
                    }
                }.buttonStyle(QuietButton())
                Button("Keep as a test") { var c = s.cases; c.append(TestCase(name: "Case \(c.count + 1)", input: text, expected: s.current ? s.result?.stdout ?? "" : "")); s.setCases(c); s.tab = .tests }.buttonStyle(QuietButton())
                Spacer(); Text(text.isEmpty ? "No input" : "\(text.split(separator: "\n", omittingEmptySubsequences: false).count) lines").font(Type.body(12)).foregroundStyle(Ink.third)
            }
            if !loadNote.isEmpty { Text(loadNote).font(Type.body(12)).foregroundStyle(loadBad ? Ink.fail : Ink.second).fixedSize(horizontal: false, vertical: true) }
        }.padding(20).onAppear { text = s.doc.stdin }.onChange(of: text) { if text != s.doc.stdin { s.setInput(text) } }.onChange(of: s.activeID) { text = s.doc.stdin; loadNote = ""; loadBad = false }
    }
}
struct TestsPane: View {
    @Environment(AppModel.self) private var app
    @Bindable var s: Studio
    @State private var open: String?
    @State private var list: [TestCase] = []
    @State private var ioNote = ""
    @State private var ioBad = false
    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            HStack(spacing: 8) {
                if let r = s.suites[s.doc.id] { SuiteLine(r: r, total: list.count { $0.enabled }) } else { Text(list.isEmpty ? "" : "\(list.count) \(list.count == 1 ? "test" : "tests")").foregroundStyle(Ink.second).lineLimit(1) }
                Spacer(minLength: 4)
                ViewThatFits(in: .horizontal) {
                    HStack(spacing: 8) {
                        Button("Import…") { importCases() }.buttonStyle(BareButton())
                        Button("Export…") { exportCases() }.buttonStyle(BareButton()).disabled(list.isEmpty)
                        Button("Add") { let c = TestCase(name: "Case \(list.count + 1)", input: s.doc.stdin, expected: ""); list.append(c); open = c.id; save() }.buttonStyle(QuietButton())
                        Button("Run all") { s.runTests() }.buttonStyle(QuietButton(tint: Ink.ion)).disabled(list.isEmpty || s.testing)
                    }
                    HStack(spacing: 6) {
                        Menu {
                            Button("Import tests…") { importCases() }
                            Button("Export tests…") { exportCases() }.disabled(list.isEmpty)
                        } label: { Image(systemName: "ellipsis.circle").frame(width: 24, height: 24) }.menuStyle(.button).buttonStyle(BareButton()).menuIndicator(.hidden).fixedSize().menuName("Import or export tests")
                        Button("Add") { let c = TestCase(name: "Case \(list.count + 1)", input: s.doc.stdin, expected: ""); list.append(c); open = c.id; save() }.buttonStyle(QuietButton())
                        Button("Run all") { s.runTests() }.buttonStyle(QuietButton(tint: Ink.ion)).disabled(list.isEmpty || s.testing)
                    }
                }
            }.font(Type.body(13)).padding(.horizontal, 20).padding(.vertical, 12)
            if !ioNote.isEmpty { Text(ioNote).font(Type.body(12)).foregroundStyle(ioBad ? Ink.fail : Ink.second).padding(.horizontal, 20).padding(.bottom, 8).fixedSize(horizontal: false, vertical: true) }
            if list.isEmpty { EmptyNote(title: "No tests yet", detail: "A test is an input and the answer you expect. Add the smallest one first, such as an empty list or a limit of 0.") }
            else {
                ScrollView { LazyVStack(alignment: .leading, spacing: 2) { ForEach($list) { $c in
                    let r = s.suites[s.doc.id]?.results.first { $0.id == c.id }
                    VStack(alignment: .leading, spacing: 8) {
                        Button { withAnimation(.settle) { open = open == c.id ? nil : c.id } } label: { HStack { VerdictMark(v: r?.verdict); Text(c.name); Spacer(); if let r { Text(ms(r.seconds)).foregroundStyle(Ink.third).monospacedDigit() } }.font(Type.body(13)) }.buttonStyle(RowButton(selected: open == c.id))
                        if open == c.id {
                            VStack(alignment: .leading, spacing: 10) {
                                TextField("Name", text: $c.name).textFieldStyle(.plain).font(Type.body(13, .medium))
                                CaseField(title: "Input", text: $c.input); CaseField(title: "Expected", text: $c.expected)
                                if let r, r.verdict != .passed { Text("Your program printed").font(Type.body(12)).foregroundStyle(Ink.fail); Text(r.actual.isEmpty ? "(nothing)" : String(r.actual.prefix(2000))).font(Type.code(13)).textSelection(.enabled); if !r.message.isEmpty { Text(r.message).font(Type.body(12)).foregroundStyle(Ink.second) } }
                                HStack { Picker("", selection: $c.comparison) { ForEach(Comparison.allCases, id: \.self) { Text($0.title).tag($0) } }.labelsHidden().fixedSize(); Toggle("On", isOn: $c.enabled).toggleStyle(.checkbox); Spacer(); Button("Delete") { list.removeAll { $0.id == c.id }; save() }.buttonStyle(BareButton()) }.font(Type.body(12))
                            }.padding(.horizontal, 14).padding(.bottom, 14)
                        }
                    }
                } }.padding(.horizontal, 10) }
            }
        }.onAppear { list = s.cases }.onChange(of: s.activeID) { list = s.cases }.onChange(of: list) { save() }
    }
    private func save() { if list != s.cases { s.setCases(list) } }
    private func exportCases() {
        let p = NSSavePanel(); p.nameFieldStringValue = "\(s.doc.title.replacingOccurrences(of: " ", with: "_").lowercased())_tests.json"
        guard p.runModal() == .OK, let u = p.url else { return }
        do { try TestCaseIO.save(list, to: u); ioNote = "Exported \(list.count) \(list.count == 1 ? "case" : "cases") to \(u.lastPathComponent)."; ioBad = false }
        catch { ioNote = "Could not export tests: \(error.localizedDescription)"; ioBad = true }
    }
    private func importCases() {
        let p = NSOpenPanel(); p.allowsMultipleSelection = false; p.canChooseDirectories = false
        guard p.runModal() == .OK, let u = p.url else { return }
        do { let loaded = try TestCaseIO.load(u); list = loaded; save(); ioNote = "Imported \(loaded.count) \(loaded.count == 1 ? "case" : "cases") from \(u.lastPathComponent)."; ioBad = false }
        catch { ioNote = error.localizedDescription; ioBad = true }
    }
}
struct CaseField: View { let title: String; @Binding var text: String
    var body: some View { VStack(alignment: .leading, spacing: 4) { Text(title).font(Type.body(12)).foregroundStyle(Ink.second); TextEditor(text: $text).font(Type.code(13)).scrollContentBackground(.hidden).frame(minHeight: 44, maxHeight: 120).padding(6).background(RoundedRectangle(cornerRadius: 8).fill(Ink.fill)).accessibilityLabel(title) } } }
struct VerdictMark: View { let v: Verdict?
    var body: some View { Image(systemName: v == nil ? "circle" : v == .passed ? "checkmark.circle.fill" : "xmark.circle.fill").foregroundStyle(v == nil ? Ink.third : v == .passed ? Ink.pass : Ink.fail).font(.system(size: 13)).accessibilityLabel(v?.title ?? "Not run") } }
struct SuiteLine: View { let r: SuiteResult; let total: Int
    var body: some View { if let b = r.build { Label(b.verdict.title, systemImage: b.verdict.symbol).foregroundStyle(Ink.fail) } else { Label("\(r.passed) of \(total) passed", systemImage: r.allPassed ? "checkmark" : "xmark").foregroundStyle(r.allPassed ? Ink.pass : Ink.fail).monospacedDigit() } } }

struct ExplainPane: View {
    @Environment(AppModel.self) private var app
    @Bindable var s: Studio
    var body: some View {
        if app.restricted { EmptyNote(title: "Closed during an exam", detail: "Explanations come back when you finish.") }
        else if let rp = s.renamePreview {
            VStack(alignment: .leading, spacing: 12) {
                Text("Rename to “\(rp.new)” (\(rp.edits.count) \(rp.edits.count == 1 ? "change" : "changes"))").font(Type.display(18, .regular)).padding(.horizontal, 20).padding(.top, 16)
                DiffView(old: rp.before, new: rp.after)
                HStack(spacing: 12) {
                    Button("Apply rename") { s.applyRename() }.buttonStyle(PrimaryButton())
                    Button("Cancel") { s.renamePreview = nil }.buttonStyle(QuietButton())
                    Text("Undo brings the old name back.").font(Type.body(12)).foregroundStyle(Ink.third)
                }.padding(.horizontal, 20).padding(.bottom, 16)
            }
        }
        else if !s.codeFixes.isEmpty {
            ScrollView { VStack(alignment: .leading, spacing: 14) {
                Text("Suggested fixes").font(Type.display(18, .regular))
                ForEach(s.codeFixes) { fix in
                    HStack {
                        VStack(alignment: .leading, spacing: 2) { Text(fix.title).font(Type.body(14, .medium)); Text("\(fix.edits.count) \(fix.edits.count == 1 ? "edit" : "edits")").font(Type.body(12)).foregroundStyle(Ink.third) }
                        Spacer()
                        Button("Apply") { s.applyFix(fix) }.buttonStyle(QuietButton(tint: Ink.ion))
                    }
                }
                Button("Close") { s.codeFixes = [] }.buttonStyle(BareButton())
            }.padding(24).frame(maxWidth: .infinity, alignment: .leading) }
        }
        else if let sig = s.signature {
            ScrollView { VStack(alignment: .leading, spacing: 12) {
                Text("Parameter hints").font(Type.body(12, .semibold)).foregroundStyle(Ink.second)
                Text(sig.label).font(Type.code(14)).textSelection(.enabled)
                if !sig.parameters.isEmpty {
                    VStack(alignment: .leading, spacing: 4) {
                        ForEach(Array(sig.parameters.enumerated()), id: \.offset) { i, p in
                            Text("\(i + 1). \(p)").font(Type.code(12.5)).foregroundStyle(i == sig.activeParameter ? Ink.ion : Ink.second)
                        }
                    }
                }
                if !sig.documentation.isEmpty { Text(sig.documentation).font(Type.body(13)).foregroundStyle(Ink.second) }
                Button("Close") { s.signature = nil }.buttonStyle(QuietButton())
            }.padding(24).frame(maxWidth: .infinity, alignment: .leading) }
        }
        else if !s.references.isEmpty {
            ScrollView { VStack(alignment: .leading, spacing: 10) {
                HStack { Text("\(s.references.count) \(s.references.count == 1 ? "use" : "uses")").font(Type.display(18, .regular)); Spacer(); Button("Close") { s.references = [] }.buttonStyle(BareButton()) }
                ForEach(s.references) { r in
                    Button { s.editor.reveal(line: r.line); s.focusEditor() } label: {
                        HStack(spacing: 12) { Text("Line \(r.line)").font(Type.code(12)).foregroundStyle(Ink.ion).frame(width: 58, alignment: .leading); Text(r.preview).font(Type.code(12.5)).lineLimit(1) }
                    }.buttonStyle(RowButton())
                }
            }.padding(24).frame(maxWidth: .infinity, alignment: .leading) }
        }
        else if let h = s.hoverText { ScrollView { VStack(alignment: .leading, spacing: 12) { Markdown(h); Button("Close") { s.hoverText = nil }.buttonStyle(QuietButton()) }.padding(24).frame(maxWidth: .infinity, alignment: .leading) } }
        else if let r = s.result, r.verdict != .passed {
            let ds = r.diagnostics
            ScrollView { VStack(alignment: .leading, spacing: 18) {
                ForEach(Array(ds.prefix(1))) { d in if let e = Explanation.explain(d, language: s.doc.language) ?? Explanation.forVerdict(r.verdict, r, language: s.doc.language) { ExplainBody(e: e) } else { Text(d.message).font(Type.body(15)) } }
                if ds.isEmpty, let e = Explanation.forVerdict(r.verdict, r, language: s.doc.language) { ExplainBody(e: e) }
                if ds.count > 1 { DisclosureGroup("\(ds.count - 1) more. Fix the first one, then run again.") { VStack(alignment: .leading, spacing: 6) { ForEach(ds.dropFirst()) { d in Button { s.editor.reveal(line: d.line) } label: { Text("Line \(d.line): \(d.message)").font(Type.code(12)).foregroundStyle(Ink.second).multilineTextAlignment(.leading) }.buttonStyle(.plain) } }.padding(.top, 6) }.font(Type.body(13)) }
                let raw = r.verdict == .compileError ? r.buildLog : r.stderr
                if !raw.isEmpty { DisclosureGroup("The exact message") { Text(raw.prefix(6000)).font(Type.code(12)).foregroundStyle(Ink.second).textSelection(.enabled).padding(.top, 6).frame(maxWidth: .infinity, alignment: .leading) }.font(Type.body(13)) }
            }.padding(24).frame(maxWidth: .infinity, alignment: .leading) }
        } else if let t = s.trace {
            ScrollView { VStack(alignment: .leading, spacing: 14) {
                Text(.init(t.narration(at: s.step))).font(Type.display(20, .regular)).fixedSize(horizontal: false, vertical: true)
                if let st = t.steps.indices.contains(s.step) ? t.steps[s.step] : nil { Text((s.doc.body.components(separatedBy: "\n").indices.contains(st.line - 1) ? s.doc.body.components(separatedBy: "\n")[st.line - 1] : "").trimmingCharacters(in: .whitespaces)).font(Type.code(14)).foregroundStyle(Ink.ion) }
                Text(Provenance.observed.label).font(Type.body(12)).foregroundStyle(Ink.third)
                Divider().padding(.vertical, 6)
                Text("Try this").font(Type.body(13, .semibold)); Text("Cover the result. Change one number and say the new answer before the screen does.").font(Type.body(13)).foregroundStyle(Ink.second)
            }.padding(24).frame(maxWidth: .infinity, alignment: .leading) }
        } else { EmptyNote(title: "Nothing to explain yet", detail: "Run your code. If it stops early, the reason appears here in plain words.") }
    }
}
struct ExplainBody: View { let e: Explanation
    var body: some View { VStack(alignment: .leading, spacing: 14) {
        Text(e.what).font(Type.display(20, .regular)).fixedSize(horizontal: false, vertical: true)
        part("Why", e.why); part("What to check", e.check)
        if !e.example.isEmpty { Text(e.example).font(Type.code(13)).padding(12).frame(maxWidth: .infinity, alignment: .leading).background(RoundedRectangle(cornerRadius: 10).fill(Ink.fill)).textSelection(.enabled) }
        if let m = e.misconception { part("A common mix-up", m) }
    } }
    private func part(_ t: String, _ b: String) -> some View { VStack(alignment: .leading, spacing: 3) { Text(t).font(Type.body(12, .semibold)).foregroundStyle(Ink.second); Text(.init(b)).font(Type.body(14)).fixedSize(horizontal: false, vertical: true) } }
}

struct TracePane: View {
    @Bindable var s: Studio
    @State private var table = false
    var body: some View {
        if case .stopped = s.debugState { DebugPane(s: s) } else if s.debugger != nil { DebugPane(s: s) } else if case .failed(let m) = s.debugState { EmptyNote(title: "The debugger could not start", detail: m) }
        else if let t = s.trace, t.steps.indices.contains(s.step) {
            VStack(alignment: .leading, spacing: 0) {
                HStack { Tabs(items: [(false, "Now"), (true, "Every step")], selection: $table, size: 12); Spacer(); Text(t.provenance.label).font(Type.body(11)).foregroundStyle(Ink.third) }.padding(.horizontal, 22).padding(.vertical, 8)
                if table { TraceTable(s: s, t: t) } else { TraceNow(s: s, t: t) }
            }
        } else { EmptyNote(title: "No recording", detail: TraceEngine.supports(s.doc.language) ? "Run the program and every step is recorded here." : TraceEngine.unsupportedReason(s.doc.language)) }
    }
}
struct TraceNow: View {
    @Bindable var s: Studio; let t: Trace
    var body: some View {
        let st = t.steps[s.step], stack = t.stack(at: s.step), ch = Set(t.changes(at: s.step).map(\.name)), al = t.aliases(at: s.step)
        ScrollView { VStack(alignment: .leading, spacing: 20) {
            if stack.count > 1 { VStack(alignment: .leading, spacing: 4) { Text("Calls").font(Type.body(12, .semibold)).foregroundStyle(Ink.second); ForEach(Array(stack.enumerated()), id: \.offset) { i, f in Text(f.function == "<module>" ? "program" : "\(f.function)(\(f.variables.sorted { $0.key < $1.key }.prefix(3).map { "\($0.key)=\($0.value.text)" }.joined(separator: ", ")))").font(Type.code(13)).foregroundStyle(i == stack.count - 1 ? Ink.text : Ink.third).padding(.leading, CGFloat(min(i, 12)) * 12).lineLimit(1) } } }
            VStack(alignment: .leading, spacing: 12) {
                if st.variables.isEmpty { Text("No variables yet.").font(Type.body(13)).foregroundStyle(Ink.third) }
                ForEach(st.variables.sorted { $0.key < $1.key }, id: \.key) { k, v in
                    VStack(alignment: .leading, spacing: 5) {
                        HStack(alignment: .firstTextBaseline, spacing: 10) { Text(k).font(Type.code(13)).foregroundStyle(ch.contains(k) ? Ink.ion : Ink.second); if v.cells == nil && v.pairs == nil { Text(v.text).font(Type.code(18, .light)).contentTransition(.numericText()).textSelection(.enabled) }; Spacer(); Text(v.type).font(Type.body(11)).foregroundStyle(Ink.third) }
                        if let c = v.cells { Cells(c: c, count: v.count) }
                        if let p = v.pairs { Grid(alignment: .leading, horizontalSpacing: 14, verticalSpacing: 3) { ForEach(Array(p.enumerated()), id: \.offset) { _, x in GridRow { Text(x[0]).foregroundStyle(Ink.second); Text(x.count > 1 ? x[1] : "") } } }.font(Type.code(13)) }
                    }.animation(.settle, value: v.text)
                }
            }
            ForEach(al, id: \.self) { g in Label("\(g.joined(separator: " and ")) are the same object. Changing one changes both.", systemImage: "link").font(Type.body(12)).foregroundStyle(Ink.warn) }
            let o = t.outputUpTo(s.step); if !o.isEmpty { VStack(alignment: .leading, spacing: 4) { Text("Printed so far").font(Type.body(12, .semibold)).foregroundStyle(Ink.second); Text(o.suffix(1200)).font(Type.code(13)) } }
        }.padding(22).frame(maxWidth: .infinity, alignment: .leading) }
    }
}
struct Cells: View { let c: [String]; let count: Int?
    var body: some View { ScrollView(.horizontal) { HStack(alignment: .top, spacing: 3) { ForEach(Array(c.enumerated()), id: \.offset) { i, x in VStack(spacing: 2) { Text(x).font(Type.code(13)).lineLimit(1).padding(.horizontal, 8).frame(minWidth: 30, minHeight: 28).background(RoundedRectangle(cornerRadius: 6).fill(Ink.fill)); Text("\(i)").font(Type.code(9)).foregroundStyle(Ink.third) } }; if let n = count, n > c.count { Text("+\(n - c.count) more").font(Type.body(11)).foregroundStyle(Ink.third).padding(.top, 6) } } }.scrollIndicators(.never) } }
struct TraceTable: View {
    @Bindable var s: Studio; let t: Trace
    var body: some View {
        ScrollViewReader { p in ScrollView { LazyVStack(alignment: .leading, spacing: 0) {
            ForEach(t.steps.indices, id: \.self) { i in
                Button { s.stopPlaying(); s.step = i } label: { HStack(alignment: .firstTextBaseline, spacing: 12) { Text("\(i + 1)").foregroundStyle(Ink.third).frame(width: 34, alignment: .trailing); Text("line \(t.steps[i].line)").foregroundStyle(Ink.second).frame(width: 58, alignment: .leading); Text(t.changes(at: i).map { "\($0.name) = \($0.after.text)" }.joined(separator: ", ")).lineLimit(1) }.font(Type.code(12)) }.buttonStyle(RowButton(selected: i == s.step)).id(i)
            }
        }.padding(.horizontal, 8) }.onAppear { p.scrollTo(s.step, anchor: .center) }.onChange(of: s.step) { p.scrollTo(s.step) } }
    }
}
struct DebugPane: View {
    @Bindable var s: Studio
    var body: some View {
        VStack(alignment: .leading, spacing: 14) {
            HStack(spacing: 10) {
                Text({ switch s.debugState { case .launching: "Starting the debugger…"; case .running: "Running"; case .stopped(let w): "Paused: \(w)"; default: "" } }()).font(Type.body(14, .semibold)); Spacer()
                ForEach([("continue", "Continue"), ("next", "Next line"), ("stepIn", "Step in"), ("stepOut", "Step out")], id: \.0) { c, t in Button(t) { s.debugStep(c) }.buttonStyle(QuietButton()) }
                Button("Stop") { s.stop() }.buttonStyle(QuietButton(tint: Ink.fail))
            }
            ScrollView { VStack(alignment: .leading, spacing: 8) {
                ForEach(s.debugFrames) { f in Text("\(f.name)  line \(f.line)").font(Type.code(12)).foregroundStyle(Ink.second) }; Divider()
                ForEach(s.debugVars) { v in HStack(spacing: 10) { Text(v.name).foregroundStyle(Ink.second); Text(v.value); Spacer(); Text(v.type).foregroundStyle(Ink.third) }.font(Type.code(13)) }
                if !s.stream.isEmpty { Divider(); Text(s.stream).font(Type.code(12)) }
            }.frame(maxWidth: .infinity, alignment: .leading) }
        }.padding(20)
    }
}

/// Read-only text for output of any size.
struct LogView: NSViewRepresentable {
    let text: String; var size: Double = 13; var wrap = true
    func makeNSView(context: Context) -> NSScrollView { let s = NSTextView.scrollableTextView(); let v = s.documentView as! NSTextView; v.isEditable = false; v.drawsBackground = false; s.drawsBackground = false; v.textContainerInset = .zero; v.textContainer?.lineFragmentPadding = 0; s.scrollerStyle = .overlay; s.autohidesScrollers = true; v.setAccessibilityLabel("Program output"); return s }
    func updateNSView(_ s: NSScrollView, context: Context) {
        let v = s.documentView as! NSTextView, a: [NSAttributedString.Key: Any] = [.font: NSFont.monospacedSystemFont(ofSize: size, weight: .regular), .foregroundColor: Ink.nsText, .paragraphStyle: { let p = NSMutableParagraphStyle(); p.lineSpacing = 4; return p }()]
        v.textContainer?.widthTracksTextView = wrap; v.isHorizontallyResizable = !wrap; if !wrap { v.textContainer?.size.width = 20000; v.maxSize.width = .greatestFiniteMagnitude }; s.hasHorizontalScroller = !wrap
        let end = s.contentView.bounds.maxY >= v.frame.height - 30
        if text.hasPrefix(v.string), !v.string.isEmpty { let add = String(text.dropFirst(v.string.count)); if !add.isEmpty { v.textStorage?.append(NSAttributedString(string: add, attributes: a)) } } else { v.textStorage?.setAttributedString(NSAttributedString(string: text, attributes: a)) }
        if end { v.scrollToEndOfDocument(nil) }   // follow only when already at the end
    }
}
/// Shows your page with no network, no stored data and no way to leave.
struct WebPreview: NSViewRepresentable {
    let html: String
    final class Guard: NSObject, WKNavigationDelegate { func webView(_ w: WKWebView, decidePolicyFor n: WKNavigationAction) async -> WKNavigationActionPolicy { n.navigationType == .other && ["about", "data", ""].contains(n.request.url?.scheme ?? "") ? .allow : .cancel } }
    func makeCoordinator() -> Guard { Guard() }
    func makeNSView(context: Context) -> WKWebView { let c = WKWebViewConfiguration(); c.websiteDataStore = .nonPersistent(); let w = WKWebView(frame: .zero, configuration: c); w.navigationDelegate = context.coordinator; return w }
    static let policy = "<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src data:; font-src data:; form-action 'none'\">"
    func updateNSView(_ w: WKWebView, context: Context) { let d = digest(html); if w.identifier?.rawValue != d { w.identifier = .init(d); w.loadHTMLString(Self.policy + html, baseURL: nil) } }
}
extension Studio {
    var previousResult: RunResult? { previous[activeID] }
    var previousText: String? { result?.stdout }
    /// While you move through a recording, the value that changed most recently.
    var scrubValue: (name: String, value: String)? {
        guard let t = trace, step < t.steps.count - 1 else { return nil }
        for k in stride(from: step, through: max(0, step - 400), by: -1) { if let c = t.changes(at: k).last(where: { $0.after.cells == nil && $0.after.pairs == nil && $0.after.text.count <= 14 }) { return (c.name, c.after.text) } }
        return nil
    }
    func sendLine(_ t: String) { stream += t + "\n"; let id = activeID; Task { await Runner.shared.send(t + "\n", document: id) } }
    func endInput() { let id = activeID; Task { await Runner.shared.sendEOF(document: id) } }
}
