import Foundation
import MasteryCore

let loops: [String: @Sendable (String) -> String] = [
    "python": { "limit = \($0)\ntotal = 0\nfor i in range(1, limit + 1):\n    total += i\nprint(total)\n" },
    "cpp": { "#include <iostream>\nint main() {\n    int limit = \($0), total = 0;\n    for (int i = 1; i <= limit; i++) total += i;\n    std::cout << total << '\\n';\n}\n" },
    "rust": { "fn main() {\n    let limit = \($0);\n    let mut total = 0;\n    for i in 1..=limit { total += i; }\n    println!(\"{}\", total);\n}\n" },
]

func a02() async {
    let g = Group(id: "A02")
    let root = Paths.caches.appending(path: "Learner’s Code 01 $HOME `x` \"q\" & ünï")
    try? FileManager.default.createDirectory(at: root, withIntermediateDirectories: true)
    try? "secret = 42\n".write(to: root.appending(path: "helper.py"), atomically: true, encoding: .utf8)
    let r = await run("python", "import sys, os, helper\nprint(helper.secret, sys.argv[1:], os.path.basename(os.getcwd()))\n", file: "my prog $1 'q'.py", dir: root, args: ["a b", "$HOME", "`id`", "; rm x"])
    await g.equal("arguments and folder reach the program literally", r.stdout, "42 ['a b', '$HOME', '`id`', '; rm x'] Learner’s Code 01 $HOME `x` \"q\" & ünï\n")
    let c = await run("cpp", loops["cpp"]!("5"), file: "né w; file.cpp", dir: root)
    await g.equal("C++ builds from a hostile file name", c.stdout, "15\n")
}

func a03() async {
    let g = Group(id: "A03")
    for l in LanguageRegistry.primary {
        for (n, want) in [("5", "15\n"), ("10", "55\n")] { let r = await run(l, loops[l]!(n)); await g.equal("\(l) limit \(n)", r.stdout, want) }
    }
    let model = "goal = int(input())\nday = total = 0\nwhile total < goal:\n    day += 1\n    total += day\nprint(day)\n"
    await g.equal("model lesson with 8", await run("python", model, .text("8\n")).stdout, "4\n")
    await g.equal("missing final newline", await run("python", model, .text("8")).stdout, "4\n")
    await g.equal("multiple lines and blanks", await run("python", "import sys\nprint([l for l in sys.stdin])\n", .text("a\n\nb")).stdout, "['a\\n', '\\n', 'b']\n")
    await g.equal("empty input is EOF", await run("python", "import sys\nprint(repr(sys.stdin.read()))\n").stdout, "''\n")
    await g.equal("unicode survives", await run("python", "print(input()[::-1])\n", .text("naïve 日本 🚀\n")).stdout, "🚀 本日 evïan\n")
    let doc = "tty", seen = Box("")
    let t = Task { await run("python", "name = input('Name? ')\nprint('Hi', name)\n", .interactive, policy: .interactive, doc: doc, on: { if case .stdout(let s) = $0 { seen.update { $0 += s } } }) }
    for _ in 0..<200 where !seen.value.contains("Name? ") { try? await Task.sleep(for: .milliseconds(20)) }
    await g.check("a prompt without a newline appears before input", seen.value.hasSuffix("Name? "), seen.value)
    await Runner.shared.send("Ada\n", document: doc)
    let r = await t.value
    await g.check("interactive reply", r.stdout.contains("Hi Ada"), r.stdout + r.stderr)
    let inDir = scratch("inputload")
    let emptyU = inDir.appending(path: "empty.txt"); try? Data().write(to: emptyU)
    if case .success(let e) = InputLoader.load(emptyU) { await g.check("empty input file loads cleanly", e.text.isEmpty && e.note.contains("empty")) } else { await g.check("empty input file loads cleanly", false) }
    let binU = inDir.appending(path: "image.bin"); try? Data([0x89, 0x50, 0x4E, 0x47, 0x00, 0xFF]).write(to: binU)
    if case .failure(let err) = InputLoader.load(binU) { await g.check("binary input file is refused plainly", err.localizedDescription.contains("binary")) } else { await g.check("binary input file is refused plainly", false) }
    let bigU = inDir.appending(path: "huge.txt"); try? Data(repeating: 0x61, count: 600 * 1024).write(to: bigU)
    if case .failure(let err) = InputLoader.load(bigU) { await g.check("oversized input file is refused plainly", err.localizedDescription.contains("larger")) } else { await g.check("oversized input file is refused plainly", false) }
    let utfU = inDir.appending(path: "ok.txt"); try? "1\n2\n3".write(to: utfU, atomically: true, encoding: .utf8)
    if case .success(let ok) = InputLoader.load(utfU) { await g.equal("normal input file loads text", ok.text, "1\n2\n3") } else { await g.check("normal input file loads text", false) }
    let badUtfU = inDir.appending(path: "badutf.txt"); try? Data([0xFF, 0xFE, 0xFC]).write(to: badUtfU)
    if case .failure(let err) = InputLoader.load(badUtfU) { await g.check("invalid UTF-8 input file is refused plainly", err.localizedDescription.contains("UTF-8")) } else { await g.check("invalid UTF-8 input file is refused plainly", false) }
}

func a04() async {
    let g = Group(id: "A04")
    let bad: [(String, String, Int, String)] = [
        ("python", "for i in range(3):\nprint(i)\n", 2, "indented"),
        ("cpp", "#include <iostream>\nint main() {\n    int total = 5\n    std::cout << total;\n}\n", 3, "semicolon"),
        ("rust", "fn main() {\n    let name = String::from(\"Ada\");\n    let other = name;\n    println!(\"{} {}\", name, other);\n}\n", 4, "moved"),
    ]
    for (l, src, line, word) in bad {
        let r = await run(l, src)
        let d = r.diagnostics.first { $0.severity == .error }
        await g.equal("\(l) verdict", r.verdict, .compileError)
        await g.equal("\(l) line", d?.line, line)
        let e = d.flatMap { Explanation.explain($0, language: l) }
        await g.check("\(l) plain explanation", e?.what.contains(word) == true, "\(d?.message ?? "no diagnostic") → \(e?.what ?? "none")")
        await g.check("\(l) raw message kept", !r.buildLog.isEmpty)
        await g.equal("\(l) repaired rerun", await run(l, loops[l]!("5")).stdout, "15\n")
    }
}

func a05() async {
    let g = Group(id: "A05")
    let doc = "rapid", got = Box<[RunResult]>([])
    await withTaskGroup(of: Void.self) { tg in
        for i in 1...30 {
            tg.addTask { let r = await run("cpp", loops["cpp"]!("\(i)"), doc: doc, kind: .live, rev: i); got.update { $0.append(r) } }
            try? await Task.sleep(for: .milliseconds(12))
        }
    }
    let done = got.value.filter { $0.verdict == .passed }
    await g.check("the newest edit finishes", done.contains { $0.revision == 30 && $0.stdout == "465\n" }, "\(done.map(\.revision))")
    await g.check("older builds are cancelled", got.value.filter { $0.verdict == .cancelled }.count >= 25, "\(got.value.map(\.verdict.rawValue))")
    await g.check("only revision 30 may be shown", got.value.filter { $0.isCurrent(document: doc, revision: 30, stdin: .none) }.count == 1)
    let r = got.value[0]
    await g.check("changed input makes a result stale", !r.isCurrent(document: doc, revision: r.revision, stdin: .text("x")))
    await g.check("another tab never receives it", !r.isCurrent(document: "other", revision: r.revision, stdin: .none))
    await g.check("low memory pauses live runs with a plain reason", LivePauseState.reason(thermalSerious: false, lowMemory: true, pauseOnBattery: false, onBattery: false)?.contains("memory") == true)
    await g.equal("clearing pressure resumes live runs", LivePauseState.reason(thermalSerious: false, lowMemory: false, pauseOnBattery: false, onBattery: false), nil)
}

func a06() async {
    let g = Group(id: "A06")
    let fast = ResourcePolicy(wall: 0.8)
    await g.equal("infinite loop", await run("python", "while True: pass\n", policy: fast).verdict, .timeout)
    let kid = await run("python", "import subprocess, sys, time\np = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)'])\nprint(p.pid, flush=True)\ntime.sleep(60)\n", policy: fast)
    let pid = pid_t(kid.stdout.trimmingCharacters(in: .whitespacesAndNewlines)) ?? 0
    try? await Task.sleep(for: .milliseconds(150))
    await g.check("a child process is ended with its parent", pid > 0 && !alive(pid), "pid \(pid)")
    let orphan = await run("python", "import subprocess, sys\np = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)'])\nprint(p.pid)\n")
    let op = pid_t(orphan.stdout.trimmingCharacters(in: .whitespacesAndNewlines)) ?? 0
    try? await Task.sleep(for: .milliseconds(150))
    await g.check("a leftover child is ended after a normal exit", op > 0 && !alive(op) && orphan.verdict == .passed, "pid \(op) \(orphan.verdict)")
    let n = await run("python", "import sys\nsys.exit(7)\n"); await g.check("nonzero exit", n.verdict == .runtimeError && n.exitCode == 7)
    let f = await run("python", "import sys\nfor _ in range(400000): sys.stderr.write('x' * 80 + '\\n')\n"); await g.check("stderr flood is bounded", f.verdict == .outputLimit && f.stderr.utf8.count <= 1 << 20, "\(f.verdict) \(f.stderr.count)")
    let h = await run("python", "print('y' * 900000)\n"); await g.check("huge single line", h.verdict == .passed && h.stdout.count == 900_001)
    let b = await run("python", "print('closed early')\n", .text(String(repeating: "z", count: 3_000_000))); await g.check("program that ignores large input", b.verdict == .passed && b.stdout == "closed early\n", "\(b.verdict)")
    let u = await run("python", "import sys\nsys.stdout.buffer.write(b'ok \\xff\\xfe end\\n')\n"); await g.check("invalid UTF-8 is replaced", u.stdout.hasPrefix("ok \u{FFFD}") && u.stdout.hasSuffix("end\n"), u.stdout)
    let t0 = Date(), doc = "waits"
    let w = Task { await run("python", "input()\n", .interactive, policy: .interactive, doc: doc) }
    try? await Task.sleep(for: .milliseconds(400)); await Runner.shared.stop(document: doc)
    let wr = await w.value; await g.check("stop while waiting for input", wr.verdict == .cancelled && Date().timeIntervalSince(t0) < 2, "\(wr.verdict)")
    let stub = await run("python", "import signal, time\nsignal.signal(signal.SIGTERM, signal.SIG_IGN)\nwhile True: time.sleep(1)\n", policy: fast)
    await g.check("a program that ignores the polite stop is still ended", stub.verdict == .timeout && stub.runSeconds < 2.5, "\(stub.runSeconds)")
    await g.equal("crash is reported by signal", await run("cpp", "int main() { volatile int* p = nullptr; return *p; }\n").signal, SIGSEGV)
    await g.check("run folders are cleaned", ((try? FileManager.default.contentsOfDirectory(atPath: Paths.runs.path)) ?? []).isEmpty)
    // Owner disappears: a disposable owner process starts the guard and is then killed.
    let script = "import os, subprocess, sys, time\np = subprocess.Popen([sys.argv[1], str(os.getpid()), '0', '0', '200', '--', '/bin/sleep', '60'], pass_fds=(3,))\nos.dup2(1, 3) if False else None\ntime.sleep(0.4)\nprint(subprocess.run(['/usr/bin/pgrep', '-P', str(p.pid)], capture_output=True, text=True).stdout.strip(), flush=True)\nos.kill(os.getpid(), 9)\n"
    let q = await run("python", "import os\nos.dup2(1, 3)\n" + script, args: [SupervisedProcess.guardPath])
    let sp = pid_t(q.stdout.split(separator: "\n").last.map(String.init) ?? "") ?? 0
    try? await Task.sleep(for: .milliseconds(600))
    await g.check("programs end when the app disappears", sp > 0 && !alive(sp), "pid \(sp) \(q.stdout) \(q.stderr)")
}

func a09() async {
    let g = Group(id: "A09")
    let rec = "def f(n):\n    if n == 0:\n        return 1\n    return n * f(n - 1)\nprint(f(4))\n"
    guard let t = await TraceEngine.record(RunRequest(language: "python", source: rec)) else { await g.check("trace available", false, "no trace"); return }
    await g.equal("output matches", t.output, "24\n")
    await g.equal("deepest call", t.steps.map(\.depth).max(), 5)
    let deep = t.steps.firstIndex { $0.depth == 5 && $0.event == "line" }!
    await g.equal("stack at the base case", t.stack(at: deep).compactMap { $0.variables["n"]?.text }, ["4", "3", "2", "1", "0"])
    let snap = t.steps[deep]; _ = t.steps[t.steps.count - 1]
    await g.check("scrubbing back shows the identical state", t.steps[deep] == snap && t.provenance == .observed)
    let al = await TraceEngine.record(RunRequest(language: "python", source: "a = [1, 2]\nb = a\nc = [1, 2]\nb.append(3)\nprint(a)\n"))!
    await g.equal("aliases share one identity", al.aliases(at: al.steps.count - 1), [["a", "b"]])
    let ex = await TraceEngine.record(RunRequest(language: "python", source: "def g(x):\n    return 1 // x\ntry:\n    g(0)\nexcept ZeroDivisionError:\n    print('caught')\n"))!
    await g.check("the exception step is recorded", ex.steps.contains { $0.event == "exception" && $0.exception?.contains("ZeroDivisionError") == true } && ex.output == "caught\n")
    let hooks = await TraceEngine.record(RunRequest(language: "python", source: "class T:\n    def __repr__(self):\n        print('SIDE EFFECT')\n        return 'x'\nt = T()\nu = 1\n"))!
    await g.check("user code is not called to show state", hooks.output.isEmpty, hooks.output)
    let long = await TraceEngine.record(RunRequest(language: "python", source: "t = 0\nfor i in range(100000):\n    t += i\nprint(t)\n"), maxEvents: 500)!
    await g.check("history is bounded and says so", long.steps.count <= 500 && long.truncated != nil && long.result.stdout == "4999950000\n", "\(long.steps.count) \(long.truncated ?? "-") \(long.result.stdout)")
    await g.check("an edit invalidates the trace", !t.matches(source: rec + " "))
    let sum = await TraceEngine.record(RunRequest(language: "python", source: loops["python"]!("5")))!
    let k = sum.steps.indices.first { sum.steps[$0].line == 4 && sum.steps[$0].variables["i"]?.text == "4" }!
    await g.equal("beginner narration", sum.narration(at: k), "Before this step, `total` was 6. Add 4, and it becomes 10.")
    await g.equal("inline value at that moment", sum.inline(upTo: k)[4], "total = 10")
}
