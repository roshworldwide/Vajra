import AppKit
import MasteryCore
import SwiftUI

extension AppModel {
    private func dayKey(_ d: Date) -> String { let c = Calendar.current.dateComponents([.year, .month, .day], from: d); return String(format: "%04d-%02d-%02d", c.year!, c.month!, c.day!) }
    /// Focused time is stored for each local day, so a restart loses at most a few seconds.
    func bankFocus() { let s = focusedSeconds - bankedFocus; guard s >= 5 else { return }; bankedFocus = focusedSeconds; let k = "focus.\(dayKey(now))"; profile.set(k, profile.get(k, 0.0) + s) }
    func focusHours(from a: Date, to b: Date) -> Double { var t = 0.0, d = Calendar.current.startOfDay(for: a); while d < b { t += profile.get("focus.\(dayKey(d))", 0.0); d = Calendar.current.date(byAdding: .day, value: 1, to: d)! }; return t / 3600 }
    func adjustFocus(minutes: Double) { let k = "focus.\(dayKey(now))"; profile.set(k, max(0, profile.get(k, 0.0) + minutes * 60)); try? profile.record("focusAdjusted", subject: k, ["minutes": minutes]) }

    /// Skills first met in a window, judged after the same follow-up time for everyone.
    func cohort(_ name: String, from: Date, days: Int, follow: Int) -> Cohort {
        let end = Calendar.current.date(byAdding: .day, value: days, to: from)!, judge = Calendar.current.date(byAdding: .day, value: follow, to: end)!
        let by = Dictionary(grouping: attempts.filter(\.counts), by: \.skill), mine = by.filter { k, v in let f = v.map(\.at).min()!; return f >= from && f < end }
        let kept = mine.keys.filter { k in Scheduler.replay(mine[k]!.filter { $0.at < judge }, settings: settings.scheduler)[k]?.status == .retained }
        let lv = mine.values.flatMap { $0 }.compactMap { a in content?.exerciseByID[a.item].map { Double(max(1, $0.level)) } }
        let late = mine.values.flatMap { v -> [Attempt] in guard let ok = v.filter(\.independent).map(\.at).min() else { return [] }; return v.filter { $0.at.timeIntervalSince(ok) >= 7 * 86400 && $0.at < judge } }
        return Cohort(name: name, enrolled: Array(mine.keys), retained: kept, focusedHours: focusHours(from: from, to: end), followUpDays: follow, completeFollowUp: now >= judge, meanDifficulty: Stats.mean(lv) ?? 1, recall: late.isEmpty ? nil : Double(late.count(where: \.independent)) / Double(late.count))
    }
    struct Evidence: Identifiable { var id: String, count: Int, latest: String?, latestTitle: String, next: String }
    /// Eleven kinds of evidence. None of them can stand in for another.
    var evidence: [Evidence] {
        let ok = attempts.filter(\.independent), c = content
        func labs(_ p: (ContentIndex.B) -> Bool) -> [Attempt] { ok.filter { a in c?.labByID[a.item].map(p) ?? false } }
        func ex(_ p: (ContentIndex.E) -> Bool) -> [Attempt] { ok.filter { a in c?.exerciseByID[a.item].map(p) ?? false } }
        func row(_ n: String, _ a: [Attempt], _ next: String) -> Evidence { let l = a.max { $0.at < $1.at }?.item; return .init(id: n, count: Set(a.map(\.item)).count, latest: l, latestTitle: l.flatMap { x in c?.exerciseByID[x]?.title ?? c?.labByID[x]?.title } ?? "", next: next) }
        let checks = c?.index.lessons.filter { l in let s = profile.get("lesson.\(l.id)", LessonState()); return !s.checks.isEmpty } ?? []
        let bands = Band.all.reduce(0) { $0 + profile.get("proofs.\($1.id)", 0) }, benches = (c?.index.labs ?? []).map { ($0.id, profile.get("bench.\($0.id)", BenchState())) }, reviewed = benches.filter { !$0.1.reviews.isEmpty }, handed = benches.filter { $0.1.handoff.count > 40 }
        let designs = profile.get("designs", [DesignDoc]()).filter { !$0.simplest.isEmpty && !$0.alternatives.isEmpty }
        return [
            .init(id: "Comprehension", count: checks.count, latest: checks.last?.id, latestTitle: checks.last?.title ?? "", next: "Answer the checks in one lesson, or read an unfamiliar lab."),
            row("Algorithm choice", ex { $0.slot == "checkpoint" || $0.slot == "transfer" }, "Take a set of three unseen problems without a topic shown."),
            .init(id: "Proof", count: bands, latest: nil, latestTitle: "", next: "Defend one idea in the proof studio."),
            row("Implementation", ex { _ in true }, "Solve one problem with no hints."),
            row("Debugging", labs { $0.slot == "repair" } + ex { $0.slot == "debug" || $0.slot == "contrast" }, "Repair one lab, starting from the bug report."),
            row("Systems reasoning", labs { ["E04", "E05", "E07", "E08"].contains($0.group) }, "Try the reading lab in Machine and memory."),
            row("Testing", labs { $0.slot == "testdesign" || $0.group == "E09" }, "Design a test that catches a believable wrong patch."),
            .init(id: "Design", count: designs.count, latest: nil, latestTitle: designs.last?.title ?? "", next: "Write the simplest design that could work, then name one alternative."),
            row("Reliability", labs { ["E08", "E10", "E12"].contains($0.group) }, "Run one incident from first symptom to prevention."),
            .init(id: "Collaboration", count: reviewed.count, latest: reviewed.last?.0, latestTitle: reviewed.last.flatMap { c?.labByID[$0.0]?.title } ?? "", next: "Review a teammate's patch after finishing a lab."),
            .init(id: "Communication", count: handed.count, latest: handed.last?.0, latestTitle: handed.last.flatMap { c?.labByID[$0.0]?.title } ?? "", next: "Write a hand-off that someone could act on tomorrow."),
        ]
    }
    func exportHistory(csv: Bool) {
        let p = NSSavePanel(); p.nameFieldStringValue = csv ? "attempts.csv" : "attempts.json"; guard p.runModal() == .OK, let u = p.url else { return }
        do { if csv { let q: (String) -> String = { "\"" + $0.replacing("\"", with: "\"\"") + "\"" }; let f = ISO8601DateFormatter()
                try (["item,skill,family,slot,language,date,time_zone,outcome,score,help,outside_help,answer_seen_before,first_try,confidence,focused_seconds,track,simulated"] + attempts.map { a in [q(a.item), q(a.skill), q(a.family), a.slot, a.language, f.string(from: a.at), q(a.zone), a.outcome.rawValue, "\(a.score)", q(a.help.title), "\(a.outsideHelp)", "\(a.exposed)", "\(a.firstTry)", a.confidence.map(String.init) ?? "", "\(Int(a.activeSeconds))", a.track, "\(a.simulated)"].joined(separator: ",") }).joined(separator: "\n").write(to: u, atomically: true, encoding: .utf8)
            } else { let e = JSONEncoder(); e.outputFormatting = [.prettyPrinted, .sortedKeys]; e.dateEncodingStrategy = .iso8601; try e.encode(attempts).write(to: u) } } catch { toast = "Export stopped. \(error.localizedDescription)" }
    }
}

struct ProgressScreen: View {
    @Environment(AppModel.self) private var app
    enum Tab: String, CaseIterable { case map = "Map", evidence = "Evidence", experiment = "Experiment", week = "This week", plan = "Plan" }
    private var tab: Binding<Tab> { app.tab("progress", .map) }
    @State private var sky = SkyState()
    var body: some View {
        ZStack(alignment: .topLeading) {
            switch tab.wrappedValue {
            case .map: map
            case .evidence: ScrollView { EvidencePane().page(820).padding(.top, 50) }
            case .experiment: ScrollView { ExperimentPane().page(820).padding(.top, 50) }
            case .week: ScrollView { WeekPane().page(720).padding(.top, 50) }
            case .plan: ScrollView { WeekPlanPane().page(980).padding(.top, 50) }
            }
            Tabs(items: Tab.allCases.map { ($0, $0.rawValue) }, selection: tab).padding(.leading, app.lead(40)).padding(.top, 18)
        }
    }
    @ViewBuilder private var map: some View {
        if let c = app.content {
            let s = app.skills.values, own = s.count { $0.status == .independent || $0.status == .retained }, kept = s.count { $0.status == .retained }
            SkyView(stars: SkyMap.stars(c.index, app: app), state: sky, center: CGPoint(x: 0.54, y: 0.53), scale: 0.60, labels: true, tilt: 0.70) { app.open($0.id) }.ignoresSafeArea()
            if let h = sky.hover { VStack(alignment: .leading, spacing: 2) { Text(h.star.title).font(Type.body(13, .semibold)); Text(h.star.status.title).font(Type.body(12)).foregroundStyle(Ink.second) }.padding(.horizontal, 12).padding(.vertical, 8).glass(14).position(x: h.at.x, y: h.at.y - 36).allowsHitTesting(false) }
            VStack(alignment: .leading, spacing: 6) { Text("\(own)").font(Type.display(76, .ultraLight)).contentTransition(.numericText()); Text(own == 1 ? "idea you can use on your own" : "ideas you can use on your own").font(Type.body(15)).foregroundStyle(Ink.second); Text(kept == 0 ? "An idea is kept once it survives a week and an unfamiliar problem." : "\(kept) kept after a week and an unfamiliar problem").font(Type.body(13)).foregroundStyle(Ink.third).frame(maxWidth: app.narrow ? 250 : 480, alignment: .leading).fixedSize(horizontal: false, vertical: true) }.frame(maxHeight: .infinity, alignment: .bottomLeading).padding(.leading, 40).padding(.bottom, 40).allowsHitTesting(false)
            HStack(spacing: 18) { ForEach([SkillStatus.learning, .assisted, .independent, .retained, .needsReview], id: \.self) { k in HStack(spacing: 7) { StatusDot(s: k); Text(k.title).font(Type.body(12)).foregroundStyle(Ink.second) } } }.frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .bottomTrailing).padding(28).allowsHitTesting(false)
        } else { MissingContent() }
    }
}
struct EvidencePane: View {
    @Environment(AppModel.self) private var app
    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            PageTitle(title: "What you have shown", note: "Each kind of evidence stands alone. A high score in one never fills a gap in another.")
            ForEach(app.evidence) { e in Button { if let l = e.latest { app.open(l) } else if e.id == "Design" || e.id == "Reliability" { app.route = .design } else if e.id == "Proof" || e.id == "Algorithm choice" { app.route = .arena } else { app.route = .projects } } label: { HStack(alignment: .firstTextBaseline, spacing: 18) { Text("\(e.count)").font(Type.display(22)).monospacedDigit().foregroundStyle(e.count == 0 ? Ink.third : Ink.text).frame(width: 44, alignment: .trailing); VStack(alignment: .leading, spacing: 2) { Text(e.id).font(Type.body(15)); Text(e.latestTitle.isEmpty ? e.next : "Latest: \(e.latestTitle). Next: \(e.next.lowercasedFirst)").font(Type.body(12.5)).foregroundStyle(Ink.second).multilineTextAlignment(.leading) } } }.buttonStyle(RowButton()) }.padding(.leading, -12)
            if !app.skills.isEmpty { SectionTitle("Ideas"); ForEach(app.skills.values.sorted { ($0.status.rawValue, $0.skill) < ($1.status.rawValue, $1.skill) }, id: \.skill) { s in DisclosureGroup { VStack(alignment: .leading, spacing: 5) { ForEach(Array(s.log.suffix(6).enumerated()), id: \.offset) { Text($1.text).font(Type.body(12.5)).foregroundStyle(Ink.second) }; HStack { Button("Practise") { app.practise(s.skill) }; Button("Later") { app.deferSkill(s.skill, days: 3) }; Button("Start this idea again") { app.resetSkill(s.skill) } }.buttonStyle(BareButton()).font(Type.body(12)) }.padding(.vertical, 6).padding(.leading, 28) } label: { HStack(spacing: 12) { StatusDot(s: s.status); Text(app.skillTitle(s.skill)).font(Type.body(14)); Spacer(); Text(s.status.title).font(Type.body(12)).foregroundStyle(Ink.second) }.padding(.vertical, 5) } } }
            if !app.attempts.isEmpty { SectionTitle("Recent attempts"); ForEach(app.attempts.suffix(20).reversed()) { a in HStack(spacing: 12) { Image(systemName: a.outcome == .passed ? "checkmark" : a.outcome == .toolFailure || a.outcome == .interrupted ? "minus" : "xmark").foregroundStyle(a.outcome == .passed ? Ink.pass : Ink.third).frame(width: 14); Text(app.content?.exerciseByID[a.item]?.title ?? app.content?.labByID[a.item]?.title ?? a.item).font(Type.body(13.5)); Spacer(); Text(a.outsideHelp ? "Outside help" : a.help.title).font(Type.body(12)).foregroundStyle(Ink.second); Text(a.at.formatted(date: .abbreviated, time: .shortened)).font(Type.body(12)).foregroundStyle(Ink.third)
                Menu { Button("I had outside help") { fix(a, .init(attempt: a.id, outsideHelp: true, reason: "Learner correction")) }; Button("I had no outside help") { fix(a, .init(attempt: a.id, outsideHelp: false, reason: "Learner correction")) }; Button("This was a tool problem") { fix(a, .init(attempt: a.id, outcome: .toolFailure, reason: "Learner correction")) } } label: { Image(systemName: "ellipsis") }.menuStyle(.borderlessButton).menuIndicator(.hidden).fixedSize().accessibilityLabel("Correct this record") }.padding(.vertical, 5) } }
            HStack { Button("Export as CSV…") { app.exportHistory(csv: true) }; Button("Export as JSON…") { app.exportHistory(csv: false) } }.buttonStyle(QuietButton()).padding(.top, 24)
        }
    }
    private func fix(_ a: Attempt, _ c: Profile.Correction) { try? app.profile.correct(c); app.refresh(); app.toast = "Corrected. The original record is kept." }
}
struct ExperimentPane: View {
    @Environment(AppModel.self) private var app
    @State private var days = 28
    @State private var follow = 30
    var body: some View {
        let first = app.attempts.filter(\.counts).map(\.at).min()
        VStack(alignment: .leading, spacing: 0) {
            PageTitle(title: "Is it working?", note: "Skills still usable after a month, for every ten focused hours. Your first weeks are compared with later ones, and with nobody else.")
            HStack(spacing: 20) { Picker("Group length", selection: $days) { Text("2 weeks").tag(14); Text("4 weeks").tag(28) }.fixedSize(); Picker("Wait before judging", selection: $follow) { Text("7 days").tag(7); Text("30 days").tag(30) }.fixedSize() }.font(Type.body(13)).padding(.top, 18)
            if let f = first {
                let base = Calendar.current.startOfDay(for: f), a = app.cohort("First \(days) days", from: base, days: days, follow: follow), start = Calendar.current.date(byAdding: .day, value: -(days + follow), to: app.now)!, b = app.cohort("Latest complete \(days) days", from: max(start, Calendar.current.date(byAdding: .day, value: days, to: base)!), days: days, follow: follow), r = Throughput.compare(baseline: a, current: b)
                HStack(alignment: .firstTextBaseline, spacing: 14) { Text(r.ratio.map { "\($0.formatted(.number.precision(.fractionLength(0...1))))×" } ?? "Too early").font(Type.display(54, .ultraLight)).foregroundStyle(r.highlighted ? Ink.ion : Ink.text); Text(r.ratio == nil ? "to say" : "observed, not a promise").font(Type.body(14)).foregroundStyle(Ink.second) }.padding(.top, 26)
                ForEach(r.lines, id: \.self) { Text($0).font(Type.body(14)).padding(.top, 4) }; ForEach(r.warnings, id: \.self) { Text($0).font(Type.body(13)).foregroundStyle(Ink.warn).padding(.top, 4) }
            } else { Text("Your first few unfamiliar problems become the baseline.").font(Type.body(15)).foregroundStyle(Ink.second).padding(.top, 26) }
            SectionTitle("Measures")
            Grid(alignment: .leading, horizontalSpacing: 26, verticalSpacing: 10) { ForEach(measures, id: \.0) { m in GridRow { Text(m.0).font(Type.body(14)); Text(m.1).font(Type.body(14, .medium)).monospacedDigit(); Text(m.2).font(Type.body(12)).foregroundStyle(Ink.third) } } }
            HStack(spacing: 10) { Text("Thinking away from the keyboard counts too.").font(Type.body(13)).foregroundStyle(Ink.second); Button("Add 10 minutes") { app.adjustFocus(minutes: 10); app.toast = "Ten minutes added to today." }.buttonStyle(QuietButton()) }.padding(.top, 22)
        }
    }
    private var measures: [(String, String, String)] {
        let a = app.attempts.filter(\.counts), first = a.filter(\.firstTry), good = first.filter(\.independent), t = a.filter { $0.slot == "transfer" }
        func of(_ n: Int, _ d: Int) -> String { d == 0 ? "No data" : "\(n) of \(d)" }
        var late = 0, held = 0; for v in Dictionary(grouping: a, by: \.skill).values { if let k = v.filter(\.independent).map(\.at).min() { let l = v.filter { $0.at.timeIntervalSince(k) >= 7 * 86400 }; late += l.count; held += l.count(where: \.independent) } }
        let m = app.profile.mistakes(), rep = Dictionary(grouping: m, by: \.category).values.filter { $0.count > 1 }.map(\.count).reduce(0, +), sure = a.filter { ($0.confidence ?? 0) >= 4 }
        let span = a.map(\.at).min().map { "since \($0.formatted(date: .abbreviated, time: .omitted))" } ?? ""
        return [("First try, no help", of(good.count, first.count), span), ("Median focused time to solve", Stats.median(good.map(\.activeSeconds).filter { $0 > 0 }).map { "\(Int(($0 / 60).rounded(.up))) min" } ?? "No data", "Waiting for tools is not counted"), ("Recall after a week", of(held, late), "Unaided, 7 or more days later"), ("Unfamiliar settings", of(t.count(where: \.independent), t.count), "Transfer problems"), ("Hints for each problem", a.isEmpty ? "No data" : (Double(a.reduce(0) { $0 + min(6, $1.help.rawValue) }) / Double(a.count)).formatted(.number.precision(.fractionLength(1))), "0 is none, 6 is partial code"), ("Right when you felt sure", of(sure.count { $0.outcome == .passed }, sure.count), "Confidence 4 or 5"), ("Repeated mistakes", of(rep, m.count), "Same kind more than once"), ("Focused time, last 7 days", "\(Int(app.focusHours(from: app.now.addingTimeInterval(-6 * 86400), to: app.now) * 60)) min", "Only while this app is in front")]
    }
}
struct WeekPane: View {
    @Environment(AppModel.self) private var app
    var body: some View {
        let from = app.now.addingTimeInterval(-7 * 86400), a = app.attempts.filter { $0.at >= from && $0.counts }, solved = Set(a.filter(\.independent).map(\.item)), helped = Set(a.filter { $0.outcome == .passed && !$0.independent }.map(\.item)).subtracting(solved), missed = Set(a.filter { $0.outcome != .passed }.map(\.item)).subtracting(solved).subtracting(helped), d = Recommender.difficulty(app.attempts)
        let text = a.isEmpty ? "Nothing was recorded in the last seven days. That is fine. Start with the shortest thing on Today." : "You solved \(solved.count) on your own and \(helped.count) with help. \(missed.isEmpty ? "Nothing is left unresolved." : "\(missed.count) still resist you.")"
        let next = switch d { case .harder: "Choose the harder option for your next three problems and see whether you still pass without hints."; case .repair: "Pick one idea that failed twice and do its shortest repair before anything new."; case .vary: "Try the same idea in a different kind of problem and compare how long the first good idea takes."; case .insufficient: "Predict the result out loud before every run for one session. Count how often you are wrong." }
        VStack(alignment: .leading, spacing: 0) {
            Text(text).font(Type.display(28)).lineSpacing(6).fixedSize(horizontal: false, vertical: true)
            SectionTitle("One experiment for next week").padding(.top, 20); Text(next).font(Type.body(16)).foregroundStyle(Ink.second).fixedSize(horizontal: false, vertical: true)
            if !missed.isEmpty { SectionTitle("Still open"); ForEach(missed.sorted(), id: \.self) { i in Button(app.content?.exerciseByID[i]?.title ?? app.content?.labByID[i]?.title ?? i) { app.open(i) }.buttonStyle(RowButton()) }.padding(.leading, -12) }
            Button("Write about it") { let n = Note(title: "Week of \(app.now.formatted(date: .abbreviated, time: .omitted))", body: "\(text)\n\n**Next experiment.** \(next)\n\n" + NoteTemplate.week.body, folder: "Weeks"); try? app.profile.save(n); app.noteID = n.id; app.route = .notebook }.buttonStyle(QuietButton()).padding(.top, 26)
        }
    }
}
