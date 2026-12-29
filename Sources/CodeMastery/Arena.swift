import AppKit
import MasteryCore
import SwiftUI

struct Triage: Codable, Equatable { var hard = 0, idea = "", stuck = "", next = "", minutes = 0 }
extension AppModel {
    /// Unseen problem families from a range of levels, easiest first. Checkpoint and transfer items are never spent here, and reserve items only when nothing else is left.
    func draw(_ p: ContestProfile, from a: String, to b: String) -> [String] {
        guard let c = content else { return [] }; let seen = familiesSeen
        let pool = c.index.exercises.filter { $0.group >= a && $0.group <= b && $0.verified && ["guided", "reserve"].contains($0.slot) && !seen.contains($0.family) }.shuffled()
        var fam: Set<String> = [], one: [ContentIndex.E] = []; for e in pool where e.slot == "guided" && fam.insert(e.family).inserted { one.append(e) }; for e in pool where one.count < p.problems && e.slot == "reserve" && fam.insert(e.family).inserted { one.append(e) }
        one.sort { $0.level < $1.level }; guard one.count > p.problems else { return one.map(\.id) }
        return (0..<p.problems).map { one[(($0 * 2 + 1) * one.count) / (2 * p.problems)].id }
    }
    func event(_ k: ContestEvent.Kind, _ i: Int? = nil, _ t: String? = nil) { guard var c = contest else { return }; c.events.append(ContestEvent(at: now, kind: k, problem: i, text: t)); contest = c }
    /// If the app was closed or the Mac slept during a round, that time is taken out and the round says so.
    func restoreRound() { guard let c = contest, c.running else { return }; let beat = profile.get("beat", 0.0); guard beat > 0, now.timeIntervalSince1970 - beat > 60 else { return }; var k = c; k.events.append(ContestEvent(at: Date(timeIntervalSince1970: max(beat, c.events.last?.at.timeIntervalSince1970 ?? beat)), kind: .sleep)); k.events.append(ContestEvent(at: now, kind: .wake, text: "The clock stood still while the app was closed.")); contest = k; toast = "Your round is still here. The clock stood still while the app was closed." }
    func finishRound() { event(.finish); syncRestriction(); studio.settingsChanged() }
}
/// The clock and the problem letters, wherever you are.
struct RoundPill: View {
    @Environment(AppModel.self) private var app
    var body: some View {
        if let c = app.contest, c.running, app.route != .arena { TimelineView(.periodic(from: .now, by: 1)) { _ in
            let r = c.score()
            HStack(spacing: 4) {
                Button { app.route = .arena } label: { Text(c.remaining(at: app.now).map(clock) ?? clock(c.elapsed(at: app.now))).font(Type.body(13, .semibold)).monospacedDigit() }.buttonStyle(BareButton(active: true)).padding(.trailing, 6)
                ForEach(c.items.indices, id: \.self) { i in Button(c.letter(i)) { app.event(.open, i); app.open(c.items[i]) }.buttonStyle(BareButton(active: app.route == .problem(c.items[i]))).foregroundStyle(r.solvedAt[i] != nil ? Ink.pass : Ink.text).accessibilityLabel("Problem \(c.letter(i))\(r.solvedAt[i] != nil ? ", solved" : "")") }
            }.font(Type.body(13, .medium)).padding(.horizontal, 16).padding(.vertical, 7).glass(18)
        } }
    }
}
struct ArenaView: View {
    @Environment(AppModel.self) private var app
    enum Tab: String, CaseIterable { case rounds = "Rounds", proof = "Proof studio", judge = "Talk to a judge", author = "Make a problem", interview = "Interviews", official = "Official results" }
    private var tab: Binding<Tab> { app.tab("arena", .rounds) }
    var body: some View {
        if let c = app.contest, c.running || (!c.finished && c.events.last?.kind == .pause) { RoundView(c: c) }
        else {
            VStack(alignment: .leading, spacing: 0) {
                Tabs(items: Tab.allCases.map { ($0, $0.rawValue) }, selection: tab).padding(.leading, app.lead(40)).padding(.top, 18).padding(.bottom, 6)
                switch tab.wrappedValue { case .rounds: RoundsHome(); case .proof: ProofStudio(); case .judge: JudgeRoom(); case .author: AuthorView(); case .interview: InterviewRoom(); case .official: OfficialView() }
            }.frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
        }
    }
}
struct RoundsHome: View {
    @Environment(AppModel.self) private var app
    @State private var from = "B01"
    @State private var to = "B04"
    @State private var look: String?
    var body: some View {
        let past = app.profile.contests().filter(\.finished).reversed()
        ScrollView { VStack(alignment: .leading, spacing: 0) {
            PageTitle(title: "Practise under a clock", note: "Problems you have never seen, with no topics shown. Hints and explanations come back when you finish.")
            HStack(spacing: 10) { Text("Levels").font(Type.body(13)).foregroundStyle(Ink.second); Choose(label: "From level", items: Band.all.map { ($0.id, $0.title) }, selection: $from); Text("to").font(Type.body(13)).foregroundStyle(Ink.second); Choose(label: "To level", items: Band.all.filter { $0.id >= from }.map { ($0.id, $0.title) }, selection: $to) }.padding(.top, 20)
            VStack(spacing: 0) { ForEach(ContestProfile.all) { p in Button { let i = app.draw(p, from: from, to: max(from, to)); if i.count < p.problems { app.toast = "Only \(i.count) unseen problems fit those levels. Widen the range or choose a shorter format." } else { app.startRound(p, i) } } label: { HStack { VStack(alignment: .leading, spacing: 2) { Text(p.title).font(Type.body(16, .medium)); Text(note(p)).font(Type.body(12.5)).foregroundStyle(Ink.second) }; Spacer(); Text(p.minutes == 0 ? "No clock" : "\(p.minutes) min").font(Type.body(13)).monospacedDigit().foregroundStyle(Ink.second); Text("\(p.problems)").font(Type.display(20)).frame(width: 36, alignment: .trailing) } }.buttonStyle(RowButton()) } }.padding(.leading, -12).padding(.top, 14)
            if !past.isEmpty { SectionTitle("Earlier rounds"); ForEach(Array(past)) { c in let r = c.score(); VStack(alignment: .leading, spacing: 10) { Button { withAnimation(.settle) { look = look == c.id ? nil : c.id } } label: { HStack { Text(c.profile.title).font(Type.body(14)); Spacer(); Text("\(r.solved) of \(c.items.count)").font(Type.body(13, .medium)); Text(c.events.first?.at.formatted(date: .abbreviated, time: .omitted) ?? "").font(Type.body(12)).foregroundStyle(Ink.third) } }.buttonStyle(RowButton(selected: look == c.id)); if look == c.id { ReplayView(c: c, ghost: past.first { $0.profile.id == c.profile.id && ($0.events.first?.at ?? .distantFuture) < (c.events.first?.at ?? .distantPast) }).padding(.leading, 12).padding(.bottom, 16) } } }.padding(.leading, -12) }
        }.page(780) }
    }
    private func note(_ p: ContestProfile) -> String { switch p.id { case "sprint": "Read one statement and say exactly what it asks."; case "short": "Three problems, ordered by solves, then by time and wrong tries."; case "mixed": "Five problems whose value falls with time."; case "team": "Three roles, one keyboard. Alone, you switch roles."; case "subtasks": "Part of the tests earns part of the points."; default: "One hard problem over as many sessions as it takes." } }
}
/// A round in progress. The board records decisions, not keystrokes.
struct RoundView: View {
    @Environment(AppModel.self) private var app
    let c: Contest
    @State private var end = false
    @State private var note = ""
    var body: some View {
        let r = c.score()
        ScrollView { VStack(alignment: .leading, spacing: 0) {
            HStack(alignment: .firstTextBaseline) {
                VStack(alignment: .leading, spacing: 4) { Text(c.profile.title).font(Type.body(15)).foregroundStyle(Ink.second); TimelineView(.periodic(from: .now, by: 1)) { _ in Text(c.remaining(at: app.now).map(clock) ?? clock(c.elapsed(at: app.now))).font(Type.display(64, .ultraLight)).monospacedDigit().foregroundStyle(c.remaining(at: app.now) == 0 ? Ink.warn : Ink.text) } }
                Spacer(); Button(c.running ? "Pause" : "Resume") { app.event(c.running ? .pause : .resume) }.buttonStyle(QuietButton()); Button("Finish") { end = true }.buttonStyle(QuietButton())
            }
            if let m = c.remaining(at: app.now), m == 0 { Text("Time is up. You can keep going. Later solves are kept apart from the result.").font(Type.body(14)).foregroundStyle(Ink.warn).padding(.top, 6) }
            Text("\(r.solved) solved\(r.penalty > 0 ? ", \(Int(r.penalty)) penalty minutes" : "")\(c.profile.scoring != .solvedPenalty ? ", \(Int(r.points)) points" : "")").font(Type.body(14)).foregroundStyle(Ink.second).padding(.top, 6)
            if c.profile.team > 1 { TeamDesk(c: c).padding(.top, 18) }
            VStack(spacing: 14) { ForEach(c.items.indices, id: \.self) { i in ProblemCard(c: c, i: i, solved: r.solvedAt[i]) } }.padding(.top, 22)
        }.page(820).padding(.top, 20) }
        .confirmationDialog("Finish this round?", isPresented: $end) { Button("Finish") { app.finishRound() }; Button("Keep going", role: .cancel) {} } message: { Text("Results are fixed. You can still solve the rest afterwards, and those count as practice.") }
    }
}
struct ProblemCard: View {
    @Environment(AppModel.self) private var app
    let c: Contest, i: Int, solved: Double?
    @State private var t = Triage()
    var body: some View {
        let key = "triage.\(c.id).\(i)", parked = c.events.last { $0.problem == i && [.open, .park].contains($0.kind) }?.kind == .park, tries = c.events.count { $0.kind == .submit && $0.problem == i }
        VStack(alignment: .leading, spacing: 12) {
            HStack(spacing: 14) { Text(c.letter(i)).font(Type.display(26)).foregroundStyle(solved != nil ? Ink.pass : Ink.text).frame(width: 30); if let s = solved { Text("Solved at \(clock(s))").font(Type.body(14)).foregroundStyle(Ink.pass) } else { Text(tries == 0 ? (parked ? "Parked" : "") : "\(tries) tr\(tries == 1 ? "y" : "ies")\(parked ? ", parked" : "")").font(Type.body(14)).foregroundStyle(Ink.second) }; Spacer()
                if solved == nil { Button("I see an idea") { app.event(.idea, i) }.buttonStyle(BareButton()); Button("Park it") { app.event(.park, i, t.next) }.buttonStyle(BareButton()) }; Button("Open") { app.event(.open, i); app.open(c.items[i]) }.buttonStyle(QuietButton(tint: Ink.ion)) }.font(Type.body(13))
            if solved == nil { HStack(spacing: 10) { Picker("Feels", selection: $t.hard) { Text("Not judged").tag(0); Text("Easy").tag(1); Text("Fair").tag(2); Text("Hard").tag(3); Text("Very hard").tag(4) }.labelsHidden().fixedSize(); field("Likely approach", $t.idea); field("What blocks me", $t.stuck); field("Cheapest next step", $t.next) } }
        }.padding(16).background(RoundedRectangle(cornerRadius: 18).fill(Ink.fill)).onAppear { t = app.profile.get(key, Triage()) }.onChange(of: t) { app.profile.set(key, t) }
    }
    private func field(_ l: String, _ b: Binding<String>) -> some View { TextField(l, text: b).textFieldStyle(.plain).font(Type.body(13)).padding(8).background(RoundedRectangle(cornerRadius: 9).fill(Ink.fill)) }
}
struct TeamDesk: View {
    @Environment(AppModel.self) private var app
    let c: Contest
    @State private var role = 0
    @State private var hand = ""
    static let roles = [("Keyboard", "Only you type. Everyone else is on paper."), ("Thinking", "Read ahead and bring one checked idea."), ("Checking", "Attack the proof and prepare hard cases.")]
    var body: some View { VStack(alignment: .leading, spacing: 10) {
        HStack { Tabs(items: Self.roles.indices.map { ($0, Self.roles[$0].0) }, selection: $role); Spacer(); Text("Solo rehearsal of a three-person round").font(Type.body(12)).foregroundStyle(Ink.third) }
        Text(Self.roles[role].1).font(Type.body(14)).foregroundStyle(Ink.second)
        HStack { TextField("Hand-off: what the next person needs to know", text: $hand).textFieldStyle(.plain).font(Type.body(14)).padding(10).background(RoundedRectangle(cornerRadius: 10).fill(Ink.fill)); Button("Hand over") { app.event(.note, nil, "\(Self.roles[role].0) handed over: \(hand)"); hand = ""; role = (role + 1) % 3 }.buttonStyle(QuietButton()).disabled(hand.isEmpty) }
    } }
}
/// Where the time went, one lane for each problem, and one thing to try next.
struct ReplayView: View {
    @Environment(AppModel.self) private var app
    let c: Contest; var ghost: Contest?
    var body: some View {
        let end = c.events.last { $0.kind == .finish }?.at ?? app.now, total = max(1, c.elapsed(at: end)), phases = c.timeByPhase(at: end), r = c.score()
        VStack(alignment: .leading, spacing: 14) {
            VStack(alignment: .leading, spacing: 8) { ForEach(c.items.indices, id: \.self) { i in HStack(spacing: 12) {
                Text(c.letter(i)).font(Type.body(13, .semibold)).frame(width: 16)
                GeometryReader { g in ZStack(alignment: .leading) { Capsule(style: .circular).fill(Ink.fill); ForEach(Array(spans(i, end).enumerated()), id: \.offset) { _, s in Capsule(style: .circular).fill(s.2 ? Ink.third.opacity(0.5) : Ink.ice).frame(width: max(3, g.size.width * (s.1 - s.0) / total)).offset(x: g.size.width * s.0 / total) }
                    ForEach(Array(marks(i).enumerated()), id: \.offset) { _, m in Image(systemName: m.1 == .passed ? "checkmark.circle.fill" : "xmark.circle.fill").font(.system(size: 11)).foregroundStyle(m.1 == .passed ? Ink.pass : Ink.fail).background(Circle().fill(Ink.void)).offset(x: g.size.width * m.0 / total - 5) } } }.frame(height: 12)
                Button(app.solved(c.items[i]) ? "Solved" : "Solve it now") { app.open(c.items[i]) }.buttonStyle(BareButton()).font(Type.body(12)).frame(width: 84, alignment: .leading)
            } } }
            Text(phases.map { "\($0.0) \(clock($0.1))" }.joined(separator: "   ")).font(Type.body(12.5)).monospacedDigit().foregroundStyle(Ink.second)
            if c.events.contains(where: { $0.kind == .wake }) { Text("The clock stood still while the app was closed or asleep.").font(Type.body(12)).foregroundStyle(Ink.third) }
            if let g = ghost { let q = g.score(upTo: total); Text("At this point last time you had \(q.solved) solved. This time, \(r.solved).").font(Type.body(13)).foregroundStyle(Ink.second) }
            Text(advice(phases, r)).font(Type.body(15)).fixedSize(horizontal: false, vertical: true)
        }
    }
    private func spans(_ i: Int, _ end: Date) -> [(Double, Double, Bool)] { var o: [(Double, Double, Bool)] = [], on: Double?; for e in c.events { let t = c.elapsed(at: e.at); if e.kind == .open || e.kind == .park || e.kind == .finish { if let s = on { o.append((s, t, false)); on = nil } }; if e.kind == .open, e.problem == i { on = t } }; if let s = on { o.append((s, c.elapsed(at: end), false)) }; return o }
    private func marks(_ i: Int) -> [(Double, Verdict)] { c.events.filter { $0.kind == .submit && $0.problem == i }.map { (c.elapsed(at: $0.at), $0.verdict ?? .wrongAnswer) } }
    private func advice(_ p: [(String, Double)], _ r: Contest.Row) -> String {
        let total = max(1, p.map(\.1).reduce(0, +)), share = Dictionary(p.map { ($0.0, $0.1 / total) }, uniquingKeysWith: +)
        if r.wrong >= 3 { return "Next time, spend ninety seconds before each submission on the smallest and the largest legal input." }
        if (share["Debugging"] ?? 0) > 0.35 { return "Next time, write the plan in five lines before typing. Most of this round went into fixing code." }
        if (share["Reading"] ?? 0) > 0.5 { return "Next time, read every statement once before settling on one. Compare which one you would have chosen." }
        if r.solved == c.items.count { return "Next time, choose a harder range. Everything here was within reach." }
        return "Next time, write down the cheapest experiment before you leave a problem, so you can come back to it faster."
    }
}
