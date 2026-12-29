import Foundation

public enum Provenance: String, Codable, Sendable {
    case observed, structure, reference, illustration
    public var label: String {
        switch self { case .observed: "Observed in your run"; case .structure: "Read from your file"; case .reference: "Reference visualization"; case .illustration: "Simplified example" }
    }
}

public struct TraceValue: Codable, Sendable, Equatable {
    public var type: String, text: String, identity: Int?, cells: [String]?, pairs: [[String]]?, count: Int?
    /// Rows of a table or a grid. In a table the first row holds the column names.
    public var rows: [[String]]?
    public init(type: String, text: String, identity: Int? = nil, cells: [String]? = nil, pairs: [[String]]? = nil, count: Int? = nil, rows: [[String]]? = nil) { self.type = type; self.text = text; self.identity = identity; self.cells = cells; self.pairs = pairs; self.count = count; self.rows = rows }
    /// True when the text says why there is no value: "not set yet", "moved" or "borrowed".
    public var isState: Bool { type == "state" }
    enum CodingKeys: String, CodingKey { case rows = "g", type = "t", text = "r", identity = "i", cells = "c", pairs = "k", count = "n" }
}
public struct TraceStep: Codable, Sendable, Equatable {
    public var index: Int, event: String, line: Int, depth: Int, function: String, frame: Int
    public var variables: [String: TraceValue]
    public var output: String?, returned: TraceValue?, exception: String?, cut: String?
    /// A sentence written by the recorder when plain values would not explain the step.
    public var note: String? = nil
    enum CodingKeys: String, CodingKey { case index = "s", event = "e", line = "l", depth = "d", function = "f", frame = "fr", variables = "v", output = "o", returned = "r", exception = "x", cut, note = "m" }
}

/// A finished recording. Stepping backward replays recorded state; it never reverses side effects.
public struct Trace: Sendable {
    public let runID: UUID
    public let sourceDigest: String
    public let stdinDigest: String
    public let provenance: Provenance
    public let steps: [TraceStep]
    public let truncated: String?
    public let result: RunResult
    /// Output printed before each step, for instant seeking.
    public let outputLengths: [Int]
    public let output: String
    /// The program itself, line by line, so a sentence can say what kind of line ran.
    public let lines: [String]
    private let indents: [Int]

    init(_ q: RunRequest, steps all: [TraceStep], result: RunResult, provenance: Provenance = .observed) {
        let text: [Substring] = q.source.split(separator: "\n", omittingEmptySubsequences: false); indents = text.map { (l: Substring) -> Int in l.prefix { $0 == " " || $0 == "\t" }.count }; lines = text.map { $0.trimmingCharacters(in: .whitespaces) }; runID = q.id; sourceDigest = q.sourceDigest; stdinDigest = digest(q.stdin.digestText); self.provenance = provenance
        steps = all.filter { $0.event != "end" }; truncated = all.last?.cut; self.result = result
        var o = "", n: [Int] = []
        for s in all { o += s.output ?? ""; if s.event != "end" { n.append(o.count) } }
        output = o; outputLengths = n
    }
    public func matches(source: String) -> Bool { digest(source) == sourceDigest }
    public func outputUpTo(_ i: Int) -> String { steps.isEmpty ? output : String(output.prefix(outputLengths[min(max(0, i), steps.count - 1)])) }

    /// Variables whose value changed when step `i` finished, compared inside the same frame.
    public func changes(at i: Int) -> [(name: String, before: TraceValue?, after: TraceValue)] {
        guard steps.indices.contains(i) else { return [] }
        let s = steps[i]
        guard s.event == "line", let n = steps[(i + 1)...].first(where: { $0.frame == s.frame }) else { return [] }
        return n.variables.filter { s.variables[$0.key] != $0.value }.map { ($0.key, s.variables[$0.key], $0.value) }.sorted { $0.0 < $1.0 }
    }
    /// The call stack at a step, outermost first.
    public func stack(at i: Int) -> [TraceStep] {
        guard steps.indices.contains(i) else { return [] }
        var need = steps[i].depth, out = [steps[i]]
        var j = i - 1
        while j >= 0 && need > 0 { if steps[j].depth == need - 1 { out.insert(steps[j], at: 0); need -= 1 }; j -= 1 }
        return out
    }
    /// Latest value written by each line up to step `i`: the inline values drawn beside the code.
    public func inline(upTo i: Int, source: String = "") -> [Int: String] {
        let text = source.split(separator: "\n", omittingEmptySubsequences: false).map { $0.filter { !$0.isWhitespace } }
        var m: [Int: String] = [:]
        guard !steps.isEmpty else { return m }
        for k in 0...min(i, steps.count - 1) {
            let c = changes(at: k)
            // `limit = 10` beside `limit = 10` says nothing new, so it is left out.
            if c.count == 1, text.indices.contains(steps[k].line - 1), text[steps[k].line - 1] == "\(c[0].name)=\(c[0].after.text)".filter({ !$0.isWhitespace }) { continue }
            if !c.isEmpty { m[steps[k].line] = c.prefix(3).map { "\($0.name) = \($0.after.text.count > 48 ? String($0.after.text.prefix(47)) + "…" : $0.after.text)" }.joined(separator: "   ") }
            if let r = steps[k].returned, steps[k].event == "return", steps[k].depth > 0 { m[steps[k].line] = "→ " + String(r.text.prefix(48)) }
        }
        return m
    }
    /// One sentence about a step, written from the recorded values only.
    public func narration(at i: Int) -> String {
        guard steps.indices.contains(i) else { return "" }
        let s = steps[i]
        if let n = s.note { return n }
        switch s.event {
        case "call": return "Enter `\(s.function)` with " + (s.variables.isEmpty ? "no values." : s.variables.sorted { $0.key < $1.key }.map { "`\($0.key)` = \($0.value.text)" }.joined(separator: ", ") + ".")
        case "return": return s.depth == 0 ? (steps.contains { $0.event == "exception" } && result.verdict != .passed ? "The program stops here, because nothing caught the error." : "The program ends.") : s.returned.map { "`\(s.function)` returns \($0.text)." } ?? "`\(s.function)` is done, and hands nothing back."
        case "exception": return "It goes wrong here: \((s.exception ?? "").trimmingCharacters(in: CharacterSet(charactersIn: ".")))."
        default:
            if steps.indices.contains(i + 1), steps[i + 1].event == "call", steps[i + 1].depth == s.depth + 1 { return "This line calls `\(steps[i + 1].function)`, so the program steps inside." }
            let c = changes(at: i)
            if c.isEmpty {
                let t = lines.indices.contains(s.line - 1) ? lines[s.line - 1] : "", w = String(t.drop { !$0.isLetter }.prefix { $0.isLetter }), next = steps[(i + 1)...].first { $0.frame == s.frame && $0.event == "line" }
                if let o = steps.indices.contains(i + 1) ? steps[i + 1].output : nil, !["for", "while"].contains(w) { let p = o.trimmingCharacters(in: .newlines); return p.isEmpty ? "This line prints an empty line." : "This line prints “\(p.count > 60 ? p.prefix(59) + "…" : p)”." }
                if let next, ["for", "while", "loop", "until"].contains(w) || t.contains(".each") { return next.line > s.line && isInside(next.line, s.line) ? "The loop goes on. Next is line \(next.line)." : next.line == s.line ? "The loop checks its rule again." : "The loop is finished. Next is line \(next.line)." }
                if let next, ["if", "else", "elif", "elsif", "unless", "guard", "switch", "match", "case"].contains(w) { return isInside(next.line, s.line) ? "The test says yes. Next is line \(next.line)." : "The test says no. Next is line \(next.line)." }
                if let next, next.line < s.line { return "Back up to line \(next.line)." }
                if ["def", "fn", "func", "function", "fun", "sub", "proc"].contains(w), let f = t.firstMatch(of: /\b(?:def|fn|func|function|fun|sub|proc)\s+([\w.]+)/) { return "`\(f.1)` is learned, but not run yet. It waits until someone calls it." }
                return w == "return" ? "Time to go back to whoever called." : "Line \(s.line) runs. No value changes."
            }
            // Two names on one object change together. Say it once.
            var told: [Int: String] = [:]
            let one = c.filter { x in guard let o = x.after.identity, x.before != nil, x.before?.isState != true else { return true }; if told[o] != nil { return false }; told[o] = x.name; return true }
            if one.count < c.count, let f = one.first(where: { x in c.contains { $0.name != x.name && $0.after.identity == x.after.identity && x.after.identity != nil } }), let b = f.before {
                let also = c.filter { $0.name != f.name && $0.after.identity == f.after.identity }.map { "`\($0.name)`" }.joined(separator: " and ")
                let what = b.cells != nil && f.after.cells != nil ? Self.cellStory(f.name, b.cells!, f.after.cells!) : "`\(f.name)` changes to \(f.after.text)."
                return what + " \(also) \(also.contains(" and ") ? "are the same object, so they change" : "is the same object, so it changes") too."
            }
            return c.map { x in
                if x.after.isState { return x.after.text == "given back" ? "The memory behind `\(x.name)` is given back. The name still holds the old address, which is now dangerous." : x.after.text == "moved" ? "The value of `\(x.name)` has moved away. The name can no longer be used." : x.after.text == "borrowed" ? "`\(x.name)` is lent out for changing, so nobody else may look at it now." : "`\(x.name)` exists now, but holds no value yet." }
                if let b = x.before, !b.isState, let a = b.cells, let n = x.after.cells, a != n { return Self.cellStory(x.name, a, n) }
                if x.before?.isState == true { return "`\(x.name)` gets its first value, \(x.after.text)." }
                if let b = x.before, let bi = Int(b.text), let ai = Int(x.after.text) {
                    let d = ai - bi
                    return d > 0 ? "Before this step, `\(x.name)` was \(bi). Add \(d), and it becomes \(ai)." : "Before this step, `\(x.name)` was \(bi). Take away \(-d), and it becomes \(ai)."
                }
                return x.before == nil ? "`\(x.name)` starts as \(x.after.text)." : "`\(x.name)` changes from \(x.before!.text) to \(x.after.text)."
            }.joined(separator: " ")
        }
    }
    /// Whether a line sits deeper than the line that leads to it, by indentation.
    private func isInside(_ line: Int, _ head: Int) -> Bool { guard indents.indices.contains(line - 1), indents.indices.contains(head - 1) else { return false }; return line > head && indents[line - 1] > indents[head - 1] }
    /// What happened inside a list, told by the cells that differ.
    static func cellStory(_ name: String, _ a: [String], _ b: [String]) -> String {
        if a.count == b.count {
            let d = a.indices.filter { a[$0] != b[$0] }
            if d.count == 2, a[d[0]] == b[d[1]], a[d[1]] == b[d[0]] { return "`\(name)` swaps places \(d[0]) and \(d[1]): \(a[d[0]]) and \(a[d[1]]) trade." }
            if d.count == 1 { return "Place \(d[0]) of `\(name)` changes from \(a[d[0]]) to \(b[d[0]])." }
        }
        if b.count == a.count + 1, Array(b.dropLast()) == a { return "\(b.last!) joins the end of `\(name)`." }
        if b.count == a.count + 1, Array(b.dropFirst()) == a { return "\(b[0]) joins the front of `\(name)`." }
        if a.count == b.count + 1, Array(a.dropLast()) == b { return "\(a.last!) leaves the end of `\(name)`." }
        if a.count == b.count + 1, Array(a.dropFirst()) == b { return "\(a[0]) leaves the front of `\(name)`." }
        return "`\(name)` is now [\(b.joined(separator: ", "))]."
    }
    /// Names that share one mutable object right now.
    public func aliases(at i: Int) -> [[String]] {
        guard steps.indices.contains(i) else { return [] }
        var g: [Int: [String]] = [:]
        for (k, v) in steps[i].variables { if let id = v.identity { g[id, default: []].append(k) } }
        return g.values.filter { $0.count > 1 }.map { $0.sorted() }.sorted { $0[0] < $1[0] }
    }
}
