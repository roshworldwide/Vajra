import Foundation
import MasteryCore

setbuf(stdout, nil)
signal(SIGPIPE, SIG_IGN)
let root = URL(filePath: CommandLine.arguments[0]).deletingLastPathComponent()
let project = URL(filePath: #filePath).deletingLastPathComponent().deletingLastPathComponent().deletingLastPathComponent()
let disposable = FileManager.default.temporaryDirectory.appending(path: "cm-acceptance-\(getpid())")
Paths.overrideRoot = disposable
SupervisedProcess.guardPath = root.appending(path: "cmguard").path
TraceEngine.scriptURL = project.appending(path: "Resources/python/tracer.py")
TraceEngine.toolsURL = project.appending(path: "Resources/tracers")

let all: [(String, @Sendable () async -> Void)] = [("SNIP", snip), ("A02", a02), ("A03", a03), ("A04", a04), ("A05", a05), ("A06", a06), ("A09", a09), ("A10", a10), ("A18", a18), ("A19", a19), ("A21", a21), ("A30", a30), ("A36", a36), ("A37", a37), ("A38", a38), ("A40", a40), ("A42", a42), ("A43", a43), ("A46", a46), ("A50", a50), ("VIS", visual), ("STEP", stepping), ("STEP2", steppingDeep), ("THREAD", threading), ("PROJ", projects), ("SERV", serving), ("A01", a01), ("A07", a07), ("A08", a08), ("A11", a11), ("A13", a13), ("A17", a17), ("A20", a20), ("A22", a22), ("A23", a23), ("A24", a24), ("A25", a25), ("A26", a26), ("A27", a27), ("A28", a28), ("A29", a29), ("A31", a31), ("A32", a32), ("A34", a34), ("A39", a39), ("A41", a41), ("A44", a44), ("A45", a45), ("A47", a47), ("A49", a49), ("A51", a51), ("PLAN", plan)]
if CommandLine.arguments.contains("--list") { print(all.map(\.0).joined(separator: "\n")); exit(0) }
if let i = CommandLine.arguments.firstIndex(of: "--steps") { await showSteps(CommandLine.arguments[i + 1], CommandLine.arguments[i + 2]); exit(0) }
let only = CommandLine.arguments.dropFirst().map { $0.uppercased() }
let started = Date()
for (id, f) in all where only.isEmpty || only.contains(id) { let t = Date(); await f(); print("\(id)  \(String(format: "%.1f", Date().timeIntervalSince(t)))s") }
let e = await ledger.entries
let fails = e.filter { $0.outcome == .fail }.count, skips = e.filter { $0.outcome == .skip }.count
print("pass \(e.count - fails - skips)  fail \(fails)  skipped \(skips)  in \(String(format: "%.1f", Date().timeIntervalSince(started)))s")
try? FileManager.default.removeItem(at: disposable)
exit(fails == 0 ? 0 : 1)
