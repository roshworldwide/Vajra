import Foundation
import SQLite3

/// Decides when live runs pause for thermal state, low memory, or battery, and reports why in plain words.
public enum LivePauseState {
    public static func reason(thermalSerious: Bool, lowMemory: Bool, pauseOnBattery: Bool, onBattery: Bool) -> String? {
        if lowMemory { return "Live is paused while the Mac is short of memory." }
        if thermalSerious { return "Live is paused while the Mac cools down." }
        if pauseOnBattery && onBattery { return "Live is paused on battery." }
        return nil
    }
}

/// Compiles and runs one immutable request at a time per workspace, newest first.
/// A newer request for the same document cancels the older one, so stale output can never arrive late.
public actor Runner {
    public static let shared = Runner()
    private var active: [String: (id: UUID, process: SupervisedProcess?)] = [:]
    private var cancelled: Set<UUID> = []
    private var buildSlots = 2
    private var waiters: [CheckedContinuation<Void, Never>] = []
    private let locator: ToolLocator
    public private(set) var cacheLimit = 80
    public init(locator: ToolLocator = .shared) { self.locator = locator }

    public func stop(document: String) { if let a = active[document] { cancelled.insert(a.id); a.process?.stop() } }
    public func stopAll() { for (_, a) in active { cancelled.insert(a.id); a.process?.stop() } }
    public func send(_ text: String, document: String) { active[document]?.process?.send(text) }
    public func sendEOF(document: String) { active[document]?.process?.sendEOF() }
    public func interrupt(document: String) { active[document]?.process?.interrupt() }

    private func takeSlot() async { if buildSlots > 0 { buildSlots -= 1 } else { await withCheckedContinuation { waiters.append($0) } } }
    private func freeSlot() { if waiters.isEmpty { buildSlots += 1 } else { waiters.removeFirst().resume() } }

    public func execute(_ q: RunRequest, onEvent: (@Sendable (RunEvent) -> Void)? = nil) async -> RunResult {
        let queued = ContinuousClock.now
        if q.kind != .test { if let old = active[q.document] { cancelled.insert(old.id); old.process?.stop() } }
        let key = q.kind == .test ? "\(q.document)#\(q.id)" : q.document
        active[key] = (q.id, nil)
        defer { if active[key]?.id == q.id { active[key] = nil }; cancelled.remove(q.id) }

        guard let a = LanguageRegistry.shared.adapter(q.language) else { return .failure(q, .missingTool, "No adapter for \(q.language).") }
        guard a.isExecutable else { return .failure(q, .missingTool, "\(a.name) files are edited here, not run.") }
        guard q.trusted else { return .failure(q, .untrusted, "This code has not been trusted to run.") }
        if q.kind == .check, a.check == nil { return .failure(q, .missingTool, "\(a.name) has no memory check here.") }
        if a.id == "sql" { return await SQLRunner.run(q) }

        onEvent?(.phase(.preparing))
        var tools: [String: ResolvedTool] = [:]
        for t in a.tools {
            guard let r = await locator.locate(t) else { return .failure(q, .missingTool, "\(a.name) needs `\(t.name)`, which was not found. \(a.install)") }
            tools[t.name] = r
        }
        let primary = tools[a.tools[0].name]!
        let fm = FileManager.default
        let dir = Paths.runs.appending(path: q.id.uuidString)
        let src = dir.appending(path: q.fileName)
        do {
            try fm.createDirectory(at: dir, withIntermediateDirectories: true)
            try q.source.write(to: src, atomically: false, encoding: .utf8)
        } catch { return .failure(q, .testerError, "Could not prepare a run folder: \(error.localizedDescription)") }
        defer { try? fm.removeItem(at: dir) }

        var exe = dir.appending(path: "program").path
        func fill(_ t: [String]) -> [String] {
            t.map { s in
                var s = s.replacingOccurrences(of: "{src}", with: src.path).replacingOccurrences(of: "{exe}", with: exe)
                    .replacingOccurrences(of: "{dir}", with: dir.path).replacingOccurrences(of: "{stem}", with: src.deletingPathExtension().lastPathComponent)
                    .replacingOccurrences(of: "{tool}", with: primary.path)
                for (n, t) in tools { s = s.replacingOccurrences(of: "{\(n)}", with: t.path) }
                return s
            }
        }
        var env = ToolLocator.baseEnvironment.merging(a.environment) { $1 }
        env["TMPDIR"] = dir.path
        if a.id == "go" { env["GOCACHE"] = Paths.ensure(Paths.caches.appending(path: "go")).path; env["GOPATH"] = Paths.ensure(Paths.caches.appending(path: "gopath")).path }
        if let wd = q.workingDirectory { env["PYTHONPATH"] = wd.path }

        var result = RunResult.failure(q, .passed, "")
        result.toolchain = primary.version
        result.queueSeconds = seconds(since: queued)

        if let b = q.kind == .check ? a.check : a.build {
            let keyed = digest([q.source, a.id, "\(a.version)", primary.path, primary.version, b.joined(separator: "\u{1}"), q.fileName])
            let cached = Paths.builds.appending(path: keyed)
            // A memory check needs the symbols the compiler leaves beside the program, so it is never moved into the cache.
            let singleFile = q.kind != .check && b.contains { $0.contains("{exe}") }
            if singleFile, fm.isExecutableFile(atPath: cached.path) {
                exe = cached.path; result.usedCachedBuild = true
                try? fm.setAttributes([.modificationDate: Date()], ofItemAtPath: cached.path)
                if let log = try? String(contentsOf: cached.appendingPathExtension("log"), encoding: .utf8) {
                    result.buildLog = log
                    result.diagnostics = DiagnosticParser.parse(log, style: a.diagnostics, fileName: q.fileName)
                }
            } else {
                await takeSlot()
                defer { freeSlot() }
                result.queueSeconds = seconds(since: queued)
                if cancelled.contains(q.id) || Task.isCancelled { return .failure(q, .cancelled, "Replaced by a newer edit.") }
                onEvent?(.phase(.compiling))
                let cmd = fill(b)
                let p = SupervisedProcess(ProcessSpec(cmd[0], Array(cmd.dropFirst()), environment: env, directory: dir, wall: q.policy.buildWall, outputLimit: 1 << 20))
                active[key] = (q.id, p)
                let o = await p.run()
                result.buildSeconds = o.wall
                result.buildLog = (o.err + o.out).replacingOccurrences(of: dir.path + "/", with: "")
                result.diagnostics = DiagnosticParser.parse(result.buildLog, style: a.diagnostics, fileName: q.fileName)
                result.command = cmd
                if o.cancelled || cancelled.contains(q.id) { result.verdict = .cancelled; result.note = "The build was stopped."; return result }
                if o.timedOut { result.verdict = .timeout; result.note = "The build passed its \(Int(q.policy.buildWall)) second limit."; return result }
                if !o.succeeded { result.verdict = .compileError; onEvent?(.diagnostics(result.diagnostics)); return result }
                if singleFile, let built = b.contains("{exe}") ? exe : exe as String?, fm.fileExists(atPath: built) {
                    try? fm.removeItem(at: cached)
                    if (try? fm.moveItem(atPath: built, toPath: cached.path)) != nil {
                        exe = cached.path
                        try? result.buildLog.write(to: cached.appendingPathExtension("log"), atomically: true, encoding: .utf8)
                        trimCache()
                    }
                }
            }
            onEvent?(.diagnostics(result.diagnostics))
        }
        if cancelled.contains(q.id) || Task.isCancelled { result.verdict = .cancelled; return result }

        let cmd = fill(a.run) + q.arguments
        result.command = cmd
        var input = ProcessSpec.Input.none
        switch q.stdin { case .none: break; case .text(let s): input = .data(Data(s.utf8)); case .interactive: input = .interactive }
        let decoder = StreamDecoder(onEvent)
        let p = SupervisedProcess(ProcessSpec(cmd[0], Array(cmd.dropFirst()), environment: env, directory: q.workingDirectory ?? dir, input: input,
                                              terminal: q.stdin == .interactive, wall: q.policy.wall, outputLimit: q.policy.outputBytes, cpuSeconds: q.policy.cpuSeconds),
                                  onChunk: { decoder.feed($0, $1) })
        active[key] = (q.id, p)
        onEvent?(.phase(q.stdin == .interactive ? .awaitingInput : .running))
        let o = await p.run()
        decoder.finish()
        result.runSeconds = o.wall; result.peakMemory = o.peakMemory; result.cpuSeconds = o.cpu
        result.stdout = stripANSI(o.out); result.stderr = stripANSI(o.err).replacingOccurrences(of: dir.path + "/", with: "")
        result.exitCode = o.exitCode; result.signal = o.signal; result.truncated = o.truncated
        if o.cancelled || cancelled.contains(q.id) { result.verdict = .cancelled }
        else if let e = o.launchError { result.verdict = .testerError; result.note = "Could not start the program: \(String(cString: strerror(e)))." }
        else if o.truncated { result.verdict = .outputLimit }
        else if o.timedOut { result.verdict = .timeout; result.note = "Stopped after \(q.policy.wall.formatted()) seconds." }
        else if o.exitCode != 0 {
            result.verdict = .runtimeError
            let found = DiagnosticParser.parse(result.stderr, style: a.diagnostics, fileName: q.fileName)
            result.diagnostics += found
            if found.contains(where: { $0.code == "SyntaxError" || $0.code == "IndentationError" || $0.code == "TabError" }) { result.verdict = .compileError; result.buildLog = result.stderr }
        }
        onEvent?(.phase(.finished))
        return result
    }

    private func trimCache() {
        let fm = FileManager.default
        guard let all = try? fm.contentsOfDirectory(at: Paths.builds, includingPropertiesForKeys: [.contentModificationDateKey]) else { return }
        let bins = all.filter { $0.pathExtension.isEmpty }
        guard bins.count > cacheLimit else { return }
        let date = { (u: URL) in (try? u.resourceValues(forKeys: [.contentModificationDateKey]).contentModificationDate) ?? .distantPast }
        for u in bins.sorted(by: { date($0) < date($1) }).prefix(bins.count - cacheLimit) {
            try? fm.removeItem(at: u); try? fm.removeItem(at: u.appendingPathExtension("log"))
        }
    }
    public func clearCaches() { try? FileManager.default.removeItem(at: Paths.builds); Paths.ensure(Paths.builds) }
    public nonisolated static func cacheBytes() -> Int {
        let e = FileManager.default.enumerator(at: Paths.caches, includingPropertiesForKeys: [.fileSizeKey])
        var n = 0
        while let u = e?.nextObject() as? URL { n += (try? u.resourceValues(forKeys: [.fileSizeKey]).fileSize) ?? 0 }
        return n
    }
    /// Leftovers from a crash. Only folders this app created, only when no run is active.
    public nonisolated static func sweepRunFolders() {
        for u in (try? FileManager.default.contentsOfDirectory(at: Paths.runs, includingPropertiesForKeys: nil)) ?? [] where UUID(uuidString: u.lastPathComponent) != nil {
            try? FileManager.default.removeItem(at: u)
        }
    }
}

func seconds(since t: ContinuousClock.Instant) -> Double {
    let d = ContinuousClock.now - t
    return Double(d.components.seconds) + Double(d.components.attoseconds) / 1e18
}

final class StreamDecoder: @unchecked Sendable {   // only touched from the process thread, then once after it ends
    private var out = UTF8Stream(), err = UTF8Stream()
    private let sink: (@Sendable (RunEvent) -> Void)?
    init(_ s: (@Sendable (RunEvent) -> Void)?) { sink = s }
    func feed(_ s: OutputStream, _ d: Data) {
        guard let sink else { return }
        switch s {
        case .stdout: let t = stripANSI(out.feed(d)); if !t.isEmpty { sink(.stdout(t)) }
        case .stderr: let t = stripANSI(err.feed(d)); if !t.isEmpty { sink(.stderr(t)) }
        case .events: break
        }
    }
    func finish() { let a = out.finish(), b = err.finish(); if !a.isEmpty { sink?(.stdout(a)) }; if !b.isEmpty { sink?(.stderr(b)) } }
}

/// SQL runs in-process against a disposable in-memory database with file access denied.
public enum SQLRunner {
    public struct Grid: Sendable, Equatable { public var columns: [String]; public var rows: [[String]]; public var capped: Bool }
    public static let rowCap = 1000

    public static func evaluate(_ sql: String, setup: String = "", wall: Double = 5) -> (grids: [Grid], error: String?, line: Int) {
        var db: OpaquePointer?
        guard sqlite3_open_v2(":memory:", &db, SQLITE_OPEN_READWRITE | SQLITE_OPEN_CREATE | SQLITE_OPEN_NOMUTEX, nil) == SQLITE_OK else { return ([], "Could not open a scratch database.", 1) }
        defer { sqlite3_close_v2(db) }
        sqlite3_set_authorizer(db, { _, op, a, b, _, _ in
            if op == SQLITE_ATTACH || op == SQLITE_DETACH { return SQLITE_DENY }
            if op == SQLITE_FUNCTION, let b, ["load_extension", "readfile", "writefile"].contains(String(cString: b).lowercased()) { return SQLITE_DENY }
            if op == SQLITE_PRAGMA, let a, ["temp_store_directory", "data_store_directory", "writable_schema"].contains(String(cString: a).lowercased()) { return SQLITE_DENY }
            return SQLITE_OK
        }, nil)
        let limit = UnsafeMutablePointer<UInt64>.allocate(capacity: 1)
        limit.pointee = DispatchTime.now().uptimeNanoseconds + UInt64(wall * 1e9)
        defer { limit.deallocate() }
        sqlite3_progress_handler(db, 2000, { p in DispatchTime.now().uptimeNanoseconds > p!.load(as: UInt64.self) ? 1 : 0 }, limit)
        if !setup.isEmpty { sqlite3_exec(db, setup, nil, nil, nil) }
        var grids: [Grid] = [], error: String?, line = 1
        sql.withCString { start in
            var p: UnsafePointer<CChar>? = start
            while let q = p, q.pointee != 0 {
                var st: OpaquePointer?
                let rc = sqlite3_prepare_v2(db, q, -1, &st, &p)
                line = 1 + String(cString: start).utf8.prefix(q - start).filter { $0 == 10 }.count
                guard rc == SQLITE_OK else { error = String(cString: sqlite3_errmsg(db)); return }
                guard let st else { continue }
                defer { sqlite3_finalize(st) }
                let n = sqlite3_column_count(st)
                var g = Grid(columns: (0..<n).map { String(cString: sqlite3_column_name(st, $0)) }, rows: [], capped: false)
                while true {
                    let s = sqlite3_step(st)
                    if s == SQLITE_ROW {
                        if g.rows.count >= rowCap { g.capped = true; break }
                        g.rows.append((0..<n).map { sqlite3_column_type(st, $0) == SQLITE_NULL ? "NULL" : sqlite3_column_text(st, $0).map { String(cString: $0) } ?? "" })
                    } else if s == SQLITE_DONE { break } else { error = s == SQLITE_INTERRUPT ? "Stopped at the time limit." : String(cString: sqlite3_errmsg(db)); return }
                }
                if n > 0 { grids.append(g) }
            }
        }
        return (grids, error, line)
    }

    static func run(_ q: RunRequest) async -> RunResult {
        var r = RunResult.failure(q, .passed, "")
        let t = ContinuousClock.now
        let (g, e, line) = await Task.detached { evaluate(q.source, wall: q.policy.wall) }.value
        r.runSeconds = seconds(since: t); r.toolchain = "SQLite " + String(cString: sqlite3_libversion())
        r.stdout = g.map { g in
            let all = [g.columns] + g.rows
            if g.columns.count == 1 { return g.rows.map { $0[0] }.joined(separator: "\n") }
            let w = g.columns.indices.map { c in all.map { $0[c].count }.max() ?? 0 }
            return all.map { row in zip(row, w).map { $0.padding(toLength: $1, withPad: " ", startingAt: 0) }.joined(separator: "  ").trimmingCharacters(in: .newlines) }.joined(separator: "\n") + (g.capped ? "\n… first \(rowCap) rows" : "")
        }.joined(separator: "\n\n") + (g.isEmpty ? "" : "\n")
        if let e { r.verdict = e.hasPrefix("Stopped") ? .timeout : .runtimeError; r.stderr = "line \(line): \(e)\n"; r.diagnostics = [Diagnostic(file: q.fileName, line: line, column: 1, severity: .error, message: e)] }
        return r
    }
}
