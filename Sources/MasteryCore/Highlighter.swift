import Foundation

public enum TokenKind: UInt8, Sendable { case keyword, type, string, number, comment, function, constant, symbol, directive, attribute }
public struct Token: Sendable, Equatable { public var start: Int, length: Int, kind: TokenKind }
public enum LineState: Sendable, Equatable { case normal, comment(Int), string(Int) }

/// A small line-based lexer. Each line needs only the state at the end of the line above, so an edit
/// re-colours the changed lines and stops as soon as the state settles.
public struct Highlighter: Sendable {
    struct Quote: Sendable { var open: [UInt16], close: [UInt16], multiline = false, escapes = true }
    struct Grammar: Sendable {
        var line: [[UInt16]] = [], block: (open: [UInt16], close: [UInt16], nested: Bool)?, quotes: [Quote] = []
        var keywords: Set<String> = [], types: Set<String> = [], constants: Set<String> = [], directive = false, attributes: UInt16 = 0, capitalTypes = true, insensitive = false, dash = false
    }
    let g: Grammar
    public let language: String
    public init(language: String) { self.language = language; g = Self.grammar(language) }

    static func u(_ s: String) -> [UInt16] { Array(s.utf16) }
    static func w(_ s: String) -> Set<String> { Set(s.split(separator: " ").map(String.init)) }

    public func tokenize(_ s: [UInt16], state start: LineState) -> ([Token], LineState) {
        var out: [Token] = [], i = 0, st = start
        let n = s.count
        func at(_ p: [UInt16], _ i: Int) -> Bool { !p.isEmpty && i + p.count <= n && (0..<p.count).allSatisfy { s[i + $0] == p[$0] } }
        func put(_ a: Int, _ b: Int, _ k: TokenKind) { if b > a { out.append(Token(start: a, length: b - a, kind: k)) } }
        func isWord(_ c: UInt16) -> Bool { (c >= 48 && c <= 57) || (c >= 65 && c <= 90) || (c >= 97 && c <= 122) || c == 95 || c > 127 || (g.dash && c == 45) }
        func readString(_ q: Quote, _ from: Int, _ begin: Int) -> Int? {   // returns the end, or nil if the string stays open
            var j = from
            while j < n { if q.escapes && s[j] == 92 { j += 2; continue }; if at(q.close, j) { return j + q.close.count }; j += 1 }
            return nil
        }
        if case .comment(var d) = st, let b = g.block {
            while i < n && d > 0 { if at(b.close, i) { d -= 1; i += b.close.count } else if b.nested && at(b.open, i) { d += 1; i += b.open.count } else { i += 1 } }
            put(0, i, .comment); st = d > 0 ? .comment(d) : .normal
            if d > 0 { return (out, st) }
        } else if case .string(let k) = st, k < g.quotes.count {
            if let e = readString(g.quotes[k], 0, 0) { put(0, e, .string); i = e; st = .normal } else { put(0, n, .string); return (out, st) }
        }
        var first = i == 0
        scan: while i < n {
            let c = s[i]
            if c == 32 || c == 9 { i += 1; continue }
            if g.line.contains(where: { at($0, i) }) { put(i, n, .comment); break }
            if let b = g.block, at(b.open, i) {
                var d = 1, j = i + b.open.count
                while j < n && d > 0 { if at(b.close, j) { d -= 1; j += b.close.count } else if b.nested && at(b.open, j) { d += 1; j += b.open.count } else { j += 1 } }
                put(i, j, .comment); i = j
                if d > 0 { return (out, .comment(d)) }
                continue
            }
            if first && g.directive && c == 35 { var j = i + 1; while j < n && isWord(s[j]) { j += 1 }; put(i, j, .directive); i = j; first = false
                while i < n && s[i] == 32 { i += 1 }; if i < n && s[i] == 60 { put(i, n, .string); break }; continue }
            first = false
            if c == 39 && language == "rust" {   // lifetime or char
                if i + 2 < n && s[i + 1] != 92 && s[i + 2] != 39 && isWord(s[i + 1]) { var j = i + 1; while j < n && isWord(s[j]) { j += 1 }; put(i, j, .attribute); i = j; continue }
            }
            for (k, q) in g.quotes.enumerated() where at(q.open, i) {
                if let e = readString(q, i + q.open.count, i) { put(i, e, .string); i = e; continue scan }
                put(i, n, .string)
                return (out, q.multiline ? .string(k) : .normal)
            }
            if c >= 48 && c <= 57 || (c == 46 && i + 1 < n && s[i + 1] >= 48 && s[i + 1] <= 57) {
                var j = i + 1; while j < n && (isWord(s[j]) || (s[j] == 46 && j + 1 < n && s[j + 1] >= 48 && s[j + 1] <= 57)) { j += 1 }
                put(i, j, .number); i = j; continue
            }
            if c == g.attributes && c != 0 { var j = i + 1; while j < n && (isWord(s[j]) || s[j] == 46) { j += 1 }; put(i, j, .attribute); i = max(j, i + 1); continue }
            if isWord(c) {
                var j = i + 1; while j < n && isWord(s[j]) { j += 1 }
                let raw = String(decoding: s[i..<j], as: UTF16.self), word = g.insensitive ? raw.uppercased() : raw
                var k = j; while k < n && s[k] == 32 { k += 1 }
                if g.keywords.contains(word) { put(i, j, .keyword) } else if g.types.contains(word) { put(i, j, .type) } else if g.constants.contains(word) { put(i, j, .constant) }
                else if k < n && (s[k] == 40 || (s[k] == 33 && language == "rust" && k + 1 < n && s[k + 1] != 61)) { put(i, j, .function) }
                else if g.capitalTypes && c >= 65 && c <= 90 && raw.count > 1 { put(i, j, raw == raw.uppercased() ? .constant : .type) }
                i = j; continue
            }
            if c < 128 { put(i, i + 1, .symbol) }
            i += 1
        }
        return (out, .normal)
    }

    static func grammar(_ l: String) -> Grammar {
        let dq = Quote(open: u("\""), close: u("\"")), sq = Quote(open: u("'"), close: u("'"))
        let c = (open: u("/*"), close: u("*/"), nested: false)
        switch l {
        case "python": return Grammar(line: [u("#")], quotes: [Quote(open: u("\"\"\""), close: u("\"\"\""), multiline: true), Quote(open: u("'''"), close: u("'''"), multiline: true), dq, sq],
            keywords: w("and as assert async await break class continue def del elif else except finally for from global if import in is lambda nonlocal not or pass raise return try while with yield match case"),
            types: w("int str float bool list dict set tuple bytes complex object frozenset range type"), constants: w("True False None self cls"), attributes: 64)
        case "cpp", "c", "objc": return Grammar(line: [u("//")], block: c, quotes: [Quote(open: u("R\"("), close: u(")\""), multiline: true, escapes: false), dq, sq],
            keywords: w("alignas auto break case catch class const consteval constexpr constinit continue co_await co_return co_yield default delete do else enum explicit export extern final for friend goto if inline mutable namespace new noexcept operator override private protected public register requires return sizeof static static_cast dynamic_cast reinterpret_cast const_cast struct switch template this throw try typedef typename union using virtual volatile while concept restrict"),
            types: w("int long short char bool float double void unsigned signed size_t ssize_t int8_t int16_t int32_t int64_t uint8_t uint16_t uint32_t uint64_t string vector map set unordered_map unordered_set pair array deque queue stack priority_queue optional string_view span tuple function unique_ptr shared_ptr NSInteger NSString id"), constants: w("true false nullptr NULL std nil YES NO"), directive: true, attributes: l == "objc" ? 64 : 0)
        case "rust": return Grammar(line: [u("//")], block: (u("/*"), u("*/"), true), quotes: [Quote(open: u("r#\""), close: u("\"#"), multiline: true, escapes: false), Quote(open: u("\""), close: u("\""), multiline: true), sq],
            keywords: w("as async await break const continue crate dyn else enum extern fn for if impl in let loop match mod move mut pub ref return static struct super trait type unsafe use where while"),
            types: w("i8 i16 i32 i64 i128 isize u8 u16 u32 u64 u128 usize f32 f64 bool char str String Vec Option Result Box Rc Arc RefCell HashMap HashSet BTreeMap BTreeSet VecDeque"), constants: w("true false self Self None Some Ok Err"), attributes: 35)
        case "swift": return Grammar(line: [u("//")], block: (u("/*"), u("*/"), true), quotes: [Quote(open: u("\"\"\""), close: u("\"\"\""), multiline: true), dq],
            keywords: w("actor as associatedtype async await break case catch class continue default defer deinit do else enum extension fallthrough fileprivate final for func get guard if import in indirect init inout internal is isolated lazy let mutating nonisolated open operator override private protocol public repeat rethrows return set some static struct subscript super switch throw throws try typealias unowned var weak where while any"),
            types: w("Int String Double Float Bool Character Array Dictionary Set Optional Void Any"), constants: w("true false nil self Self"), attributes: 64)
        case "javascript", "typescript": return Grammar(line: [u("//")], block: c, quotes: [Quote(open: u("`"), close: u("`"), multiline: true), dq, sq],
            keywords: w("async await break case catch class const continue debugger default delete do else export extends finally for from function get if import in instanceof let new of return set static super switch throw try typeof var void while with yield abstract declare enum implements interface keyof namespace private protected public readonly satisfies type as"),
            types: w("number string boolean object unknown any never bigint symbol Array Map Set Promise Record"), constants: w("true false null undefined NaN Infinity this"), attributes: 64)
        case "go": return Grammar(line: [u("//")], block: c, quotes: [Quote(open: u("`"), close: u("`"), multiline: true, escapes: false), dq, sq],
            keywords: w("break case chan const continue default defer else fallthrough for func go goto if import interface map package range return select struct switch type var"),
            types: w("int int8 int16 int32 int64 uint uint8 uint16 uint32 uint64 float32 float64 string bool byte rune error any"), constants: w("true false nil iota"))
        case "java", "kotlin", "scala", "csharp", "dart", "zig", "php", "fsharp": return Grammar(line: [u("//")] + (l == "php" ? [u("#")] : []), block: c, quotes: [Quote(open: u("\"\"\""), close: u("\"\"\""), multiline: true), dq, sq],
            keywords: w("abstract as async await break case catch class companion const continue data def default defer do else enum error extends extension false final finally for foreach fn fun function if implements import in inline instanceof interface internal is let match module mut namespace new null object of open out override package private protected pub public readonly record return sealed static struct super switch this throw throws try type using val var virtual void when where while with yield echo comptime"),
            types: w("int long short char byte boolean bool float double string String Int Long Double Boolean List Map Set var u8 u32 i32 i64 usize"), constants: w("true false null this undefined"), attributes: 64)
        case "sql": return Grammar(line: [u("--")], block: c, quotes: [Quote(open: u("'"), close: u("'"), escapes: false), dq],
            keywords: w("SELECT FROM WHERE INSERT INTO VALUES UPDATE SET DELETE CREATE TABLE INDEX VIEW DROP ALTER ADD COLUMN PRIMARY KEY FOREIGN REFERENCES UNIQUE NOT NULL DEFAULT CHECK JOIN LEFT RIGHT INNER OUTER CROSS ON AS AND OR IN IS LIKE BETWEEN EXISTS GROUP BY ORDER HAVING LIMIT OFFSET UNION ALL DISTINCT CASE WHEN THEN ELSE END BEGIN COMMIT ROLLBACK TRANSACTION WITH RECURSIVE OVER PARTITION EXPLAIN QUERY PLAN PRAGMA CONFLICT DO NOTHING RETURNING ASC DESC"),
            types: w("INTEGER TEXT REAL BLOB NUMERIC"), constants: w("TRUE FALSE"), capitalTypes: false, insensitive: true)
        case "html": return Grammar(block: (u("<!--"), u("-->"), false), quotes: [dq, sq], capitalTypes: false, dash: true)
        case "css": return Grammar(block: c, quotes: [dq, sq], attributes: 64, capitalTypes: false, dash: true)
        case "ruby", "perl", "bash", "zsh", "r", "julia", "elixir", "nim", "yaml", "toml": return Grammar(line: [u("#")], quotes: [dq, sq],
            keywords: w("alias and begin break case class def defmodule defp do done echo elif else elsif elseif end ensure esac exit export fi for foreach function if import in let library local loop module my next nil not or our print puts read repeat require rescue return self source sub then unless until use using var when while yield proc macro struct"), constants: w("true false nil TRUE FALSE NULL None"))
        case "haskell", "lua": return Grammar(line: [u("--")], block: l == "lua" ? (u("--[["), u("]]"), false) : (u("{-"), u("-}"), true), quotes: [dq, sq],
            keywords: w("and break case class data deriving do else elseif end for function goto if import in infix instance let local module newtype not of or repeat return then type until where while"), constants: w("true false nil True False"))
        case "ocaml": return Grammar(block: (u("(*"), u("*)"), true), quotes: [dq], keywords: w("and as begin class do done downto else end exception external for fun function if in include let match method module mutable new object of open rec sig struct then to try type val when while with"), constants: w("true false"))
        case "clojure": return Grammar(line: [u(";")], quotes: [dq], keywords: w("def defn fn let if when cond loop recur do ns require for doseq println"), capitalTypes: false, dash: true)
        case "erlang": return Grammar(line: [u("%")], quotes: [dq, sq], keywords: w("case end fun if of receive after when try catch"))
        case "fortran": return Grammar(line: [u("!")], quotes: [dq, sq], keywords: w("PROGRAM END DO IF THEN ELSE INTEGER REAL PRINT READ SUBROUTINE FUNCTION CALL IMPLICIT NONE RETURN CONTAINS MODULE USE"), capitalTypes: false, insensitive: true)
        case "json": return Grammar(quotes: [dq], constants: w("true false null"), capitalTypes: false)
        default: return Grammar(capitalTypes: false)
        }
    }

    /// Offline word completion: keywords, common library names and words already in the file.
    public func completions(prefix p: String, in text: String, limit: Int = 12) -> [String] {
        guard p.count >= 1 else { return [] }
        let l = p.lowercased()
        var count: [String: Int] = [:]
        let bytes = Array(text.utf8), n = bytes.count
        var i = 0
        while i < n {
            let b = bytes[i]
            if (b >= 65 && b <= 90) || (b >= 97 && b <= 122) || b == 95 {
                var j = i + 1
                while j < n {
                    let c = bytes[j]
                    if (c >= 65 && c <= 90) || (c >= 97 && c <= 122) || (c >= 48 && c <= 57) || c == 95 { j += 1 } else { break }
                }
                if j - i >= 3 { count[String(decoding: bytes[i..<j], as: UTF8.self), default: 0] += 1 }
                i = j
            } else { i += 1 }
        }
        count[p] = nil
        let own = count.filter { $0.key.lowercased().hasPrefix(l) }.sorted { ($1.value, $0.key) < ($0.value, $1.key) }.map(\.key)
        let lib = (Self.library[language] ?? []).filter { $0.lowercased().hasPrefix(l) }
        let kw = (g.keywords.union(g.types).union(g.constants)).filter { $0.lowercased().hasPrefix(l) && $0 != p }.sorted()
        var seen: Set<String> = []
        return Array((own + lib + kw).filter { seen.insert($0).inserted }.prefix(limit))
    }
    static let library: [String: [String]] = [
        "python": ["print", "input", "len", "range", "enumerate", "zip", "sorted", "reversed", "sum", "min", "max", "abs", "map", "filter", "any", "all", "divmod", "isinstance", "append", "split", "strip", "join", "defaultdict", "Counter", "deque", "heappush", "heappop", "bisect_left", "bisect_right", "lru_cache", "gcd", "isqrt", "permutations", "combinations"],
        "cpp": ["cout", "cin", "push_back", "emplace_back", "size", "begin", "end", "sort", "lower_bound", "upper_bound", "accumulate", "max_element", "min_element", "reverse", "getline", "iostream", "vector", "algorithm", "numeric", "unordered_map", "priority_queue"],
        "rust": ["println", "read_line", "unwrap", "expect", "parse", "trim", "split_whitespace", "collect", "iter", "into_iter", "enumerate", "push", "len", "sort_unstable", "to_string", "clone", "HashMap", "BTreeMap", "VecDeque", "BinaryHeap"],
    ]
}
