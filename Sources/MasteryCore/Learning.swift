import Foundation

// Pure, deterministic learning logic. Nothing here reads the clock or the disk.

public enum Help: Int, Codable, Sendable, Comparable, CaseIterable {
    case none, goal, example, invariant, structure, pseudocode, partial, solution
    public static func < (a: Help, b: Help) -> Bool { a.rawValue < b.rawValue }
    public var title: String { ["No help", "Clarify the goal", "Smallest example", "Key fact", "Data structure", "Pseudocode", "Partial code", "Full solution"][rawValue] }
}
public enum AttemptOutcome: String, Codable, Sendable { case passed, partial, failed, interrupted, toolFailure }
public enum StudyMode: String, Codable, Sendable, CaseIterable { case learn, practice, exam, contest, project
    public var title: String { rawValue.capitalized }
    public var allowsHints: Bool { self == .learn || self == .practice || self == .project }
}

public struct Attempt: Codable, Sendable, Identifiable {
    public var id = UUID().uuidString
    public var item: String
    public var family: String
    public var skill: String
    public var slot: String
    public var language: String
    public var at: Date
    public var zone: String
    public var session: String
    public var outcome: AttemptOutcome
    public var score: Double          // 0 wrong step, 0.5 partly correct, 1 verified correct
    public var help: Help = .none
    public var outsideHelp = false
    public var exposed = false        // answer seen before this attempt
    public var firstTry = true
    public var mode: StudyMode = .practice
    public var confidence: Int?       // 1...5, before the result
    public var digest: String
    public var activeSeconds = 0.0
    public var toolSeconds = 0.0
    public var idleSeconds = 0.0
    public var track: String = "solve"
    public var simulated = false
    public var note = ""
    public init(item: String, family: String, skill: String, slot: String, language: String = "python", at: Date, zone: String = TimeZone.current.identifier, session: String,
                outcome: AttemptOutcome, score: Double? = nil, help: Help = .none, exposed: Bool = false, firstTry: Bool = true, mode: StudyMode = .practice, confidence: Int? = nil,
                digest: String, active: Double = 0, track: String = "solve") {
        self.item = item; self.family = family; self.skill = skill; self.slot = slot; self.language = language; self.at = at; self.zone = zone; self.session = session
        self.outcome = outcome; self.score = score ?? (outcome == .passed ? 1 : outcome == .partial ? 0.5 : 0); self.help = help; self.exposed = exposed; self.firstTry = firstTry
        self.mode = mode; self.confidence = confidence; self.digest = digest; activeSeconds = active; self.track = track
    }
    public var counts: Bool { outcome != .interrupted && outcome != .toolFailure }
    public var independent: Bool { outcome == .passed && help == .none && !outsideHelp && !exposed }
}

public enum SkillStatus: String, Codable, Sendable, CaseIterable {
    case new, learning, assisted, independent, retained, needsReview
    public var title: String { self == .needsReview ? "Needs review" : rawValue.capitalized }
}

public struct SkillState: Codable, Sendable {
    public var skill: String
    public var status: SkillStatus = .new
    public var attempts = 0
    public var firstIndependent: Date?
    public var lastIndependent: Date?
    public var independentItems: [String] = []
    public var independentFamilies: [String] = []
    public var delayedSuccess: Date?
    public var transferSuccess: Date?
    public var day30Transfer: Date?
    public var languages: [String: Int] = [:]
    public var interval = 0
    public var due: Date?
    public var retryAfter: Date?
    public var lapses = 0
    public var lastLapse: Date?
    public var consecutive = 0
    public var strongestHelp: Help = .none
    public var recentScores: [Double] = []
    public var seenDigests: Set<String> = []
    public var items: [String] = []
    public var log: [Entry] = []
    public struct Entry: Codable, Sendable { public var at: Date; public var text: String; public var attempt: String }
    public init(_ s: String) { skill = s }
    /// One minus the mean of the last five eligible first-attempt scores. Unknown history is neutral.
    public var gap: Double { recentScores.isEmpty ? 0.5 : 1 - recentScores.reduce(0, +) / Double(recentScores.count) }
}

public struct SchedulerSettings: Codable, Sendable, Equatable {
    public static let version = 1
    public var intervals = [1, 3, 7, 14, 30]
    public var weights = [30.0, 25, 20, 15, 10]
    public var routineReviewMinutes = 10
    public var retentionDays = 7
    public init() {}
}

public enum Scheduler {
    static func calendar(_ zone: String) -> Calendar { var c = Calendar(identifier: .gregorian); c.timeZone = TimeZone(identifier: zone) ?? .gmt; return c }
    /// Due dates are calendar days in the learner's zone, so daylight-saving changes never move them.
    public static func due(after d: Date, days: Int, zone: String) -> Date { let c = calendar(zone); return c.date(byAdding: .day, value: days, to: c.startOfDay(for: d))! }
    public static func daysOverdue(_ due: Date, now: Date, zone: String) -> Int { let c = calendar(zone); return c.dateComponents([.day], from: c.startOfDay(for: due), to: c.startOfDay(for: now)).day ?? 0 }

    public static func apply(_ a: Attempt, to s: inout SkillState, settings: SchedulerSettings = .init()) {
        func log(_ t: String) { s.log.append(.init(at: a.at, text: t, attempt: a.id)); if s.log.count > 200 { s.log.removeFirst() } }
        guard a.counts else { log("Interrupted or blocked by a tool. Not counted."); return }
        if s.seenDigests.contains(a.item + a.digest) { log("Same submission as before. Nothing changes."); return }
        s.seenDigests.insert(a.item + a.digest)
        s.attempts += 1
        if !s.items.contains(a.item) { s.items.append(a.item) }
        if a.firstTry && a.help == .none && !a.exposed { s.recentScores = Array((s.recentScores + [a.score]).suffix(5)) }
        s.strongestHelp = max(s.strongestHelp, a.help)
        let held = s.status == .independent || s.status == .retained

        if a.outcome != .passed || a.help == .solution {
            s.consecutive = 0; s.interval = 0
            if held || s.status == .needsReview { s.lapses += 1; s.lastLapse = a.at; s.status = .needsReview } else { s.status = .learning }
            s.retryAfter = a.at.addingTimeInterval(600)
            s.due = due(after: a.at, days: 1, zone: a.zone)
            log(a.help == .solution ? "Solution revealed. A different example comes after another task, and a check tomorrow." : "Not solved yet. A different example comes after another task, and a check tomorrow.")
            return
        }
        if !a.independent {
            if s.status == .new || s.status == .learning { s.status = .assisted }
            s.due = due(after: a.at, days: settings.intervals[s.interval], zone: a.zone)
            log(a.exposed ? "Passed after seeing the answer. Counts as assisted." : "Passed with help (\(a.help.title.lowercased())). The interval stays at \(settings.intervals[s.interval]) days until an unaided pass.")
            return
        }
        s.consecutive += 1; s.retryAfter = nil
        s.languages[a.language, default: 0] += 1
        let fresh = !s.independentItems.contains(a.item)
        let onTime = s.due.map { a.at >= $0 } ?? false
        if s.firstIndependent == nil {
            s.firstIndependent = a.at; s.interval = 0
            s.due = due(after: a.at, days: settings.intervals[0], zone: a.zone)
            log("First unaided pass. Next check in \(settings.intervals[0]) day.")
        } else if fresh && onTime {
            s.interval = min(s.interval + 1, settings.intervals.count - 1)
            s.due = due(after: a.at, days: settings.intervals[s.interval], zone: a.zone)
            log("Unaided pass on a new problem when due. Next check in \(settings.intervals[s.interval]) days.")
        } else { log(fresh ? "Unaided pass before the check was due. Recorded; the date stays." : "Unaided pass on a problem already solved. Recorded; the date stays.") }
        if fresh { s.independentItems.append(a.item) }
        if !s.independentFamilies.contains(a.family) { s.independentFamilies.append(a.family) }
        let since = a.at.timeIntervalSince(s.firstIndependent!) / 86400
        if fresh, since >= Double(settings.retentionDays) { s.delayedSuccess = a.at }
        if fresh, a.slot == "transfer" || a.slot == "unassisted" { s.transferSuccess = s.transferSuccess ?? a.at; if since >= 30 { s.day30Transfer = a.at } }
        s.lastIndependent = a.at
        let recovered = s.lastLapse.map { l in s.delayedSuccess.map { $0 > l } ?? false } ?? true
        if s.independentItems.count >= 2, s.delayedSuccess != nil, s.transferSuccess != nil, recovered {
            if s.status != .retained { log("Retained: two different unaided passes, one after \(settings.retentionDays)+ days, and an unseen transfer problem.") }
            s.status = .retained
        } else if s.status != .needsReview || s.consecutive >= 2 { s.status = .independent }
    }

    public static func replay(_ attempts: [Attempt], settings: SchedulerSettings = .init()) -> [String: SkillState] {
        var m: [String: SkillState] = [:]
        for a in attempts.sorted(by: { ($0.at, $0.id) < ($1.at, $1.id) }) { apply(a, to: &m[a.skill, default: SkillState(a.skill)], settings: settings) }
        return m
    }

    public enum Probe: String, Codable, Sendable { case cold, immediate, nextSession, day7, day30 }
    /// Which transfer probe this attempt can satisfy. A late learner passes one eligible check, never the missed ones.
    public static func probe(instructed: Date?, at: Date, sameSession: Bool, passed: Set<Probe>) -> Probe? {
        guard let i = instructed, at >= i else { return passed.contains(.cold) ? nil : .cold }
        let d = at.timeIntervalSince(i) / 86400
        if sameSession { return passed.contains(.immediate) ? nil : .immediate }
        let open: [Probe] = [.nextSession] + (d >= 7 ? [.day7] : []) + (d >= 30 ? [.day30] : [])
        return open.last { !passed.contains($0) }.flatMap { p in p == .day30 && !passed.contains(.day7) ? .day7 : p }
    }
}

// MARK: - Recommendation

public struct Candidate: Sendable, Identifiable {
    public enum Slot: String, Sendable, Codable, CaseIterable { case recall, repair, new, transfer }
    public var id: String, title: String, skill: String, slot: Slot, minutes: Int
    public var due: Date?
    public var gap: Double?, transferNeed: Double?, relevance: Double?, variety: Double?
    public var language: String?
    public var assessment = false, revealed = false
    public var exposures = 0
    public var lastAttempt: Date?
    public init(id: String, title: String = "", skill: String = "", slot: Slot, minutes: Int, due: Date? = nil, gap: Double? = nil, transferNeed: Double? = nil, relevance: Double? = nil, variety: Double? = nil,
                language: String? = nil, exposures: Int = 0, lastAttempt: Date? = nil, assessment: Bool = false, revealed: Bool = false) {
        self.id = id; self.title = title; self.skill = skill; self.slot = slot; self.minutes = minutes; self.due = due; self.gap = gap; self.transferNeed = transferNeed
        self.relevance = relevance; self.variety = variety; self.language = language; self.exposures = exposures; self.lastAttempt = lastAttempt; self.assessment = assessment; self.revealed = revealed
    }
}
public struct Recommendation: Sendable, Identifiable {
    public var id: String { candidate.id }
    public var candidate: Candidate
    public var factors: [Double]
    public var score: Double
    public var assumed: [String]
    public static let names = ["Due", "Gap", "Transfer", "Goal", "Variety"]
}

public enum Recommender {
    public static func score(_ f: [Double], weights: [Double] = SchedulerSettings().weights) -> Double { zip(f, weights).map(*).reduce(0, +) }
    /// Due today is 0.5, rising in a straight line to 1 after seven days. Future items have none.
    public static func urgency(_ due: Date?, now: Date, zone: String) -> Double {
        guard let due else { return 0 }
        let d = Scheduler.daysOverdue(due, now: now, zone: zone)
        return d < 0 ? 0 : min(1, 0.5 + 0.5 * Double(d) / 7)
    }
    public static func variety(_ kind: String, last three: [String]) -> Double { switch three.suffix(3).filter({ $0 == kind }).count { case 0: 1; case 1: 0.5; default: 0 } }

    public static func rank(_ all: [Candidate], now: Date, zone: String, minutes: Int, languages: Set<String>, settings: SchedulerSettings = .init()) -> [Recommendation] {
        all.filter { $0.minutes <= minutes && !$0.assessment && !$0.revealed && ($0.language.map(languages.contains) ?? true) }.map { c in
            var assumed: [String] = []
            func known(_ v: Double?, _ n: String) -> Double { if let v { return min(1, max(0, v)) }; assumed.append(n); return 0.5 }
            let f = [urgency(c.due, now: now, zone: zone), known(c.gap, "Gap"), known(c.transferNeed, "Transfer"), known(c.relevance, "Goal"), known(c.variety, "Variety")]
            return Recommendation(candidate: c, factors: f, score: score(f, weights: settings.weights), assumed: assumed)
        }.sorted { a, b in
            if abs(a.score - b.score) > 1e-9 { return a.score > b.score }
            if a.candidate.exposures != b.candidate.exposures { return a.candidate.exposures < b.candidate.exposures }
            let x = a.candidate.lastAttempt ?? .distantPast, y = b.candidate.lastAttempt ?? .distantPast
            return x != y ? x < y : a.candidate.id < b.candidate.id
        }
    }
    /// Builds a session: bounded reviews, one repair at most per skill, and always one independent attempt.
    public static func plan(_ all: [Candidate], now: Date, zone: String, minutes: Int, languages: Set<String>, reviewOnly: Bool = false, settings: SchedulerSettings = .init()) -> [Recommendation] {
        let ranked = rank(all, now: now, zone: zone, minutes: minutes, languages: languages, settings: settings)
        var left = minutes, reviews = reviewOnly ? minutes : min(settings.routineReviewMinutes, max(5, minutes / 3)), out: [Recommendation] = [], skills: Set<String> = []
        func take(_ r: Recommendation) { out.append(r); left -= r.candidate.minutes; skills.insert(r.candidate.skill) }
        if !reviewOnly, minutes >= 15, let own = ranked.first(where: { $0.candidate.slot == .new || $0.candidate.slot == .transfer }) { take(own) }
        for r in ranked where r.candidate.minutes <= left && !skills.contains(r.candidate.skill) {
            if r.candidate.slot == .recall { guard r.candidate.minutes <= reviews else { continue }; reviews -= r.candidate.minutes }
            else if reviewOnly { continue }
            take(r)
            if out.count >= (minutes <= 20 ? 1 : minutes <= 45 ? 3 : 5) { break }
        }
        return out.sorted { a, b in (a.candidate.slot == .recall ? 0 : 1, -a.score) < (b.candidate.slot == .recall ? 0 : 1, -b.score) }
    }
    public enum Drift: String, Sendable { case harder, repair, vary, insufficient }
    /// Rolling window of six comparable unaided tasks.
    public static func difficulty(_ last: [Attempt]) -> Drift {
        let w = last.filter { $0.counts && $0.firstTry && $0.help == .none && !$0.exposed }.suffix(6)
        guard w.count == 6 else { return .insufficient }
        let p = w.filter(\.independent)
        return p.count >= 5 && Set(p.map(\.family)).count >= 3 ? .harder : p.count <= 2 ? .repair : .vary
    }
}

// MARK: - Band checkpoints and retention throughput

public struct Checkpoint: Sendable {
    public enum State: String, Sendable { case notStarted, building, provisional, ready, insufficientItems }
    public var state: State
    public var reasons: [String]
    public init(state: State, reasons: [String]) { self.state = state; self.reasons = reasons }
}
public enum BandProgress {
    public struct SetResult: Sendable { public var session: String; public var attempts: [Attempt]; public init(_ s: String, _ a: [Attempt]) { session = s; attempts = a } }
    public static func evaluate(sets: [SetResult], proofs: Int, delayed: [Attempt], needsProof: Bool, eligibleUnseen: Int, bypass: Bool = false) -> Checkpoint {
        if bypass { return .init(state: .provisional, reasons: ["You moved ahead by placement. Nothing here is certified, and you can come back at any time."]) }
        let valid = sets.filter { $0.attempts.count == 3 }
        guard !sets.isEmpty else { return .init(state: eligibleUnseen < 6 ? .insufficientItems : .notStarted, reasons: eligibleUnseen < 6 ? ["Only \(eligibleUnseen) unseen items are left; a checkpoint needs 6."] : []) }
        var why: [String] = []
        let two = Array(valid.suffix(2))
        if two.count < 2 { why.append("One more set of three unseen problems is needed.") }
        if Set(two.map(\.session)).count < two.count { why.append("The two sets must be in different sessions.") }
        let tries = two.flatMap(\.attempts), good = tries.filter(\.independent)
        if tries.contains(where: \.exposed) { why.append("A problem whose answer was already seen cannot count.") }
        if Set(tries.map(\.family)).count < 3 { why.append("At least three problem families are needed.") }
        if good.count < 4 { why.append("\(good.count) of \(tries.count) solved without help. Four of six are needed.") }
        if two.contains(where: { !$0.attempts.contains(where: \.independent) }) { why.append("Each set needs at least one unaided solution.") }
        if needsProof && proofs < 1 { why.append("One argument checked against the rubric is needed.") }
        if !why.isEmpty { return .init(state: two.count < 2 && eligibleUnseen < 3 ? .insufficientItems : .building, reasons: why) }
        let last = two.flatMap(\.attempts).map(\.at).min()!, fams = Set(tries.map(\.family))
        guard delayed.contains(where: { $0.independent && !fams.contains($0.family) && $0.at.timeIntervalSince(last) >= 7 * 86400 }) else {
            return .init(state: .provisional, reasons: ["Provisional. One unaided transfer problem from a new family is due at least seven days later."])
        }
        return .init(state: .ready, reasons: ["Four of six unaided, both sets passed, and a delayed transfer. The next band is recommended. Nothing is ever locked."])
    }
}

public struct Cohort: Codable, Sendable {
    public var name: String
    public var enrolled: [String]           // skill ids
    public var retained: [String]
    public var focusedHours: Double
    public var followUpDays: Int
    public var completeFollowUp: Bool
    public var meanDifficulty: Double
    public var recall: Double?              // delayed recall rate
    public init(name: String, enrolled: [String], retained: [String], focusedHours: Double, followUpDays: Int = 30, completeFollowUp: Bool = true, meanDifficulty: Double = 1, recall: Double? = nil) {
        self.name = name; self.enrolled = enrolled; self.retained = retained; self.focusedHours = focusedHours; self.followUpDays = followUpDays; self.completeFollowUp = completeFollowUp; self.meanDifficulty = meanDifficulty; self.recall = recall
    }
    public var distinct: Int { Set(retained).intersection(enrolled).count }
    public var perTenHours: Double? { focusedHours > 0 ? Double(distinct) / focusedHours * 10 : nil }
}
public enum Throughput {
    public static let guardSkills = 10
    public struct Report: Sendable { public var ratio: Double?; public var highlighted: Bool; public var lines: [String]; public var warnings: [String] }
    public static func compare(baseline b: Cohort, current c: Cohort) -> Report {
        var w: [String] = []
        let lines = [b, c].map { "\($0.name): \($0.distinct) of \(Set($0.enrolled).count) skills retained in \($0.focusedHours.formatted(.number.precision(.fractionLength(0...1)))) focused hours" }
        guard b.completeFollowUp, c.completeFollowUp, b.followUpDays == c.followUpDays else { return .init(ratio: nil, highlighted: false, lines: lines, warnings: ["Insufficient data: both groups need the same completed follow-up time."]) }
        guard let x = b.perTenHours, let y = c.perTenHours, x > 0 else { return .init(ratio: nil, highlighted: false, lines: lines, warnings: ["Insufficient data: the baseline has no retained skills yet, so a ratio has no meaning."]) }
        let small = Set(b.enrolled).count < guardSkills || Set(c.enrolled).count < guardSkills
        if small { w.append("Small sample: at least \(guardSkills) skills per group are needed before this is highlighted.") }
        let easier = c.meanDifficulty < b.meanDifficulty * 0.9
        if easier { w.append("The newer tasks were easier, so part of the change may come from that.") }
        let worse = (b.recall ?? 0) - (c.recall ?? b.recall ?? 0) > 0.1
        if worse { w.append("Delayed recall dropped from \(Int((b.recall ?? 0) * 100))% to \(Int((c.recall ?? 0) * 100))%. Faster is not better yet.") }
        return .init(ratio: y / x, highlighted: !small && !easier && !worse, lines: lines, warnings: w)
    }
}

// MARK: - Diagnosis

public struct DiagnosisRow: Sendable, Identifiable { public var id: String, name: String, probe: String, drill: String }
public struct Evidence: Sendable {
    public var contract: Bool?, model: Bool?, pattern: Bool?, proof: Bool?, pseudocode: Bool?
    public var verdict: Verdict?
    public var memoryPeakExceeded = false
    public var delayed = false, contestStall = false, syntaxErrors = 0, slowReading = false
    public init(contract: Bool? = nil, model: Bool? = nil, pattern: Bool? = nil, proof: Bool? = nil, pseudocode: Bool? = nil, verdict: Verdict? = nil, memoryPeakExceeded: Bool = false, delayed: Bool = false, contestStall: Bool = false, syntaxErrors: Int = 0, slowReading: Bool = false) {
        self.contract = contract; self.model = model; self.pattern = pattern; self.proof = proof; self.pseudocode = pseudocode; self.verdict = verdict; self.memoryPeakExceeded = memoryPeakExceeded
        self.delayed = delayed; self.contestStall = contestStall; self.syntaxErrors = syntaxErrors; self.slowReading = slowReading
    }
}
public enum Diagnoser {
    public static let rows: [DiagnosisRow] = [
        .init(id: "reading", name: "Reading", probe: "What must be printed for the smallest legal input?", drill: "Rewrite the contract in your own words. Mark every “each”, “at least” and “exactly”. Then test the empty and boundary cases."),
        .init(id: "modeling", name: "Modeling", probe: "Which detail changes the answer?", drill: "Cross out story details that never change the answer. Map what is left to variables."),
        .init(id: "pattern", name: "Pattern retrieval", probe: "What work is repeated?", drill: "Compare two untitled statements that share one hidden structure."),
        .init(id: "proof", name: "Proof", probe: "Which step must always hold?", drill: "Repair a false claim using its smallest counterexample."),
        .init(id: "translation", name: "Translation", probe: "What does this pseudocode line read and write?", drill: "Map the line to typed variables and a loop skeleton. Then hide the skeleton."),
        .init(id: "syntax", name: "Syntax or API", probe: "Can you do this one operation on its own?", drill: "A tiny exercise in this language, then back to the same line."),
        .init(id: "wrong", name: "Wrong answer", probe: "Where does the first state differ?", drill: "Replay a reduced case against the reference or a hand trace."),
        .init(id: "time", name: "Time limit", probe: "How many times does the busiest line run?", drill: "Count operations, double the input, and find the repeated work."),
        .init(id: "memory", name: "Memory limit", probe: "Which objects are alive at the same time?", drill: "Estimate the bytes and the peak before running."),
        .init(id: "contest", name: "Contest decisions", probe: "When did you stop learning anything new?", drill: "Replay that moment and compare two next moves."),
        .init(id: "retention", name: "Retention", probe: "Could you rebuild the key fact without the original wording?", drill: "Derive it again tomorrow, closed book, in a different form."),
    ]
    public struct Finding: Sendable { public var row: DiagnosisRow?; public var certain: Bool; public var because: String }
    /// Earliest supported break, in order: contract, model, pattern, proof, plan, code, then run-time evidence.
    public static func classify(_ e: Evidence) -> Finding {
        func f(_ id: String, _ certain: Bool, _ b: String) -> Finding { .init(row: rows.first { $0.id == id }, certain: certain, because: b) }
        if e.contract == false { return f("reading", true, "The smallest legal case was answered differently from the statement.") }
        if e.model == false { return f("modeling", true, "The hand answer used the wrong quantity.") }
        if e.pattern == false { return f("pattern", true, "The repeated work was not found, although the model was right.") }
        if e.proof == false { return f("proof", true, "The step that must always hold was not established.") }
        if e.pseudocode == false { return f("translation", true, "The model was right, and the plan did not follow it.") }
        switch e.verdict {
        case .compileError: return f("syntax", e.pseudocode == true || e.model == true, e.pseudocode == true ? "The plan was right and the code did not build." : "The code did not build. The plan is not known yet.")
        case .timeout: return f("time", true, "The program was stopped by the time limit.")
        case _ where e.memoryPeakExceeded: return f("memory", true, "Peak memory passed the limit.")
        case .wrongAnswer where e.model == true && e.pseudocode == true: return f("wrong", true, "Plan and model were right, so the code differs from the plan somewhere.")
        case .runtimeError where e.pseudocode == true: return f("syntax", false, "The plan was right and the program crashed. This is a guess until you find the line.")
        default: break
        }
        if e.contestStall { return f("contest", false, "Time passed without a new observation in your own timeline.") }
        if e.delayed { return f("retention", false, "It was solved before and not today.") }
        return .init(row: nil, certain: false, because: e.slowReading ? "Reading slowly is not a failure, and there is no other evidence." : "Unknown cause. One short question can narrow it down.")
    }
}

// MARK: - Engineering rubric

public struct Rubric: Codable, Sendable {
    public static let version = 1
    public static let dimensions: [(id: String, title: String, weight: Double)] = [
        ("requirements", "Requirements and scope", 10), ("correctness", "Correctness and contracts", 25), ("testing", "Testing and diagnosis", 15), ("design", "Design and maintainability", 15),
        ("reliability", "Reliability, privacy and recovery", 15), ("performance", "Performance and resource use", 10), ("communication", "Communication and ownership", 10)]
    public enum Critical: String, Codable, Sendable, CaseIterable { case correctness, dataLoss, privacy, skippedCheck, unverifiedRecovery }
    public struct Score: Codable, Sendable { public var points: Double; public var passed: Bool; public var provisional: Bool; public var reasons: [String] }
    public static func score(_ r: [String: Int?], critical: [Critical] = [], pendingHuman: Bool = false) -> Score {
        var pts = 0.0, why: [String] = [], missing = false
        for d in dimensions {
            guard let v = r[d.id] ?? nil else { missing = true; why.append("\(d.title) is not assessed yet."); continue }
            pts += d.weight * Double(v) / 4
            if v < 2 { why.append("\(d.title) is below 2.") }
        }
        if pts < 75 && !missing { why.append("\(pts.formatted()) points. 75 are needed.") }
        why += critical.map { "Blocked: \($0.rawValue)." }
        if pendingHuman { why.append("Waiting for a person's review.") }
        return .init(points: pts, passed: why.isEmpty, provisional: missing || pendingHuman, reasons: why)
    }
}
public enum PeerComparison {
    public struct Record: Sendable { public var participant: String, rules: String, score: Double, optedIn: Bool, withdrawn: Bool
        public init(_ p: String, rules: String, score: Double, optedIn: Bool = true, withdrawn: Bool = false) { participant = p; self.rules = rules; self.score = score; self.optedIn = optedIn; self.withdrawn = withdrawn } }
    public static func distribution(_ all: [Record], rules: String) -> (scores: [Double]?, note: String) {
        var best: [String: Double] = [:]
        for r in all where r.optedIn && !r.withdrawn && r.rules == rules && best[r.participant] == nil { best[r.participant] = r.score }
        guard best.count >= 30 else { return (nil, "\(best.count) comparable participants. A distribution needs 30, so only your own earlier results are shown.") }
        return (best.values.sorted(), "\(best.count) people who chose to share. They are not a random sample of anyone.")
    }
}
