import Foundation

/// Records what a program really does. Each language uses the best tool it has: its own debugger hook, or probes placed in a private copy.
public enum TraceEngine {
    nonisolated(unsafe) public static var scriptURL: URL?   // the Python recorder, set at launch
    nonisolated(unsafe) public static var toolsURL: URL?    // the folder with every other recorder
    public enum Support: Sendable { case recorded, structure, example }
    static let compiled: [String: Instrumenter.Language] = ["c": .c, "cpp": .cpp, "objc": .objc, "rust": .rust, "swift": .swift, "go": .go]
    static let hooked: Set<String> = ["python", "javascript", "typescript", "ruby", "perl", "bash", "zsh", "java"]
    static let structured: Set<String> = ["html", "css", "json", "yaml", "toml", "markdown", "text"]
    public static func support(_ language: String) -> Support { compiled[language] != nil || hooked.contains(language) || language == "sql" ? .recorded : structured.contains(language) ? .structure : .example }
    public static func supports(_ language: String) -> Bool { support(language) == .recorded }
    /// Python's recorder is quick enough to stand in for an ordinary run on every edit.
    public static func recordsWhileTyping(_ language: String) -> Bool { language == "python" }
    public static func unsupportedReason(_ language: String) -> String {
        let n = LanguageRegistry.shared.adapter(language)?.name ?? language
        return support(language) == .structure ? "\(n) files do not run. The Visualizer walks through their structure." : "Steps cannot be recorded for \(n) yet. The Visualizer has a worked example for it."
    }

    public static let emptyNote = "The program finished, but none of its steps were recorded. Watch it again. If this keeps happening, the program may have no line that runs."
    public static func record(_ q: RunRequest, maxEvents: Int = 4000) async -> Trace? {
        guard q.trusted else { return nil }
        if q.language == "python" { return await python(q, maxEvents) }
        if q.language == "sql" { return await Task.detached { SQLWalk.record(q) }.value }
        if structured.contains(q.language) { return StructureWalk.record(q) }
        guard supports(q.language), let kit = toolsURL, let a = LanguageRegistry.shared.adapter(q.language), let spec = a.tools.first, let tool = await ToolLocator.shared.locate(spec) else { return nil }
        let fm = FileManager.default, dir = Paths.runs.appending(path: q.id.uuidString), src = dir.appending(path: q.fileName), log = dir.appending(path: "output")
        guard (try? fm.createDirectory(at: dir, withIntermediateDirectories: true)) != nil else { return nil }
        defer { try? fm.removeItem(at: dir) }
        var env = ToolLocator.baseEnvironment.merging(a.environment) { $1 }; env["TMPDIR"] = dir.path
        if a.id == "go" { env["GOCACHE"] = Paths.ensure(Paths.caches.appending(path: "go")).path; env["GOPATH"] = Paths.ensure(Paths.caches.appending(path: "gopath")).path }
        var r = RunResult.failure(q, .passed, ""); r.toolchain = tool.version
        func tidy(_ s: String) -> String { stripANSI(s).replacingOccurrences(of: dir.path + "/", with: "") }

        var command: [String], probes: [Instrumenter.Probe] = [], inStream = false
        if let lang = compiled[a.id] {
            guard let b = await build(q, a, lang, tool, kit, dir, src, env, &r, tidy) else { return Trace(q, steps: [], result: r) }
            command = [b.path]; probes = b.probes
        } else {
            let path = { (n: String) in kit.appending(path: n).path }
            let ending = q.source.contains("\n__END__") || q.source.contains("\n__DATA__") ? "" : ["javascript": "globalThis.cmEnd = 1;", "typescript": "globalThis.cmEnd = 1;", "ruby": "$cm_end = 1", "perl": ";$DB::cm_end = 1;", "bash": ":", "zsh": ":"][a.id] ?? ""
            guard (try? (q.source + (ending.isEmpty ? "" : (q.source.hasSuffix("\n") ? "" : "\n") + ending + "\n")).write(to: src, atomically: false, encoding: .utf8)) != nil else { return nil }
            switch a.id {
            case "javascript", "typescript": command = [tool.path, "--no-warnings", path("trace.mjs"), src.path]
            case "ruby": command = [tool.path, path("trace.rb"), src.path]
            case "perl": command = [tool.path, "-I" + kit.path, "-d:CMTrace", src.path]
            case "java": command = [tool.path, "-XX:TieredStopAtLevel=1", "-XX:+UseSerialGC", path("Trace.java"), src.path]
            case "bash": command = [tool.path, "--noprofile", "--norc", path("trace.bash"), src.path]; inStream = true
            default: command = [tool.path, "-f", path("trace.zsh"), src.path]; inStream = true
            }
        }
        env["CM_OUT"] = log.path; env["CM_CAP"] = "\(maxEvents)"; fm.createFile(atPath: log.path, contents: nil)
        var input = ProcessSpec.Input.none; if case .text(let s) = q.stdin { input = .data(Data(s.utf8)) }
        let o = await SupervisedProcess(ProcessSpec(command[0], Array(command.dropFirst()), environment: env, directory: q.workingDirectory ?? dir, input: input, wall: max(q.policy.wall, 12), outputLimit: inStream ? 16 << 20 : q.policy.outputBytes, eventChannel: !inStream)).run()
        let (steps, printed) = inStream ? shell(o.stdout, a.id, q.source) : assemble(o.events, printed: { let h = try? FileHandle(forReadingFrom: log); defer { try? h?.close() }; return (try? h?.read(upToCount: 1 << 20)) ?? Data() }(), probes: probes, source: q.source)
        var all = steps
        r.stdout = stripANSI(printed); r.stderr = tidy(o.err); r.exitCode = o.exitCode; r.signal = o.signal; r.runSeconds = o.wall; r.peakMemory = o.peakMemory; r.command = command
        let cut = all.last?.cut != nil
        r.verdict = o.cancelled ? .cancelled : cut ? .passed : o.timedOut ? .timeout : o.truncated ? .outputLimit : o.exitCode == 0 ? .passed : .runtimeError
        if !cut, r.verdict == .runtimeError {
            r.diagnostics += DiagnosticParser.parse(r.stderr, style: a.diagnostics, fileName: q.fileName)
            if all.filter({ $0.event != "end" }).isEmpty { r.verdict = .compileError; r.buildLog = r.stderr }
            else if let s = o.signal ?? (o.exitCode ?? 0 > 128 ? (o.exitCode ?? 0) - 128 : nil), let end = all.popLast(), let last = all.last, last.event != "exception" {
                var x = last; x.event = "exception"; x.returned = nil; x.output = nil; x.exception = s == 11 || s == 10 ? "the program touched memory it does not own" : r.stderr.split(separator: "\n").last.map { String($0.prefix(200)) } ?? "the program stopped itself"; all += [x, end]
            }
        }
        for i in all.indices { all[i].index = i }
        // A run that worked and left no steps is a fault of the recording, not of the program. Say so instead of showing nothing.
        if r.verdict == .passed, !all.contains(where: { $0.event != "end" }) { r.note = emptyNote }
        return Trace(q, steps: all, result: r)
    }

    // MARK: Building the private copy

    private static func build(_ q: RunRequest, _ a: LanguageAdapter, _ lang: Instrumenter.Language, _ tool: ResolvedTool, _ kit: URL, _ dir: URL, _ src: URL, _ env: [String: String], _ r: inout RunResult, _ tidy: (String) -> String) async -> (path: String, probes: [Instrumenter.Probe])? {
        let exe = dir.appending(path: "recorded").path, read = { (n: String) in (try? String(contentsOf: kit.appending(path: n), encoding: .utf8)) ?? "" }
        let began = ContinuousClock.now; defer { r.buildSeconds = seconds(since: began) }
        let plain = { @Sendable (quick: Bool) async -> (Bool, String) in await Self.ordinary(q, a, tool, dir, env, quick: quick) }
        func broken(_ log: String) { r.verdict = .compileError; r.buildLog = log; r.diagnostics = DiagnosticParser.parse(log, style: a.diagnostics, fileName: q.fileName) }
        // A probe can hide a mistake: Go stops complaining about a variable that is never used, and C finds headers the recorder brought along.
        let original = Task { [.go, .c, .cpp, .objc].contains(lang) ? await plain(lang != .go) : (true, "") }

        var command: [String]
        switch lang {
        case .cpp, .c, .objc:
            let name = lang == .cpp ? "cm.hpp" : "cm.h", std = lang == .cpp ? ["-std=c++20"] : lang == .c ? ["-std=gnu17"] : ["-fobjc-arc"], x = lang == .cpp ? "c++-header" : lang == .c ? "c-header" : "objective-c-header"
            let flags = std + ["-O0", "-w", "-ftrivial-auto-var-init=pattern", "-fno-color-diagnostics"], header = await Headers.shared.ready(name, x, flags, tool, read(name), env)
            command = [tool.path] + flags + ["-ferror-limit=0", "-include", header, src.path, "-o", exe] + (lang == .objc ? ["-framework", "Foundation"] : [])
        case .rust: command = [tool.path, "--edition=2021", "--crate-name", "practice", "-C", "debuginfo=0", "-C", "opt-level=0", "-C", "overflow-checks=on", "--cap-lints", "allow", "--error-format=short", "--color=never", src.path, "-o", exe]
        case .swift: command = [tool.path, "-Onone", "-suppress-warnings", "-module-name", "practice", src.path, "-o", exe]
        case .go: command = [tool.path, "build", "-gcflags=-e", "-o", exe, src.path, dir.appending(path: "cm.go").path]; try? read("cm.go").write(to: dir.appending(path: "cm.go"), atomically: false, encoding: .utf8)
        }
        let tail = lang == .rust ? "\n" + read("cm.rs") : lang == .swift ? "\n" + read("cm.swift") : ""
        var copy = Instrumenter(q.source, language: lang), built = false, log = ""
        for round in 0..<16 {
            if Task.isCancelled { r.verdict = .cancelled; return nil }
            if round == 15 { copy.linesOnly() }
            guard (try? (copy.output + tail).write(to: src, atomically: false, encoding: .utf8)) != nil else { return nil }
            let o = await SupervisedProcess(ProcessSpec(command[0], Array(command.dropFirst()), environment: env, directory: dir, wall: q.policy.buildWall, outputLimit: 1 << 20)).run()
            if o.succeeded { built = true; break }; log = tidy(o.err + o.out)
            if ProcessInfo.processInfo.environment["CM_DEBUG"] != nil { print("ROUND", round, log) }
            if o.cancelled || o.timedOut { r.verdict = o.timedOut ? .timeout : .cancelled; return nil }
            let errors = log.matches(of: /(?m)^(?:\.\/)?([^\s:][^:\n]*):(\d+):(\d+): (?:fatal )?(?:error(?:\[\w+\])?: )?(.*)$/).compactMap { m -> (Int, Int, String)? in
                guard String(m.1).hasSuffix(q.fileName), lang == .go || m.0.contains("error"), !m.0.contains("note:"), let l = Int(m.2), let c = Int(m.3) else { return nil }; return (l, c, String(m.4)) }
            if !copy.repair(errors.map { (line: $0.0, column: $0.1, message: $0.2) }) {
                let p = await plain(false); if !p.0 { broken(p.1); return nil }
                if round < 14 { copy.linesOnly() } else { break }
            }
        }
        let o = await original.value; if !o.0 { broken(o.1); return nil }
        if ProcessInfo.processInfo.environment["CM_DEBUG"] != nil { print(copy.output) }
        guard built else { r.verdict = .testerError; r.note = "This program builds, but its steps could not be recorded."; r.buildLog = log; return nil }
        return (exe, copy.probes)
    }
    /// Exactly the build the learner would get, for exactly the messages the learner would get.
    private static func ordinary(_ q: RunRequest, _ a: LanguageAdapter, _ tool: ResolvedTool, _ dir: URL, _ env: [String: String], quick: Bool) async -> (Bool, String) {
        let d = dir.appending(path: "plain"), f = d.appending(path: q.fileName); try? FileManager.default.createDirectory(at: d, withIntermediateDirectories: true); try? q.source.write(to: f, atomically: false, encoding: .utf8)
        var c = (a.build ?? []).map { $0.replacingOccurrences(of: "{tool}", with: tool.path).replacingOccurrences(of: "{src}", with: f.path).replacingOccurrences(of: "{exe}", with: d.appending(path: "program").path).replacingOccurrences(of: "{dir}", with: d.path) }
        if quick, let o = c.firstIndex(of: "-o") { c.removeSubrange(o...o + 1); c.insert("-fsyntax-only", at: 1) }
        let o = await SupervisedProcess(ProcessSpec(c[0], Array(c.dropFirst()), environment: env, directory: d, wall: q.policy.buildWall)).run()
        return (o.succeeded, stripANSI(o.err + o.out).replacingOccurrences(of: d.path + "/", with: ""))
    }
    /// The C and C++ recorders are compiled once per toolchain, which saves about a second on every run.
    private actor Headers {
        static let shared = Headers(); private var making: [String: Task<String, Never>] = [:]
        func ready(_ name: String, _ kind: String, _ flags: [String], _ tool: ResolvedTool, _ text: String, _ env: [String: String]) async -> String {
            let key = digest([text, tool.path, tool.version, flags.joined(separator: " "), kind]); if let t = making[key] { return await t.value }
            let t = Task { await Self.make(key, name, kind, flags, tool, text, env) }; making[key] = t; return await t.value
        }
        /// Written once and never touched again: a changed file would make its precompiled copy unusable.
        private static func make(_ key: String, _ name: String, _ kind: String, _ flags: [String], _ tool: ResolvedTool, _ text: String, _ env: [String: String]) async -> String {
            let dir = Paths.ensure(Paths.caches.appending(path: "recorders/" + key.prefix(24))), h = dir.appending(path: name), pch = h.path + ".pch"
            if !FileManager.default.fileExists(atPath: pch) {
                if (try? String(contentsOf: h, encoding: .utf8)) != text { try? text.write(to: h, atomically: true, encoding: .utf8) }; let part = pch + ".\(UUID().uuidString.prefix(6))"
                let o = await SupervisedProcess(ProcessSpec(tool.path, flags + ["-x", kind, h.path, "-o", part], environment: env, directory: dir, wall: 60)).run()
                if o.succeeded { try? FileManager.default.moveItem(atPath: part, toPath: pch) } else { try? FileManager.default.removeItem(atPath: part) }
            }
            return h.path
        }
    }

    // MARK: Reading the recording

    private struct Raw: Decodable {
        struct Row: Decodable { var name, kind, text: String; var id: Int; init(from d: Decoder) throws { var c = try d.unkeyedContainer(); name = try c.decode(String.self); kind = try c.decode(String.self); text = try c.decode(String.self); id = (try? c.decode(Int.self)) ?? 0 } }
        var e: String, p: Int?, l: Int?, d: Int?, f: String?, fr: Int?, v: [Row]?, o: Int?, r: [String]?, x: String?
    }
    static func assemble(_ events: Data, printed: Data, probes: [Instrumenter.Probe], source: String) -> ([TraceStep], String) {
        let dec = JSONDecoder(), lines = source.reduce(source.hasSuffix("\n") ? 0 : 1) { $0 + ($1 == "\n" ? 1 : 0) }
        var steps: [TraceStep] = [], from = 0, latest: [Int: [String: TraceValue]] = [:], cut: String?
        // Objects are numbered in the order a person meets them, whatever their address was.
        var numbers: [Int: Int] = [:]; func number(_ i: Int) -> Int { if let n = numbers[i] { return n }; numbers[i] = numbers.count + 1; return numbers.count }
        func small(_ t: String) -> String { t.hasPrefix("\"") || !t.contains("#") ? t : t.replacing(/#(\d+)/) { "#\(number(Int($0.1) ?? 0))" } }
        for row in events.split(separator: 10) {
            guard let e = try? dec.decode(Raw.self, from: row) else { continue }
            if e.e == "cut" { cut = "Recording stopped after \(steps.count) steps. The program was still running."; break }
            guard let l = e.l, let d = e.d, let fr = e.fr else { continue }
            var v: [String: TraceValue] = [:]; for x in e.v ?? [] { v[x.name] = value(x.kind, small(x.text), x.id > 0 ? number(x.id) : 0) }
            if let p = e.p, probes.indices.contains(p) { for (n, why) in probes[p].states { v[n] = TraceValue(type: "state", text: why) } }
            if e.e == "return" || e.e == "exception", v.isEmpty { v = latest[fr] ?? [:] }
            // A loop's own variable changes on the loop's line, so its step shows the value from before.
            let earlier = latest[fr], turning = e.e == "line" && e.p.map { probes.indices.contains($0) && !probes[$0].loop.isEmpty && probes[$0].loop.contains { v[$0] != earlier?[$0] } } == true
            latest[fr] = v; let to = min(max(from, e.o ?? from), printed.count), out = String(decoding: printed[from..<to], as: UTF8.self); from = to
            let ended = l > lines && e.e == "line" && d == 0
            let s = TraceStep(index: steps.count, event: ended ? "return" : e.e, line: ended ? (steps.last?.line ?? l) : min(l, lines), depth: d, function: e.f ?? "", frame: fr, variables: v, output: out.isEmpty ? nil : out, returned: e.r.flatMap { $0.count > 1 ? value($0[0], small($0[1]), 0) : nil }, exception: e.x)
            if turning, let e0 = e.p { var h = s; for n in probes[e0].loop { h.variables[n] = earlier?[n] }; append(h, &steps); var t = s; t.output = nil; append(t, &steps) } else { append(s, &steps) }
        }
        let rest = String(decoding: printed[from...], as: UTF8.self)
        steps.append(TraceStep(index: steps.count, event: "end", line: 0, depth: 0, function: "", frame: 0, variables: [:], output: rest.isEmpty ? nil : rest, cut: cut))
        return (steps, String(decoding: printed, as: UTF8.self))
    }
    /// Two stops on one line with nothing between them are one step to a person.
    private static func append(_ s: TraceStep, _ steps: inout [TraceStep]) {
        if let p = steps.last, p.event == "line", ["line", "return"].contains(s.event), p.frame == s.frame, p.line == s.line, p.variables == s.variables, s.output == nil, s.event == "line" || s.depth == 0 { var n = s; n.output = p.output; steps[steps.count - 1] = n } else { steps.append(s) }
    }
    static func value(_ kind: String, _ text: String, _ id: Int) -> TraceValue {
        if text == "freed" { return TraceValue(type: "state", text: "given back") }
        if text.hasPrefix("\"") { return TraceValue(type: kind, text: text) }
        if text == "not set" { return TraceValue(type: "state", text: "not set yet") }
        if text.contains("iter: "), kind.contains("<") || kind.contains("Iter") || kind.contains("Split") { return TraceValue(type: "iterator", text: "values on demand") }
        var v = TraceValue(type: kind, text: text, identity: id > 0 ? id : nil)
        var t = Substring(text); if t.hasPrefix("#"), let m = t.firstMatch(of: /^#(\d+) ?/) { v.identity = Int(m.1); t = t[m.range.upperBound...]; if !t.isEmpty { v.text = String(t) } }; if t.hasPrefix("&") { t = t.drop { $0 == "&" }; if t.hasPrefix("mut ") { t = t.dropFirst(4) } }
        guard let open = t.firstIndex(where: { "[{(\"'".contains($0) }), "[{".contains(t[open]), let last = t.last, "]}".contains(last) else { return v }
        let parts = split(t[t.index(after: open)..<t.index(before: t.endIndex)]); let whole = parts.filter { $0 != "…" }
        if t[open] == "[" { guard t[..<open].allSatisfy({ $0 == " " }) else { return v }; v.cells = whole; v.count = parts.count > whole.count ? nil : whole.count
            if whole.count > 0, whole.allSatisfy({ $0.hasPrefix("[") && $0.hasSuffix("]") }) { v.rows = whole.map { split($0.dropFirst().dropLast()) } } }
        else { let p = whole.map { pair($0) }; if !whole.isEmpty, p.allSatisfy({ $0 != nil }) { v.pairs = p.map { $0! } } else if t.startIndex == open { v.cells = whole }; v.count = parts.count > whole.count ? nil : whole.count }
        return v
    }
    private static func scan(_ s: Substring, _ stop: (Character, Substring.Index) -> Bool) {
        var d = 0, q: Character?, i = s.startIndex
        while i < s.endIndex { let c = s[i]
            if let k = q { if c == "\\" { i = s.index(after: i); if i >= s.endIndex { break } } else if c == k { q = nil } }
            else if c == "\"" || (c == "'" && s[i...].dropFirst().prefix(3).contains("'")) { q = c } else if "([{".contains(c) { d += 1 } else if ")]}".contains(c) { d -= 1 } else if d == 0, stop(c, i) { return }
            i = s.index(after: i) }
    }
    static func split(_ s: Substring) -> [String] {
        var out: [String] = [], from = s.startIndex; scan(s) { c, i in if c == "," { out.append(s[from..<i].trimmingCharacters(in: .whitespaces)); from = s.index(after: i) }; return false }
        let last = s[from...].trimmingCharacters(in: .whitespaces); if !last.isEmpty { out.append(last) }; return out
    }
    private static func pair(_ s: String) -> [String]? {
        var at: Substring.Index?; let t = s[...]; scan(t) { c, i in if c == ":", t[t.index(after: i)...].hasPrefix(" ") { at = i; return true }; return false }
        return at.map { [t[..<$0].trimmingCharacters(in: .whitespaces), t[t.index(after: $0)...].trimmingCharacters(in: .whitespaces)] }
    }
    /// Shell steps travel inside the output itself, between control characters no script prints.
    static func shell(_ data: Data, _ id: String, _ source: String) -> ([TraceStep], String) {
        var steps: [TraceStep] = [], printed = "", pending = "", frames = 1, stack = [1], cut: String?
        let lines = source.reduce(source.hasSuffix("\n") ? 0 : 1) { $0 + ($1 == "\n" ? 1 : 0) }
        for (k, chunk) in String(decoding: data, as: UTF8.self).split(separator: "\u{2}", omittingEmptySubsequences: false).enumerated() {
            guard k > 0, let e = chunk.firstIndex(of: "\u{3}") else { pending += chunk; printed += chunk; continue }
            let f = chunk[..<e].split(separator: "\u{1c}", omittingEmptySubsequences: false), after = String(chunk[chunk.index(after: e)...]); defer { pending += after; printed += after }
            if f.first == "cut" { cut = "Recording stopped after \(steps.count) steps. The script was still running."; continue }
            guard f.count == 4, let l = Int(f[0]), var d = Int(f[1]) else { continue }; if id == "bash" { d = max(0, d - 1) }
            var v: [String: TraceValue] = [:]
            for x in f[3].split(separator: "\u{1f}") { let p = x.split(separator: "\u{1e}", omittingEmptySubsequences: false); guard p.count == 3 else { continue }; let items = p[2].split(separator: "\u{1d}", omittingEmptySubsequences: false).dropFirst().map(String.init)
                func shown(_ s: String) -> String { Double(s) != nil ? s : "\"\(s.prefix(160))\"" }
                switch p[1] { case "s": v[String(p[0])] = TraceValue(type: Double(p[2]) != nil ? "number" : "text", text: shown(String(p[2])))
                case "h": let q = stride(from: 0, to: items.count - 1, by: 2).map { [shown(items[$0]), shown(items[$0 + 1])] }; v[String(p[0])] = TraceValue(type: "map", text: "{" + q.map { $0.joined(separator: ": ") }.joined(separator: ", ") + "}", pairs: q.isEmpty ? nil : q, count: q.count)
                default: let c = items.map(shown); v[String(p[0])] = TraceValue(type: "array", text: "[" + c.joined(separator: ", ") + "]", cells: c, count: c.count) } }
            let name = d == 0 ? "script" : String(f[2])
            while stack.count > d + 1, let last = steps.last { let fr = stack.popLast()!; if stack.count == d + 1 || true { let lv = steps.last { $0.frame == fr }; append(TraceStep(index: 0, event: "return", line: lv?.line ?? last.line, depth: stack.count, function: lv?.function ?? name, frame: fr, variables: lv?.variables ?? [:], output: pending.isEmpty ? nil : pending), &steps); pending = "" } }
            let entered = stack.count < d + 1; while stack.count < d + 1 { frames += 1; stack.append(frames) }
            let ended = l > lines && d == 0
            var s = TraceStep(index: 0, event: ended ? "return" : entered ? "call" : "line", line: ended ? steps.last?.line ?? l : min(l, lines), depth: d, function: name, frame: stack[d], variables: v, output: pending.isEmpty ? nil : pending); pending = ""
            if entered { s.note = "Enter `\(name)`. A shell function sees every name around it, and its own arguments as $1, $2 and so on." }; append(s, &steps)
        }
        steps.append(TraceStep(index: steps.count, event: "end", line: 0, depth: 0, function: "", frame: 0, variables: [:], output: pending.isEmpty ? nil : pending, cut: cut)); return (steps, printed)
    }

    // MARK: Python

    private static func python(_ q: RunRequest, _ maxEvents: Int) async -> Trace? {
        guard let script = scriptURL, let py = await ToolLocator.shared.locate(ToolSpec("python3")) else { return nil }
        let dir = Paths.runs.appending(path: q.id.uuidString)
        let src = dir.appending(path: q.fileName)
        guard (try? FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true)) != nil,
              (try? q.source.write(to: src, atomically: false, encoding: .utf8)) != nil else { return nil }
        defer { try? FileManager.default.removeItem(at: dir) }
        var input = ProcessSpec.Input.none
        if case .text(let s) = q.stdin { input = .data(Data(s.utf8)) }
        var env = ToolLocator.baseEnvironment
        if let wd = q.workingDirectory { env["PYTHONPATH"] = wd.path }
        let o = await SupervisedProcess(ProcessSpec(py.path, ["-u", "-B", script.path, src.path, "\(maxEvents)"], environment: env, directory: q.workingDirectory ?? dir,
                                                    input: input, wall: max(q.policy.wall, 8), outputLimit: q.policy.outputBytes, eventChannel: true)).run()
        var r = RunResult.failure(q, .passed, "")
        r.stdout = o.out; r.stderr = o.err.replacingOccurrences(of: dir.path + "/", with: ""); r.exitCode = o.exitCode; r.runSeconds = o.wall
        r.verdict = o.cancelled ? .cancelled : o.timedOut ? .timeout : o.truncated ? .outputLimit : o.exitCode == 0 ? .passed : .runtimeError
        r.diagnostics = DiagnosticParser.parse(r.stderr, style: .python, fileName: q.fileName)
        let dec = JSONDecoder()
        let steps = o.events.split(separator: 10).compactMap { try? dec.decode(TraceStep.self, from: $0) }.map { s in
            var s = s; for (k, v) in s.variables where v.cells != nil && v.rows == nil { let c = v.cells!; if !c.isEmpty, c.allSatisfy({ $0.hasPrefix("[") && $0.hasSuffix("]") && !$0.contains("…") }) { s.variables[k]!.rows = c.map { split($0.dropFirst().dropLast()) } } }; return s }
        return Trace(q, steps: steps, result: r)
    }
}
