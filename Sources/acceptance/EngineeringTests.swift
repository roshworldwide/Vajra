import Foundation
import MasteryCore

/// A prepared history with one bad revision, a regression test, a minimal fix and a conflict, all in a disposable folder.
@Sendable func a38() async {
    let g = Group(id: "A38"), fm = FileManager.default
    let real = Paths.ensure(disposable.appending(path: "Learner’s real $repo \"01\"")); let marker = real.appending(path: "work.py"); try? "keep = True\n".write(to: marker, atomically: true, encoding: .utf8)
    let good = "def total(xs):\n    t = 0\n    for x in xs:\n        t += x\n    return t\n", bad = "def total(xs):\n    t = 0\n    for x in xs[1:]:\n        t += x\n    return t\n"
    let h = (1...6).map { i in Lab.Commit(message: "r\(i)", files: ["sum.py": i < 4 ? good : bad, "log.txt": "r\(i)\n"]) }
    guard let b = try? await LabBench(id: "A38", files: ["sum.py": bad, "log.txt": "r6\n"], history: h, root: disposable.appending(path: "labs")) else { await g.check("a disposable working copy is created", false); return }
    let log = await b.log(); await g.equal("one commit for each prepared revision, with no extra", log.map(\.message), ["r6", "r5", "r4", "r3", "r2", "r1"])
    let tracked = await b.git(["ls-files"]).out.split(separator: "\n").map(String.init); await g.equal("the files are really in the history", tracked.sorted(), ["log.txt", "sum.py"])
    await g.check("a fresh copy has no pending change", await b.diff().isEmpty)
    var lo = 0, hi = log.count - 1, looked = 0; let chron = Array(log.reversed())
    while lo + 1 < hi { let mid = (lo + hi) / 2; looked += 1; let d = await b.checkout(chron[mid].id); let broken = d.flatMap { try? String(contentsOf: $0.appending(path: "sum.py"), encoding: .utf8) }?.contains("[1:]") == true; if let d { try? fm.removeItem(at: d) }; if broken { hi = mid } else { lo = mid } }
    await g.check("bisecting finds the first bad revision", chron[hi].message == "r4" && looked <= 3, "\(chron[hi].message) after \(looked)")
    let test = "from sum import total\nok = total([5, 2]) == 7 and total([]) == 0\nprint('PASS total' if ok else 'FAIL total: the first value is lost')\nraise SystemExit(0 if ok else 1)\n"
    let before = await b.check(test, timeout: 10); await g.check("the regression test fails first", before.verdict == .wrongAnswer && before.lines.first?.reason == "the first value is lost", before.log)
    try? b.write(["sum.py": good]); let after = await b.check(test, timeout: 10); await g.check("the minimal fix passes", after.ok, after.log)
    let diff = await b.diff(); await g.check("the diff shows exactly the changed line", diff.contains("-    for x in xs[1:]:") && diff.contains("+    for x in xs:") && !diff.contains("log.txt"), diff)
    await g.check("the fix is committed", await b.commit("Count the first value")); await g.check("nothing is pending afterwards", await b.diff().isEmpty)
    await b.git(["checkout", "-q", "-b", "other", "HEAD~1"]); try? b.write(["sum.py": good.replacingOccurrences(of: "xs:", with: "list(xs):")]); await b.commit("A second fix"); let m = await b.git(["merge", "main"])
    await g.check("a conflict is reported, not hidden", m.exitCode != 0 && b.read("sum.py").contains("<<<<<<<"), m.out + m.err); try? b.write(["sum.py": good]); await g.check("the conflict can be resolved", await b.commit("Resolve")); await g.check("the result still passes", await b.check(test, timeout: 10).ok)
    await g.equal("no remote exists", await b.git(["remote"]).out, ""); let push = await b.git(["push", "https://example.invalid/x.git", "main"]); await g.check("network transports are refused", push.exitCode != 0 && (push.err.contains("not allowed") || push.err.contains("transport")), push.err)
    for p in ["../escape.py", "/tmp/escape.py", ".git/hooks/post-commit", "a/../../escape.py", ""] { await g.check("path “\(p)” is refused", (try? b.write([p: "x"])) == nil) }
    try? fm.createSymbolicLink(at: b.folder.appending(path: "link"), withDestinationURL: real); await g.check("a planted link cannot redirect a write", (try? b.write(["link/work.py": "gone"])) == nil && (try? String(contentsOf: marker, encoding: .utf8)) == "keep = True\n")
    await g.check("the learner's own folder is untouched", (try? fm.contentsOfDirectory(atPath: real.path)) == ["work.py"])
}

/// A lost update shown by a fixed schedule, a bounded shutdown, and a pipeline that cannot hide a failure.
@Sendable func a40() async {
    let g = Group(id: "A40")
    func play(_ order: [Int], atomic: Bool) -> Int { var shared = 0, seen = [0, 0], at = [0, 0]; for w in order { if atomic { if at[w] == 0 { shared += 1 } } else if at[w] == 0 { seen[w] = shared } else { shared = seen[w] + 1 }; at[w] += 1 }; return shared }
    await g.equal("one after the other gives 2", play([0, 0, 1, 1], atomic: false), 2); await g.equal("the fixed bad schedule loses an update", play([0, 1, 0, 1], atomic: false), 1)
    var all = true; for m in 0..<16 { let o = (0..<4).map { m >> $0 & 1 }; if o.filter({ $0 == 0 }).count == 2, play(o, atomic: true) != 2 { all = false } }; await g.check("the repair holds in every schedule", all)
    let src = "import signal, sys\nn = 0\ndef stop(*_):\n    print('drained', n, flush=True)\n    sys.exit(0)\nsignal.signal(signal.SIGTERM, stop)\nprint('ready', flush=True)\nwhile True:\n    n += 1\n"
    let ready = Box(false), task = Task { await run("python", src, policy: .init(wall: 20), on: { if case .stdout(let s) = $0, s.contains("ready") { ready.value = true } }) }
    for _ in 0..<400 where !ready.value { try? await Task.sleep(for: .milliseconds(10)) }
    let t0 = Date(); task.cancel(); let r = await task.value
    await g.check("cancelling asks politely and ends in bounded time", ready.value && r.verdict == .cancelled && Date().timeIntervalSince(t0) < 2.5, "\(r.verdict) \(Date().timeIntervalSince(t0)) \(r.stdout)")
    var p = Pipeline.standard; await p.run { s in (s == "unit" ? false : s == "format" ? nil : true, 0.1, s) }
    let st = Dictionary(uniqueKeysWithValues: p.stages.map { ($0.id, $0.state) })
    await g.check("a failed stage stays visible", p.verdict == .failed && st["unit"] == .failed); await g.check("later stages are blocked, not green", st["integration"] == .blocked && st["package"] == .blocked); await g.check("an optional stage may be skipped", st["format"] == .skipped)
    var q = Pipeline.standard; await q.run { s in (s == "static" ? nil : true, 0.1, s) }; await g.check("a skipped required stage is never green", q.verdict == .blocked)
    var ran: [String] = []; await p.run(onlyFailed: true) { s in ran.append(s); return (true, 0.1, s) }; await g.check("only unfinished stages run again", !ran.contains("build") && ran.contains("unit") && p.verdict == .passed, "\(ran)")
}
