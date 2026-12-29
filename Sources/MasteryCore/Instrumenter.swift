import Foundation

/// Places recording probes in a private copy of a compiled program, without adding or moving a line.
/// It reads tokens, not full grammar. Whatever it misjudges, the compiler rejects, and `repair` takes that probe back out.
struct Instrumenter {
    enum Language: String { case c, cpp, objc, rust, swift, go }
    enum Kind { case plain, array, grid, record, recordPointer, object }
    struct Variable { var name: String, kind = Kind.plain }
    struct Probe { var line: Int, names: [String], states: [String: String] = [:], loop: [String] = [], at = 0, call = 0 }
    struct Token { enum Kind { case word, number, string, symbol }; var kind: Kind, start: Int, end: Int, line: Int, endLine: Int, text: String }
    private struct Insert { var at: Int, text: String, probe: Int, marks: [(Range<Int>, String)] }

    let language: Language
    private let source: [UInt8]
    private let toks: [Token]
    private let mate: [Int]
    private var inserts: [Insert] = []
    private(set) var probes: [Probe] = [Probe(line: 0, names: [])]
    /// Learned from compiler errors: names a probe must leave alone, and returns that cannot be wrapped.
    private var dropped: [String: String] = [:]
    private var spans: [(range: Range<Int>, insert: Int)] = []
    private var records: Set<String> = [], globals: [Variable] = [], started = false, plainReturns = false
    private(set) var output = ""
    var lineCount: Int { source.reduce(1) { $0 + ($1 == 10 ? 1 : 0) } }

    init(_ text: String, language: Language) {
        self.language = language; source = Array(text.utf8); toks = Self.scan(source, language)
        var m = Array(repeating: -1, count: toks.count), open: [Int] = []
        for (i, t) in toks.enumerated() where t.kind == .symbol {
            if ["(", "[", "{"].contains(t.text) { open.append(i) } else if [")", "]", "}"].contains(t.text), let o = open.popLast() { m[o] = i; m[i] = o }
        }
        mate = m; rebuild()
    }

    // MARK: Reading

    static func scan(_ s: [UInt8], _ lang: Language) -> [Token] {
        var out: [Token] = [], i = 0, line = 1; let n = s.count
        let cLike = lang == .c || lang == .cpp || lang == .objc
        func at(_ k: Int) -> UInt8 { k < n ? s[k] : 0 }
        func word(_ c: UInt8) -> Bool { c == 95 || (c >= 48 && c <= 57) || (c >= 65 && c <= 90) || (c >= 97 && c <= 122) || c >= 128 || c == 36 }
        func digit(_ c: UInt8) -> Bool { c >= 48 && c <= 57 }
        let ch = { (c: Character) -> UInt8 in c.asciiValue! }
        /// Returns the end of a quoted string that starts at `k`, following Swift's `\( … )`.
        func quoted(_ k: Int, _ q: UInt8, triple: Bool, hashes: Int = 0) -> Int {
            var k = k + (triple ? 3 : 1)
            while k < n {
                if s[k] == 92 && hashes == 0 {
                    if lang == .swift, at(k + 1) == 40 { var d = 0; k += 1; while k < n { if s[k] == 40 { d += 1 } else if s[k] == 41 { d -= 1; if d == 0 { break } } else if s[k] == 34 { k = quoted(k, 34, triple: false) - 1 }; k += 1 }; k += 1; continue }
                    k += 2; continue
                }
                if s[k] == q, !triple || (at(k + 1) == q && at(k + 2) == q) {
                    let e = k + (triple ? 3 : 1); if hashes == 0 { return e }; if (0..<hashes).allSatisfy({ at(e + $0) == 35 }) { return e + hashes }
                }
                if s[k] == 10 && !triple && lang != .rust && hashes == 0 { return k }
                k += 1
            }
            return n
        }
        while i < n {
            let c = s[i], start = i, first = line
            if c == 10 { line += 1; i += 1; continue }
            if c == 32 || c == 9 || c == 13 { i += 1; continue }
            if c == 47 && at(i + 1) == 47 { while i < n && s[i] != 10 { i += 1 }; continue }
            if c == 47 && at(i + 1) == 42 { var d = 1; i += 2; while i < n && d > 0 { if s[i] == 42 && at(i + 1) == 47 { d -= 1; i += 2 } else if !cLike && lang != .go && s[i] == 47 && at(i + 1) == 42 { d += 1; i += 2 } else { if s[i] == 10 { line += 1 }; i += 1 } }; continue }
            if c == 35 && (cLike || (lang == .swift && (at(i + 1) == ch("i") || at(i + 1) == ch("e")))) { while i < n && s[i] != 10 { if s[i] == 92 && at(i + 1) == 10 { line += 1; i += 1 }; i += 1 }; continue }
            var kind = Token.Kind.symbol
            if lang == .cpp, c == ch("R"), at(i + 1) == 34 {
                var k = i + 2; while k < n && s[k] != 40 { k += 1 }; let tag = [41] + s[min(i + 2, n)..<min(k, n)] + [34]
                while k < n && !s[k...].starts(with: tag) { k += 1 }; i = min(n, k + tag.count); kind = .string
            } else if lang == .rust, c == ch("r") || (c == ch("b") && at(i + 1) == ch("r")), let h = { () -> Int? in var k = i + (c == ch("b") ? 2 : 1), h = 0; while at(k) == 35 { h += 1; k += 1 }; return at(k) == 34 ? h : nil }() {
                var k = i; while s[k] != 34 { k += 1 }; k += 1; while k < n && !(s[k] == 34 && (0..<h).allSatisfy { at(k + 1 + $0) == 35 }) { k += 1 }; i = min(n, k + 1 + h); kind = .string
            } else if lang == .swift, c == 35, at(i + 1) == 34 || at(i + 1) == 35 { var h = 0; while at(i + h) == 35 { h += 1 }; i = quoted(i + h, 34, triple: at(i + h + 1) == 34 && at(i + h + 2) == 34, hashes: h); kind = .string
            } else if c == 34 { i = quoted(i, 34, triple: lang == .swift && at(i + 1) == 34 && at(i + 2) == 34); kind = .string
            } else if c == 96 && lang == .go { i += 1; while i < n && s[i] != 96 { i += 1 }; i += 1; kind = .string
            } else if c == 39 && lang == .rust && at(i + 1) != 92 && { () -> Bool in var k = i + 2; while k < n && s[k] & 0xC0 == 0x80 { k += 1 }; return at(k) != 39 }() { i += 1; while i < n && word(s[i]) { i += 1 }; kind = .word
            } else if c == 39 { i = quoted(i, 39, triple: false); kind = .string
            } else if digit(c) { while i < n && (word(s[i]) || (s[i] == 46 && digit(at(i + 1))) || (s[i] == 39 && lang == .cpp && word(at(i + 1))) || ((s[i] == 43 || s[i] == 45) && (s[i - 1] | 32) == ch("e") && !(at(start + 1) | 32 == ch("x")))) { i += 1 }; kind = .number
            } else if word(c) { while i < n && word(s[i]) { i += 1 }; kind = .word
            } else {
                let three = i + 3 <= n ? String(decoding: s[i..<i + 3], as: UTF8.self) : "", two = i + 2 <= n ? String(decoding: s[i..<i + 2], as: UTF8.self) : ""
                if ["..=", "...", "..<", "<<=", "&&="].contains(three) { i += 3 }
                else if ["::", "->", "=>", ":=", "..", "++", "--", "<=", ">=", "==", "!=", "&&", "||", "<<", "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=", "<-", "??", "?."].contains(two) { i += 2 } else { i += 1 }
            }
            i = min(i, n); let raw = s[start..<i]; line += raw.reduce(0) { $0 + ($1 == 10 ? 1 : 0) }
            out.append(Token(kind: kind, start: start, end: i, line: first, endLine: line, text: String(decoding: raw, as: UTF8.self)))
        }
        return out
    }

    private func text(_ i: Int) -> String { toks.indices.contains(i) && toks[i].kind != .string ? toks[i].text : "" }
    private func isWord(_ i: Int) -> Bool { toks.indices.contains(i) && toks[i].kind == .word }
    /// The token after `i`, stepping over a whole bracketed group.
    private func after(_ i: Int) -> Int { ["(", "[", "{"].contains(text(i)) && mate[i] > i ? mate[i] + 1 : i + 1 }
    private func find(_ t: Set<String>, _ i: Int, _ end: Int) -> Int? { var k = i; while k < end { if t.contains(text(k)) { return k }; k = after(k) }; return nil }
    /// `<…>` read as type arguments, or nil when it is a comparison.
    private func angle(_ i: Int, _ end: Int) -> Int? {
        guard text(i) == "<" else { return nil }; var d = 0, k = i
        while k < end { let t = text(k); if t == "<" { d += 1 } else if t == ">" { d -= 1; if d == 0 { return k + 1 } } else if [";", "{", "&&", "||", "=="].contains(t) || t == ")" { return nil }; k = t == "{" ? k + 1 : after(k) }
        return nil
    }
    private func pieces(_ i: Int, _ end: Int) -> [Range<Int>] {
        var out: [Range<Int>] = [], from = i, k = i
        while k < end { if text(k) == ",", k > from || k == from { out.append(from..<k); from = k + 1; k += 1; continue }; k = angle(k, end) ?? after(k) }
        if from < end { out.append(from..<end) }; return out
    }
    /// The `{` that opens a statement's body. A literal such as `[]int{1, 2}` in the header is stepped over.
    private func body(_ i: Int, _ end: Int) -> Int? {
        var k = i
        while k < end { if text(k) == "{" { let m = mate[k]; guard m > k else { return nil }; if m + 1 < end, toks[m + 1].line == toks[m].line, ["{", ".", ")", ",", ";"].contains(text(m + 1)), language != .rust || text(m + 1) == "{" { k = m + 1; continue }; return k }; k = after(k) }
        return nil
    }

    // MARK: Writing

    private mutating func put(_ at: Int, _ text: String, probe: Int = 0, marks: [(Range<Int>, String)] = []) { inserts.append(Insert(at: at, text: text, probe: probe, marks: marks)) }
    private mutating func probe(_ line: Int, _ scope: [Variable]) -> (id: Int, vars: [Variable]) {
        let id = probes.count; var seen: Set<String> = [], v: [Variable] = [], states: [String: String] = [:]
        for x in scope.reversed() where v.count < 24 && seen.insert(x.name).inserted { if let why = dropped["\(id):\(x.name)"] { if !why.isEmpty { states[x.name] = why } } else { v.append(x) } }
        v.reverse(); probes.append(Probe(line: line, names: v.map(\.name), states: states, at: spot, call: calls)); return (id, v)
    }
    /// Writes one probe's text and remembers where every name sits inside it.
    private mutating func write(_ at: Int, _ id: Int, _ head: String, _ v: [Variable], _ each: (Variable) -> (String, String, String), _ tail: String, separator: String = ",") {
        var s = head, marks: [(Range<Int>, String)] = []
        for (k, x) in v.enumerated() { if k > 0 { s += separator }; let (a, b, c) = each(x); let from = s.utf8.count; s += a + b + c; marks.append((from..<s.utf8.count, x.name)) }
        put(at, s + tail, probe: id, marks: marks)
    }
    private static func c(_ v: Variable) -> (String, String, String) {
        let m = switch v.kind { case .plain: "CM_V"; case .array: "CM_A"; case .grid: "CM_G"; case .record: "CM_S"; case .recordPointer: "CM_P"; case .object: "CM_O" }
        return ("\(m)(\"\(v.name)\",", v.name, "),")
    }
    private static func swiftName(_ n: String) -> String { n }
    private enum Place { case statement, condition }
    private mutating func line(_ at: Int, _ line: Int, _ scope: [Variable], _ place: Place = .statement, loop: [Variable] = []) {
        spot = at; let (id, v) = probe(line, scope), end = place == .statement ? "; " : ""; probes[id].loop = loop.map(\.name)
        switch language {
        case .cpp: write(at, id, "cm_::L(\(id),\(line)" + (v.isEmpty ? "" : ","), v, { ("\"\($0.name)\",", $0.name, "") }, ")" + (place == .statement ? "; " : ", "))
        case .c, .objc: write(at, id, "(cm_b(),", v, Self.c, "cm_send(\"line\",\(id),\(line),\"\"))" + (place == .statement ? "; " : ", "), separator: "")
        case .rust: write(at, id, "crate::cm_::line(\(id),\(line),crate::cm_v!{", v, { ("\"\($0.name)\",&", $0.name, ";") }, "}); " , separator: "")
        case .swift: write(at, id, place == .statement ? "cm_.L(\(id),\(line),[" : "cm_.B(\(id),\(line),[", v, { ("(\"\($0.name)\",", $0.name, " as Any)") }, "])" + (place == .statement ? "; " : ", "))
        case .go: write(at, id, "cmL(\(id),\(line)" + (v.isEmpty ? "" : ","), v, { ("\"\($0.name)\",", $0.name, "") }, ")" + (place == .statement ? end : " && "))
        }
    }
    private mutating func enter(_ at: Int, _ name: String, _ line: Int, _ params: [Variable]) {
        spot = at; calls += 1; let (id, v) = probe(line, params), n = name.replacingOccurrences(of: "\"", with: "")
        switch language {
        case .cpp: write(at, id, " cm_::F cm_f_(\"\(n)\",\(id),\(line)" + (v.isEmpty ? "" : ","), v, { ("\"\($0.name)\",", $0.name, "") }, "); ")
        case .c, .objc: write(at, id, " cm_b(); ", v, { let x = Self.c($0); return (x.0, x.1, "); ") }, "CM_F(cm_enter(\"\(n)\",\(id),\(line))); ", separator: "")
        case .rust: write(at, id, " let _cm = crate::cm_::enter(\"\(n)\",\(id),\(line),crate::cm_v!{", v, { ("\"\($0.name)\",&", $0.name, ";") }, "}); ", separator: "")
        case .swift: write(at, id, " cm_.enter(\"\(n)\",\(id),\(line),[", v, { ("(\"\($0.name)\",", $0.name, " as Any)") }, "]); defer { cm_.leave() }; ")
        case .go: write(at, id, " defer cmEnter(\"\(n)\",\(id),\(line)" + (v.isEmpty ? "" : ","), v, { ("\"\($0.name)\",", $0.name, "") }, ")(); ")
        }
    }
    /// Wraps a returned expression, so the value itself is recorded.
    private mutating func returned(_ i: Int, _ end: Int, _ line: Int, type: String? = nil) {
        guard i < end else { return }
        let id = probes.count; probes.append(Probe(line: line, names: [])); if plainReturns || dropped["\(id):"] != nil { return }
        let head = switch language { case .cpp: "cm_::R(\(line),"; case .c, .objc: "CM_R(\(line),"; case .rust: "crate::cm_r!(\(line),"; case .swift: "cm_.R(\(line),"; case .go: type.map { "cmR[\($0)](\(line)," } ?? "cmR(\(line)," }
        put(toks[i].start, head, probe: id, marks: [(0..<head.utf8.count, "")]); put(toks[end - 1].end, ")", probe: id, marks: [(0..<1, "")])
    }

    private mutating func rebuild() {
        inserts = []; probes = [Probe(line: 0, names: [])]; globals = []; records = []; started = false
        switch language {
        case .c, .cpp, .objc: findRecords(); cTop(0, toks.count, inType: false)
        case .rust: rustItems(0, toks.count)
        case .swift: var s: [Variable] = []; swiftBlock(0, toks.count, &s, top: true)
        case .go: goTop()
        }
        var out: [UInt8] = [], k = 0; spans = []
        for (n, x) in inserts.enumerated().sorted(by: { ($0.element.at, $0.offset) < ($1.element.at, $1.offset) }) {
            out += source[k..<x.at]; k = x.at; let from = out.count; out += Array(x.text.utf8); spans.append((from..<out.count, n))
        }
        out += source[k...]; output = String(decoding: out, as: UTF8.self)
    }

    /// Learns from `line:column` errors that fall inside probes. False means none did, so the fault is in the program itself.
    mutating func repair(_ errors: [(line: Int, column: Int, message: String)]) -> Bool {
        var starts = [0]; let bytes = Array(output.utf8); for (i, b) in bytes.enumerated() where b == 10 { starts.append(i + 1) }
        var learned = false
        for e in errors where starts.indices.contains(e.line - 1) {
            var at = starts[e.line - 1]
            if language == .rust { let row = String(decoding: bytes[at..<(starts.indices.contains(e.line) ? starts[e.line] : bytes.count)], as: UTF8.self); at += row.prefix(e.column - 1).utf8.count } else { at += e.column - 1 }
            guard let s = spans.first(where: { $0.range.contains(at) }) ?? spans.last(where: { $0.range.upperBound == at }) else { continue }
            let x = inserts[s.insert], rel = at - s.range.lowerBound
            let named = x.marks.first { $0.0.contains(rel) }?.1 ?? x.marks.first { m in !m.1.isEmpty && e.message.contains("`\(m.1)`") || e.message.contains("'\(m.1)'") }?.1
            let why = e.message.contains("moved") ? "moved" : e.message.contains("borrow") && !e.message.contains("moved") && e.message.contains("cannot") ? "borrowed" : e.message.contains("initialized") ? "not set yet" : ""
            // The compiler names one place per move. The value stays away until the name is given a new one.
            if let named, why == "moved", probes.indices.contains(x.probe) { let p = probes[x.probe], back = toks.indices.first { toks[$0].start > p.at && text($0) == named && text($0 + 1) == "=" }.map { toks[$0].start } ?? .max
                for (i, q) in probes.enumerated() where q.call == p.call && q.at > p.at && q.at <= back && q.names.contains(named) { dropped["\(i):\(named)"] = why } }
            if let named { learned = dropped.updateValue(why, forKey: "\(x.probe):\(named)") == nil || learned }
            else { for m in x.marks { learned = dropped.updateValue("", forKey: "\(x.probe):\(m.1)") == nil || learned } }
        }
        if learned { rebuild() }; return learned
    }
    /// The last resort: keep the lines and give up the values that would not compile.
    mutating func linesOnly() { plainReturns = true; for (i, p) in probes.enumerated() { for n in p.names { dropped["\(i):\(n)"] = "" } }; rebuild() }

    // MARK: C, C++ and Objective-C

    private static let cStop: Set<String> = ["return", "delete", "new", "throw", "using", "typedef", "goto", "break", "continue", "else", "case", "default", "operator", "if", "for", "while", "do", "switch", "try", "catch", "co_return", "co_await", "co_yield", "sizeof", "static_assert", "public", "private", "protected", "this", "namespace"]
    private static let cBuiltin: Set<String> = ["unsigned", "signed", "long", "short", "int", "char", "double", "float", "bool", "void", "auto", "_Bool"]
    private static let cQualifier: Set<String> = ["const", "static", "constexpr", "inline", "register", "volatile", "extern", "thread_local", "mutable", "typename", "__block", "__weak", "__strong"]

    private mutating func findRecords() {
        for i in toks.indices where text(i) == "struct" || text(i) == "union" {
            if isWord(i + 1) { records.insert(text(i + 1)) }
            if i > 0, text(i - 1) == "typedef" { let b = text(i + 1) == "{" ? i + 1 : i + 2; let k = text(b) == "{" ? mate[b] + 1 : b; if k > 0, isWord(k) { records.insert(text(k)) } }
        }
    }
    /// Names declared by a statement, or nil when it is not a declaration.
    private func cDeclared(_ i: Int, _ end: Int) -> [Variable]? {
        var j = i, type = "", structured = false
        while Self.cQualifier.contains(text(j)) { j += 1 }
        guard isWord(j), !Self.cStop.contains(text(j)) else { return nil }
        if ["struct", "class", "enum", "union"].contains(text(j)) { structured = text(j) == "struct" || text(j) == "union"; type = text(j + 1); j += 2 }
        else if Self.cBuiltin.contains(text(j)) { while Self.cBuiltin.contains(text(j)) || text(j) == "const" { type = text(j); j += 1 } }
        else { type = text(j); j += 1; while true { if let a = angle(j, end) { j = a } else if text(j) == "::", isWord(j + 1) { type = text(j + 1); j += 2 } else { break } } }
        structured = structured || records.contains(type)
        var out: [Variable] = [], first = true
        while j < end {
            var stars = 0; while ["*", "&", "&&", "const", "__strong", "__weak"].contains(text(j)) { if text(j) == "*" { stars += 1 }; j += 1 }
            if text(j) == "[", first, language == .cpp { for k in j + 1..<mate[j] where isWord(k) { out.append(Variable(name: text(k))) }; return out }
            guard isWord(j), !Self.cStop.contains(text(j)), j + 1 >= end || ["=", ";", ",", "[", "{", "(", ":", "in"].contains(text(j + 1)) else { return first ? nil : out }
            var dims = 0, k = j + 1; while text(k) == "[" { dims += 1; k = mate[k] + 1 }
            var kind = Kind.plain
            if language != .cpp { kind = dims == 1 ? .array : dims == 2 ? .grid : structured && stars == 0 ? .record : structured && stars == 1 ? .recordPointer : language == .objc && (type == "id" || (stars == 1 && !Self.cBuiltin.contains(type) && !structured)) ? .object : .plain }
            if dims < 3 || language == .cpp { out.append(Variable(name: text(j), kind: kind)) }
            guard let c = find([","], k, end) else { return out }; j = c + 1; first = false
        }
        return out
    }
    private func cParameters(_ i: Int, _ end: Int) -> [Variable] {
        pieces(i, end).compactMap { r in
            let stop = find(["="], r.lowerBound, r.upperBound) ?? r.upperBound; var last: Int?, array = false; guard find(["("], r.lowerBound, stop) == nil else { return nil }
            var k = r.lowerBound; while k < stop { if text(k) == "[" { array = true } else if isWord(k) { last = k }; k = angle(k, stop) ?? after(k) }
            guard let l = last, l > r.lowerBound, !Self.cBuiltin.contains(text(l)), text(l) != "const" else { return nil }
            var v = cDeclared(r.lowerBound, stop)?.first ?? Variable(name: text(l)); v.name = text(l); if array { v.kind = .plain }; return v
        }
    }
    private mutating func cTop(_ i: Int, _ end: Int, inType: Bool) {
        var i = i, start = i
        while i < end {
            let t = text(i)
            if t == ";" { if !inType, language != .objc || text(start) != "@", let d = cDeclared(start, i), find(["("], start, i) == nil { if !(start..<i).contains(where: { ["extern", "const", "constexpr", "using"].contains(text($0)) }) { globals += d } }; i += 1; start = i; continue }
            if t == ":", ["public", "private", "protected"].contains(text(i - 1)) { i += 1; start = i; continue }
            if language == .objc, t == "@", ["interface", "protocol", "end", "implementation"].contains(text(i + 1)) {
                if text(i + 1) == "interface" || text(i + 1) == "protocol" { while i < end, !(text(i) == "@" && text(i + 1) == "end") { i += 1 } } else if text(i + 1) == "implementation" { i += 1; let l = toks[i].line; while i < end, toks[i].line == l, text(i) != "{" { i += 1 }; if text(i) == "{" { i = after(i) }; start = i; continue }
                i += 2; start = i; continue
            }
            guard t == "{" else { i = t == "(" || t == "[" ? after(i) : i + 1; continue }
            guard mate[i] > i else { return }
            let close = mate[i]
            if language == .objc, ["-", "+"].contains(text(start)) { objcMethod(start, i); i = close + 1; start = i; continue }
            var words = Set<String>(); var k = start; while k < i { words.insert(text(k)); k = angle(k, i) ?? after(k) }
            if words.contains("operator") || find(["("], start, i) != nil, !(start..<i).contains(where: { text($0) == "=" && !words.contains("operator") }) {
                cFunction(start, i, words); i = close + 1; start = i; continue
            }
            if words.contains("enum") { i = close + 1; continue }
            if !words.isDisjoint(with: ["class", "struct", "union", "namespace", "extern"]) { cTop(i + 1, close, inType: words.isDisjoint(with: ["namespace", "extern"])); if words.contains("namespace") || words.contains("extern") { start = close + 1 }; i = close + 1; continue }
            i = close + 1
        }
    }
    private func used(_ from: Int, _ to: Int) -> [Variable] { let w = Set((from..<to).filter { isWord($0) }.map { text($0) }); return globals.filter { w.contains($0.name) } }
    private mutating func cFunction(_ start: Int, _ open: Int, _ words: Set<String>) {
        guard words.isDisjoint(with: ["constexpr", "consteval"]) else { return }
        var name = "function", group: Int?, k = start
        if let o = (start..<open).first(where: { text($0) == "operator" }) { k = o + 1; if text(k) == "(" { k = mate[k] + 1 }; name = "operator" + (text(o + 1) == "(" ? "()" : (o + 1..<(find(["("], k, open) ?? open)).map { text($0) }.joined()); group = find(["("], k, open) }
        else { while k < open { if text(k) == "(", isWord(k - 1), !["__attribute__", "decltype", "noexcept", "alignas", "requires"].contains(text(k - 1)) { group = k; name = (k > start + 1 && text(k - 2) == "~" ? "~" : "") + text(k - 1); break }; k = angle(k, open) ?? after(k) } }
        guard let g = group else { return }
        let params = cParameters(g + 1, mate[g]); var scope = used(open, mate[open]) + params
        let quiet = words.contains("void") && text(g + 1) != "void" || name == "main" || (start..<g).contains { text($0) == "void" }
        cBody(open, name, params, &scope, end: quiet)
    }
    private mutating func objcMethod(_ start: Int, _ open: Int) {
        var name = "", params: [Variable] = [], k = after(start + 1)
        while k < open { if text(k) == ":" { name += ":"; let g = k + 1, v = text(g) == "(" ? after(g) : g; let object = text(g) == "(" && (text(g + 1) == "id" || (text(mate[g] - 1) == "*" && !Self.cBuiltin.contains(text(g + 1)) && !records.contains(text(g + 1)))); params.append(Variable(name: text(v), kind: object ? .object : records.contains(text(g + 1)) && text(mate[g] - 1) != "*" ? .record : .plain)); k = v + 1 } else { if isWord(k) { name += text(k) }; k += 1 } }
        var scope = used(open, mate[open]) + params; cBody(open, name, params, &scope, end: text(start + 2) == "void")
    }
    private mutating func cBody(_ open: Int, _ name: String, _ params: [Variable], _ scope: inout [Variable], end: Bool) {
        let close = mate[open]; enter(toks[open].end, name, toks[open].line, params)
        let last = cBlock(open + 1, close, &scope)
        if end, last != "return" { line(toks[close].start, toks[close].line, scope) }
    }
    @discardableResult private mutating func cBlock(_ i: Int, _ end: Int, _ scope: inout [Variable]) -> String {
        var i = i, last = ""; while i < end { last = text(i); let n = cStatement(i, end, &scope); i = max(n, i + 1) }; return last
    }
    /// A loop or branch body. One bare statement gets braces, so its probe belongs to it.
    private mutating func cInner(_ i: Int, _ end: Int, _ scope: [Variable], top: Int? = nil, loop: [Variable] = []) -> Int {
        var s = scope
        if text(i) == "{" { if let top { line(toks[i].end, top, s, loop: loop) }; cBlock(i + 1, mate[i], &s); return mate[i] + 1 }
        put(toks[min(i, toks.count - 1)].start, "{ "); if let top { line(toks[i].start, top, s, loop: loop) }
        let n = cStatement(i, end, &s); put(toks[max(i, n - 1)].end, " }"); return n
    }
    private mutating func cStatement(_ i: Int, _ end: Int, _ scope: inout [Variable], probed: Bool = false) -> Int {
        let t = text(i), at = toks[i].start, l = toks[i].line
        if t == ";" { return i + 1 }
        if t == "{" { var s = scope; guard mate[i] > i else { return end }; cBlock(i + 1, mate[i], &s); return mate[i] + 1 }
        if t == "case" || t == "default" { var k = i; while k < end, text(k) != ":" { k = after(k) }; return k + 1 }
        if isWord(i), text(i + 1) == ":", !Self.cStop.contains(t) { return i + 2 }
        if ["struct", "class", "enum", "union"].contains(t), let b = find(["{"], i, find([";"], i, end) ?? end), find(["="], i, b) == nil { _ = b; return (find([";"], i, end) ?? end - 1) + 1 }
        if ["using", "typedef", "static_assert", "template"].contains(t) { return (find([";"], i, end) ?? end - 1) + 1 }
        if t == "@", text(i + 1) != "" , let b = find(["{"], i, min(end, i + 4)), ["autoreleasepool", "try", "finally", "catch", "synchronized"].contains(text(i + 1)) { var s = scope; cBlock(b + 1, mate[b], &s); return mate[b] + 1 }
        if t == "try" || t == "catch" || t == "else" { guard let b = find(["{"], i, end) else { return i + 1 }; var s = scope; if t == "catch", text(i + 1) == "(" { s += [] }; cBlock(b + 1, mate[b], &s); return mate[b] + 1 }
        if !probed { line(at, l, scope) }
        switch t {
        case "if":
            var g = i + 1; if text(g) == "constexpr" { g += 1 }; guard text(g) == "(" else { return end }
            var s = scope; if let semi = find([";"], g + 1, mate[g]) { s += cDeclared(g + 1, semi) ?? [] } else if find(["="], g + 1, mate[g]) != nil, let d = cDeclared(g + 1, mate[g]) { s += d }
            var n = cInner(mate[g] + 1, end, s)
            if text(n) == "else" {
                if text(n + 1) == "if", text(n + 2) == "(" { let c = n + 2; if find([";"], c + 1, mate[c]) == nil, find(["="], c + 1, mate[c]).map({ _ in cDeclared(c + 1, mate[c]) == nil }) ?? true { line(toks[c].end, toks[c].line, scope, .condition) }; n = cStatement(n + 1, end, &s, probed: true) } else { n = cInner(n + 1, end, s) }
            }
            return n
        case "while":
            guard text(i + 1) == "(" else { return end }; var s = scope
            if let d = cDeclared(i + 2, mate[i + 1]), find(["="], i + 2, mate[i + 1]) != nil { s += d; return cInner(mate[i + 1] + 1, end, s, top: l, loop: d) }
            line(toks[i + 1].end, l, scope, .condition); return cInner(mate[i + 1] + 1, end, s)
        case "do":
            let n = cInner(i + 1, end, scope); guard text(n) == "while", text(n + 1) == "(" else { return n }; line(toks[n + 1].end, toks[n].line, scope, .condition); return mate[n + 1] + 2
        case "for":
            guard text(i + 1) == "(" else { return end }; let g = i + 1, c = mate[g]; var s = scope
            guard let a = find([";"], g + 1, c), let b = find([";"], a + 1, c) else {
                let colon = find([":", "in"], g + 1, c) ?? c; if let semi = find([";"], g + 1, colon) { s += cDeclared(g + 1, semi) ?? []; s += cDeclared(semi + 1, colon) ?? [] } else { s += cDeclared(g + 1, colon) ?? [] }; return cInner(c + 1, end, s, top: l, loop: Array(s.dropFirst(scope.count)))
            }
            let own = cDeclared(g + 1, a) ?? (g + 1..<a).filter { isWord($0) && text($0 + 1) == "=" }.map { Variable(name: text($0)) }; if cDeclared(g + 1, a) != nil { s += own }
            line(toks[a].end, l, s, .condition, loop: own); if b == a + 1 { put(toks[a].end, "1") }
            return cInner(c + 1, end, s)
        case "switch":
            guard text(i + 1) == "(", text(mate[i + 1] + 1) == "{" else { return end }; var s = scope; let b = mate[i + 1] + 1; cBlock(b + 1, mate[b], &s); return mate[b] + 1
        default: break
        }
        let semi = find([";"], i, end) ?? end
        let names = cDeclared(i, semi)
        if language == .cpp { cLambdas(i, semi, scope, names?.first?.name ?? "lambda") }
        if t == "return", i + 1 < semi, text(i + 1) != "{", find([","], i + 1, semi) == nil, !["nullptr", "NULL", "nil"].contains(text(i + 1)) { returned(i + 1, semi, l) }
        scope += names ?? []
        return semi + 1
    }
    private mutating func cLambdas(_ i: Int, _ end: Int, _ scope: [Variable], _ name: String) {
        var k = i
        while k < end {
            if text(k) == "[", k == i || !(isWord(k - 1) && text(k - 1) != "return" || [")", "]"].contains(text(k - 1))), mate[k] > k {
                var b = mate[k] + 1, params: [Variable] = []; if text(b) == "(" { params = cParameters(b + 1, mate[b]); b = mate[b] + 1 }
                while b < end, text(b) != "{", text(b) != ";", text(b) != "," { b = after(b) }
                if text(b) == "{" { let all = ["&", "="].contains(text(k + 1)) && [",", "]"].contains(text(k + 2)); var s = (all ? scope : []) + params; cBody(b, name, params, &s, end: false); k = mate[b] + 1; continue }
            }
            k += 1
        }
    }

    // MARK: Rust

    private static let rustWords: Set<String> = ["mut", "ref", "box", "true", "false", "in", "if", "self", "let", "_"]
    private func rustNames(_ i: Int, _ end: Int) -> [Variable] {
        (i..<max(i, end)).compactMap { k in
            guard isWord(k), let c = text(k).first, c.isLowercase || c == "_", !Self.rustWords.contains(text(k)), !["(", "{", "::", "!", ":"].contains(text(k + 1)) || k + 1 == end, k == i || text(k - 1) != "::" else { return nil }
            return Variable(name: text(k))
        }
    }
    private mutating func rustItems(_ i: Int, _ end: Int) {
        var i = i
        while i < end {
            switch text(i) {
            case "fn": i = rustFunction(i, end)
            case "impl", "trait", "mod": if let b = find(["{", ";"], i, end), text(b) == "{" { rustItems(b + 1, mate[b]); i = mate[b] + 1 } else { i += 1 }
            case "macro_rules": i = after(find(["{", "("], i, end) ?? i)
            default: i = after(i)
            }
        }
    }
    private mutating func rustFunction(_ i: Int, _ end: Int) -> Int {
        guard let g = { () -> Int? in var k = i + 2; if let a = angle(k, end) { k = a }; return text(k) == "(" ? k : find(["("], k, end) }(), let b = find(["{", ";"], mate[g] + 1, end) else { return end }
        guard text(b) == "{" else { return b + 1 }
        if (max(0, i - 3)..<i).contains(where: { ["const", "async"].contains(text($0)) && toks[$0].line == toks[i].line }) { return mate[b] + 1 }
        var params: [Variable] = []
        for r in pieces(g + 1, mate[g]) { if let c = find([":"], r.lowerBound, r.upperBound) { params += rustNames(r.lowerBound, c) } else if r.contains(where: { text($0) == "self" }) { params.append(Variable(name: "self")) } }
        let value = text(mate[g] + 1) == "->"; enter(toks[b].end, text(i + 1), toks[b].line, params); var s = params
        let open = rustBlock(b + 1, mate[b], &s, tail: value); if !value, open { line(toks[mate[b]].start, toks[mate[b]].line, s) }
        return mate[b] + 1
    }
    /// Returns whether the end of the block can be reached with a plain statement there.
    @discardableResult private mutating func rustBlock(_ i: Int, _ end: Int, _ scope: inout [Variable], tail: Bool) -> Bool { var i = i, open = true; while i < end { let (n, o) = rustStatement(i, end, &scope, tail: tail); i = max(n, i + 1); open = o }; return open }
    private static let rustBlocks: Set<String> = ["if", "while", "for", "loop", "match", "unsafe", "{"]
    private mutating func rustStatement(_ start: Int, _ end: Int, _ scope: inout [Variable], tail: Bool) -> (Int, Bool) {
        var i = start; while text(i) == "#", text(i + 1) == "[" { i = mate[i + 1] + 1 }
        guard i < end else { return (end, true) }; let t = text(i), l = toks[i].line
        if t == ";" { return (i + 1, true) }
        if t == "fn" { return (rustFunction(i, end), true) }
        if ["struct", "enum", "impl", "mod", "trait", "macro_rules", "use", "const", "static", "type", "extern"].contains(t) { let b = find([";", "{", "("], i, end) ?? end - 1; return (text(b) == ";" ? b + 1 : { let n = after(b); return text(n) == ";" ? n + 1 : n }(), true) }
        line(toks[start].start, l, scope); var k = i
        if t.hasPrefix("'"), text(i + 1) == ":" { k = i + 2 }
        if Self.rustBlocks.contains(text(k)) {
            let n = rustExpression(k, end, scope, tail: tail)
            if n < end, [".", "?"].contains(text(n)) { let e = find([";"], n, end) ?? end; return (e + 1, e < end) }
            return (text(n) == ";" ? n + 1 : n, !(n >= end && tail))
        }
        let e = find([";"], i, end) ?? end
        if t == "let" { let stop = find(["=", ":"], i + 1, e) ?? e; let names = rustNames(i + 1, stop); if let q = find(["else"], stop, e), text(q + 1) == "{", text(q - 1) != "}" { var s = scope; rustBlock(q + 2, mate[q + 1], &s, tail: false) }; scope += names; return (e + 1, true) }
        if t == "return" { returned(i + 1, e, l); return (e + 1, false) }
        if e == end { if tail, !["panic", "unreachable", "todo", "unimplemented", "break", "continue"].contains(t) { returned(i, end, l) }; return (end, tail || !["break", "continue", "panic"].contains(t)) }
        return (e + 1, !["break", "continue", "panic", "unreachable"].contains(t))
    }
    /// Block-shaped expressions. Returns the token after them.
    private mutating func rustExpression(_ k: Int, _ end: Int, _ scope: [Variable], tail: Bool) -> Int {
        let t = text(k), l = toks[k].line; var s = scope
        func bound() -> [Variable] { [] }
        if t == "{" { rustBlock(k + 1, mate[k], &s, tail: tail); return mate[k] + 1 }
        guard let b = body(k + 1, end) else { return end }; let c = mate[b]
        switch t {
        case "unsafe", "loop": rustBlock(b + 1, c, &s, tail: tail && t == "unsafe"); return c + 1
        case "for": let q = find(["in"], k + 1, b) ?? b; s += rustNames(k + 1, q); line(toks[b].end, l, s, loop: rustNames(k + 1, q)); rustBlock(b + 1, c, &s, tail: false); return c + 1
        case "while":
            if let q = (k + 1..<b).first(where: { text($0) == "let" }) { let own = rustNames(q + 1, find(["="], q, b) ?? b); s += own; line(toks[b].end, l, s, loop: own) } else { put(toks[k + 1].start, "{ "); line(toks[k + 1].start, l, scope); put(toks[b - 1].end, " }") }
            rustBlock(b + 1, c, &s, tail: false); return c + 1
        case "if":
            var q = k + 1; while q < b { if text(q) == "let" { let e = find(["="], q, b) ?? b; s += rustNames(q + 1, e); q = e }; q += 1 }
            rustBlock(b + 1, c, &s, tail: tail); guard text(c + 1) == "else" else { return c + 1 }
            if text(c + 2) == "if" { let n = c + 3; if let b2 = body(n, end), !(n..<b2).contains(where: { text($0) == "let" }) { put(toks[n].start, "{ "); line(toks[n].start, toks[n].line, scope); put(toks[b2 - 1].end, " }") }; return rustExpression(c + 2, end, scope, tail: tail) }
            var o = scope; rustBlock(c + 3, mate[c + 2], &o, tail: tail); return mate[c + 2] + 1
        default:   // match
            var i = b + 1
            while i < c {
                guard let arrow = find(["=>"], i, c) else { break }; let guardAt = find(["if"], i, arrow) ?? arrow; var a = scope + rustNames(i, guardAt); let x = arrow + 1
                if text(x) == "{" , [",", ""].contains(text(mate[x] + 1)) || toks[mate[x] + 1].line > toks[mate[x]].line || mate[x] + 1 >= c { line(toks[x].end, toks[i].line, a); rustBlock(x + 1, mate[x], &a, tail: tail); i = mate[x] + 1 }
                else { var e = x; while e < c, text(e) != "," { e = text(e) == "::" ? (angle(e + 1, c) ?? e + 1) : after(e) }; put(toks[x].start, "{ "); line(toks[x].start, toks[x].line, a)
                    if text(x) == "return" { returned(x + 1, e, toks[x].line) } else if tail, !["panic", "unreachable", "todo", "continue", "break"].contains(text(x)) { returned(x, e, toks[x].line) }; put(toks[e - 1].end, " }"); i = e }
                if text(i) == "," { i += 1 }
            }
            return c + 1
        }
    }

    // MARK: Swift

    private static let swiftJoin: Set<String> = ["+", "-", "*", "/", "%", "=", "==", "!=", "<", ">", "<=", ">=", "&&", "||", "??", "?", ":", ",", "->", "+=", "-=", "*=", "/=", "%=", "...", "..<", "&", "|", "^", "."]
    private func swiftEnd(_ i: Int, _ end: Int) -> Int {
        var k = i
        while k < end {
            if text(k) == ";" { return k }
            let n = after(k); if n >= end { return end }; let last = n - 1
            if toks[n].line > toks[last].endLine { let a = text(last), b = text(n); if !(Self.swiftJoin.contains(a) && !["?", ".", ">", "..."].contains(a)) && !(Self.swiftJoin.contains(b) && !["-", "&", "..."].contains(b) || b == "?." || b == "else") { return n } }
            k = n
        }
        return end
    }
    private func swiftNames(_ i: Int, _ end: Int) -> [Variable] {
        var out: [Variable] = [], k = i
        while k < end {
            if ["let", "var"].contains(text(k)) { var q = k + 1; let stop = find(["=", "where"], q, end) ?? end; while q < stop { if isWord(q), text(q - 1) != ".", text(q + 1) != "(", !["_", "let", "var"].contains(text(q)), !(text(q + 1) == ":" && text(q - 1) != "let" && text(q - 1) != "var" ) { out.append(Variable(name: text(q))); if text(q + 1) == ":", stop == end || text(q - 1) == "let" || text(q - 1) == "var" { break } } else if [","].contains(text(q)), ["let", "var", "case"].contains(text(q + 1)) || k + 2 == q { break }; q += 1 }; k = max(q, k + 1); continue }
            k += 1
        }
        return out
    }
    private func swiftParameters(_ i: Int, _ end: Int) -> [Variable] { pieces(i, end).compactMap { r in find([":"], r.lowerBound, r.upperBound).flatMap { isWord($0 - 1) && text($0 - 1) != "_" ? Variable(name: text($0 - 1)) : nil } } }
    private mutating func swiftMembers(_ i: Int, _ end: Int) {
        var i = i
        while i < end {
            let t = text(i)
            if (t == "func" || t == "init"), i == 0 || text(i - 1) != "." { i = swiftFunction(i, end, method: !(max(0, i - 3)..<i).contains { ["static", "class"].contains(text($0)) }) }
            else if ["struct", "class", "enum", "extension", "actor"].contains(t), !["func", "var", "let"].contains(text(i + 1)), let b = find(["{"], i, end) { swiftMembers(b + 1, mate[b]); i = mate[b] + 1 }
            else { i = after(i) }
        }
    }
    private mutating func swiftFunction(_ i: Int, _ end: Int, method: Bool) -> Int {
        guard let g = find(["("], i, end) else { return i + 1 }; var k = mate[g] + 1; let line = toks[i].line
        while k < end, text(k) != "{" { if toks[k].line > toks[k - 1].endLine, !["->", "where", "throws", "async", "{"].contains(text(k)) { return k }; k = after(k) }
        guard k < end, mate[k] > k else { return end }; let c = mate[k], params = swiftParameters(g + 1, mate[g]), value = find(["->"], mate[g] + 1, k) != nil
        var s = (method && text(i) == "func" ? [Variable(name: "self")] : []) + params
        enter(toks[k].end, text(i) == "init" ? "init" : text(i + 1), line, s)
        if value, k + 1 < c, swiftEnd(k + 1, c) >= c, text(k + 1) != "return" { let l = toks[k + 1].line; self.line(toks[k + 1].start, l, s); put(toks[k + 1].start, "return "); if !["if", "switch"].contains(text(k + 1)) { returned(k + 1, c, l) }; return c + 1 }
        let last = swiftBlock(k + 1, c, &s, top: false); if !value, last != "return" { self.line(toks[c].start, toks[c].line, s) }
        return c + 1
    }
    @discardableResult private mutating func swiftBlock(_ i: Int, _ end: Int, _ scope: inout [Variable], top: Bool) -> String {
        var i = i, last = ""
        while i < end { let t = text(i); if t != ";" { last = t }; let n = swiftStatement(i, end, &scope, top: top); i = max(n, i + 1) }
        if top, started { let at = source.count; put(at, "\n"); line(at, lineCount, scope) }
        return last
    }
    private mutating func swiftStatement(_ start: Int, _ end: Int, _ scope: inout [Variable], top: Bool, probed: Bool = false) -> Int {
        var i = start; if text(i) == ";" { return i + 1 }
        while text(i) == "@" { i = text(i + 2) == "(" ? mate[i + 2] + 1 : i + 2 }
        while ["public", "private", "fileprivate", "internal", "static", "final", "mutating", "override", "nonisolated", "indirect", "lazy", "weak"].contains(text(i)), i < end { i = text(i + 1) == "(" ? mate[i + 1] + 1 : i + 1 }
        guard i < end else { return end }; let t = text(i), l = toks[i].line
        if t == "func" { return swiftFunction(i, end, method: false) }
        if ["struct", "class", "enum", "extension", "actor", "protocol"].contains(t) { guard let b = find(["{"], i, end) else { return end }; if t != "protocol" { swiftMembers(b + 1, mate[b]) }; return mate[b] + 1 }
        if ["import", "typealias", "precedencegroup", "infix", "prefix", "postfix"].contains(t) { return swiftEnd(i, end) }
        if !probed { if top, !started { started = true; put(toks[start].start, "cm_.enter(\"program\",0,\(l),[]); ") }; line(toks[start].start, l, scope) }
        var k = i; if isWord(i), text(i + 1) == ":", ["for", "while", "repeat", "if", "switch", "do"].contains(text(i + 2)) { k = i + 2 }
        switch text(k) {
        case "if", "guard", "while":
            guard let b = body(k + 1, end) else { return end }; var s = scope; let names = swiftNames(k + 1, b)
            if text(k) == "guard" { swiftBlock(b + 1, mate[b], &s, top: false); scope += names; return mate[b] + 1 }
            if text(k) == "while" { line(toks[k + 1].start, l, scope, .condition) }
            s += names; swiftBlock(b + 1, mate[b], &s, top: false); let n = mate[b] + 1; guard text(n) == "else", text(k) == "if" else { return n }; var o = scope
            if text(n + 1) == "if" { line(toks[n + 2].start, toks[n + 1].line, scope, .condition); return swiftStatement(n + 1, end, &o, top: false, probed: true) }
            swiftBlock(n + 2, mate[n + 1], &o, top: false); return mate[n + 1] + 1
        case "for":
            guard let b = body(k + 1, end) else { return end }; var s = scope; let q = find(["in"], k + 1, b) ?? b
            for x in k + 1..<q where isWord(x) && !["case", "let", "var", "_", "try", "await"].contains(text(x)) && text(x - 1) != "." && text(x + 1) != "(" { s.append(Variable(name: text(x))) }
            line(toks[b].end, l, s, loop: Array(s.dropFirst(scope.count))); swiftBlock(b + 1, mate[b], &s, top: false); return mate[b] + 1
        case "repeat": var s = scope; guard text(k + 1) == "{" else { return end }; swiftBlock(k + 2, mate[k + 1], &s, top: false); let n = mate[k + 1] + 1; if text(n) == "while" { line(toks[n + 1].start, toks[n].line, scope, .condition) }; return swiftEnd(n, end)
        case "do": var s = scope; guard let b = find(["{"], k, end) else { return end }; swiftBlock(b + 1, mate[b], &s, top: false); var n = mate[b] + 1; while text(n) == "catch", let c = find(["{"], n, end) { var o = scope + swiftNames(n, c); swiftBlock(c + 1, mate[c], &o, top: false); n = mate[c] + 1 }; return n
        case "defer": guard text(k + 1) == "{" else { return end }; var s = scope; swiftBlock(k + 2, mate[k + 1], &s, top: false); return mate[k + 1] + 1
        case "switch":
            guard let b = body(k + 1, end) else { return end }; let c = mate[b]; var x = b + 1
            while x < c { guard ["case", "default", "@"].contains(text(x)) else { x += 1; continue }; if text(x) == "@" { x += 2; continue }; var colon = x; while colon < c, text(colon) != ":" { colon = after(colon) }; var s = scope + swiftNames(x, colon); x = colon + 1
                while x < c, !["case", "default", "@"].contains(text(x)) || (text(x) == "@" && text(x + 1) != "unknown") { x = max(x + 1, swiftStatement(x, c, &s, top: false)) } }
            return c + 1
        default: break
        }
        let e = swiftEnd(k, end)
        if t == "return", i + 1 < e { returned(i + 1, e, l) }
        if t == "let" || t == "var" { var q = i + 1
            while q < e { if text(q) == "(" { for x in q + 1..<mate[q] where isWord(x) && text(x) != "_" && text(x + 1) != ":" { scope.append(Variable(name: text(x))) } } else if isWord(q), text(q) != "_" { scope.append(Variable(name: text(q))) }
                guard let c = find([","], q, e) else { break }; q = c + 1; if !isWord(q) || !["=", ":"].contains(text(q + 1)) { break } } }
        return e
    }

    // MARK: Go

    private func goEnd(_ i: Int, _ end: Int) -> Int {
        var k = i
        while k < end { if text(k) == ";" { return k }; let n = after(k); if n >= end { return end }; let p = toks[n - 1]
            if toks[n].line > p.endLine, p.kind != .symbol || [")", "]", "}", "++", "--"].contains(p.text) { return n }; k = n }
        return end
    }
    private func goParameters(_ i: Int, _ end: Int) -> [Variable] { let p = pieces(i, end); guard p.contains(where: { $0.count > 1 && isWord($0.lowerBound) && ![".", "["].contains(text($0.lowerBound + 1)) || $0.count > 2 && isWord($0.lowerBound) && text($0.lowerBound + 1) == "[" }) else { return [] }; return p.compactMap { isWord($0.lowerBound) && text($0.lowerBound) != "_" ? Variable(name: text($0.lowerBound)) : nil } }
    private func goDeclared(_ i: Int, _ end: Int) -> [Variable] {
        if text(i) == "var" { if text(i + 1) == "(" { var out: [Variable] = [], k = i + 2; while k < mate[i + 1] { if isWord(k) { out.append(Variable(name: text(k))) }; k = max(k + 1, goEnd(k, mate[i + 1])) }; return out }
            var out: [Variable] = [], k = i + 1; while isWord(k), k < end { if text(k) != "_" { out.append(Variable(name: text(k))) }; if text(k + 1) == "," { k += 2 } else { break } }; return out }
        guard let q = find([":="], i, end) else { return [] }; return (i..<q).filter { isWord($0) && text($0) != "_" }.map { Variable(name: text($0)) }
    }
    private mutating func goTop() {
        var i = 0
        while i < toks.count {
            if text(i) == "var" { let e = goEnd(i, toks.count); globals += goDeclared(i, e); i = e; continue }
            guard text(i) == "func" else { i = after(i); continue }
            var g = i + 1, params: [Variable] = []; if text(g) == "(" { params = goParameters(g + 1, mate[g]); g = mate[g] + 1 }; let name = text(g); g += 1; if text(g) == "[" { g = mate[g] + 1 }
            guard text(g) == "(" else { i += 1; continue }; params += goParameters(g + 1, mate[g]); i = goFunction(g, toks.count, name, params, [])
        }
    }
    /// From the parameter group to the end of the body.
    private mutating func goFunction(_ g: Int, _ end: Int, _ name: String, _ params: [Variable], _ outer: [Variable]) -> Int {
        var b = mate[g] + 1; let from = b
        while b < end, text(b) != "{" || ["interface", "struct"].contains(text(b - 1)) { if toks[b].line > toks[b - 1].endLine { return b }; b = after(b) }
        guard b < end, mate[b] > b else { return end }; let c = mate[b], simple = b > from && text(from) != "(" ? String(decoding: source[toks[from].start..<toks[b - 1].end], as: UTF8.self) : nil
        enter(toks[b].end, name, toks[b].line, params); var s = used(b, c) + outer + params; let keep = result; result = simple; defer { result = keep }
        let last = goBlock(b + 1, c, &s); if b == from, last != "return" { line(toks[c].start, toks[c].line, s) }; return c + 1
    }
    private var result: String?
    private var spot = 0, calls = 0
    @discardableResult private mutating func goBlock(_ i: Int, _ end: Int, _ scope: inout [Variable]) -> String { var i = i, last = ""; while i < end { if text(i) != ";" { last = text(i) }; let n = goStatement(i, end, &scope); i = max(n, i + 1) }; return last }
    private mutating func goLiterals(_ i: Int, _ end: Int, _ scope: [Variable], _ name: String) {
        var k = i; while k < end { if text(k) == "func", text(k + 1) == "(" { let p = goParameters(k + 2, mate[k + 1]); k = max(k + 1, goFunction(k + 1, end, name, p, text(i) == "go" ? [] : scope)) } else { k += 1 } }
    }
    private mutating func goStatement(_ i: Int, _ end: Int, _ scope: inout [Variable], probed: Bool = false) -> Int {
        let t = text(i), l = toks[i].line; if t == ";" { return i + 1 }
        if t == "{" { var s = scope; goBlock(i + 1, mate[i], &s); return mate[i] + 1 }
        if t == "type" || t == "const" { return goEnd(i, end) }
        if !probed { line(toks[i].start, l, scope) }
        var k = i; if isWord(i), text(i + 1) == ":", !["default", "case"].contains(t) { k = i + 2 }
        switch text(k) {
        case "if":
            guard let b = body(k + 1, end) else { return end }; var s = scope; if let q = find([";"], k + 1, b) { s += goDeclared(k + 1, q) }
            let inner = s; goBlock(b + 1, mate[b], &s); let n = mate[b] + 1; guard text(n) == "else" else { return n }; var o = inner
            if text(n + 1) == "if" { if let b2 = body(n + 2, end), find([";"], n + 2, b2) == nil { line(toks[n + 2].start, toks[n + 1].line, o, .condition); put(toks[n + 2].start, "("); put(toks[b2 - 1].end, ")") }; return goStatement(n + 1, end, &o, probed: true) }
            goBlock(n + 2, mate[n + 1], &o); return mate[n + 1] + 1
        case "for":
            guard let b = body(k + 1, end) else { return end }; var s = scope
            if let q = find([";"], k + 1, b) { s += goDeclared(k + 1, q); let z = find([";"], q + 1, b) ?? b; if z > q + 1 { line(toks[q + 1].start, l, s, .condition, loop: Array(s.dropFirst(scope.count))); put(toks[q + 1].start, "("); put(toks[z - 1].end, ")") } else { line(toks[b].end, l, s, loop: Array(s.dropFirst(scope.count))) } }
            else if find(["range"], k + 1, b) != nil { s += goDeclared(k + 1, b); line(toks[b].end, l, s, loop: Array(s.dropFirst(scope.count))) }
            else if b > k + 1 { line(toks[k + 1].start, l, s, .condition); put(toks[k + 1].start, "("); put(toks[b - 1].end, ")") }
            goBlock(b + 1, mate[b], &s); return mate[b] + 1
        case "switch", "select":
            guard let b = body(k + 1, end) else { return end }; let c = mate[b]; var outer = scope; if let q = find([";"], k + 1, b) { outer += goDeclared(k + 1, q) }; var x = b + 1
            while x < c { guard ["case", "default"].contains(text(x)) else { x += 1; continue }; var colon = x; while colon < c, text(colon) != ":" { colon = after(colon) }; var s = outer + goDeclared(x + 1, colon); x = colon + 1; while x < c, !["case", "default"].contains(text(x)) { x = max(x + 1, goStatement(x, c, &s)) } }
            return c + 1
        default: break
        }
        let e = goEnd(k, end), names = goDeclared(k, e); goLiterals(k, e, scope, names.first?.name ?? "function")
        if t == "return", i + 1 < e, find([","], i + 1, e) == nil, text(i + 1) != "nil", let result { returned(i + 1, e, l, type: result) }
        scope += names; return e
    }
}
