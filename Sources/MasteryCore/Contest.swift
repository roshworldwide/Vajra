import Foundation

public struct ContestProfile: Codable, Sendable, Identifiable, Hashable {
    public enum Scoring: String, Codable, Sendable { case solvedPenalty, decay, partial }
    public var id: String, title: String, version = 1, scoring: Scoring, minutes: Int, problems: Int
    public var wrongPenaltyMinutes = 20, freezeMinutes = 0, documentation = true, team = 1
    public init(id: String, title: String, scoring: Scoring, minutes: Int, problems: Int, freezeMinutes: Int = 0, team: Int = 1) { self.id = id; self.title = title; self.scoring = scoring; self.minutes = minutes; self.problems = problems; self.freezeMinutes = freezeMinutes; self.team = team }
    public static let all: [ContestProfile] = [
        .init(id: "sprint", title: "Reading sprint", scoring: .partial, minutes: 5, problems: 1),
        .init(id: "short", title: "Short blind round", scoring: .solvedPenalty, minutes: 45, problems: 3),
        .init(id: "mixed", title: "Mixed round", scoring: .decay, minutes: 120, problems: 5),
        .init(id: "team", title: "Team rehearsal", scoring: .solvedPenalty, minutes: 180, problems: 6, freezeMinutes: 30, team: 3),
        .init(id: "subtasks", title: "Partial credit", scoring: .partial, minutes: 150, problems: 3),
        .init(id: "deep", title: "One problem, no clock", scoring: .partial, minutes: 0, problems: 1),
    ]
}
public struct ContestEvent: Codable, Sendable, Identifiable {
    public enum Kind: String, Codable, Sendable { case start, pause, resume, open, park, idea, implement, submit, finish, note, tool, correction, sleep, wake }
    public var id = UUID().uuidString, at: Date, kind: Kind, problem: Int?, points: Double?, verdict: Verdict?, text: String?
    public init(at: Date, kind: Kind, problem: Int? = nil, points: Double? = nil, verdict: Verdict? = nil, text: String? = nil) { self.at = at; self.kind = kind; self.problem = problem; self.points = points; self.verdict = verdict; self.text = text }
}
/// A contest is its event list. The clock and score are always recomputed, so a crash or sleep loses nothing.
public struct Contest: Codable, Sendable, Identifiable {
    public var id = UUID().uuidString, profile: ContestProfile, items: [String], events: [ContestEvent] = []
    /// Every round inside the app is a rehearsal. Official results are entered by hand and stored apart.
    public var practice = true
    public init(profile: ContestProfile, items: [String]) { self.profile = profile; self.items = items }
    public func letter(_ i: Int) -> String { String(UnicodeScalar(UInt8(65 + i))) }

    public func elapsed(at now: Date) -> TimeInterval {
        var run: Date?, t = 0.0
        for e in events { switch e.kind {
            case .start, .resume, .wake: if run == nil { run = e.at }
            case .pause, .finish, .sleep: if let r = run { t += e.at.timeIntervalSince(r); run = nil }
            default: break } }
        if let r = run { t += max(0, now.timeIntervalSince(r)) }
        return t
    }
    public func remaining(at now: Date) -> TimeInterval? { profile.minutes == 0 ? nil : max(0, Double(profile.minutes) * 60 - elapsed(at: now)) }
    public var running: Bool { events.last { [.start, .resume, .wake, .pause, .finish, .sleep].contains($0.kind) }.map { [.start, .resume, .wake].contains($0.kind) } ?? false }
    public var finished: Bool { events.contains { $0.kind == .finish } }

    public struct Row: Sendable, Equatable { public var solved = 0, points = 0.0, penalty = 0.0, wrong = 0, solvedAt: [Int: Double] = [:]; public init() {} }
    /// Submissions after time are kept for upsolving and never change the timed result.
    public func score(upTo limit: Double? = nil) -> Row {
        var r = Row(), wrong: [Int: Int] = [:], best: [Int: Double] = [:]
        let end = Double(profile.minutes) * 60
        for (k, e) in events.enumerated() where e.kind == .submit {
            var c = self; c.events = Array(events[..<k]); let t = c.elapsed(at: e.at)
            if profile.minutes > 0 && t > end { continue }
            if let limit, t > limit { continue }
            guard let p = e.problem, r.solvedAt[p] == nil || profile.scoring == .partial else { continue }
            switch profile.scoring {
            case .partial: best[p] = max(best[p] ?? 0, e.points ?? (e.verdict == .passed ? 1 : 0)); if e.verdict == .passed { r.solvedAt[p] = r.solvedAt[p] ?? t }
            case .solvedPenalty, .decay:
                if e.verdict == .passed {
                    r.solvedAt[p] = t; r.penalty += (t / 60).rounded(.down) + Double((wrong[p] ?? 0) * profile.wrongPenaltyMinutes)
                    let full = Double(p + 1) * 500
                    if profile.scoring == .decay { best[p] = max(full * 0.3, full - full / 250 * (t / 60).rounded(.down) - 50 * Double(wrong[p] ?? 0)) }
                } else if e.verdict != .compileError && e.verdict != .cancelled && e.verdict != .testerError && e.verdict != .missingTool { wrong[p, default: 0] += 1; r.wrong += 1 }
            }
        }
        r.solved = r.solvedAt.count; r.points = best.values.reduce(0, +)
        return r
    }
    /// Order: solved, then points, then lower penalty, then earlier last solve. Equal rows share a place.
    public static func ranks(_ rows: [Row]) -> [Int] {
        func key(_ r: Row) -> [Double] { [-Double(r.solved), -r.points, r.penalty, r.solvedAt.values.max() ?? 0] }
        return rows.map { r in 1 + rows.count { key($0).lexicographicallyPrecedes(key(r)) } }
    }
    public func timeByPhase(at now: Date) -> [(String, Double)] {
        var m: [String: Double] = [:], phase = "Reading", last: Date?, on = false
        for e in events + [ContestEvent(at: now, kind: .note)] {
            if on, let l = last { m[phase, default: 0] += e.at.timeIntervalSince(l) }
            last = e.at
            switch e.kind {
            case .start, .resume, .wake: on = true; case .pause, .finish, .sleep: on = false
            case .open: phase = "Reading"; case .idea: phase = "Reasoning"; case .implement: phase = "Implementing"; case .park: phase = "Parked"; case .tool: phase = "Tool time"
            case .submit: phase = e.verdict == .passed ? "Between problems" : "Debugging"
            default: break }
        }
        return m.sorted { $0.value > $1.value }
    }
}

public struct ExternalResult: Codable, Sendable, Hashable { public var platform: String, handle: String, eventID: String, name: String, date: String, rating: Int?, rank: Int? }
public enum ExternalHistory {
    public struct Import: Sendable { public var added: [ExternalResult], duplicates: Int, unrated: Int, changed: [String], rejected: [String] }
    /// CSV header: platform,handle,event_id,name,date,rating,rank. A blank or "unrated" rating stays unrated.
    public static func importCSV(_ text: String, existing: [ExternalResult]) -> Import {
        var out = Import(added: [], duplicates: 0, unrated: 0, changed: [], rejected: [])
        var seen = Dictionary(existing.map { ("\($0.platform)|\($0.eventID)", $0) }, uniquingKeysWith: { a, _ in a })
        for (n, line) in text.replacingOccurrences(of: "\r\n", with: "\n").split(separator: "\n").enumerated() where !(n == 0 && line.lowercased().hasPrefix("platform")) {
            let f = line.split(separator: ",", omittingEmptySubsequences: false).map { $0.trimmingCharacters(in: .whitespaces) }
            guard f.count == 7, !f[0].isEmpty, !f[2].isEmpty, f[4].wholeMatch(of: /\d{4}-\d{2}-\d{2}/) != nil else { out.rejected.append("Row \(n + 1): needs 7 fields and a YYYY-MM-DD date."); continue }
            let blank = f[5].isEmpty || f[5].lowercased() == "unrated"
            guard blank || (Int(f[5]).map { (0...5000).contains($0) } ?? false) else { out.rejected.append("Row \(n + 1): “\(f[5])” is not a rating."); continue }
            let r = ExternalResult(platform: f[0].lowercased(), handle: f[1], eventID: f[2], name: f[3], date: f[4], rating: Int(f[5]), rank: Int(f[6]))
            let k = "\(r.platform)|\(r.eventID)"
            if let old = seen[k] { if old == r { out.duplicates += 1 } else { out.changed.append("\(r.name): stored \(old.rating.map(String.init) ?? "unrated"), file says \(r.rating.map(String.init) ?? "unrated"). Kept the stored row.") }; continue }
            if r.rating == nil { out.unrated += 1 }
            seen[k] = r; out.added.append(r)
        }
        return out
    }
    public static func current(_ all: [ExternalResult], platform: String) -> String { all.filter { $0.platform == platform && $0.rating != nil }.max { $0.date < $1.date }?.rating.map(String.init) ?? "Unrated" }
}
