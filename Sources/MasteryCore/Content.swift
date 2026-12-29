import Foundation

public struct QA: Codable, Sendable, Hashable { public var q: String, a: String }
public struct LineWhy: Codable, Sendable, Hashable { public var line: Int, why: String }
public struct Blank: Codable, Sendable, Hashable { public var line: Int, hide: String, hint: String }
public struct Mistake: Codable, Sendable, Hashable { public var code: String, symptom: String, repair: String }
public struct Check: Codable, Sendable, Hashable { public var q: String, options: [String], answer: Int, why: String }
public struct Card: Codable, Sendable, Hashable { public var front: String, back: String }

public struct Lesson: Codable, Sendable, Identifiable, Hashable {
    public var id: String, title: String, skill: String, minutes: Int, objective: String, retrieve: QA
    public var first: String, build: String, reason: String, code: String, stdin: String, lang: String
    public var lines: [LineWhy], predict: QA, blanks: [Blank], mistake: Mistake, checks: [Check]
    public var exit: String, transfer: String?, card: Card, prereqs: [String], cpp: String?, rust: String?
    public var glossary: [String: String], expected: String, verified: Bool
}
public struct Case: Codable, Sendable, Hashable { public var i: String, o: String; public init(i: String, o: String) { self.i = i; self.o = o } }
public struct Exercise: Codable, Sendable, Identifiable, Hashable {
    public var id: String, slot: String, title: String, family: String, skill: String
    public var statement: String, input: String, output: String, constraints: String
    public var level: Int, minutes: Int, starter: String?, flawed: String?, prereqs: [String], float_tol: Double?
    public var cases: [Case], verified: Bool, oracle_checked: Bool
    public var sealed: Bool { ["checkpoint", "transfer", "reserve"].contains(slot) }
}
public struct Question: Codable, Sendable, Hashable, Identifiable { public var id: String, q: String, options: [String] }
public struct Lab: Codable, Sendable, Identifiable, Hashable {
    public var id: String, slot: String, title: String, family: String, skill: String, minutes: Int, ticket: String, objective: String
    public var files: [String: String], editable: [String], visible: String?, dims: [String], questions: [Question]
    public var history: [Commit], recovery: String, tools: [String], seed: Int, timeout: Double, prereqs: [String], failure_injection: String, verified: Bool
    public struct Commit: Codable, Sendable, Hashable { public var message: String, files: [String: String]; public init(message: String, files: [String: String]) { self.message = message; self.files = files } }
}
public struct Milestone: Codable, Sendable, Hashable { public var title: String, kind: String, brief: String, check: String }
public struct Project: Codable, Sendable, Identifiable, Hashable {
    public var id: String, kind: String, title: String, minutes: Int, story: String, constraints: String, files: [String: String]
    public var milestones: [Milestone], design_choices: String, debugging: String, refactor: String, extensions: [String], rubric: [String: String], prereqs: [String]
    public var maintenance: Maintenance?, timeout: Double, verified: Bool
    public struct Maintenance: Codable, Sendable, Hashable { public var brief: String, check: String }
}
public struct CodeNote: Codable, Sendable, Hashable { public var label: String, code: String }
public struct SealedExercise: Codable, Sendable {
    public var solution: String, oracle: String, wrong: [CodeNote], proof: String, failure: String, complexity: String, transfer_q: String
    public var hints: [String], cpp: String?, rust: String?, checker: String?, gen_src: String?, valid: String?, tags: [String], cases: [Case]
}
public struct SealedLab: Codable, Sendable {
    public var heldout: String?, solution: [String: String], notes: String, hints: [String], change_request: String, answers: [Answer]
    public var wrong: [Patch]
    public struct Answer: Codable, Sendable { public var id: String, answer: String, why: String }
    public struct Patch: Codable, Sendable { public var label: String, files: [String: String] }
}
public struct ContentIndex: Codable, Sendable {
    public var version: String
    public var lessons: [L], exercises: [E], labs: [B], projects: [P]
    public struct L: Codable, Sendable, Identifiable, Hashable { public var id: String, title: String, skill: String, minutes: Int, objective: String, prereqs: [String], exit: String, transfer: String?, verified: Bool; public var group: String { String(id.prefix(3)) } }
    public struct E: Codable, Sendable, Identifiable, Hashable { public var id: String, slot: String, title: String, family: String, skill: String, level: Int, minutes: Int, verified: Bool, oracle_checked: Bool, prereqs: [String], langs: [String]
        public var group: String { String(id.prefix(3)) }; public var sealed: Bool { ["checkpoint", "transfer", "reserve"].contains(slot) } }
    public struct B: Codable, Sendable, Identifiable, Hashable { public var id: String, slot: String, title: String, family: String, skill: String, minutes: Int, verified: Bool, dims: [String], prereqs: [String]; public var group: String { String(id.prefix(3)) }
        public var sealed: Bool { slot == "unassisted" || slot == "transfer" } }
    public struct P: Codable, Sendable, Identifiable, Hashable { public var id: String, kind: String, title: String, minutes: Int, verified: Bool, prereqs: [String] }
}

public struct Band: Sendable, Identifiable, Hashable {
    public var id: String, title: String, target: String, summary: String, evidence: String
    public static let all: [Band] = [
        .init(id: "B00", title: "Absolute zero", target: "Start here", summary: "Your first ten steps: print, store, choose, repeat.", evidence: "Explain a short program and change it on your own"),
        .init(id: "B01", title: "First programs", target: "Pre-contest", summary: "Input, arithmetic, text, lists, functions and tests.", evidence: "Turn a story into code and supply the boundary cases"),
        .init(id: "B02", title: "Do it directly", target: "800–999", summary: "Simulation, counting, sorting, parity.", evidence: "Recognise when the direct way is enough"),
        .init(id: "B03", title: "Remember the past", target: "1000–1199", summary: "Counts, sets, divisibility, running sums.", evidence: "Compare a direct and a faster way, and say when it matters"),
        .init(id: "B04", title: "Move with purpose", target: "1200–1399", summary: "Windows, intervals, halving, constructions.", evidence: "Name a precondition and break a tempting approach"),
        .init(id: "B05", title: "Explore and reuse", target: "1400–1599", summary: "Graph search, first dynamic programs, bits.", evidence: "Find the state or predicate without tags"),
        .init(id: "B06", title: "Weigh the options", target: "1600–1799", summary: "Shortest paths, merging sets, knapsack, proofs.", evidence: "Justify the invariant and pass a stress suite"),
        .init(id: "B07", title: "Shape the data", target: "1800–1999", summary: "Range queries, ancestors, strings, components.", evidence: "Reduce a statement to a known model"),
        .init(id: "B08", title: "Combine two ideas", target: "2000–2199", summary: "Rerooting, lazy updates, subsets, matching.", evidence: "Rebuild a full implementation without an editorial"),
        .init(id: "B09", title: "Take it apart", target: "2200–2399", summary: "Decomposition, persistence, flows, geometry.", evidence: "Prove the cost and handle the degenerate cases"),
        .init(id: "B10", title: "Undo and transform", target: "2400–2599", summary: "Rollback, convolution, suffixes, hulls.", evidence: "Test interacting parts against a small oracle"),
        .init(id: "B11", title: "Change the question", target: "2600–2799", summary: "Costed flows, virtual trees, games, duality.", evidence: "State a transformation's domain and refute a shortcut"),
        .init(id: "B12", title: "Find the lemma", target: "2800–2999", summary: "Dynamic forests, hard constructions, randomness.", evidence: "Prove the key lemma, then stress-test a new variant"),
        .init(id: "B13", title: "Into the unknown", target: "3000+ practice", summary: "New invariants, proof repair, problem setting.", evidence: "Defend a derivation and transfer it"),
    ]
    public static let strands: [Band] = [
        .init(id: "E01", title: "Requirements", target: "Decide what to build", summary: "Turn vague requests into examples and non-goals.", evidence: ""),
        .init(id: "E02", title: "Reading code", target: "Find your way", summary: "Unfamiliar code, history and version control.", evidence: ""),
        .init(id: "E03", title: "Types and interfaces", target: "Shape the code", summary: "Ownership, API design and refactoring.", evidence: ""),
        .init(id: "E04", title: "Machine and memory", target: "Make it fast", summary: "Layout, caches, builds and profiling.", evidence: ""),
        .init(id: "E05", title: "Concurrency", target: "Many things at once", summary: "Scheduling, cancellation and backpressure.", evidence: ""),
        .init(id: "E06", title: "Data and SQL", target: "Keep it correct", summary: "Constraints, plans, transactions, migration.", evidence: ""),
        .init(id: "E07", title: "Networking", target: "Talk to others", summary: "Requests, retries, timeouts and versions.", evidence: ""),
        .init(id: "E08", title: "Distributed systems", target: "When parts fail", summary: "Ordering, duplicates and guarantees.", evidence: ""),
        .init(id: "E09", title: "Testing", target: "Trust the change", summary: "Oracles, properties and flaky tests.", evidence: ""),
        .init(id: "E10", title: "Privacy and defence", target: "Protect people", summary: "Validation, least privilege, data lifecycle.", evidence: ""),
        .init(id: "E11", title: "Native interfaces", target: "Serve everyone", summary: "State, accessibility, offline and locales.", evidence: ""),
        .init(id: "E12", title: "Delivery", target: "Ship and own it", summary: "Pipelines, rollouts, incidents, upkeep.", evidence: ""),
    ]
}

/// Loads the bundled pack lazily. Sealed material needs an explicit reason and is refused in restricted modes.
public final class ContentStore: @unchecked Sendable {
    public enum Reason: Sendable { case judging, hint, reveal, review }
    public struct Refused: Error, Sendable { public let message: String }
    private struct Group: Decodable { var lessons: [Lesson], exercises: [Exercise], labs: [Lab] }
    public let index: ContentIndex
    public let root: URL
    private let lock = NSLock()
    private var groups: [String: Group] = [:]
    private var sealedEx: [String: [String: SealedExercise]] = [:]
    private var sealedLabs: [String: [String: SealedLab]] = [:]
    private var projectCache: [Project]?
    private var restricted = false
    public let lessonByID: [String: ContentIndex.L], exerciseByID: [String: ContentIndex.E], labByID: [String: ContentIndex.B]

    public init(root: URL) throws {
        self.root = root
        index = try JSONDecoder().decode(ContentIndex.self, from: Data(contentsOf: root.appending(path: "index.json")))
        lessonByID = Dictionary(index.lessons.map { ($0.id, $0) }, uniquingKeysWith: { a, _ in a })
        exerciseByID = Dictionary(index.exercises.map { ($0.id, $0) }, uniquingKeysWith: { a, _ in a })
        labByID = Dictionary(index.labs.map { ($0.id, $0) }, uniquingKeysWith: { a, _ in a })
    }
    public func setRestricted(_ on: Bool) { lock.withLock { restricted = on } }
    public var isRestricted: Bool { lock.withLock { restricted } }

    private func group(_ id: String) -> Group? {
        let g = String(id.prefix(3))
        return lock.withLock {
            if let x = groups[g] { return x }
            guard let d = try? Data(contentsOf: root.appending(path: "\(g).json")), let x = try? JSONDecoder().decode(Group.self, from: d) else { return nil }
            groups[g] = x; return x
        }
    }
    public func lesson(_ id: String) -> Lesson? { group(id)?.lessons.first { $0.id == id } }
    public func exercise(_ id: String) -> Exercise? { group(id)?.exercises.first { $0.id == id } }
    public func lab(_ id: String) -> Lab? { group(id)?.labs.first { $0.id == id } }
    public func projects() -> [Project] {
        lock.withLock {
            if let p = projectCache { return p }
            let p = (try? JSONDecoder().decode([Project].self, from: Data(contentsOf: root.appending(path: "projects.json")))) ?? []
            projectCache = p; return p
        }
    }
    public func sealed(exercise id: String, for r: Reason) throws -> SealedExercise {
        if r != .judging && isRestricted { throw Refused(message: "Hints and answers stay closed in this mode.") }
        let g = String(id.prefix(3))
        let all: [String: SealedExercise] = try lock.withLock {
            if let x = sealedEx[g] { return x }
            let x = try JSONDecoder().decode([String: SealedExercise].self, from: strip(g, keep: "B")); sealedEx[g] = x; return x
        }
        guard let s = all[id] else { throw Refused(message: "No reference material for \(id).") }
        return s
    }
    public func sealed(lab id: String, for r: Reason) throws -> SealedLab {
        if r != .judging && isRestricted { throw Refused(message: "Hints and answers stay closed in this mode.") }
        let g = String(id.prefix(3))
        let all: [String: SealedLab] = try lock.withLock {
            if let x = sealedLabs[g] { return x }
            let x = try JSONDecoder().decode([String: SealedLab].self, from: strip(g, keep: "E")); sealedLabs[g] = x; return x
        }
        guard let s = all[id] else { throw Refused(message: "No reference material for \(id).") }
        return s
    }
    private func strip(_ g: String, keep: String) throws -> Data {
        guard g.hasPrefix(keep) else { throw Refused(message: "Wrong kind of item.") }
        return try Data(contentsOf: root.appending(path: "sealed/\(g).json"))
    }

    public struct Hit: Sendable, Identifiable { public var id: String, title: String, kind: String, detail: String }
    /// Search never reaches sealed files, and in a restricted mode it hides sealed titles too.
    public func search(_ q: String, limit: Int = 30) -> [Hit] {
        let t = q.lowercased().split(separator: " ").map(String.init)
        guard !t.isEmpty else { return [] }
        func ok(_ s: String) -> Bool { let l = s.lowercased(); return t.allSatisfy(l.contains) }
        let r = isRestricted
        var h: [Hit] = []
        if !r { h += index.lessons.filter { ok("\($0.id) \($0.title) \($0.skill) \($0.objective)") }.map { Hit(id: $0.id, title: $0.title, kind: "Lesson", detail: $0.objective) } }
        h += index.exercises.filter { ok(r || $0.sealed ? "\($0.id) \(r ? "" : $0.title)" : "\($0.id) \($0.title) \($0.skill)") && !(r && $0.sealed) }.map { Hit(id: $0.id, title: r || $0.sealed ? "Unseen \($0.id)" : $0.title, kind: "Exercise", detail: r || $0.sealed ? "Unseen problem" : $0.skill.replacingOccurrences(of: "-", with: " ")) }
        if !r { h += index.labs.filter { ok("\($0.id) \($0.title) \($0.sealed ? "" : $0.skill)") }.map { Hit(id: $0.id, title: $0.title, kind: "Lab", detail: "\($0.minutes) min") }
            h += index.projects.filter { ok("\($0.id) \($0.title)") }.map { Hit(id: $0.id, title: $0.title, kind: "Project", detail: $0.kind) } }
        return Array(h.prefix(limit))
    }
}
