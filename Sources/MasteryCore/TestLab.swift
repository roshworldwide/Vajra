import Foundation

public enum Comparison: String, Codable, Sendable, CaseIterable {
    case exact, lines, tokens, floating, json
    public var title: String { switch self { case .exact: "Exact bytes"; case .lines: "Ignore trailing spaces"; case .tokens: "Compare words"; case .floating: "Numbers with tolerance"; case .json: "JSON structure" } }

    public func matches(_ actual: String, _ expected: String, tolerance: Double = 1e-6) -> Bool {
        switch self {
        case .exact: return Array(actual.utf8) == Array(expected.utf8)
        case .lines: return Self.norm(actual) == Self.norm(expected)
        case .tokens: return actual.split(whereSeparator: \.isWhitespace) == expected.split(whereSeparator: \.isWhitespace)
        case .floating:
            let a = actual.split(whereSeparator: \.isWhitespace), b = expected.split(whereSeparator: \.isWhitespace)
            return a.count == b.count && zip(a, b).allSatisfy { x, y in
                if let p = Double(x), let q = Double(y) { return p == q || abs(p - q) <= tolerance * max(1, abs(q)) }
                return x == y
            }
        case .json:
            guard let a = try? JSONSerialization.jsonObject(with: Data(actual.utf8), options: .fragmentsAllowed) as? NSObject,
                  let b = try? JSONSerialization.jsonObject(with: Data(expected.utf8), options: .fragmentsAllowed) as? NSObject else { return false }
            return a == b
        }
    }
    static func norm(_ s: String) -> [String] {
        var l = s.replacingOccurrences(of: "\r\n", with: "\n").components(separatedBy: "\n").map { String($0.reversed().drop(while: \.isWhitespace).reversed()) }
        while l.last?.isEmpty == true { l.removeLast() }
        return l
    }
    /// 1-based line and column of the first difference, for a focused explanation.
    public static func firstDifference(_ a: String, _ b: String) -> (line: Int, column: Int)? {
        let x = a.components(separatedBy: "\n"), y = b.components(separatedBy: "\n")
        for i in 0..<max(x.count, y.count) {
            let p = i < x.count ? x[i] : "", q = i < y.count ? y[i] : ""
            if p != q { return (i + 1, zip(p, q).prefix { $0 == $1 }.count + 1) }
        }
        return nil
    }
}

public struct TestCase: Codable, Sendable, Identifiable, Hashable {
    public var id: String, name: String, input: String, expected: String, comparison: Comparison, enabled: Bool, pinned: Bool, hidden: Bool
    public init(id: String = UUID().uuidString, name: String, input: String, expected: String, comparison: Comparison = .lines, enabled: Bool = true, pinned: Bool = false, hidden: Bool = false) {
        self.id = id; self.name = name; self.input = input; self.expected = expected; self.comparison = comparison; self.enabled = enabled; self.pinned = pinned; self.hidden = hidden
    }
}
public struct CaseResult: Sendable, Identifiable {
    public var id: String { test.id }
    public var test: TestCase, verdict: Verdict, actual: String, stderr: String, seconds: Double, peakMemory: Int, message: String
}
public struct SuiteResult: Sendable {
    public var results: [CaseResult], build: RunResult?, sourceDigest: String
    public var passed: Int { results.count { $0.verdict == .passed } }
    public var verdict: Verdict { build?.verdict == .compileError || build?.verdict == .missingTool || build?.verdict == .cancelled ? build!.verdict : results.first { $0.verdict != .passed }?.verdict ?? .passed }
    public var allPassed: Bool { build == nil && !results.isEmpty && results.allSatisfy { $0.verdict == .passed } }
}

public enum TestLab {
    /// The first case doubles as the build check, so a build error is one result rather than dozens of failures.
    public static func run(_ cases: [TestCase], language: String, source: String, fileName: String? = nil, directory: URL? = nil, document: String = "tests", checker: String? = nil,
                           tolerance: Double? = nil, policy: ResourcePolicy = .scratch, trusted: Bool = true, stopAtFirstFailure: Bool = false, progress: (@Sendable (CaseResult) -> Void)? = nil) async -> SuiteResult {
        var out: [CaseResult] = []
        for c in cases where c.enabled {
            if Task.isCancelled { break }
            let r = await Runner.shared.execute(RunRequest(session: "tests", document: document, language: language, source: source, fileName: fileName, workingDirectory: directory, stdin: .text(c.input), policy: policy, kind: .test, trusted: trusted))
            if [.compileError, .missingTool, .untrusted].contains(r.verdict) || (r.verdict == .cancelled && r.stdout.isEmpty) { return SuiteResult(results: out, build: r, sourceDigest: digest(source)) }
            var v = r.verdict, msg = r.note
            if v == .passed {
                if let checker {
                    switch await check(checker, input: c.input, output: r.stdout, expected: c.expected) {
                    case .success(let ok): v = ok ? .passed : .wrongAnswer; if !ok { msg = "The answer does not have the required properties." }
                    case .failure(let e): v = .testerError; msg = e.message
                    }
                } else if !(tolerance != nil ? Comparison.floating.matches(r.stdout, c.expected, tolerance: tolerance!) : c.comparison.matches(r.stdout, c.expected)) {
                    v = .wrongAnswer
                    if let d = Comparison.firstDifference(r.stdout, c.expected) { msg = "First difference at line \(d.line), column \(d.column)." }
                }
            }
            let cr = CaseResult(test: c, verdict: v, actual: r.stdout, stderr: r.stderr, seconds: r.runSeconds, peakMemory: r.peakMemory, message: msg)
            out.append(cr); progress?(cr)
            if stopAtFirstFailure && v != .passed { break }
        }
        return SuiteResult(results: out, build: nil, sourceDigest: digest(source))
    }

    public struct CheckerError: Error, Sendable { public var message: String }
    /// Runs reviewed checker code from the content pack: `check(inp, out, expected) -> bool`.
    public static func check(_ code: String, input: String, output: String, expected: String) async -> Result<Bool, CheckerError> {
        guard let py = await ToolLocator.shared.locate(ToolSpec("python3")) else { return .failure(.init(message: "Checking this answer needs Python, which was not found.")) }
        let driver = code + "\nimport json, sys\n_d = json.loads(sys.stdin.read())\nprint('OK' if check(_d['i'], _d['o'], _d['e']) else 'NO')\n"
        let dir = Paths.ensure(Paths.runs.appending(path: UUID().uuidString)); defer { try? FileManager.default.removeItem(at: dir) }
        let body = (try? JSONSerialization.data(withJSONObject: ["i": input, "o": output, "e": expected])) ?? Data()
        let o = await SupervisedProcess(ProcessSpec(py.path, ["-I", "-c", driver], environment: ToolLocator.baseEnvironment, directory: dir, input: .data(body), wall: 10)).run()
        let s = o.out.trimmingCharacters(in: .whitespacesAndNewlines)
        return s == "OK" ? .success(true) : s == "NO" ? .success(false) : .failure(.init(message: "The checker itself failed: \(o.err.suffix(200))"))
    }

    public static func cases(for e: Exercise, sealed: SealedExercise?) -> [TestCase] {
        let cmp: Comparison = e.float_tol != nil ? .floating : .lines
        if let s = sealed { return s.cases.enumerated().map { TestCase(id: "\(e.id)#\($0)", name: $0 < e.cases.count ? "Example \($0 + 1)" : "Case \($0 + 1)", input: $1.i, expected: $1.o, comparison: cmp, hidden: $0 >= e.cases.count) } }
        return e.cases.enumerated().map { TestCase(id: "\(e.id)#\($0)", name: "Example \($0 + 1)", input: $1.i, expected: $1.o, comparison: cmp) }
    }
}

public struct TestCaseIO {
    public struct File: Codable, Sendable {
        public var version: Int
        public var cases: [TestCase]
    }
    public struct Failure: Error, LocalizedError, Sendable, Equatable {
        public var errorDescription: String?
        public init(_ message: String) { self.errorDescription = message }
    }
    public static let maxBytes = 2 << 20
    public static func export(_ cases: [TestCase]) throws -> Data {
        let enc = JSONEncoder(); enc.outputFormatting = [.prettyPrinted, .sortedKeys]
        return try enc.encode(File(version: 1, cases: cases))
    }
    public static func save(_ cases: [TestCase], to url: URL) throws {
        try export(cases).write(to: url, options: .atomic)
    }
    public static func load(_ url: URL) throws -> [TestCase] {
        let vals = try? url.resourceValues(forKeys: [.isDirectoryKey, .fileSizeKey])
        guard vals?.isDirectory != true else { throw Failure("That is a folder, not a test file.") }
        if let size = vals?.fileSize, size > maxBytes { throw Failure("This test file is larger than 2 MB, so it was not opened.") }
        let data: Data
        do { data = try Data(contentsOf: url) } catch { throw Failure("Could not read this file. \(error.localizedDescription)") }
        return try decode(data)
    }
    public static func decode(_ data: Data) throws -> [TestCase] {
        guard data.count <= maxBytes else { throw Failure("This test file is larger than 2 MB, so it was not opened.") }
        guard !data.isEmpty else { throw Failure("This file is empty. No test cases were changed.") }
        let file: File
        do { file = try JSONDecoder().decode(File.self, from: data) }
        catch { throw Failure("This file is not a valid Code Mastery test file. No test cases were changed.") }
        guard file.version == 1 else { throw Failure("This test file uses version \(file.version), which this app cannot read. No test cases were changed.") }
        guard !file.cases.isEmpty else { throw Failure("This file has no test cases. Nothing was changed.") }
        var seen: Set<String> = []
        return file.cases.enumerated().map { i, c in
            var copy = c
            if copy.name.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty { copy.name = "Case \(i + 1)" }
            if copy.id.isEmpty || !seen.insert(copy.id).inserted { copy.id = UUID().uuidString }
            return copy
        }
    }
}

public enum InputLoader {
    public static let maxBytes = 512 * 1024
    public struct Loaded: Sendable, Equatable { public var text: String; public var byteCount: Int; public var note: String }
    public struct Failure: Error, LocalizedError, Sendable, Equatable {
        public var errorDescription: String?
        public init(_ message: String) { self.errorDescription = message }
    }
    public static func load(_ url: URL, limit: Int = maxBytes) -> Result<Loaded, Failure> {
        let vals = try? url.resourceValues(forKeys: [.isDirectoryKey, .fileSizeKey])
        guard vals?.isDirectory != true else { return .failure(.init("That is a folder. Choose a text file instead.")) }
        if let size = vals?.fileSize, size > limit {
            let mb = String(format: "%.1f MB", Double(size) / 1_048_576), cap = limit >= 1_048_576 ? "\(limit / 1_048_576) MB" : "\(limit / 1024) KB"
            return .failure(.init("This file is \(mb), which is larger than the \(cap) limit for typed program input."))
        }
        guard let data = try? Data(contentsOf: url) else { return .failure(.init("Could not read \(url.lastPathComponent).")) }
        guard data.count <= limit else {
            let cap = limit >= 1_048_576 ? "\(limit / 1_048_576) MB" : "\(limit / 1024) KB"
            return .failure(.init("This file is larger than the \(cap) limit for typed program input."))
        }
        if data.isEmpty { return .success(.init(text: "", byteCount: 0, note: "Loaded an empty file.")) }
        if data.contains(0) { return .failure(.init("\(url.lastPathComponent) looks like a binary file, not plain text.")) }
        guard let text = String(data: data, encoding: .utf8) else { return .failure(.init("\(url.lastPathComponent) is not readable UTF-8 text.")) }
        let lines = text.split(separator: "\n", omittingEmptySubsequences: false).count
        return .success(.init(text: text, byteCount: data.count, note: "Loaded \(lines) \(lines == 1 ? "line" : "lines") from \(url.lastPathComponent)."))
    }
}

/// Randomised comparison of a candidate with a trusted slow solution. Not finding a difference proves nothing.
public enum StressLab {
    public struct Report: Sendable {
        public var tried: Int, seconds: Double, failure: Failure?, note: String
        public struct Failure: Sendable { public var seed: Int, input: String, expected: String, actual: String, verdict: Verdict }
        public var summary: String { failure == nil ? "No difference in \(tried) small cases. That is evidence, not a proof." : "Smallest difference found, seed \(failure!.seed)." }
    }
    public static func generate(_ gen: String, seeds: Range<Int>, oracle: String) async -> [(seed: Int, input: String, expected: String)] {
        guard let py = await ToolLocator.shared.locate(ToolSpec("python3")) else { return [] }
        // The generator is content source such as `gen=lambda rng, i: …,` or a def. Both forms are recovered by name.
        let driver = """
        import io, json, random, re, sys, signal
        from math import *
        src, oracle, a, b = json.loads(sys.stdin.read())
        ns = {"random": random}
        exec("import random, math, itertools, string\\nfrom math import *", ns)
        s = src.strip()
        if s.startswith("def "):
            exec(s, ns); g = ns[re.match(r"def (\\w+)", s).group(1)]
        else:
            i = s.index("lambda"); s = s[i:]; g = None
            for end in range(len(s), 0, -1):
                try: g = eval(s[:end], ns); break
                except SyntaxError: continue
        out = []
        code = compile(oracle, "<oracle>", "exec")
        real = sys.stdout
        for k in range(a, b):
            t = g(random.Random(k * 7919 + 13), k % 12)
            if len(t) > 4000: continue
            sys.stdin, sys.stdout = io.TextIOWrapper(io.BytesIO(t.encode())), io.TextIOWrapper(io.BytesIO(), write_through=True)
            signal.alarm(4)
            try: exec(code, {"__name__": "__main__"}); r = sys.stdout.buffer.getvalue().decode()
            except SystemExit: r = sys.stdout.buffer.getvalue().decode()
            except BaseException: r = None
            finally: signal.alarm(0); sys.stdout = real
            if r is not None: out.append([k, t, r])
        print(json.dumps(out))
        """
        let dir = Paths.ensure(Paths.runs.appending(path: UUID().uuidString)); defer { try? FileManager.default.removeItem(at: dir) }
        let body = (try? JSONSerialization.data(withJSONObject: [gen, oracle, seeds.lowerBound, seeds.upperBound])) ?? Data()
        let o = await SupervisedProcess(ProcessSpec(py.path, ["-I", "-c", driver], environment: ToolLocator.baseEnvironment, directory: dir, input: .data(body), wall: 40, outputLimit: 16 << 20)).run()
        guard let arr = try? JSONSerialization.jsonObject(with: o.stdout) as? [[Any]] else { return [] }
        return arr.compactMap { r in guard let k = r[0] as? Int, let i = r[1] as? String, let e = r[2] as? String else { return nil }; return (k, i, e) }
    }
    public static func run(candidate: String, language: String, sealed: SealedExercise, exercise: Exercise, count: Int = 60, budget: Double = 25, progress: (@Sendable (Int) -> Void)? = nil) async -> Report {
        let t = ContinuousClock.now
        guard let gen = sealed.gen_src else { return Report(tried: 0, seconds: 0, failure: nil, note: "This exercise has no generator.") }
        let cases = await generate(gen, seeds: 0..<count, oracle: sealed.oracle).sorted { ($0.input.count, $0.seed) < ($1.input.count, $1.seed) }
        guard !cases.isEmpty else { return Report(tried: 0, seconds: seconds(since: t), failure: nil, note: "Stress testing needs Python for the generator and the slow solution.") }
        for (n, c) in cases.enumerated() {
            if Task.isCancelled || seconds(since: t) > budget { return Report(tried: n, seconds: seconds(since: t), failure: nil, note: "Stopped at the time budget.") }
            let s = await TestLab.run([TestCase(name: "seed \(c.seed)", input: c.input, expected: c.expected)], language: language, source: candidate, document: "stress", checker: sealed.checker, tolerance: exercise.float_tol, policy: ResourcePolicy(wall: 3))
            if let b = s.build { return Report(tried: n, seconds: seconds(since: t), failure: nil, note: b.verdict.title) }
            if let r = s.results.first, r.verdict != .passed {
                return Report(tried: n + 1, seconds: seconds(since: t), failure: .init(seed: c.seed, input: c.input, expected: c.expected, actual: r.actual, verdict: r.verdict), note: "")   // inputs are sorted by size, so this is the smallest of the batch
            }
            progress?(n + 1)
        }
        return Report(tried: cases.count, seconds: seconds(since: t), failure: nil, note: "")
    }
}

/// Runs a reviewed interactor against the learner's program with crossed pipes and an idle watchdog.
public enum InteractiveJudge {
    public struct Line: Sendable, Identifiable { public var id: Int, fromJudge: Bool, text: String }
    public enum End: String, Sendable { case accepted, wrong, protocolError, idle, cancelled, crashed, unavailable }
    public struct Report: Sendable { public var end: End, message: String, transcript: [Line], pids: [pid_t] }

    public static func run(interactor: String, seed: Int, language: String, source: String, idle: Double = 2, wall: Double = 20, onStart: (@Sendable (@escaping @Sendable () -> Void) -> Void)? = nil) async -> Report {
        guard let py = await ToolLocator.shared.locate(ToolSpec("python3")), let a = LanguageRegistry.shared.adapter(language), let spec = a.tools.first, let tool = await ToolLocator.shared.locate(spec) else { return Report(end: .unavailable, message: "The interactive judge needs Python and a runtime for your language.", transcript: [], pids: []) }
        let dir = Paths.ensure(Paths.runs.appending(path: UUID().uuidString)); defer { try? FileManager.default.removeItem(at: dir) }
        let src = dir.appending(path: a.fileName), exe = dir.appending(path: "program").path, judge = dir.appending(path: "interactor.py")
        try? source.write(to: src, atomically: false, encoding: .utf8); try? interactor.write(to: judge, atomically: false, encoding: .utf8)
        func fill(_ t: [String]) -> [String] { t.map { $0.replacingOccurrences(of: "{src}", with: src.path).replacingOccurrences(of: "{exe}", with: exe).replacingOccurrences(of: "{dir}", with: dir.path).replacingOccurrences(of: "{tool}", with: tool.path) } }
        if let b = a.build { let c = fill(b); let o = await SupervisedProcess(ProcessSpec(c[0], Array(c.dropFirst()), environment: ToolLocator.baseEnvironment, directory: dir, wall: 60)).run(); if !o.succeeded { return Report(end: .crashed, message: "Build error: " + o.err.prefix(300), transcript: [], pids: []) } }
        final class State: @unchecked Sendable {
            let lock = NSLock(); var lines: [Line] = [], last = Date(), mine: SupervisedProcess?, judge: SupervisedProcess?, partial = ["", ""], cancelled = false, idle = false, crashedFirst = false, judgeDone = false
            func add(_ j: Bool, _ s: String) { lock.withLock { last = Date(); let k = j ? 0 : 1; partial[k] += s; while let n = partial[k].firstIndex(of: "\n") { if lines.count < 5000 { lines.append(Line(id: lines.count, fromJudge: j, text: String(partial[k][..<n]))) }; partial[k] = String(partial[k][partial[k].index(after: n)...]) } } }
        }
        let st = State(), c = fill(a.run)
        let mine = SupervisedProcess(ProcessSpec(c[0], Array(c.dropFirst()).filter { $0 != "-u" }, environment: ToolLocator.baseEnvironment, directory: dir, input: .interactive, wall: wall)) { s, d in
            if s == .stdout { let t = String(decoding: d, as: UTF8.self); st.add(false, t); st.lock.withLock { st.judge }?.send(t) }
        }
        let jp = SupervisedProcess(ProcessSpec(py.path, ["-I", "-u", judge.path, "\(seed)"], environment: ToolLocator.baseEnvironment, directory: dir, input: .interactive, wall: wall)) { s, d in
            if s == .stdout { let t = String(decoding: d, as: UTF8.self); st.add(true, t); st.lock.withLock { st.mine }?.send(t) }
        }
        st.lock.withLock { st.mine = mine; st.judge = jp }
        onStart? { st.lock.withLock { st.cancelled = true }; mine.stop(); jp.stop() }
        let watchdog = Task { while !Task.isCancelled { try? await Task.sleep(for: .milliseconds(100)); if st.lock.withLock({ Date().timeIntervalSince(st.last) > idle }) { st.lock.withLock { st.idle = true }; mine.stop(); jp.stop(); return } } }
        async let m = Task.detached { let o = await mine.run(); st.lock.withLock { if !st.judgeDone, (o.exitCode ?? 0) != 0 || o.signal != nil { st.crashedFirst = true } }; jp.sendEOF(); return o }.value
        let j = await Task.detached { let o = await jp.run(); st.lock.withLock { st.judgeDone = true }; mine.sendEOF(); return o }.value
        if j.exitCode != nil { try? await Task.sleep(for: .milliseconds(120)); mine.stop() }
        let mo = await m
        watchdog.cancel()
        let (lines, cancelled, idled, crashed) = st.lock.withLock { (st.lines, st.cancelled, st.idle, st.crashedFirst) }
        let msg = crashed ? mo.err.split(separator: "\n").last.map(String.init) ?? "" : j.err.trimmingCharacters(in: .whitespacesAndNewlines)
        let end: End = cancelled ? .cancelled : idled ? .idle : crashed ? .crashed : j.exitCode == 0 ? .accepted : j.exitCode == 2 ? .protocolError : .wrong
        return Report(end: end, message: end == .idle ? "Nothing was exchanged for \(idle.formatted()) seconds. Did your program flush its output?" : msg, transcript: lines, pids: [mo.childPID, j.childPID])
    }
}
