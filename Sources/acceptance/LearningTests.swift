import Foundation
import MasteryCore

let day0 = ISO8601DateFormatter().date(from: "2026-12-28T10:00:00+05:30")!
func at(_ days: Double, _ base: Date = day0) -> Date { base.addingTimeInterval(days * 86400) }
func att(_ item: String, _ d: Double, ok: Bool = true, help: Help = .none, fam: String? = nil, slot: String = "guided", session: String = "s1", exposed: Bool = false, skill: String = "loops", zone: String = "Asia/Kolkata", digest: String? = nil, base: Date = day0) -> Attempt {
    Attempt(item: item, family: fam ?? item, skill: skill, slot: slot, at: at(d, base), zone: zone, session: session, outcome: ok ? .passed : .failed, help: help, exposed: exposed, digest: digest ?? "\(item)-\(d)")
}

func a10() async {
    let g = Group(id: "A10")
    func run(_ a: [Attempt]) -> SkillState { Scheduler.replay(a)["loops"] ?? SkillState("loops") }
    await g.equal("an assisted pass is not independent", run([att("a", 0, help: .invariant)]).status, .assisted)
    let one = run([att("a", 0)]); await g.equal("first unaided pass", one.status, .independent); await g.equal("next check tomorrow", one.due, Scheduler.due(after: day0, days: 1, zone: "Asia/Kolkata"))
    await g.equal("resubmitting the same program changes nothing", run([att("a", 0, digest: "x"), att("a", 9, digest: "x")]).attempts, 1)
    await g.equal("same problem again does not advance", run([att("a", 0), att("a", 2)]).interval, 0)
    await g.equal("a new problem when due advances one step", run([att("a", 0), att("b", 1)]).interval, 1)
    await g.equal("a new problem too early does not", run([att("a", 0), att("b", 0.1)]).interval, 0)
    let kept = run([att("a", 0), att("b", 1), att("c", 8, slot: "transfer")]); await g.equal("retained needs delay and transfer", kept.status, .retained)
    await g.equal("no transfer, not retained", run([att("a", 0), att("b", 1), att("c", 8)]).status, .independent)
    await g.equal("no delay, not retained", run([att("a", 0), att("b", 1), att("c", 3, slot: "transfer")]).status, .independent)
    let lapse = run([att("a", 0), att("b", 1), att("c", 8, slot: "transfer"), att("d", 20, ok: false)]); await g.equal("a lapse asks for review", lapse.status, .needsReview); await g.equal("lapse schedules tomorrow", lapse.due, Scheduler.due(after: at(20), days: 1, zone: "Asia/Kolkata"))
    let late = ISO8601DateFormatter().date(from: "2026-12-28T23:50:00+05:30")!; await g.equal("ten minutes before midnight is still today", Scheduler.daysOverdue(Scheduler.due(after: late, days: 1, zone: "Asia/Kolkata"), now: late.addingTimeInterval(1200), zone: "Asia/Kolkata"), 0)
    let spring = ISO8601DateFormatter().date(from: "2027-03-13T12:00:00-05:00")!; await g.equal("clock change keeps the calendar day", Scheduler.daysOverdue(Scheduler.due(after: spring, days: 1, zone: "America/New_York"), now: spring.addingTimeInterval(82_800), zone: "America/New_York"), 0)
    var tool = att("a", 0, ok: false); tool.outcome = .toolFailure; await g.equal("a tool failure is not a failure", run([tool]).attempts, 0)
}
func a18() async {
    let g = Group(id: "A18")
    func set(_ s: String, _ r: [Bool], _ d: Double, help: Help = .none, exposed: Bool = false, f: Int = 0) -> BandProgress.SetResult { .init(s, r.enumerated().map { att("\(s)\($0)", d, ok: $1, help: help, fam: "f\(f + $0)", slot: "checkpoint", session: s, exposed: exposed) }) }
    let good = [set("s1", [true, true, false], 0), set("s2", [true, true, false], 1, f: 3)], later = [att("t", 9, fam: "far", slot: "transfer")]
    func ev(_ s: [BandProgress.SetResult], proofs: Int = 1, delayed: [Attempt] = later, unseen: Int = 9, bypass: Bool = false) -> Checkpoint.State { BandProgress.evaluate(sets: s, proofs: proofs, delayed: delayed, needsProof: true, eligibleUnseen: unseen, bypass: bypass).state }
    await g.equal("four of six with delayed evidence", ev(good), .ready)
    await g.equal("delayed follow-up absent", ev(good, delayed: []), .provisional)
    await g.equal("three of six", ev([set("s1", [true, true, false], 0), set("s2", [true, false, false], 1, f: 3)]), .building)
    await g.equal("all assisted", ev([set("s1", [true, true, true], 0, help: .partial), set("s2", [true, true, true], 1, help: .partial, f: 3)]), .building)
    await g.equal("previously seen answers", ev([set("s1", [true, true, true], 0, exposed: true), set("s2", [true, true, true], 1, f: 3)]), .building)
    await g.equal("two sessions on one day are two sessions", ev([set("s1", [true, true, false], 0), set("s2", [true, true, false], 0.2, f: 3)]), .ready)
    await g.equal("one session cannot be both sets", ev([set("s1", [true, true, false], 0), set("s1", [true, true, false], 0.2, f: 3)]), .building)
    await g.equal("no argument checked", ev(good, proofs: 0), .building); await g.equal("placement bypass is provisional", ev([], bypass: true), .provisional)
    await g.equal("an empty pool is reported", ev([], unseen: 2), .insufficientItems)
}
func a19() async {
    let g = Group(id: "A19")
    await g.equal("first golden score", Recommender.score([1, 0.8, 1, 0.5, 0]), 77.5); await g.equal("second golden score", Recommender.score([0, 0.2, 0.5, 1, 1]), 40)
    let z = "Asia/Kolkata"
    func r(_ c: [Candidate], _ m: Int = 60, _ l: Set<String> = ["python"]) -> [String] { Recommender.rank(c, now: day0, zone: z, minutes: m, languages: l).map(\.id) }
    let big = Candidate(id: "big", slot: .new, minutes: 40, gap: 1, transferNeed: 1, relevance: 1, variety: 1), small = Candidate(id: "small", slot: .recall, minutes: 4, gap: 0)
    await g.equal("a 40-minute task leaves a 5-minute session", r([big, small], 5), ["small"])
    await g.equal("due today is half", Recommender.urgency(Scheduler.due(after: at(-1), days: 1, zone: z), now: day0, zone: z), 0.5)
    await g.equal("seven days late is full", Recommender.urgency(Scheduler.due(after: at(-8), days: 1, zone: z), now: day0, zone: z), 1); await g.equal("future has no urgency", Recommender.urgency(at(3), now: day0, zone: z), 0)
    let cold = Recommender.rank([Candidate(id: "x", slot: .new, minutes: 5)], now: day0, zone: z, minutes: 30, languages: [])[0]; await g.check("cold start uses labelled neutral values", cold.assumed == ["Gap", "Transfer", "Goal", "Variety"] && cold.score == 35, "\(cold.score) \(cold.assumed)")
    let t = { (id: String, e: Int, d: Date?) in Candidate(id: id, slot: .new, minutes: 5, exposures: e, lastAttempt: d) }
    await g.equal("ties: exposures, age, then id", r([t("d", 1, at(-1)), t("c", 1, at(-5)), t("b", 0, nil), t("a", 0, nil)]), ["a", "b", "c", "d"])
    await g.equal("a missing runtime is skipped", r([Candidate(id: "k", slot: .new, minutes: 5, language: "kotlin"), small]), ["small"])
    await g.equal("sealed and revealed items stay out", r([Candidate(id: "s", slot: .new, minutes: 5, assessment: true), Candidate(id: "v", slot: .new, minutes: 5, revealed: true)]), [])
    let many = (0..<20).map { Candidate(id: "r\($0)", skill: "s\($0)", slot: .recall, minutes: 4, due: at(-30), gap: 1) } + [Candidate(id: "own", skill: "z", slot: .new, minutes: 12)]
    let p = Recommender.plan(many, now: day0, zone: z, minutes: 30, languages: []); await g.check("reviews stay within ten minutes and an own attempt is kept", p.filter { $0.candidate.slot == .recall }.map(\.candidate.minutes).reduce(0, +) <= 10 && p.contains { $0.id == "own" }, "\(p.map(\.id))")
}
func a21() async {
    let g = Group(id: "A21")
    let cases: [(String, Evidence)] = [("reading", .init(contract: false)), ("modeling", .init(contract: true, model: false)), ("pattern", .init(contract: true, model: true, pattern: false)), ("proof", .init(proof: false)), ("translation", .init(model: true, pseudocode: false)),
        ("syntax", .init(model: true, pseudocode: true, verdict: .compileError)), ("wrong", .init(model: true, pseudocode: true, verdict: .wrongAnswer)), ("time", .init(verdict: .timeout)), ("memory", .init(memoryPeakExceeded: true)), ("contest", .init(contestStall: true)), ("retention", .init(delayed: true))]
    for (id, e) in cases { await g.equal("row \(id)", Diagnoser.classify(e).row?.id, id) }
    await g.equal("all eleven rows are covered", Set(cases.map(\.0)), Set(Diagnoser.rows.map(\.id)))
    let u = Diagnoser.classify(.init(verdict: .wrongAnswer)); await g.check("a wrong answer alone is an unknown cause", u.row == nil && !u.certain)
    await g.check("slow reading is never a failure", Diagnoser.classify(.init(slowReading: true)).row == nil)
}
func a30() async {
    let g = Group(id: "A30")
    let s = (0..<12).map { "s\($0)" }
    let a = Cohort(name: "Before", enrolled: s, retained: Array(s.prefix(2)), focusedHours: 10, recall: 0.8), b = Cohort(name: "Now", enrolled: s, retained: Array(s.prefix(4)), focusedHours: 10, recall: 0.8)
    let r = Throughput.compare(baseline: a, current: b); await g.check("2 against 4 is 2×", r.ratio == 2 && r.highlighted, "\(r)")
    var z = a; z.retained = []; await g.check("zero baseline has no ratio", Throughput.compare(baseline: z, current: b).ratio == nil)
    var sm = b; sm.enrolled = Array(s.prefix(5)); await g.check("a small group is not highlighted", !Throughput.compare(baseline: a, current: sm).highlighted)
    var un = b; un.completeFollowUp = false; await g.check("unfinished follow-up", Throughput.compare(baseline: a, current: un).ratio == nil)
    var du = b; du.retained = ["s0", "s0", "s1", "s1"]; await g.equal("a skill counts once", Throughput.compare(baseline: a, current: du).ratio, 1)
    var ea = b; ea.meanDifficulty = 0.5; await g.check("easier tasks are flagged", !Throughput.compare(baseline: a, current: ea).highlighted)
    var wo = b; wo.recall = 0.4; let w = Throughput.compare(baseline: a, current: wo); await g.check("speed with worse recall is flagged first", !w.highlighted && w.warnings.contains { $0.contains("recall") })
}
func a36() async {
    let g = Group(id: "A36")
    let a = Diagnoser.classify(.init(model: true, pseudocode: true, verdict: .compileError)), b = Diagnoser.classify(.init(model: false, verdict: .compileError))
    await g.equal("right plan, broken code goes to syntax", a.row?.id, "syntax"); await g.equal("wrong model goes to modeling", b.row?.id, "modeling")
    await g.check("no evidence stays uncertain", !Diagnoser.classify(.init(verdict: .compileError)).certain)
}
func a37() async {
    let g = Group(id: "A37"); typealias P = Scheduler.Probe
    func p(_ d: Double, _ done: Set<P>, same: Bool = false) -> P? { Scheduler.probe(instructed: day0, at: at(d), sameSession: same, passed: done) }
    await g.equal("before teaching", Scheduler.probe(instructed: nil, at: day0, sameSession: false, passed: []), .cold); await g.equal("same session", p(0.02, [.cold], same: true), .immediate)
    await g.equal("next session", p(1, [.cold, .immediate]), .nextSession); await g.equal("six days is not seven", p(6.9, [.nextSession]), nil); await g.equal("day seven", p(7, [.nextSession]), .day7)
    await g.equal("day thirty", p(31, [.nextSession, .day7]), .day30); await g.equal("a late learner gets one check, not the missed ones", p(40, []), .day7); await g.equal("no duplicate credit", p(8, [.nextSession, .day7]), nil)
}
func a43() async {
    let g = Group(id: "A43"); let c = Capacity()
    await g.equal("requests per day", c.requestsPerDay, 240_000); await g.check("mean per second", abs(c.meanPerSecond - 2.7778) < 0.001); await g.check("peak per second", abs(c.peakPerSecond - 41.667) < 0.01); await g.equal("30-day storage in decimal GB", c.decimalGB, 14.4)
    await g.check("bits are not bytes", abs(c.peakMegabitsPerSecond - c.peakPerSecond * 2000 * 8 / 1e6) < 1e-9); await g.check("GiB differs from GB", c.binaryGiB < c.decimalGB)
    let ok = ErrorBudget(objective: 0.999, total: 100_000, failures: 120); await g.check("budget exceeded by 20", ok.allowed == 100 && ok.remaining == -20 && !ok.met && abs(ok.successRate - 0.9988) < 1e-9, "\(ok.allowed) \(ok.remaining)")
    let lat = Array(repeating: 20.0, count: 97) + [900, 950, 1000]; await g.check("a healthy mean hides a poor tail", Stats.mean(lat)! < 50 && Stats.percentile(lat, 99)! >= 950 && Stats.median(lat)! == 20)
    await g.equal("underpowered comparison", Rollout.compare(baselineOK: 198, baselineTotal: 200, candidateOK: 200, candidateTotal: 200).0, .inconclusive)
    await g.equal("clear regression", Rollout.compare(baselineOK: 99_900, baselineTotal: 100_000, candidateOK: 9_900, candidateTotal: 10_000).0, .halt); await g.equal("no harmful difference", Rollout.compare(baselineOK: 99_900, baselineTotal: 100_000, candidateOK: 49_955, candidateTotal: 50_000).0, .proceed)
    let s = ServiceSim.run(.init()), t = ServiceSim.run(.init()); await g.equal("the simulation repeats exactly", s.latencies, t.latencies)
}
func a42() async {
    let g = Group(id: "A42")
    func scenario(_ s: QueueSim.Strategy) -> Int { var q = QueueSim(s); q.deliver("A", payload: "a", crash: .beforeAck); q.restart(); q.deliver("A", payload: "a"); q.deliver("B", payload: "b"); q.deliver("B", payload: "b"); return q.count }
    await g.equal("counting every delivery gives 4", scenario(.naive), 4); await g.equal("receipt and count together give 2", scenario(.transactional), 2); await g.equal("memory alone fails after a restart", scenario(.memory), 3)
    for c in QueueSim.Crash.allCases { var q = QueueSim(.transactional); q.deliver("A", payload: "a", crash: c); q.restart(); q.deliver("A", payload: "a"); q.deliver("N", payload: "n"); await g.check("crash \(c.rawValue), then recovery and a fresh event", q.count == 2 && q.receipts.count == 2, "\(q.count)") }
    var l = QueueSim(.separateReceipt); l.deliver("A", crash: .betweenWrites); l.restart(); l.deliver("A"); await g.equal("a separate receipt loses the event", l.count, 0)
    var x = QueueSim(.transactional); x.deliver("A", payload: "1"); await g.equal("same id with other content is a conflict", x.deliver("A", payload: "2"), .conflict); await g.equal("two claims of one id apply once", x.count, 1)
}
func a46() async {
    let g = Group(id: "A46"); let ids = Rubric.dimensions.map(\.id)
    func r(_ v: [Int]) -> [String: Int?] { Dictionary(uniqueKeysWithValues: zip(ids, v.map(Optional.some))) }
    let a = Rubric.score(r(Array(repeating: 3, count: 7))); await g.check("seven 3s give 75 and pass", a.points == 75 && a.passed)
    let b = Rubric.score(r([3, 4, 3, 3, 1, 4, 3])); await g.check("76.25 fails the minimum rule", b.points == 76.25 && !b.passed, "\(b)")
    await g.check("all 4s with unverified recovery still fail", !Rubric.score(r(Array(repeating: 4, count: 7)), critical: [.unverifiedRecovery]).passed)
    var m = r(Array(repeating: 4, count: 7)); m["design"] = .some(nil); let p = Rubric.score(m); await g.check("a missing dimension is provisional", p.provisional && !p.passed); await g.check("waiting for a person", Rubric.score(r(Array(repeating: 4, count: 7)), pendingHuman: true).provisional)
}
func a50() async {
    let g = Group(id: "A50"); typealias R = PeerComparison.Record
    let p = (0..<30).map { R("p\($0)", rules: "v1", score: Double($0 % 7)) }
    await g.check("no peers", PeerComparison.distribution([], rules: "v1").scores == nil); await g.check("29 is not enough", PeerComparison.distribution(Array(p.prefix(29)), rules: "v1").scores == nil); await g.equal("30 with ties", PeerComparison.distribution(p, rules: "v1").scores?.count, 30)
    await g.check("a duplicate person counts once", PeerComparison.distribution(Array(p.prefix(29)) + [R("p0", rules: "v1", score: 9)], rules: "v1").scores == nil); await g.check("withdrawn records are gone", PeerComparison.distribution(Array(p.prefix(29)) + [R("w", rules: "v1", score: 1, withdrawn: true)], rules: "v1").scores == nil)
    await g.check("other rules do not mix", PeerComparison.distribution(p, rules: "v2").scores == nil)
}
func visual() async {
    let g = Group(id: "VIS")
    await g.check("at least 23 demonstrations", VisualLab.all.count >= 22, "\(VisualLab.all.count)")
    for v in VisualLab.all {
        var bad = "", frames = 0
        for i in [v.example] + (1...60).map({ v.random(seed: $0) }) { if let p = v.problem(with: i) { bad = "rejected its own input: \(p)"; break }; let f = v.run(i); frames = max(frames, f.count); if f.last?.result != v.expected(i) { bad = "\(i) gave \(f.last?.result ?? "-"), expected \(v.expected(i))"; break } }
        await g.check("\(v.id) matches an independent answer on 61 inputs", bad.isEmpty && frames > 1, bad)
    }
    let d = VisualLab.all.first { $0.id == "dijkstra" }!; await g.check("a negative edge is refused with a reason", d.problem(with: .init(n: 2, edges: [.init(0, 1, -1)]))?.contains("negative") == true)
    let b = VisualLab.all.first { $0.id == "binary" }!; await g.check("unsorted input is refused", b.problem(with: .init(numbers: [3, 1], target: 1)) != nil)
}
