import Foundation
import MasteryCore

/// Minimal acceptance harness: every check records its group, evidence and outcome.
actor Ledger {
    enum Outcome: String, Codable { case pass, fail, skip }
    struct Entry: Codable { var group: String, name: String, outcome: Outcome, detail: String }
    private(set) var entries: [Entry] = []
    func add(_ e: Entry) {
        entries.append(e)
        if e.outcome != .pass || ProcessInfo.processInfo.environment["VERBOSE"] != nil {
            print("  \(e.outcome == .fail ? "FAIL" : e.outcome == .skip ? "skip" : "ok  ") \(e.group) \(e.name)\(e.detail.isEmpty ? "" : ": \(e.detail.prefix(400))")")
        }
    }
}
let ledger = Ledger()

struct Group: Sendable {
    let id: String
    func check(_ name: String, _ ok: Bool, _ detail: @autoclosure () -> String = "") async {
        await ledger.add(.init(group: id, name: name, outcome: ok ? .pass : .fail, detail: ok ? "" : detail()))
    }
    func equal<T: Equatable>(_ name: String, _ a: T, _ b: T) async { await check(name, a == b, "got \(a), expected \(b)") }
    func skip(_ name: String, _ why: String) async { await ledger.add(.init(group: id, name: name, outcome: .skip, detail: why)) }
}

func run(_ lang: String, _ src: String, _ input: StdinSource = .none, policy: ResourcePolicy = .scratch, doc: String = UUID().uuidString, kind: RunKind = .manual,
         rev: Int = 0, file: String? = nil, dir: URL? = nil, args: [String] = [], trusted: Bool = true, on: (@Sendable (RunEvent) -> Void)? = nil) async -> RunResult {
    await Runner.shared.execute(RunRequest(document: doc, revision: rev, language: lang, source: src, fileName: file, workingDirectory: dir, arguments: args, stdin: input, policy: policy, kind: kind, trusted: trusted), onEvent: on)
}
func alive(_ pid: pid_t) -> Bool { kill(pid, 0) == 0 }
final class Box<T>: @unchecked Sendable { private let l = NSLock(); private var v: T; init(_ v: T) { self.v = v }
    var value: T { get { l.withLock { v } } set { l.withLock { v = newValue } } }
    func update(_ f: (inout T) -> Void) { l.withLock { f(&v) } } }
