import Foundation
import MasteryCore

let contentRoot = project.appending(path: "Resources/content")
func scratch(_ n: String) -> URL { let u = disposable.appending(path: "\(n)-\(UUID().uuidString.prefix(6))"); try? FileManager.default.createDirectory(at: u, withIntermediateDirectories: true); return u }
extension TestClock { func pass(days: Double) { advance(days: days) } }

func a01() async {
    let g = Group(id: "A01"), root = scratch("fresh")
    guard let p = try? Profile(name: "Fresh", root: root) else { return await g.check("profile opens", false) }
    await g.check("a new profile is empty", p.attempts().isEmpty && p.notes().isEmpty && p.documents().isEmpty)
    let old = ProcessInfo.processInfo.environment["PATH"]; setenv("PATH", "/usr/bin:/bin", 1); defer { if let old { setenv("PATH", old, 1) } }
    let l = ToolLocator(), r = await l.locate(ToolSpec("python3")); await g.check("tools are found with Finder's short PATH", r != nil)
    await l.hide("python3", true)
    let runner = Runner(locator: l), py = await runner.execute(RunRequest(document: "x", language: "python", source: "print(1)")), c = await runner.execute(RunRequest(document: "y", language: "cpp", source: loops["cpp"]!("5")))
    await g.equal("a missing interpreter is reported", py.verdict, .missingTool); await g.equal("other languages keep working", c.stdout, "15\n")
    await g.check("the report says how to fix it", py.note.contains("python3"), py.note)
}

func a07() async {
    let g = Group(id: "A07"), dir = scratch("imported"), mark = dir.appending(path: "marker").path, fm = FileManager.default
    let hook = "open(\"\(mark)\", \"w\").write(\"ran\")\n"
    let r = await run("python", hook, trusted: false); await g.equal("untrusted code does not run", r.verdict, .untrusted)
    for (f, t) in [("Cargo.toml", "[package]\nname='x'\n"), ("build.rs", "fn main(){}"), ("package.json", "{\"scripts\":{\"postinstall\":\"touch \(mark)\"}}"), ("Makefile", "all:\n\ttouch \(mark)\n"), ("practice.py", hook)] { try? t.write(to: dir.appending(path: f), atomically: true, encoding: .utf8) }
    try? fm.createDirectory(at: dir.appending(path: ".vscode"), withIntermediateDirectories: true); try? "{\"tasks\":[]}".write(to: dir.appending(path: ".vscode/tasks.json"), atomically: true, encoding: .utf8)
    let plans = ProjectPlan.detect(dir); await g.equal("project files are recognised", Set(plans.map(\.marker)), ["Cargo.toml", "package.json", "Makefile"])
    let ws = scratch("ws"), items = Workspace.preview(from: dir, to: ws)
    await g.check("editor tasks are left out", items.first { $0.from == ".vscode" }?.status == "skipped folder")
    _ = try? Workspace.perform(items, from: dir, to: ws); try? FileManager.default.createSymbolicLink(at: dir.appending(path: "leak.txt"), withDestinationURL: URL(filePath: "/etc/hosts")); await g.equal("a link that leaves the folder is not followed", Workspace.preview(from: dir, to: ws).first { $0.from == "leak.txt" }?.status, "skipped outside link"); await g.check("the program was copied", fm.fileExists(atPath: ws.appending(path: "practice.py").path))
    var note = Note(title: "Runnable", body: "```python\n\(hook)```\n"); note.folder = "Test"
    if let p = try? Profile(name: "Trust", root: scratch("p")) { try? p.save(note); _ = p.notes() }
    await g.check("detecting, importing and noting ran nothing", !fm.fileExists(atPath: mark))
    let fp = plans.first { $0.marker == "Makefile" }!.fingerprint; try? "all:\n\techo changed\n".write(to: dir.appending(path: "Makefile"), atomically: true, encoding: .utf8)
    await g.check("an edited build file needs a new decision", ProjectPlan.detect(dir).first { $0.marker == "Makefile" }!.fingerprint != fp)
    await g.equal("after trust it runs", await run("python", hook + "print('ok')\n").stdout, "ok\n"); await g.check("and only then is the marker there", fm.fileExists(atPath: mark))
    var bad = LanguageRegistry.builtin[0]; bad.id = "evil"; bad.run = ["/bin/sh", "-c", "touch \(mark)2"]; let d = try! JSONEncoder().encode(bad)
    if let (_, why) = try? LanguageRegistry.decodeManifest(d) { await g.check("a shell manifest is refused", !why.isEmpty) }
    // The example printed in the guide is the one a person will copy, so it has to load and run exactly as written.
    let guide = (try? String(contentsOf: contentRoot.deletingLastPathComponent().deletingLastPathComponent().appending(path: "Docs/Guides/Adding a language.md"), encoding: .utf8)) ?? ""
    if let m = guide.firstMatch(of: /```json\n([\s\S]*?)```/), let (x, why) = try? LanguageRegistry.decodeManifest(Data(m.1.utf8)) {
        await g.equal("the guide's example has no problems", why, []); LanguageRegistry.activate([x]); let r = await LanguageHealth.probe(x); LanguageRegistry.activate([]); await g.check("the guide's example runs on this Mac", r.passed, r.detail)
    } else { await g.check("the guide's example loads", false) }
    let short = (try? LanguageRegistry.decodeManifest(Data(#"{"id":"x","name":"X"}"#.utf8)))?.1 ?? []
    await g.check("a file without its required parts is refused by name", short.contains("run is missing"), short.joined(separator: ", "))
    await g.check("a decoded manifest is not active", LanguageRegistry.shared.adapter("evil") == nil); LanguageRegistry.activate([bad]); await g.check("a refused manifest cannot be activated", LanguageRegistry.shared.adapter("evil") == nil)
    var good = LanguageRegistry.builtin[0]; good.id = "pythonx"; good.aliases = []; good.extensions = ["pyx1"]; LanguageRegistry.activate([good]); await g.check("a trusted extra language works", await LanguageHealth.probe(LanguageRegistry.shared.adapter("pythonx")!).passed); LanguageRegistry.activate([])
}

func a08() async {
    let g = Group(id: "A08"), sum = "import sys\nprint(sum(map(int, sys.stdin.read().split())))\n"
    let r = await TestLab.run([TestCase(name: "ok", input: "1 2\n", expected: "3"), TestCase(name: "bad", input: "1 2\n", expected: "4")], language: "python", source: sum)
    await g.equal("one pass, one fail", r.results.map(\.verdict), [.passed, .wrongAnswer])
    let t = await TestLab.run([TestCase(name: "slow", input: "", expected: "")], language: "python", source: "while True: pass\n"); await g.equal("timeout", t.verdict, .timeout)
    let ce = await TestLab.run((0..<9).map { TestCase(name: "\($0)", input: "", expected: "") }, language: "cpp", source: "int main( {"); await g.check("a compile error is one message, not nine failures", ce.build?.verdict == .compileError && ce.results.isEmpty, "\(ce.results.count)")
    let bad = await TestLab.run([TestCase(name: "x", input: "1", expected: "1")], language: "python", source: sum, checker: "this is not python ("); await g.equal("a broken checker is a tester error", bad.results.first?.verdict, .testerError)
    await g.check("CRLF is accepted", Comparison.lines.matches("a\r\nb\r\n", "a\nb")); await g.check("exact mode is exact", !Comparison.exact.matches("a \n", "a\n")); await g.check("trailing spaces are forgiven", Comparison.lines.matches("a  \n", "a\n"))
    await g.check("floats within tolerance", Comparison.floating.matches("0.3000000001", "0.3") && !Comparison.floating.matches("0.31", "0.3")); await g.check("NaN never matches", !Comparison.floating.matches("nan", "1"))
    let checker = "def check(inp, out, expected):\n    a, b = map(int, out.split())\n    return a + b == int(inp) and a > 0 and b > 0\n"
    if case .success(let ok) = await TestLab.check(checker, input: "10", output: "4 6", expected: "5 5") { await g.check("another right answer passes the checker", ok) } else { await g.check("checker ran", false) }
    if case .success(let ok) = await TestLab.check(checker, input: "10", output: "4 7", expected: "5 5") { await g.check("a wrong answer fails the checker", !ok) } else { await g.check("checker ran", false) }
    let gen = "lambda rng, i: f\"{rng.randint(1, 999)}\\n\"", a = await StressLab.generate(gen, seeds: 5..<9, oracle: sum), b = await StressLab.generate(gen, seeds: 5..<9, oracle: sum); await g.check("the same seeds give the same cases", a.map(\.input) == b.map(\.input) && a.count == 4)
    let ioDir = scratch("testio"), ioFile = ioDir.appending(path: "cases.json")
    let sample = [TestCase(id: "t1", name: "Small", input: "2 3\n", expected: "5\n", comparison: .lines), TestCase(id: "t2", name: "Float", input: "1\n", expected: "1.0\n", comparison: .floating, enabled: false)]
    do {
        try TestCaseIO.save(sample, to: ioFile)
        let back = try TestCaseIO.load(ioFile)
        await g.equal("exported test cases load back identical", back, sample)
    } catch { await g.check("exported test cases load back identical", false, error.localizedDescription) }
    var threwBad = false; do { _ = try TestCaseIO.decode(Data("{not json".utf8)) } catch { threwBad = true }
    await g.check("a broken test file is rejected", threwBad)
    var threwVer = false; do { _ = try TestCaseIO.decode(Data("{\"version\":99,\"cases\":[]}".utf8)) } catch { threwVer = true }
    await g.check("an unknown test file version is rejected", threwVer)
    var threwEmpty = false; do { _ = try TestCaseIO.decode(Data("{\"version\":1,\"cases\":[]}".utf8)) } catch { threwEmpty = true }
    await g.check("an empty test file list is rejected", threwEmpty)
    if let dup = try? TestCaseIO.decode(Data("{\"version\":1,\"cases\":[{\"id\":\"x\",\"name\":\"A\",\"input\":\"\",\"expected\":\"\",\"comparison\":\"lines\",\"enabled\":true,\"pinned\":false,\"hidden\":false},{\"id\":\"x\",\"name\":\"B\",\"input\":\"\",\"expected\":\"\",\"comparison\":\"lines\",\"enabled\":true,\"pinned\":false,\"hidden\":false}]}".utf8)) {
        await g.check("duplicate test ids are repaired on import", dup.count == 2 && dup[0].id != dup[1].id)
    } else { await g.check("duplicate test ids are repaired on import", false) }
}

func a11() async {
    let g = Group(id: "A11"), root = scratch("data"), fm = FileManager.default
    guard let p = try? Profile(name: "Data", root: root) else { return await g.check("opens", false) }
    var d = Doc(title: "draft.py", language: "python", body: "one"); try? p.save(d); d.body = "two, half typ"; d.revision = 1; try? p.save(d); try? p.snapshot(d, label: "Kept")
    let again = try? Profile(name: "Data", root: root); await g.equal("an unsaved draft survives a sudden end", again?.documents().first?.body, "two, half typ")
    let f = root.appending(path: "file.py"); var x = Doc(title: "file.py", language: "python", body: "mine"); try? Workspace.save(&x, to: f); try? "theirs".write(to: f, atomically: true, encoding: .utf8); x.body = "mine 2"
    do { try Workspace.save(&x, to: f); await g.check("an outside change is noticed", false) } catch let c as Workspace.Conflict { await g.equal("an outside change is noticed", c.disk, "theirs") } catch { await g.check("conflict type", false, "\(error)") }
    await g.equal("and is not overwritten", try? String(contentsOf: f, encoding: .utf8), "theirs"); await g.check("the draft stays marked unsaved", x.dirty)
    let ro = root.appending(path: "readonly"); try? fm.createDirectory(at: ro, withIntermediateDirectories: true); try? fm.setAttributes([.posixPermissions: 0o500], ofItemAtPath: ro.path)
    do { try Workspace.save(&x, to: ro.appending(path: "n.py")); await g.check("a failed save is reported", false) } catch { await g.check("a failed save is reported", x.dirty) }; try? fm.setAttributes([.posixPermissions: 0o700], ofItemAtPath: ro.path)
    // A real full disk: a tiny disk image, filled up.
    let img = root.appending(path: "tiny.dmg"), mnt = root.appending(path: "tiny"); try? fm.createDirectory(at: mnt, withIntermediateDirectories: true)
    func hd(_ a: [String]) async -> ProcessOutcome { await SupervisedProcess(ProcessSpec("/usr/bin/hdiutil", a, environment: ToolLocator.baseEnvironment, directory: root, wall: 60)).run() }
    if await hd(["create", "-size", "2m", "-fs", "HFS+", "-volname", "tiny", img.path]).exitCode == 0, await hd(["attach", img.path, "-nobrowse", "-mountpoint", mnt.path]).exitCode == 0 {
        let t = mnt.appending(path: "w.py"); var y = Doc(title: "w.py", language: "python", body: "safe"); try? Workspace.save(&y, to: t); _ = fm.createFile(atPath: mnt.appending(path: "fill").path, contents: nil)
        if let h = try? FileHandle(forWritingTo: mnt.appending(path: "fill")) { while (try? h.write(contentsOf: Data(count: 4096))) != nil {}; try? h.close() }
        y.body = String(repeating: "x", count: 400_000); do { try Workspace.save(&y, to: t); await g.check("a full disk is reported", false) } catch { await g.check("a full disk is reported", y.dirty) }; await g.equal("the old file is whole", try? String(contentsOf: t, encoding: .utf8), "safe"); _ = await hd(["detach", mnt.path, "-force"])
    } else { await g.skip("full disk", "a disk image could not be made here") }
    // An older database, with rows, brought forward.
    let old = root.appending(path: "old.sqlite"); if let v1 = try? Database(url: old, migrateTo: 1) { _ = try? v1.run("INSERT INTO events VALUES('e1',1,'attempt','B00-E01','{}')"); _ = try? v1.run("INSERT INTO kv VALUES('k','[5]')"); await g.equal("the fixture is version 1", v1.version, 1) }
    if let v = try? Database(url: old) { await g.equal("migrated", v.version, Database.schemaVersion); await g.equal("rows kept", (try? v.query("SELECT COUNT(*) n FROM events"))?.first?["n"]?.int, 1); await g.equal("healthy", v.integrity(), "ok") } else { await g.check("migrated", false) }
    var a = Note(title: "First", body: "See [[Second]]"); a.tags = ["loops"]; let b = Note(title: "Second", body: "Back"); try? p.save(a); try? p.save(b); try? p.save(cases: [TestCase(name: "c", input: "1", expected: "2")], owner: "doc"); for i in 0..<4 { try? p.save(att("E\(i)", Double(i * 2))) }
    let dst = root.appending(path: "b.codemastery"); do { _ = try Backup.export(p, to: dst); let q = try Backup.restore(dst, as: "Back", root: root)
        await g.check("notes, links and tags return", q.backlinks(to: b).map(\.title) == ["First"] && q.notes().first { $0.title == "First" }?.tags == ["loops"]); await g.equal("tests return", q.cases(owner: "doc").map(\.expected), ["2"]); await g.equal("history returns", q.revisions(document: d.id).map(\.body), p.revisions(document: d.id).map(\.body))
        await g.equal("the schedule is the same", q.skillStates().mapValues(\.due), p.skillStates().mapValues(\.due))
        do { _ = try Backup.restore(dst, as: "Back", root: root); await g.check("an existing profile is never replaced", false) } catch { await g.check("an existing profile is never replaced", true) }
        try "x".write(to: dst.appending(path: "notes/\(a.id).md"), atomically: true, encoding: .utf8); do { _ = try Backup.verify(dst); await g.check("a changed backup is refused", false) } catch { await g.check("a changed backup is refused", true) }
    } catch { await g.check("export and restore", false, "\(error)") }
    do { try p.clear("notes"); await g.check("clearing notes leaves progress", p.notes().isEmpty && p.attempts().count == 4) } catch { await g.check("clear", false, "\(error)") }
}

func a22() async {
    let g = Group(id: "A22"), want = "7 12\n"
    for (n, l, ok) in [("one order", ["a = 3", "b = 4", "s = a + b", "p = a * b", "print(s, p)"], true), ("an equivalent order", ["b = 4", "a = 3", "p = a * b", "s = a + b", "print(s, p)"], true), ("a dependency broken", ["a = 3", "s = a + b", "b = 4", "p = a * b", "print(s, p)"], false)] {
        let r = await run("python", l.joined(separator: "\n") + "\n"); await g.equal(n, r.verdict == .passed && r.stdout == want, ok); if !ok { await g.check("the feedback names the line and the missing name", r.diagnostics.first?.line == 2 && r.stderr.contains("'b'"), "\(r.diagnostics.first?.line ?? -1)") } }
    let cases = [TestCase(name: "a", input: "5\n1 5 2 5 3\n", expected: "5"), TestCase(name: "b", input: "1\n-4\n", expected: "-4")]
    for (n, s) in [("sorting", "input()\nprint(sorted(map(int, input().split()))[-1])\n"), ("scanning", "input()\nbest = None\nfor x in map(int, input().split()):\n    if best is None or x > best: best = x\nprint(best)\n"), ("a heap", "import heapq\ninput()\nprint(heapq.nlargest(1, map(int, input().split()))[0])\n")] { await g.check("\(n) is accepted by the same tests", await TestLab.run(cases, language: "python", source: s).allPassed) }
}

func a23() async {
    let g = Group(id: "A23"); guard let c = try? ContentStore(root: contentRoot), let e = c.index.exercises.first(where: { x in x.slot == "guided" && x.id.hasPrefix("B02") }).flatMap({ c.exercise($0.id) }), let k = try? c.sealed(exercise: e.id, for: .judging) else { return await g.check("content", false) }
    var broke = 0; for w in k.wrong.prefix(2) { let r = await StressLab.run(candidate: w.code, language: "python", sealed: k, exercise: e, count: 200); if let f = r.failure { broke += 1; let a = await run("python", w.code, .text(f.input)), b = await run("python", k.oracle, .text(f.input)); await g.check("the counterexample for “\(w.label)” really separates them", a.verdict != .passed || !Comparison.lines.matches(a.stdout, b.stdout)) } }
    await g.equal("both wrong programs are broken", broke, min(2, k.wrong.count))
    let r = await StressLab.run(candidate: k.solution, language: "python", sealed: k, exercise: e, count: 40); await g.check("finding nothing is never called a proof", r.failure == nil && r.summary.contains("not a proof"), r.summary)
}

func a24() async {
    let g = Group(id: "A24"), judge = """
    import random, sys
    random.seed(int(sys.argv[1])); secret = random.randint(1, 100)
    for _ in range(8):
        line = sys.stdin.readline().split()
        if len(line) != 2 or line[0] not in ("ask", "answer"): print("expected ask or answer", file=sys.stderr); sys.exit(2)
        x = int(line[1])
        if line[0] == "answer": sys.exit(0 if x == secret else 1)
        print("low" if x < secret else "high" if x > secret else "equal", flush=True)
    print("more than 8 messages", file=sys.stderr); sys.exit(1)

    """
    let good = "lo, hi = 1, 100\nwhile lo < hi:\n    m = (lo + hi) // 2\n    print('ask', m, flush=True)\n    r = input()\n    if r == 'low': lo = m + 1\n    else: hi = m\nprint('answer', lo, flush=True)\n"
    let a = await InteractiveJudge.run(interactor: judge, seed: 7, language: "python", source: good); await g.equal("a legal exchange is accepted", a.end, .accepted); let b = await InteractiveJudge.run(interactor: judge, seed: 7, language: "python", source: good); await g.equal("a replay is identical", a.transcript.map(\.text), b.transcript.map(\.text))
    await g.equal("a bad command", await InteractiveJudge.run(interactor: judge, seed: 1, language: "python", source: "print('hello', 5, 6, flush=True)\ninput()\n").end, .protocolError); await g.equal("a program that stops early", await InteractiveJudge.run(interactor: judge, seed: 1, language: "python", source: "raise SystemExit(3)\n").end, .crashed)
    await g.equal("too many questions", await InteractiveJudge.run(interactor: judge, seed: 1, language: "python", source: "while True:\n    print('ask', 1, flush=True)\n    input()\n").end, .wrong)
    let idle = await InteractiveJudge.run(interactor: judge, seed: 1, language: "python", source: "import sys\nsys.stdout.write('ask 5\\n')\nsys.stdin.readline()\n", idle: 1); await g.check("a missing flush is noticed", idle.end == .idle && idle.message.lowercased().contains("flush"), "\(idle.end) \(idle.message)")
    let stop = Box<(@Sendable () -> Void)?>(nil), t = Task { await InteractiveJudge.run(interactor: judge, seed: 1, language: "python", source: "import time\ntime.sleep(30)\n", idle: 25, onStart: { stop.value = $0 }) }; for _ in 0..<100 where stop.value == nil { try? await Task.sleep(for: .milliseconds(20)) }; try? await Task.sleep(for: .milliseconds(200)); stop.value?(); let c = await t.value; await g.equal("cancelling works", c.end, .cancelled)
    try? await Task.sleep(for: .milliseconds(300)); await g.check("both programs have ended every time", (a.pids + idle.pids + c.pids).filter { $0 > 0 }.allSatisfy { !alive($0) } && c.pids.count == 2, "\(c.pids)")
}

func a25() async {
    let g = Group(id: "A25"), t0 = day0; func ev(_ m: Double, _ k: ContestEvent.Kind, _ p: Int? = nil, _ v: Verdict? = nil, pts: Double? = nil) -> ContestEvent { ContestEvent(at: t0 + m * 60, kind: k, problem: p, points: pts, verdict: v) }
    let short = ContestProfile.all.first { $0.scoring == .solvedPenalty && $0.minutes > 0 }!, part = ContestProfile.all.first { $0.scoring == .partial }!
    var c = Contest(profile: short, items: ["a", "b", "c"]); c.events = [ev(0, .start), ev(5, .submit, 0, .wrongAnswer), ev(10, .submit, 0, .passed), ev(20, .submit, 1, .passed), ev(25, .submit, 2, .wrongAnswer)]
    let r = c.score(); await g.equal("two solved", r.solved, 2); await g.equal("wrong tries count only on solved problems", r.penalty, 10 + 20 + Double(short.wrongPenaltyMinutes))
    var late = c; late.events.append(ev(Double(short.minutes) + 30, .submit, 2, .passed)); await g.equal("solving after the end does not change the result", late.score().solved, 2)
    var s = c; s.events = [ev(0, .start), ev(10, .sleep), ev(70, .wake), ev(75, .submit, 0, .passed)]; await g.equal("sleep does not use up the clock", s.elapsed(at: t0 + 75 * 60), 15 * 60); await g.equal("restored from disk with the same clock", (try? JSONDecoder().decode(Contest.self, from: JSONEncoder().encode(s)))?.elapsed(at: t0 + 75 * 60), 15 * 60)
    var p = Contest(profile: part, items: ["a"]); p.events = [ev(0, .start), ev(3, .submit, 0, .wrongAnswer, pts: 40), ev(8, .submit, 0, .wrongAnswer, pts: 30)]; await g.equal("the best partial score is kept", p.score().points, 40)
    var x = Contest.Row(), y = x, z = x; x.solved = 2; x.penalty = 50; y = x; z.solved = 1; z.penalty = 5; await g.equal("equal results share a place", Contest.ranks([x, y, z]), [1, 1, 3])
}

func a26() async {
    let g = Group(id: "A26"), head = "platform,handle,event_id,name,date,rating,rank\n"
    let one = ExternalHistory.importCSV(head + "alpha,me,1,Round 1,2026-01-05,1200,300\nalpha,me,2,Round 2,2026-02-05,,50\n", existing: []); await g.equal("two rows", one.added.count, 2); await g.equal("one is unrated", one.unrated, 1)
    let two = ExternalHistory.importCSV(head + "alpha,me,1,Round 1,2026-01-05,1200,300\nalpha,me,1,Round 1,2026-01-05,1250,300\nalpha,me,x\nalpha,me,4,R,not a date,1300,1\n", existing: one.added)
    await g.check("duplicates are not counted twice", two.added.isEmpty && two.duplicates >= 1, "\(two)"); await g.check("a changed row is shown, not merged", !two.changed.isEmpty); await g.check("broken rows are named", two.rejected.count == 2, "\(two.rejected)")
    await g.equal("the latest official rating", ExternalHistory.current(one.added, platform: "alpha"), "1200"); await g.equal("no rating means Unrated", ExternalHistory.current([], platform: "alpha"), "Unrated")
}

func a29() async {
    let g = Group(id: "A29"); guard let p = try? Profile(name: "Fix", root: scratch("fix")) else { return }
    let a = att("B02-E01", 0, ok: true); try? p.save(a); await g.equal("counted as independent", p.skillStates().values.first?.status, .independent)
    try? p.correct(.init(attempt: a.id, outsideHelp: true, reason: "A friend told me the idea.")); await g.check("the correction changes what comes next", p.skillStates().values.first?.status != .independent)
    await g.equal("the original attempt is still there, unchanged", p.events("attempt", as: Attempt.self).first?.outsideHelp, false); await g.equal("the reason is kept", p.events("correction", as: Profile.Correction.self).first?.reason, "A friend told me the idea.")
    var m = MistakeRecord(title: "Off by one", category: "boundary", language: "python", created: day0); try? p.save(m); m.category = "state"; try? p.save(m); await g.equal("a corrected cause is used", p.mistakes().map(\.category), ["state"]); await g.equal("both versions are on record", p.count("mistake"), 2)
}

func a31() async {
    let g = Group(id: "A31"), root = scratch("two"), fm = FileManager.default; guard let a = try? Profile(name: "Asha", root: root), let b = try? Profile(name: "Guest", root: scratch("guest")) else { return }
    try? a.save(Note(title: "Private", body: "x")); try? a.save(att("B02-E01", 0)); await g.check("nothing is shared between learners", b.notes().isEmpty && b.attempts().isEmpty)
    let src = scratch("src"), dst = scratch("dst"); for f in ["a.py", "b.py"] { try? "print(1)\n".write(to: src.appending(path: f), atomically: true, encoding: .utf8) }; try? "print(9)\n".write(to: dst.appending(path: "a.py"), atomically: true, encoding: .utf8)
    if let m = try? Workspace.perform(Workspace.preview(from: src, to: dst), from: src, to: dst) { await g.equal("both versions are kept", try? String(contentsOf: dst.appending(path: "a.py"), encoding: .utf8), "print(9)\n"); try? "print(2)\n".write(to: dst.appending(path: "b.py"), atomically: true, encoding: .utf8); let u = try? Workspace.undo(m); await g.check("undo removes only untouched copies", u?.removed == 1 && u?.kept == 1 && fm.fileExists(atPath: dst.appending(path: "b.py").path), "\(String(describing: u))"); await g.check("the originals are still there", fm.fileExists(atPath: src.appending(path: "a.py").path)) } else { await g.check("import", false) }
    let (x, why) = Extras.load(contentRoot); await g.check("the reference shelf opens offline", x.reference.count >= 30 && x.glossary.count >= 100, why ?? "\(x.reference.count) pages, \(x.glossary.count) words")
}

func a32() async {
    let g = Group(id: "A32"), clock = TestClock(day0); guard let p = try? Profile(name: "Clock", root: scratch("clock"), clock: clock) else { return }
    func solve(_ i: String, _ f: String, _ s: String, ok: Bool = true) { var a = Attempt(item: i, family: f, skill: "two-pointers", slot: s, at: clock.now(), zone: "Asia/Kolkata", session: "\(Int(clock.now().timeIntervalSince1970 / 86400))", outcome: ok ? .passed : .failed, digest: "\(i)-\(ok)-\(clock.now())"); a.simulated = true; try? p.save(a) }
    solve("a", "f1", "guided", ok: false); try? p.save(MistakeRecord(title: "Moved the wrong end", category: "invalid assumption", item: "a", language: "python", created: clock.now())); await g.equal("a miss is learning", p.skillStates()["two-pointers"]?.status, .learning)
    clock.pass(days: 1); solve("b", "f2", "guided"); await g.equal("first unaided pass", p.skillStates()["two-pointers"]?.status, .independent); let due1 = p.skillStates()["two-pointers"]!.due!; await g.equal("due the next day", Scheduler.daysOverdue(due1, now: clock.now(), zone: "Asia/Kolkata"), -1)
    clock.pass(days: 8); solve("c", "f3", "transfer"); let s = p.skillStates()["two-pointers"]!; await g.check("a late pass in a new setting is kept", s.transferSuccess != nil && s.delayedSuccess != nil, "\(s.status)"); await g.check("the next date moved out", s.due! > due1)
    await g.equal("ledger and record agree", p.attempts().count, 3); await g.check("simulated time is marked", p.attempts().allSatisfy(\.simulated)); await g.equal("the notebook has the mistake", p.mistakes().count, 1)
}
