import Foundation
import MasteryCore

/// The notes beside the code: each says only what the recording holds, points at the right line, and never sits on another.
func threading() async {
    let g = Group(id: "THREAD")
    func rec(_ s: String, _ i: String = "") async -> Trace? { await TraceEngine.record(RunRequest(language: "python", source: s, stdin: i.isEmpty ? .none : .text(i))) }
    func notes(_ t: Trace, _ step: Int? = nil, explain: Bool = true) -> [ThreadNote] { ThreadBuilder.notes(result: t.result, trace: t, step: step ?? t.steps.count - 1, language: "python", explain: explain) }

    // Which line printed what.
    guard let loop = await rec("total = 0\nfor n in range(1, 6):\n    total += n\nprint(\"The total is\", total)\n") else { await g.check("a recording is available", false, "no trace"); return }
    let end = notes(loop)
    await g.equal("a finished run has one note, on the line that printed", end.map { "\($0.kind) \($0.line ?? 0) \($0.text)" }, ["output 4 The total is 15"])
    await g.equal("it says where its words come from", end.first?.source, "Observed in your run")
    if let k = loop.steps.firstIndex(where: { $0.line == 3 && $0.variables["n"]?.text == "3" }) {
        let n = notes(loop, k); await g.equal("in the middle of a run the note is on the line that is running", n.map(\.line), [3])
        await g.equal("it shows the value that changed", n.first.map { "\($0.name) \($0.value)" }, "total 6"); await g.equal("its sentence is the recorder's own", n.first?.text, loop.narration(at: k))
    } else { await g.check("the loop has a third turn", false) }

    if let t = await rec("def show(x):\n    print(\"in\", x)\n    return x + 1\n\nprint(\"start\")\ny = show(4)\nprint(show(9))\nprint(\"end\", y)\n") {
        await g.equal("text printed inside a call belongs to the line inside", t.prints(upTo: t.steps.count - 1).map { "\($0.line): \($0.text.trimmingCharacters(in: .newlines).replacingOccurrences(of: "\n", with: "/"))" }, ["5: start", "2: in 4/in 9", "7: 10", "8: end 5"])
        await g.equal("the notes together hold everything that was printed", notes(t).reduce(0) { $0 + $1.text.components(separatedBy: "\n").count + $1.hidden }, t.output.split(separator: "\n", omittingEmptySubsequences: false).count - 1)
        await g.check("nothing appears before it was printed", t.steps.indices.allSatisfy { i in t.prints(upTo: i).map(\.text).joined().count <= t.output.count && (i == t.steps.count - 1 || t.prints(upTo: i).map(\.text).joined().count == t.outputUpTo(i).count) })
        await g.check("notes keep the order of the lines", zip(notes(t), notes(t).dropFirst()).allSatisfy { ($0.line ?? .max) <= ($1.line ?? .max) })
    } else { await g.check("a call is recorded", false) }

    if let t = await rec("for n in range(30):\n    print(n)\n") {
        let n = notes(t); await g.equal("long output keeps the newest lines and counts the rest", n.map { "\($0.text.components(separatedBy: "\n").count) \($0.hidden) \($0.text.hasSuffix("29"))" }, ["\(ThreadBuilder.rows) \(30 - ThreadBuilder.rows) true"])
    }
    if let t = await rec((1...10).map { "print(\($0))" }.joined(separator: "\n") + "\n") {
        let n = notes(t); await g.equal("many printing lines are folded into a few notes", n.count, ThreadBuilder.most + 1); await g.equal("the folded note counts what it hides", n.last.map { "\($0.line == nil) \($0.hidden)" }, "true \(10 - ThreadBuilder.most)")
    }

    // The three programs the A53 journey types into the real window. What it expects there is measured here first.
    if let t = await rec("limit = 5\ntotal = 0\nfor n in range(1, limit + 1):\n    total += n\nprint(total)") {
        await g.equal("the journey's first program prints on its last line", notes(t).map { "\($0.line ?? 0) \($0.text)" }, ["5 15"])
        await g.equal("its fifth moment is on the loop's own line", notes(t, 4).map { "\($0.kind) \($0.line ?? 0)" }, ["now 3"])
    }
    if let t = await rec("for n in range(3):\n    print(n)\nprint(\"done\")") { await g.equal("the second prints on two lines", notes(t).map { "\($0.line ?? 0) \($0.text.replacingOccurrences(of: "\n", with: "/"))" }, ["2 0/1/2", "3 done"]) }
    if let t = await rec("for n in range(3):\n    print(n)\nprnt(\"done\")") { let n = notes(t); await g.equal("the third keeps what was printed beside the mistake", n.map { "\($0.kind) \($0.line ?? 0)" }, ["output 2", "problem 3"]); await g.check("and names the word that was wrong", n.last.map { $0.text + $0.source }?.contains("prnt") == true) }

    // Mistakes.
    if let t = await rec("a = [1, 2]\nprint(\"before\")\nprint(a[5])\n") {
        let n = notes(t), p = n.first { $0.kind == .problem }
        await g.equal("an error is tied to its own line", p?.line, 3); await g.check("it is explained in plain words, with the raw message kept", p?.text.contains("outside the list") == true && p?.source.contains("IndexError") == true && p?.detail.isEmpty == false, "\(String(describing: p))")
        await g.check("what was printed before it is still there", n.contains { $0.kind == .output && $0.line == 2 && $0.text == "before" })
        await g.check("hints stay out when they are not allowed", notes(t, explain: false).first { $0.kind == .problem }?.detail.isEmpty == true)
        if let x = t.steps.firstIndex(where: { $0.event == "exception" }), x < t.steps.count - 1 { await g.equal("stepping onto the mistake marks its line", notes(t, x).first { $0.kind == .stop }?.line, 3) }
    }
    if let t = await rec("total = 0\nwhile True:\n    total += 1\n") { await g.check("a recording cut short claims no line for the rest", notes(t).allSatisfy { $0.kind != .problem || $0.line == nil || t.truncated == nil }) }
    let q = RunRequest(language: "cpp", source: "int main() { return 0 }\n"); var bad = RunResult.failure(q, .compileError, "")
    bad.diagnostics = [Diagnostic(file: "main.cpp", line: 1, column: 22, severity: .error, message: "expected ';' after return statement"), Diagnostic(file: "main.cpp", line: 1, column: 5, severity: .error, message: "another")]
    let b = ThreadBuilder.notes(result: bad, trace: nil, step: 0, language: "cpp", explain: true)
    await g.equal("a build error without a recording has its line and counts the others", b.map { "\($0.line ?? 0) \($0.hidden) \($0.text)" }, ["1 1 A semicolon is missing."])
    var plain = RunResult.failure(q, .passed, ""); plain.stdout = "15\n"
    await g.equal("output without a recording claims no line", ThreadBuilder.notes(result: plain, trace: nil, step: 0, language: "cpp", explain: true).map { "\($0.line == nil) \($0.text)" }, ["true 15"])
    plain.stdout = ""; await g.equal("a silent run has nothing to say", ThreadBuilder.notes(result: plain, trace: nil, step: 0, language: "cpp", explain: true), [])
    await g.equal("no run, no notes", ThreadBuilder.notes(result: nil, trace: nil, step: 0, language: "cpp", explain: true), [])

    // Places.
    await g.equal("a note with room sits at its line", ThreadLayout.place([100, 300], heights: [40, 40], within: 0...800), [100, 300])
    await g.equal("two on one line share the way", ThreadLayout.place([200, 200], heights: [40, 40], gap: 20, within: 0...800), [170, 230])
    await g.equal("the first line keeps its note on screen", ThreadLayout.place([-50], heights: [40], within: 12...800), [12])
    await g.equal("the last one too", ThreadLayout.place([790], heights: [40], within: 0...800), [760])
    var seed: UInt64 = 7; func dice(_ n: Double) -> Double { seed = seed &* 6364136223846793005 &+ 1442695040888963407; return Double(seed >> 33) / Double(1 << 31) * n }
    var overlap = 0, order = 0, outside = 0, worse = 0
    for _ in 0..<2000 {
        let n = Int(dice(7)) + 1, want = (0..<n).map { _ in dice(900) }.sorted(), h = (0..<n).map { _ in 20 + dice(90) }, firm = (0..<n).map { _ in dice(1) < 0.3 ? 8.0 : 1 }, p = ThreadLayout.place(want, heights: h, firm: firm, gap: 14, within: 0...900)
        for i in 1..<max(1, n) where i < n { if p[i] < p[i - 1] + h[i - 1] + 14 - 1e-6 { overlap += 1 }; if p[i] < p[i - 1] { order += 1 } }
        let need = h.reduce(0, +) + 14 * Double(n - 1); if p[0] < -1e-6 || (need <= 900 && p[n - 1] + h[n - 1] > 900 + 1e-6) { outside += 1 }
        // No small shift of the whole tail or head may bring the notes closer to their lines.
        func cost(_ q: [Double]) -> Double { zip(zip(q, want), firm).reduce(0) { $0 + ($1.0.0 - $1.0.1) * ($1.0.0 - $1.0.1) * $1.1 } }
        func legal(_ q: [Double]) -> Bool { q[0] >= 0 && q[n - 1] + h[n - 1] <= 900 && (1..<max(1, n)).allSatisfy { $0 >= n || q[$0] >= q[$0 - 1] + h[$0 - 1] + 14 - 1e-9 } }
        if need <= 900 { let c = cost(p); for k in 0..<n { for d in [-1.0, 1] { var a = p; for j in k..<n { a[j] += d }; if legal(a), cost(a) < c - 1e-6 { worse += 1 }; var z = p; for j in 0...k { z[j] += d }; if legal(z), cost(z) < c - 1e-6 { worse += 1 } } } }
    }
    await g.equal("2,000 random screens: none overlap, change order, leave the screen or could sit closer", [overlap, order, outside, worse], [0, 0, 0, 0])
}
