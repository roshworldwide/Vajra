
import Darwin
import Foundation
/// Records steps on fd 4. Appended to a private copy of the learner's file.
enum cm_ {
    nonisolated(unsafe) static var depth = -1, frames = 0, count = 0, cap = 3000, last = 0, ready = false, stack: [(Int, String)] = [], pending = "", ids: [ObjectIdentifier: Int] = [:]
    static func begin() { if ready { return }; ready = true; if let c = getenv("CM_CAP"), let n = Int(String(cString: c)) { cap = n }; if let p = getenv("CM_OUT") { let f = open(p, O_WRONLY | O_CREAT | O_TRUNC | O_APPEND, 0o600); if f >= 0 { dup2(f, 1); close(f) } } }
    static func json(_ s: String) -> String { var o = "\""; for c in s.unicodeScalars { switch c { case "\"": o += "\\\""; case "\\": o += "\\\\"; case "\n": o += "\\n"; default: o.unicodeScalars.append(c.value < 32 ? " " : c) } }; return o + "\"" }
    static func kind(_ x: Any) -> String { let t = String(describing: type(of: x)); return t.count > 40 ? String(t.prefix(while: { $0 != "<" })) : t }
    static func text(_ x: Any, _ d: Int = 0) -> String {
        if let s = x as? String { return String((s.count > 160 ? String(s.prefix(160)) + "…" : s).debugDescription) }
        if let c = x as? Character { return "'\(c)'" }
        if x is Int || x is Double || x is Bool || x is Float || x is any FixedWidthInteger { return "\(x)" }
        let m = Mirror(reflecting: x)
        switch m.displayStyle {
        case .optional: return m.children.first.map { text($0.value, d) } ?? "nil"
        case .collection, .set: if d > 2 { return "[…]" }; let b = m.displayStyle == .set; let p = m.children.prefix(49).enumerated().map { $0 == 48 ? "…" : text($1.value, d + 1) }; return (b ? "{" : "[") + p.joined(separator: ", ") + (b ? "}" : "]")
        case .dictionary: if d > 2 { return "{…}" }; return "{" + m.children.prefix(48).compactMap { c -> String? in let k = Mirror(reflecting: c.value).children.map(\.value); return k.count == 2 ? text(k[0], d + 1) + ": " + text(k[1], d + 1) : nil }.sorted().joined(separator: ", ") + "}"
        case .tuple: return "(" + m.children.map { text($0.value, d + 1) }.joined(separator: ", ") + ")"
        case .struct, .class:
            let r = m.displayStyle == .class ? "#\(id(x as AnyObject)) " : ""; if m.children.isEmpty || d > 1 || (d > 0 && !r.isEmpty) { return r.isEmpty ? (m.children.isEmpty ? String("\(x)".prefix(60)) : kind(x) + " {…}") : String(r.dropLast()) }
            return r + kind(x) + " {" + m.children.prefix(12).map { ($0.label ?? "") + ": " + text($0.value, d + 1) }.joined(separator: ", ") + "}"
        case .enum: if let c = m.children.first, d < 2 { return ".\(c.label ?? "")(\(text(c.value, d + 1)))" }; return "." + "\(x)".prefix(60)
        default: let s = "\(x)"; return s.contains("(Function)") ? "function" : String(s.prefix(80))
        }
    }
    static func id(_ o: AnyObject) -> Int { let k = ObjectIdentifier(o); if let i = ids[k] { return i }; ids[k] = ids.count + 1; return ids.count }
    static func list(_ v: [(String, Any)]) -> String { v.map { n, x in let i = type(of: x) is AnyClass ? id(x as AnyObject) : 0; return "[\"\(n)\",\(json(kind(x))),\(json(String(text(x).prefix(1300)))),\(i)]" }.joined(separator: ",") }
    static func send(_ e: String, _ p: Int, _ l: Int, _ v: String, _ x: String = "") {
        guard pthread_main_np() != 0, let t = stack.last else { return }; fflush(stdout); last = l
        let s = "{\"e\":\"\(e)\",\"p\":\(p),\"l\":\(l),\"d\":\(depth),\"f\":\(json(t.1)),\"fr\":\(t.0),\"v\":[\(v)],\"o\":\(lseek(1, 0, SEEK_END))\(x)}\n"; var b = Array(s.utf8)[...]
        while !b.isEmpty { let n = b.withUnsafeBytes { write(4, $0.baseAddress, $0.count) }; if n <= 0 { break }; b = b.dropFirst(n) }
        count += 1; if count >= cap { _ = "{\"e\":\"cut\"}\n".withCString { write(4, $0, 12) }; exit(0) }
    }
    static func L(_ p: Int, _ l: Int, _ v: [(String, Any)]) { send("line", p, l, list(v)) }
    static func B(_ p: Int, _ l: Int, _ v: [(String, Any)]) -> Bool { L(p, l, v); return true }
    static func enter(_ n: String, _ p: Int, _ l: Int, _ v: [(String, Any)]) { guard pthread_main_np() != 0 else { return }; begin(); depth += 1; frames += 1; stack.append((frames, n)); if depth > 0 { send("call", p, l, list(v)) } }
    static func leave() { guard pthread_main_np() != 0, !stack.isEmpty else { return }; send("return", 0, last, "", pending.isEmpty ? "" : ",\"r\":\(pending)"); pending = ""; depth -= 1; stack.removeLast() }
    static func R<T>(_ l: Int, _ x: T) -> T { if pthread_main_np() != 0 { last = l; pending = "[\(json(kind(x))),\(json(String(text(x).prefix(600))))]" }; return x }
}
