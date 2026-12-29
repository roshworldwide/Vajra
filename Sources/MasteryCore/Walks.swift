import Foundation
import SQLite3

/// SQL, one stage at a time. Every table shown is the answer to a real query against the same throwaway database rules as an ordinary run.
enum SQLWalk {
    private struct Statement { var text: String, line: Int }
    static func statements(_ sql: String) -> [(text: String, line: Int)] {
        var out: [(String, Int)] = [], part = "", line = 1, start: Int?
        for c in sql { if start == nil, !c.isWhitespace { start = line }; if start != nil { part.append(c) }; if c == "\n" { line += 1 }
            if c == ";", sqlite3_complete(part) != 0 { push(&out, part, start ?? line); part = ""; start = nil } }
        if let start, !part.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty { push(&out, part, start) }
        return out
    }
    private static func push(_ out: inout [(String, Int)], _ s: String, _ line: Int) {
        var rows = s.split(separator: "\n", omittingEmptySubsequences: false)[...], l = line
        while let f = rows.first, f.trimmingCharacters(in: .whitespaces).isEmpty || f.trimmingCharacters(in: .whitespaces).hasPrefix("--") { rows = rows.dropFirst(); l += 1 }
        if !rows.isEmpty { out.append((rows.joined(separator: "\n"), l)) }
    }
    /// Main clauses of a SELECT with their offsets, ignoring anything inside brackets, quotes or comments.
    static func clauses(_ s: String) -> [(word: String, at: String.Index)] {
        var out: [(String, String.Index)] = [], depth = 0, i = s.startIndex, quote: Character?
        while i < s.endIndex { let c = s[i]
            if let q = quote { if c == q { quote = nil } } else if "'\"".contains(c) { quote = c } else if s[i...].hasPrefix("--") { i = s[i...].firstIndex(of: "\n") ?? s.endIndex; continue } else if c == "(" { depth += 1 } else if c == ")" { depth -= 1 }
            else if depth == 0, c.isLetter, i == s.startIndex || !(s[s.index(before: i)].isLetter || s[s.index(before: i)] == "_") {
                let rest = s[i...]; for w in ["SELECT", "FROM", "WHERE", "GROUP BY", "HAVING", "ORDER BY", "LIMIT", "UNION", "INTERSECT", "EXCEPT", "WINDOW"] where rest.range(of: "^" + w.replacingOccurrences(of: " ", with: "\\s+") + "\\b", options: [.regularExpression, .caseInsensitive]) != nil { out.append((w, i)); break }
            }
            i = s.index(after: i) }
        return out
    }
    static func record(_ q: RunRequest) -> Trace {
        var steps: [TraceStep] = [], done = "", state: [String: TraceValue] = [:], error: (String, Int)?, output = "", pending: String?
        let all = statements(q.source)
        func table(_ g: SQLRunner.Grid, _ kind: String) -> TraceValue { let n = g.rows.count; return TraceValue(type: kind, text: "\(n) row\(n == 1 ? "" : "s")\(g.capped ? " or more" : "")", count: n, rows: [g.columns] + g.rows.prefix(40)) }
        func tables() -> [String: TraceValue] {
            var out: [String: TraceValue] = [:]
            for t in SQLRunner.evaluate("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY rowid", setup: done).grids.first?.rows ?? [] { let n = "\"" + t[0].replacingOccurrences(of: "\"", with: "\"\"") + "\""
                let g = SQLRunner.evaluate("SELECT * FROM \(n)", setup: done).grids.first ?? .init(columns: SQLRunner.evaluate("SELECT name FROM pragma_table_info('\(t[0])')", setup: done).grids.first?.rows.map { $0[0] } ?? [], rows: [], capped: false); out[t[0]] = table(g, "table") }
            return out
        }
        func step(_ line: Int, _ note: String, _ v: [String: TraceValue]) { steps.append(TraceStep(index: steps.count, event: "line", line: line, depth: 0, function: "query", frame: 1, variables: v, output: pending, note: note)); pending = nil }
        for (text, line) in all.prefix(60) {
            let head = text.split(whereSeparator: \.isWhitespace).first?.uppercased() ?? "", c = clauses(text)
            func at(_ i: String.Index) -> Int { line + text[..<i].filter { $0 == "\n" }.count }
            let r = SQLRunner.evaluate(text, setup: done)
            if let e = r.error { error = (e, line + r.line - 1); var v = state; v["rows"] = nil; var s = TraceStep(index: steps.count, event: "exception", line: line + r.line - 1, depth: 0, function: "query", frame: 1, variables: v, output: pending, exception: e); s.note = "SQLite stops here: \(e)."; steps.append(s); break }
            if (head == "SELECT" || head == "WITH"), !c.contains(where: { ["UNION", "INTERSECT", "EXCEPT"].contains($0.word) }), let sel = c.first(where: { $0.word == "SELECT" }) {
                let start = String(text[..<sel.at]); func upTo(_ w: String) -> String.Index { guard let k = c.firstIndex(where: { $0.word == w }) else { return text.endIndex }; return k + 1 < c.count ? c[k + 1].at : text.endIndex }
                func rows(_ sql: String) -> SQLRunner.Grid? { let g = SQLRunner.evaluate(start + sql.trimmingCharacters(in: CharacterSet(charactersIn: "; \n\t")), setup: done); return g.error == nil ? g.grids.first : nil }
                func show(_ w: String, _ sql: String, _ note: (Int) -> String) { guard let i = c.first(where: { $0.word == w })?.at, let g = rows(sql) else { return }; var v = state; v["rows"] = table(g, "rows"); step(at(i), note(g.rows.count), v); before = g.rows.count }
                var before = 0
                if let f = c.first(where: { $0.word == "FROM" }) {
                    let from = String(text[f.at..<upTo("FROM")]), joined = from.uppercased().contains("JOIN")
                    show("FROM", "SELECT * \(from)") { "`FROM` comes first. It gathers \($0) row\($0 == 1 ? "" : "s")\(joined ? ", already matched across the joined tables" : "") to work with." }
                    var so = from; if c.contains(where: { $0.word == "WHERE" }) { so += " " + text[c.first { $0.word == "WHERE" }!.at..<upTo("WHERE")]; let b = before; show("WHERE", "SELECT * \(so)") { "`WHERE` tests each row. \($0) of \(b) stay\($0 == 1 ? "s" : "")." } }
                    if let g = c.first(where: { $0.word == "GROUP BY" }) { let by = text[g.at..<upTo("GROUP BY")], keys = by.replacing(/(?i)^GROUP\s+BY\s+/, with: "").trimmingCharacters(in: CharacterSet(charactersIn: "; \n")); show("GROUP BY", "SELECT \(keys), COUNT(*) AS \"rows inside\" \(so) \(by)") { "`GROUP BY` puts equal keys together. \($0) group\($0 == 1 ? "" : "s") now." }
                        if let h = c.first(where: { $0.word == "HAVING" }) { let b = before; show("HAVING", "SELECT \(keys), COUNT(*) AS \"rows inside\" \(so) \(by) \(text[h.at..<upTo("HAVING")])") { "`HAVING` tests whole groups. \($0) of \(b) stay." } } }
                }
                let stop = c.first { ["ORDER BY", "LIMIT"].contains($0.word) }?.at ?? text.endIndex
                show("SELECT", String(text[sel.at..<stop])) { "`SELECT` builds only the columns you asked for. That leaves \($0)." }
                if c.contains(where: { $0.word == "ORDER BY" }) { show("ORDER BY", String(text[sel.at..<upTo("ORDER BY")])) { _ in "`ORDER BY` puts the answer in order. Without it, no order is promised." } }
                if c.contains(where: { $0.word == "LIMIT" }) { show("LIMIT", String(text[sel.at...])) { "`LIMIT` keeps \($0) row\($0 == 1 ? "" : "s") and drops the rest." } }
            } else {
                done += text + (text.hasSuffix(";") ? "\n" : ";\n"); let now = tables(); let changed = now.filter { state[$0.key] != $0.value }.map(\.key).sorted(), gone = state.keys.filter { now[$0] == nil }.sorted(); state = now
                let n = changed.first.flatMap { now[$0]?.count } ?? 0
                step(line, head == "CREATE" ? (changed.first.map { "A new table, `\($0)`. It has columns and no rows yet." } ?? "The database now has one more object.") : !gone.isEmpty ? "`\(gone[0])` is gone." : changed.isEmpty ? "This runs, and no table changes." : "`\(changed[0])` now holds \(n) row\(n == 1 ? "" : "s").", state)
            }
            if !r.grids.isEmpty { let g = r.grids[0], t = ([g.columns] + g.rows).map { $0.joined(separator: "  ") }.joined(separator: "\n") + "\n"; output += t; pending = (pending ?? "") + t }
        }
        if error == nil, let l = steps.last { steps.append(TraceStep(index: steps.count, event: "return", line: l.line, depth: 0, function: "query", frame: 1, variables: l.variables, output: pending, note: "Every statement has run.")); pending = nil }
        steps.append(TraceStep(index: steps.count, event: "end", line: 0, depth: 0, function: "", frame: 0, variables: [:], output: pending))
        var r = RunResult.failure(q, error == nil ? .passed : .runtimeError, ""); r.stdout = output; r.toolchain = "SQLite " + String(cString: sqlite3_libversion())
        if let (m, l) = error { r.stderr = "line \(l): \(m)\n"; r.diagnostics = [Diagnostic(file: q.fileName, line: l, column: 1, severity: .error, message: m)] }
        return Trace(q, steps: steps, result: r)
    }
}

/// Files that describe something instead of doing something. The walk opens each part, goes inside, and comes back out.
enum StructureWalk {
    private struct Builder {
        var steps: [TraceStep] = [], stack: [(name: String, frame: Int, vars: [String: TraceValue])] = [("file", 1, [:])], frames = 1
        mutating func emit(_ e: String, _ line: Int, _ note: String) { guard steps.count < 3000 else { return }; let t = stack.last!; steps.append(TraceStep(index: steps.count, event: e, line: line, depth: stack.count - 1, function: t.name, frame: t.frame, variables: t.vars, note: note)) }
        mutating func open(_ name: String, _ line: Int, _ vars: [String: TraceValue] = [:], _ note: String) { frames += 1; stack.append((name, frames, vars)); emit("call", line, note) }
        mutating func set(_ k: String, _ v: String, _ line: Int, _ note: String) { stack[stack.count - 1].vars[k] = Self.value(v); emit("line", line, note) }
        mutating func close(_ line: Int, _ note: String) { guard stack.count > 1 else { return }; emit("return", line, note); stack.removeLast() }
        static func value(_ v: String) -> TraceValue { TraceEngine.value(Double(v) != nil ? "number" : v == "true" || v == "false" ? "yes or no" : "text", String(v.prefix(400)), 0) }
    }
    static func record(_ q: RunRequest) -> Trace {
        var b = Builder(), problem: (String, Int)?
        switch q.language { case "html": html(q.source, &b); case "json": problem = json(q.source, &b); case "css": css(q.source, &b); case "yaml": yaml(q.source, &b); case "toml": toml(q.source, &b); case "markdown": markdown(q.source, &b); default: plain(q.source, &b) }
        let last = max(1, q.source.split(separator: "\n", omittingEmptySubsequences: false).count - (q.source.hasSuffix("\n") ? 1 : 0))
        if problem == nil { while b.stack.count > 1 { let n = b.stack.last!.name; b.close(last, "The file ends, so `\(n)` ends too.") }; if !b.steps.isEmpty { b.emit("return", last, "That is the whole file.") } }
        else if let (m, l) = problem { b.emit("exception", l, m); b.steps[b.steps.count - 1].exception = m }
        b.steps.append(TraceStep(index: b.steps.count, event: "end", line: 0, depth: 0, function: "", frame: 0, variables: [:]))
        var r = RunResult.failure(q, problem == nil ? .passed : .runtimeError, ""); if let (m, l) = problem { r.stderr = "line \(l): \(m)\n"; r.diagnostics = [Diagnostic(file: q.fileName, line: l, column: 1, severity: .error, message: m)] }
        return Trace(q, steps: b.steps, result: r, provenance: .structure)
    }
    private static func lines(_ s: String) -> [(Int, Substring)] { s.split(separator: "\n", omittingEmptySubsequences: false).enumerated().map { ($0.offset + 1, $0.element) } }
    private static func short(_ s: some StringProtocol) -> String { let t = s.trimmingCharacters(in: .whitespacesAndNewlines).replacing(/\s+/, with: " "); return t.count > 60 ? t.prefix(59) + "…" : t }

    private static func html(_ s: String, _ b: inout Builder) {
        let empty: Set<String> = ["area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"]; var i = s.startIndex, line = 1
        func move(_ to: String.Index) { line += s[i..<to].filter { $0 == "\n" }.count; i = to }
        while i < s.endIndex {
            if s[i...].hasPrefix("<!--") { let e = s[i...].range(of: "-->")?.upperBound ?? s.endIndex; b.emit("line", line, "A comment. The browser skips it."); move(e); continue }
            if s[i] == "<", let e = s[i...].firstIndex(of: ">") {
                let raw = s[s.index(after: i)..<e], here = line; move(s.index(after: e))
                if raw.hasPrefix("!") { b.emit("line", here, "This tells the browser to read the page by the modern rules."); continue }
                if raw.hasPrefix("/") { let n = raw.dropFirst().trimmingCharacters(in: .whitespaces).lowercased(); if b.stack.dropFirst().contains(where: { $0.name == n }) { while b.stack.last!.name != n { let m = b.stack.last!.name; b.close(here, "`<\(m)>` was never closed, so the browser closes it here.") }; b.close(here, "`</\(n)>` closes the box. Back to `\(b.stack[b.stack.count - 2].name)`.") } else { b.emit("line", here, "`</\(n)>` closes something that is not open. The browser ignores it.") }; continue }
                let n = String(raw.prefix { !$0.isWhitespace && $0 != "/" }).lowercased(); var v: [String: TraceValue] = [:]
                for m in raw.dropFirst(n.count).matches(of: /([\w:-]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'>\/]+)))?/) { v[String(m.1)] = Builder.value(String(m.2 ?? m.3 ?? m.4 ?? "true")) }
                let with = v.isEmpty ? "" : " It carries " + v.keys.sorted().map { "`\($0)`" }.joined(separator: ", ") + "."
                b.open(n, here, v, "Open `<\(n)>` inside `\(b.stack.last!.name)`.\(with)")
                if empty.contains(n) || raw.hasSuffix("/") { b.close(here, "`<\(n)>` holds nothing, so it closes itself.") }
                else if n == "style" || n == "script" { let e = s[i...].range(of: "</\(n)", options: .caseInsensitive)?.lowerBound ?? s.endIndex; if !short(s[i..<e]).isEmpty { let l = line; b.set("text", short(s[i..<e]), l, n == "style" ? "Rules for how the page looks." : "A program that belongs to the page.") }; move(e) }
                continue
            }
            let e = s[s.index(after: i)...].firstIndex(of: "<") ?? s.endIndex, t = short(s[i..<e]); let skip = s[i..<e].prefix { $0.isWhitespace }.filter { $0 == "\n" }.count
            if !t.isEmpty { b.set("text", t, line + skip, "The words “\(t)” go inside `\(b.stack.last!.name)`.") }; move(e)
        }
    }
    private static func json(_ s: String, _ b: inout Builder) -> (String, Int)? {
        let c = Array(s); var i = 0, line = 1, bad: (String, Int)?
        func space() { while i < c.count, c[i].isWhitespace { if c[i] == "\n" { line += 1 }; i += 1 } }
        func string() -> String? { guard i < c.count, c[i] == "\"" else { return nil }; var o = ""; i += 1; while i < c.count, c[i] != "\"" { if c[i] == "\n" { return nil }; if c[i] == "\\" { o.append(c[i]); i += 1 }; if i < c.count { o.append(c[i]); i += 1 } }; guard i < c.count else { return nil }; i += 1; return o }
        func value(_ key: String) -> Bool {
            space(); let l = line; guard i < c.count else { bad = ("The file ends where a value should be.", line); return false }
            if c[i] == "{" || c[i] == "[" { let object = c[i] == "{", end: Character = object ? "}" : "]"; i += 1; b.open(key, l, [:], object ? "`\(key)` is an object: names, each with a value." : "`\(key)` is a list: values in order."); var n = 0; space()
                if i < c.count, c[i] == end { i += 1; b.close(line, "It is empty."); return true }
                while true { space(); var k = "\(n)"; if object { guard let t = string() else { bad = (i < c.count && c[i] == end ? "A comma promises one more value, and none comes." : "A name in double quotes belongs here.", line); return false }; k = t; space(); guard i < c.count, c[i] == ":" else { bad = ("A colon belongs after `\(k)`.", line); return false }; i += 1 }
                    guard value(k) else { return false }; n += 1; space(); guard i < c.count else { bad = ("The file ends before `\(key)` is closed.", line); return false }
                    if c[i] == "," { i += 1; continue }; if c[i] == end { i += 1; b.close(line, "`\(key)` closes with \(n) \(n == 1 ? "value" : "values") inside."); return true }; bad = ("A comma or `\(end)` belongs here.", line); return false } }
            if c[i] == "\"" { guard let t = string() else { bad = ("This text never closes its quote.", l); return false }; b.set(key, "\"\(t)\"", l, "`\(key)` holds the text “\(short(t))”."); return true }
            var w = ""; while i < c.count, !c[i].isWhitespace, !",]}".contains(c[i]) { w.append(c[i]); i += 1 }
            guard ["true", "false", "null"].contains(w) || w.wholeMatch(of: /-?(0|[1-9]\d*)(\.\d+)?([eE][+-]?\d+)?/) != nil else { bad = (w.isEmpty ? "A value belongs here." : "`\(w)` is not a JSON value.", l); return false }
            b.set(key, w, l, w == "null" ? "`\(key)` is null: known to be empty." : "`\(key)` is \(w)."); return true
        }
        guard value("document") else { return bad }; space(); return i < c.count ? ("There is extra text after the document ends.", line) : nil
    }
    private static func css(_ s: String, _ b: inout Builder) {
        var part = "", start: Int?, line = 1, comment = false; let c = Array(s); var i = 0
        while i < c.count { let x = c[i]; defer { if x == "\n" { line += 1 }; i += 1 }
            if comment { if x == "*", i + 1 < c.count, c[i + 1] == "/" { comment = false; i += 1 }; continue }; if x == "/", i + 1 < c.count, c[i + 1] == "*" { comment = true; i += 1; continue }
            func set() { let p = part.split(separator: ":", maxSplits: 1).map { short($0) }; if p.count == 2 { b.set(p[0], p[1], start ?? line, "`\(p[0])` becomes \(p[1]) for everything `\(b.stack.last!.name)` picks.") } else if !short(part).isEmpty { b.emit("line", start ?? line, "`\(short(part))` is an instruction for the whole file.") }; part = ""; start = nil }
            if x == "{" { let n = short(part); b.open(n, start ?? line, [:], n.hasPrefix("@") ? "`\(n)` is a condition. The rules inside count only when it holds." : "`\(n)` picks which parts of the page these lines change."); part = ""; start = nil } else if x == "}" { if !short(part).isEmpty { set() }; b.close(line, "The rule ends."); part = ""; start = nil } else if x == ";" { set() } else { if start == nil, !x.isWhitespace { start = line }; if start != nil { part.append(x) } } }
    }
    private static func yaml(_ s: String, _ b: inout Builder) {
        var indents = [-1], counts: [Int: Int] = [:]
        for (l, raw) in lines(s) { let t = raw.trimmingCharacters(in: .whitespaces); if t.isEmpty { continue }; if t.hasPrefix("#") { b.emit("line", l, "A comment, for people only."); continue }; if t == "---" { b.emit("line", l, "A new document starts."); continue }
            var n = raw.prefix { $0 == " " }.count, rest = t; while n <= indents.last! { indents.removeLast(); b.close(l, "The indent goes back, so `\(b.stack.last!.name)` ends.") }
            if rest.hasPrefix("- ") || rest == "-" { let f = b.stack.last!.frame, k = counts[f, default: 0]; counts[f] = k + 1; rest = String(rest.dropFirst(1)).trimmingCharacters(in: .whitespaces); if rest.contains(": ") || rest.hasSuffix(":") || rest.isEmpty { b.open("item \(k)", l, [:], "A dash starts item \(k) of `\(b.stack.last!.name)`."); indents.append(n); n += 2 } else { b.set("\(k)", rest, l, "Item \(k) of `\(b.stack.last!.name)` is \(short(rest))."); continue } }
            guard let c = rest.firstRange(of: /:(\s|$)/) else { if !rest.isEmpty { b.set("text", rest, l, "More text for `\(b.stack.last!.name)`.") }; continue }
            let k = rest[..<c.lowerBound].trimmingCharacters(in: CharacterSet(charactersIn: " \"'")), v = rest[c.upperBound...].trimmingCharacters(in: .whitespaces)
            if v.isEmpty { b.open(k, l, [:], "`\(k)` opens. Everything indented under it belongs to it."); indents.append(n) } else { b.set(k, v, l, "`\(k)` is \(short(v)).") } }
    }
    private static func toml(_ s: String, _ b: inout Builder) {
        for (l, raw) in lines(s) { let t = raw.trimmingCharacters(in: .whitespaces); if t.isEmpty { continue }; if t.hasPrefix("#") { b.emit("line", l, "A comment, for people only."); continue }
            if t.hasPrefix("[") , !t.contains("=") { while b.stack.count > 1 { b.close(l, "A new heading ends `\(b.stack.last!.name)`.") }; let n = t.trimmingCharacters(in: CharacterSet(charactersIn: "[] ")); b.open(n, l, [:], t.hasPrefix("[[") ? "One more entry in the list `\(n)`." : "The table `\(n)` starts. The lines below belong to it."); continue }
            let p = t.split(separator: "=", maxSplits: 1).map { $0.trimmingCharacters(in: .whitespaces) }; if p.count == 2 { b.set(p[0], p[1], l, "`\(p[0])` is \(short(p[1])).") } else { b.emit("line", l, "This continues the value above.") } }
    }
    private static func markdown(_ s: String, _ b: inout Builder) {
        var levels = [0], code = false
        for (l, raw) in lines(s) { let t = raw.trimmingCharacters(in: .whitespaces); if t.hasPrefix("```") { code.toggle(); if code { b.open("code", l, [:], "A code block. Everything is kept exactly as typed.") } else { b.close(l, "The code block ends.") }; continue }; if code || t.isEmpty { continue }
            let h = t.prefix { $0 == "#" }.count
            if h > 0, h < 7, t.dropFirst(h).first == " " { while levels.last! >= h { levels.removeLast(); b.close(l, "A heading of the same size or bigger ends `\(b.stack.last!.name)`.") }; let n = short(t.dropFirst(h)); b.open(n, l, ["level": Builder.value("\(h)")], "“\(n)” is a level \(h) heading. What follows sits under it."); levels.append(h) }
            else if t.hasPrefix("- ") || t.hasPrefix("* ") || t.firstMatch(of: /^\d+\.[ ]/) != nil { b.set("item", short(t.drop { !$0.isWhitespace }), l, "One entry in a list.") }
            else if t.hasPrefix(">") { b.set("quote", short(t.dropFirst()), l, "A quotation, set apart from the text.") } else { b.set("text", short(t), l, "A line of ordinary text.") } }
    }
    private static func plain(_ s: String, _ b: inout Builder) {
        var words = 0, letters = 0
        for (l, raw) in lines(s) where l > 0 { let n = raw.split(whereSeparator: \.isWhitespace).count; if raw.isEmpty { continue }; words += n; letters += raw.count; b.stack[0].vars["words so far"] = Builder.value("\(words)"); b.stack[0].vars["letters so far"] = Builder.value("\(letters)"); b.set("line", "\"\(short(raw))\"", l, "Line \(l) has \(n) word\(n == 1 ? "" : "s") and \(raw.count) letters and marks.") }
    }
}
