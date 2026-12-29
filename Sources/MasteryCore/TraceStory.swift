import Foundation

/// Turns a recording into things a screen can move: tiles that keep their identity, cells that remember where they were,
/// index pointers found in the program's own text, and the tree of calls. It adds no values of its own.
public struct TraceStory: Sendable {
    public struct Pointer: Sendable, Equatable, Hashable { public var label: String, at: Int, exact: Bool }
    public struct Tile: Sendable, Equatable, Identifiable {
        public var id: String, names: [String], value: TraceValue, before: TraceValue?
        public var changed = false, read = false, handed = false
        /// One lasting number per cell, so a moved cell can be seen moving.
        public var cells: [Int] = [], was: [Int] = []
        public var history: [Double] = [], pointers: [Pointer] = [], first = 0
    }
    public struct Call: Sendable, Equatable, Identifiable {
        public var id: Int, parent: Int?, depth: Int, name: String, given: String, start: Int, end: Int?, back: String?, failed = false
    }
    public struct Outer: Sendable, Equatable, Identifiable { public var id: Int, name: String, line: Int, values: String }
    public struct Scene: Sendable, Equatable {
        public var line = 0, next: Int?, event = "line", function = "", tiles: [Tile] = [], outer: [Outer] = [], prints = "", output = ""
        public init() {}
        init(line: Int, next: Int?, event: String, function: String, tiles: [Tile], outer: [Outer], prints: String, output: String) { self.line = line; self.next = next; self.event = event; self.function = function; self.tiles = tiles; self.outer = outer; self.prints = prints; self.output = output }
        public var failed: Bool { event == "exception" }
    }
    public struct Jump: Sendable, Hashable { public var from: Int, to: Int }

    public let trace: Trace
    public let calls: [Call]
    /// First number of a list in this language: 0 almost everywhere, 1 in a few.
    public let base: Int
    /// What the outermost level is called: a program, or a file that only has structure.
    public let root: String
    private let following: [Int?], order: [Int: [String]], ids: [String: [(Int, [Int])]], past: [String: [(Int, Double)]]
    private let uses: [(list: String, index: String, shift: Int, line: Int)], words: [Set<String>]

    static func bare(_ s: String) -> String { String(s.drop { !($0.isLetter || $0.isNumber || $0 == "_") }).lowercased() }
    private static func key(_ f: Int, _ n: String) -> String { "\(f)/\(n)" }

    public init(_ t: Trace, language: String) {
        trace = t; let s = t.steps; root = t.provenance == .structure ? "file" : "program"
        base = ["lua", "r", "julia", "fortran", "zsh"].contains(language) ? 1 : 0
        var last: [Int: Int] = [:], nx = [Int?](repeating: nil, count: s.count)
        for i in s.indices.reversed() { nx[i] = last[s[i].frame]; last[s[i].frame] = i }
        following = nx

        var ord: [Int: [String]] = [:], seen: [Int: Set<String>] = [:], cid: [String: [(Int, [Int])]] = [:], num: [String: [(Int, Double)]] = [:], now: [String: [String]] = [:], serial = 0
        for (i, x) in s.enumerated() {
            for (n, v) in x.variables.sorted(by: { $0.key < $1.key }) {
                if seen[x.frame, default: []].insert(n).inserted { ord[x.frame, default: []].append(n) }
                let k = Self.key(x.frame, n)
                if let c = v.cells { if now[k] != c { cid[k, default: []].append((i, Self.follow(now[k] ?? [], cid[k]?.last?.1 ?? [], c, &serial))); now[k] = c } }
                else if let d = Double(v.text), d.isFinite, num[k]?.last?.1 != d { num[k, default: []].append((i, d)) }
            }
        }
        order = ord; ids = cid; past = num

        var cs: [Call] = [Call(id: 0, parent: nil, depth: 0, name: root, given: "", start: 0, end: nil, back: nil)], open = [0]
        for (i, x) in s.enumerated() {
            if x.event == "call", x.depth > 0 {
                while open.count > max(1, x.depth) { let e = open.removeLast(); if cs[e].end == nil { cs[e].end = i; cs[e].failed = true } }
                let g = x.variables.sorted { $0.key < $1.key }.map { $0.value.text }.joined(separator: ", ")
                cs.append(Call(id: cs.count, parent: open.last, depth: open.count, name: x.function, given: g.count > 22 ? String(g.prefix(21)) + "…" : g, start: i, end: nil, back: nil)); open.append(cs.count - 1)
            } else if x.event == "return", x.depth > 0, open.count > 1, open.count == x.depth + 1 { let e = open.removeLast(); cs[e].end = i; cs[e].back = x.returned?.text ?? "" }
            else if x.event == "line" { while open.count > x.depth + 1, open.count > 1 { let e = open.removeLast(); if cs[e].end == nil { cs[e].end = i; cs[e].failed = true } } }
        }
        calls = cs

        // a[i], a[i + 1], a.at(i), a.(i), and a(i) where that is how a language writes it.
        let round = ["scala", "fortran"].contains(language) ? "|\\(" : ""
        let r = try! NSRegularExpression(pattern: "([\\p{L}_]\\w*)\\s*(?:\\.?\\[|\\.\\(|\\.at\\(|\\.get\\(\(round))\\s*[$]?\\(*([\\p{L}_]\\w*)\\s*(?:([+-])\\s*(\\d+))?\\s*(?:as\\s+usize)?\\s*[\\])]")
        var us: [(String, String, Int, Int)] = [], ws: [Set<String>] = []
        for (n, l) in t.lines.enumerated() {
            let o = l as NSString
            for m in r.matches(in: l, range: NSRange(location: 0, length: o.length)) { let d = m.range(at: 4).location == NSNotFound ? 0 : (Int(o.substring(with: m.range(at: 4))) ?? 0) * (o.substring(with: m.range(at: 3)) == "-" ? -1 : 1); us.append((o.substring(with: m.range(at: 1)).lowercased(), o.substring(with: m.range(at: 2)).lowercased(), d, n + 1)) }
            ws.append(Set(l.lowercased().split { !($0.isLetter || $0.isNumber || $0 == "_") }.map(String.init)))
        }
        uses = us.map { (list: $0.0, index: $0.1, shift: $0.2, line: $0.3) }; words = ws
    }

    /// Keeps the number of every cell that stayed or moved; a value never seen before gets a new number.
    static func follow(_ a: [String], _ ids: [Int], _ b: [String], _ serial: inout Int) -> [Int] {
        var out = [Int?](repeating: nil, count: b.count), left: [String: [Int]] = [:]
        // A value pushed at the front moves everything one place along; one taken from the front moves everything back.
        let shift = b.count > a.count && b.suffix(a.count) == a[...] && !(b.prefix(a.count) == a[...]) ? b.count - a.count : a.count > b.count && a.suffix(b.count) == b[...] && !(a.prefix(b.count) == b[...]) ? b.count - a.count : 0
        for (i, v) in a.enumerated() where ids.indices.contains(i) { let j = i + shift; if b.indices.contains(j), b[j] == v { out[j] = ids[i] } else { left[v, default: []].append(ids[i]) } }
        for (j, v) in b.enumerated() where out[j] == nil { if let k = left[v]?.first { left[v]!.removeFirst(); out[j] = k } else { serial += 1; out[j] = serial } }
        return out.map { $0! }
    }
    private func value<T>(_ m: [(Int, T)]?, at i: Int) -> T? {
        guard let m, !m.isEmpty, m[0].0 <= i else { return nil }
        var lo = 0, hi = m.count; while lo + 1 < hi { let x = (lo + hi) / 2; if m[x].0 <= i { lo = x } else { hi = x } }; return m[lo].1
    }
    private func steppedInto(_ i: Int) -> Bool { trace.steps.indices.contains(i + 1) && trace.steps[i + 1].event == "call" && trace.steps[i + 1].depth > trace.steps[i].depth }

    /// What to show while line `i` runs: the values as that line leaves them, so the sentence, the line and the tiles agree.
    public func scene(at i: Int) -> Scene {
        let s = trace.steps; guard s.indices.contains(i) else { return Scene() }
        let x = s[i], inside = steppedInto(i), n = x.event == "line" && !inside ? following[i] : nil, after = n ?? i
        var vars = x.variables; if let n { for (k, v) in s[n].variables { vars[k] = v } }
        // A value that comes back from a call lands when the caller goes on.
        var landed: Set<String> = []
        if i > 0, s[i - 1].event == "return", s[i - 1].depth == x.depth + 1, let c = s[..<i].lastIndex(where: { $0.frame == x.frame }) { landed = Set(x.variables.filter { s[c].variables[$0.key] != $0.value }.keys) }
        let line = words.indices.contains(x.line - 1) ? words[x.line - 1] : []
        var tiles: [Tile] = [], whose: [Int: Int] = [:]
        for name in order[x.frame] ?? [] {
            guard let v = vars[name] else { continue }
            let b = x.variables[name], changed = x.event == "call" || (n != nil && b != v) || landed.contains(name), read = !changed && x.event == "line" && line.contains(Self.bare(name))
            if let o = v.identity, let at = whose[o], tiles[at].value == v { tiles[at].names.append(name); tiles[at].changed = tiles[at].changed || changed; tiles[at].read = tiles[at].read || read; continue }
            if let o = v.identity { whose[o] = tiles.count }
            let k = Self.key(x.frame, name); var t = Tile(id: k, names: [name], value: v, before: b, changed: changed, read: read); t.first = base
            if let c = v.cells {
                let now = value(ids[k], at: after) ?? []; t.cells = now.count == c.count ? now : Array(c.indices); t.was = b?.cells != nil ? value(ids[k], at: i) ?? [] : []
                let me = Self.bare(name); var p: Set<Pointer> = []
                for u in uses where u.list == me { if u.shift != 0 && u.line != x.line { continue }
                    guard let q = vars.first(where: { Self.bare($0.key) == u.index })?.value, let w = Int(q.text) else { continue }
                    let at = w + u.shift - base; if c.indices.contains(at) { p.insert(Pointer(label: u.shift == 0 ? u.index : "\(u.index) \(u.shift > 0 ? "+" : "−") \(abs(u.shift))", at: at, exact: u.line == x.line)) } }
                t.pointers = Dictionary(grouping: p, by: \.label).values.map { g in g.first { $0.exact } ?? g[0] }.sorted { ($0.at, $0.label) < ($1.at, $1.label) }
            } else if let h = past[k] { t.history = h.prefix { $0.0 <= after }.suffix(60).map(\.1) }
            tiles.append(t)
        }
        if x.event == "return", x.depth > 0, let r = x.returned { tiles.append(Tile(id: "\(x.frame)/→", names: ["hands back"], value: r, before: nil, changed: true, handed: true)) }
        let outer = trace.stack(at: i).dropLast().enumerated().map { d, o in Outer(id: d, name: o.depth == 0 ? root : o.function, line: o.line, values: (order[o.frame] ?? []).compactMap { k in o.variables[k].map { "\(k) \($0.text.count > 18 ? String($0.text.prefix(17)) + "…" : $0.text)" } }.joined(separator: "   ")) }
        let shown = min(i + (inside ? 0 : 1), s.count - 1), here = trace.outputLengths[i], end = i + 1 < s.count ? trace.outputLengths[shown] : trace.output.count
        let printed = end > here && x.event == "line" ? String(trace.output.dropFirst(here).prefix(end - here)) : ""
        return Scene(line: x.line, next: following[i].map { s[$0].line }, event: x.event, function: x.depth == 0 ? root : x.function, tiles: tiles, outer: outer, prints: printed, output: String(trace.output.prefix(max(end, here))))
    }

    /// How often each line has run up to a step.
    public func heat(upTo i: Int) -> [Int: Int] { var m: [Int: Int] = [:]; for x in trace.steps.prefix(i + 1) where x.event == "line" { m[x.line, default: 0] += 1 }; return m }
    /// Every move from one line to the next inside one function, and how often it happened.
    public func jumps(upTo i: Int) -> [Jump: Int] { var m: [Jump: Int] = [:]; for k in 0..<max(0, min(i, trace.steps.count)) where trace.steps[k].event == "line" { if let n = following[k], n <= i, trace.steps[n].event == "line" { m[Jump(from: trace.steps[k].line, to: trace.steps[n].line), default: 0] += 1 } }; return m }
    /// The lines of the function that is running, in the order they are written.
    public func path(at i: Int) -> [Int] { guard trace.steps.indices.contains(i) else { return [] }; let f = trace.steps[i].function; return Set(trace.steps.filter { $0.function == f && $0.event == "line" }.map(\.line)).sorted() }
    /// The calls worth drawing at a step: every open call, and what it has finished so far.
    public func tree(at i: Int, limit: Int = 48) -> (calls: [Call], hidden: Int) {
        let live = calls.filter { $0.start <= i }; guard live.count > limit else { return (live, 0) }
        let open = Set(live.filter { $0.end.map { $0 >= i } ?? true }.map(\.id)); var keep = open
        for p in open.sorted(by: >) { let kids = live.filter { $0.parent == p && !open.contains($0.id) }.suffix(6); if keep.count + kids.count > limit { break }; keep.formUnion(kids.map(\.id)) }
        if keep.count > limit { keep = Set(open.sorted().suffix(limit)); keep.insert(0) }
        var out = live.filter { keep.contains($0.id) }; for k in out.indices where out[k].parent.map({ !keep.contains($0) }) ?? false { out[k].parent = 0 }
        return (out, live.count - out.count)
    }
}
