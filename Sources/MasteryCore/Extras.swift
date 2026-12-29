import Foundation

/// Everything around the lessons: reference shelf, incidents, design briefs, interviews, claims and plans.
/// Each list may be empty, so the app works while the library grows.
public struct Extras: Codable, Sendable {
    public struct Misconception: Codable, Sendable, Identifiable, Hashable { public var id: String, skill: String, claim: String, truth: String, code: String, shows: String }
    public struct Term: Codable, Sendable, Identifiable, Hashable { public var id: String { term }; public var term: String, plain: String, example: String }
    public struct RefPage: Codable, Sendable, Identifiable, Hashable { public var id: String, shelf: String, title: String, body: String }
    public struct PlacementItem: Codable, Sendable, Identifiable, Hashable { public var id: String, kind: String, band: String, q: String, code: String, options: [String], answer: Int, why: String
        public init(id: String, kind: String, band: String, q: String, code: String, options: [String], answer: Int, why: String) { self.id = id; self.kind = kind; self.band = band; self.q = q; self.code = code; self.options = options; self.answer = answer; self.why = why } }
    public struct Series: Codable, Sendable, Hashable { public var name: String, unit: String, values: [Double] }
    public struct Clue: Codable, Sendable, Identifiable, Hashable { public var id: String, at: String, kind: String, text: String, noise: Bool }
    public struct Move: Codable, Sendable, Identifiable, Hashable { public var id: String, title: String, stage: String, reversible: Bool, good: Bool, result: String }
    public struct Choice: Codable, Sendable, Hashable { public var text: String, right: Bool, why: String }
    public struct Incident: Codable, Sendable, Identifiable, Hashable { public var id: String, title: String, brief: String, clues: [Clue], series: [Series], impact: [Choice], moves: [Move], cause: [Choice], verify: [Choice], prevention: [Choice], followup: String, test: String, model_summary: String }
    public struct Brief: Codable, Sendable, Identifiable, Hashable { public var id: String, title: String, brief: String, people: Double, per_day: Double, peak: Double, bytes: Double, days: Double, ask: [String], simplest: String, twist: String, broke: [Choice], review: [String] }
    public struct Turn: Codable, Sendable, Hashable { public var text: String, next: String, note: String }
    public struct Node: Codable, Sendable, Identifiable, Hashable { public var id: String, say: String, options: [Turn] }
    public struct Interview: Codable, Sendable, Identifiable, Hashable { public var id: String, title: String, kind: String, start: String, nodes: [Node], rubric: [String], exercise: String? }
    public struct AIPatch: Codable, Sendable, Identifiable, Hashable { public var id: String, title: String, request: String, claim: String, before: String, after: String, check: String, good: Bool, kind: String, why: String, unseen: String }
    public struct Bridge: Codable, Sendable, Identifiable, Hashable { public var id: String, idea: String, task: String, question: String, exercise: String, lab: String, broken: String, repaired: String, check: String, left_out: String, reverse: String }
    public struct Day: Codable, Sendable, Identifiable, Hashable { public var id: String, title: String, solve: String, build: String, check: String, items: [String] }
    public struct Interactive: Codable, Sendable, Identifiable, Hashable { public var id: String, title: String, statement: String, interactor: String, starter: String, solution: String, wrong: String, limit: String, hint: String }
    public struct Claim: Codable, Sendable, Identifiable, Hashable { public var id: String, band: String, claim: String, holds: Bool, input_help: String, candidate: String, reference: String, valid: String, counterexample: String, parts: [String], argument: String, gap: String }

    public var misconceptions: [Misconception] = [], glossary: [Term] = [], reference: [RefPage] = [], placement: [PlacementItem] = []
    public var incidents: [Incident] = [], briefs: [Brief] = [], interviews: [Interview] = [], patches: [AIPatch] = [], bridges: [Bridge] = []
    public var week: [Day] = [], plan: [Day] = [], interactive: [Interactive] = [], claims: [Claim] = []
    public init() {}
    enum CodingKeys: String, CodingKey, CaseIterable { case misconceptions, glossary, reference, placement, incidents, briefs, interviews, patches, bridges, week, plan, interactive, claims }
    public init(from d: Decoder) throws {
        let c = try d.container(keyedBy: CodingKeys.self)
        func g<T: Decodable>(_ k: CodingKeys, _ t: [T].Type) throws -> [T] { try c.decodeIfPresent(t, forKey: k) ?? [] }
        misconceptions = try g(.misconceptions, [Misconception].self); glossary = try g(.glossary, [Term].self); reference = try g(.reference, [RefPage].self); placement = try g(.placement, [PlacementItem].self)
        incidents = try g(.incidents, [Incident].self); briefs = try g(.briefs, [Brief].self); interviews = try g(.interviews, [Interview].self); patches = try g(.patches, [AIPatch].self); bridges = try g(.bridges, [Bridge].self)
        week = try g(.week, [Day].self); plan = try g(.plan, [Day].self); interactive = try g(.interactive, [Interactive].self); claims = try g(.claims, [Claim].self)
    }
    public static func load(_ root: URL) -> (Extras, String?) {
        let u = root.appending(path: "extras.json"); guard FileManager.default.fileExists(atPath: u.path) else { return (Extras(), "The extra library is not installed.") }
        do { return (try JSONDecoder().decode(Extras.self, from: Data(contentsOf: u)), nil) } catch { return (Extras(), "The extra library could not be read. \(error)") }
    }
}
