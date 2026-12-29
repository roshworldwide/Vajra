import Foundation

/// Small programs worth watching. For a language whose steps cannot be recorded here, the example carries a script of its own lines,
/// and what plays is that script. It is always labelled "Simplified example", never a recording.
public struct VisualExample: Sendable, Identifiable, Equatable {
    public var language: String, key: String, title: String, source: String, roles: [String: Int]
    public var id: String { language + "." + key }

    public static let all: [VisualExample] = {
        guard let u = TraceEngine.toolsURL?.appending(path: "examples.txt"), let s = try? String(contentsOf: u, encoding: .utf8) else { return [] }
        return ("\n" + s).components(separatedBy: "\n=== ").dropFirst().compactMap { part in
            guard let n = part.firstIndex(of: "\n") else { return nil }; let h = part[..<n].split(separator: "|", omittingEmptySubsequences: false).map { $0.trimmingCharacters(in: .whitespaces) }; guard h.count > 3 else { return nil }
            var roles: [String: Int] = [:]; for r in h[3].split(separator: " ") { let k = r.split(separator: "="); if k.count == 2 { roles[String(k[0])] = Int(k[1]) } }
            return VisualExample(language: h[0], key: h[1], title: h[2], source: part[part.index(after: n)...].trimmingCharacters(in: .newlines) + "\n", roles: roles)
        }
    }()
    public static func list(_ language: String) -> [VisualExample] { all.filter { $0.language == language } }

    /// Plays the example's own script. Nil when the language can be recorded for real.
    public func illustration() -> Trace? {
        guard !roles.isEmpty else { return nil }
        var steps: [TraceStep] = [], pending: String?, frames = 1, stack: [(name: String, frame: Int)] = [("program", 1)]
        let capital = language == "erlang", dollar = ""
        func name(_ s: String) -> String { dollar + (capital ? s.prefix(1).uppercased() + s.dropFirst() : s) }
        func number(_ n: Int) -> TraceValue { TraceValue(type: "number", text: "\(n)") }
        func list(_ a: [Int]) -> TraceValue { let c = a.map(String.init); return TraceValue(type: "list", text: "[" + c.joined(separator: ", ") + "]", cells: c, count: c.count) }
        func at(_ role: String, _ v: [String: TraceValue], _ event: String = "line", returned: Int? = nil) {
            var x: [String: TraceValue] = [:]; for (k, y) in v { x[name(k)] = y }; let t = stack.last!
            steps.append(TraceStep(index: steps.count, event: event, line: roles[role] ?? 1, depth: stack.count - 1, function: t.name, frame: t.frame, variables: x, output: pending, returned: returned.map(number))); pending = nil
        }
        var printed = ""
        switch key {
        case "count":
            var v: [String: TraceValue] = [:], total = 0; at("limit", v); v["limit"] = number(5); let oneLine = roles["loop"] == roles["body"]
            if roles["total"] != roles["loop"] { at("total", v) }; v["total"] = number(0)
            for n in 1...5 { if !oneLine { at("loop", v) }; v["number"] = number(n); at("body", v); total += n; v["total"] = number(total) }
            if !oneLine { at("loop", v) }; v["number"] = nil; at("print", v); printed = "15\n"; pending = printed; at("print", v, "return")
        case "sort":
            var a = [5, 2, 4, 1], v: [String: TraceValue] = [:]; let base = a.count, first = ["lua", "r", "julia", "fortran"].contains(language) ? 1 : 0; at("list", v); v["numbers"] = list(a)
            for i in 0..<base - 1 { at("outer", v); v["i"] = number(i + first); for j in 0..<base - 1 - i { at("inner", v); v["j"] = number(j + first); at("if", v); if a[j] > a[j + 1] { at("swap", v); a.swapAt(j, j + 1); v["numbers"] = list(a) } }; v["j"] = nil }
            v["i"] = nil; at("print", v); printed = (["scala", "csharp", "php", "lua", "r", "fortran", "ocaml"].contains(language) ? "1 2 4 5" : language == "fsharp" ? "[|1; 2; 4; 5|]" : language == "zig" ? "{ 1, 2, 4, 5 }" : language == "nim" ? "@[1, 2, 4, 5]" : "[1, 2, 4, 5]") + "\n"; pending = printed; at("print", v, "return")
        default:
            let f = source.firstMatch(of: /(?i)factorial\w*/).map { String($0.0) } ?? "factorial"; at("call", [:])
            func call(_ n: Int) -> Int { frames += 1; stack.append((f, frames)); let v = ["n": number(n)]; at("fn", v, "call"); let r: Int; if roles["base"] != roles["fn"] || n <= 1 { at("base", v) }; if n <= 1 { r = 1 } else { at("rec", v); r = n * call(n - 1) }; at(n <= 1 ? "base" : "rec", v, "return", returned: r); stack.removeLast(); return r }
            let r = call(4); at("print", ["answer": number(r)]); printed = "24\n"; pending = printed; at("print", ["answer": number(r)], "return")
        }
        steps.append(TraceStep(index: steps.count, event: "end", line: 0, depth: 0, function: "", frame: 0, variables: [:], output: pending))
        let q = RunRequest(language: language, source: source); var r = RunResult.failure(q, .passed, ""); r.stdout = printed
        return Trace(q, steps: steps, result: r, provenance: .illustration)
    }
}
