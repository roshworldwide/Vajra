import Foundation

/// One remark beside the code. It names the line it is about and says where its words came from.
public struct ThreadNote: Sendable, Equatable, Identifiable {
    public enum Kind: Int, Sendable { case now, stop, problem, output }
    public var id: String, kind: Kind
    /// The line this belongs to. Nil when the run did not say which line it was, because a guess would look like a fact.
    public var line: Int?
    public var text: String
    public var detail = ""
    /// The one short value that changed at this moment.
    public var name = "", value = ""
    /// What was left out here: lines of output, or further problems.
    public var hidden = 0
    public var source = ""
}

extension Trace {
    /// What each line printed, up to a step, in the order the lines first printed.
    /// Anything printed right after a call comes back belongs to the line that made the call.
    public func prints(upTo i: Int) -> [(line: Int, text: String)] {
        guard !steps.isEmpty else { return [] }
        let last = min(max(0, i), steps.count - 1)
        var order: [Int] = [], text: [Int: String] = [:]
        func add(_ line: Int, _ s: String) { if text[line] == nil { order.append(line) }; text[line, default: ""] += s }
        for k in 0...last { if let o = steps[k].output, !o.isEmpty { add(printer(before: k), o) } }
        if last == steps.count - 1 { let rest = output.dropFirst(outputLengths[last]); if !rest.isEmpty { add(printer(before: steps.count), String(rest)) } }
        return order.map { ($0, text[$0]!) }
    }
    private func printer(before k: Int) -> Int {
        guard k > 0 else { return steps[0].line }
        let p = steps[k - 1]
        guard p.event == "return", p.depth > 0 else { return p.line }
        return steps[..<(k - 1)].last { $0.depth == p.depth - 1 }?.line ?? p.line
    }
}

/// Turns a finished run into the few notes worth reading beside it.
public enum ThreadBuilder {
    /// Lines of output kept in one note, and notes about output kept in all.
    public static let rows = 8, most = 6

    public static func notes(result: RunResult?, trace: Trace?, step: Int, language: String, explain: Bool) -> [ThreadNote] {
        guard let r = result else { return [] }
        let t = trace.flatMap { $0.steps.isEmpty ? nil : $0 }, moving = t.map { step < $0.steps.count - 1 } ?? false
        var out: [ThreadNote] = []
        if let t, moving { out.append(moment(t, max(0, step))) }
        if !moving, r.verdict != .passed { out.append(problem(r, t, language, explain)) }
        if let t { out += output(t, step) }
        else if r.verdict != .compileError, !r.stdout.isEmpty { let (s, n) = tail(r.stdout); out.append(ThreadNote(id: "out", kind: .output, line: nil, text: s, hidden: n, source: "From your run. Which line printed it was not recorded.")) }
        return out.sorted { ($0.line ?? .max, $0.kind.rawValue) < ($1.line ?? .max, $1.kind.rawValue) }
    }

    private static func moment(_ t: Trace, _ i: Int) -> ThreadNote {
        let s = t.steps[i], c = t.changes(at: i).first { $0.after.cells == nil && $0.after.pairs == nil && !$0.after.isState && $0.after.text.count <= 14 }
        return ThreadNote(id: "now", kind: s.event == "exception" ? .stop : .now, line: s.line, text: t.narration(at: i), name: c?.name ?? "", value: c?.after.text ?? "", source: t.provenance.label)
    }
    private static func problem(_ r: RunResult, _ t: Trace?, _ language: String, _ explain: Bool) -> ThreadNote {
        let d = r.diagnostics.first { $0.severity == .error } ?? r.diagnostics.first
        let e = d.flatMap { Explanation.explain($0, language: language) } ?? Explanation.forVerdict(r.verdict, r, language: language)
        // A program stopped by its limit has no message, but a recording still knows where it was.
        let line = d.map(\.line).flatMap { $0 > 0 ? $0 : nil } ?? ([.timeout, .outputLimit].contains(r.verdict) ? t?.steps.last?.line : nil)
        return ThreadNote(id: "problem", kind: .problem, line: line, text: e?.what ?? d?.message ?? (r.note.isEmpty ? r.verdict.title : r.note), detail: explain ? e?.check ?? "" : "", name: r.verdict.title, hidden: max(0, r.diagnostics.count { $0.severity == .error } - 1), source: d?.message ?? "")
    }
    private static func output(_ t: Trace, _ step: Int) -> [ThreadNote] {
        let all = t.prints(upTo: step), kept = all.suffix(most)
        var out = kept.map { p in let (s, n) = tail(p.text); return ThreadNote(id: "out-\(p.line)", kind: .output, line: p.line, text: s, hidden: n, source: t.provenance.label) }
        let left = all.dropLast(kept.count).reduce(0) { $0 + count($1.text) }
        if left > 0 { out.append(ThreadNote(id: "out", kind: .output, line: nil, text: "", hidden: left, source: t.provenance.label)) }
        return out
    }
    private static func body(_ s: String) -> [String] { (s.hasSuffix("\n") ? String(s.dropLast()) : s).components(separatedBy: "\n") }
    private static func count(_ s: String) -> Int { body(s).count }
    /// The newest lines, and how many came before them.
    static func tail(_ s: String) -> (String, Int) { let l = body(s); return (l.suffix(rows).joined(separator: "\n"), max(0, l.count - rows)) }
}

/// Where the notes sit: each as near to its line as the others allow, in the same order, never on top of one another.
public enum ThreadLayout {
    /// - Parameters:
    ///   - wanted: where the top of each note would like to be, in reading order.
    ///   - firm: how strongly each one holds its place. The moment on screen holds hardest.
    /// - Returns: the top of each note. When they need more room than there is, they start at the top and run on.
    public static func place(_ wanted: [Double], heights: [Double], firm: [Double] = [], gap: Double = 20, within room: ClosedRange<Double>) -> [Double] {
        let n = min(wanted.count, heights.count); guard n > 0 else { return [] }
        var before = [Double](repeating: 0, count: n); for i in 1..<n { before[i] = before[i - 1] + heights[i - 1] + gap }
        // Without the space the earlier notes take, the task is to keep a list from ever going down with the least movement.
        // Neighbours that would cross are pooled and share their mean, which is the exact answer.
        var pools: [(sum: Double, weight: Double, count: Int)] = []
        for i in 0..<n {
            let w = firm.indices.contains(i) ? max(0.001, firm[i]) : 1; pools.append(((wanted[i] - before[i]) * w, w, 1))
            while pools.count > 1, let b = pools.last, case let a = pools[pools.count - 2], a.sum / a.weight > b.sum / b.weight { pools.removeLast(2); pools.append((a.sum + b.sum, a.weight + b.weight, a.count + b.count)) }
        }
        let low = room.lowerBound, high = max(low, room.upperBound - before[n - 1] - heights[n - 1])
        return zip(pools.flatMap { Array(repeating: $0.sum / $0.weight, count: $0.count) }, before).map { min(high, max(low, $0)) + $1 }
    }
}
