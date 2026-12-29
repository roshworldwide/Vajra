import Foundation

public struct CheckLine: Sendable, Identifiable, Hashable { public var id: Int, name: String, passed: Bool, reason: String }
public struct CheckReport: Sendable { public var lines: [CheckLine], verdict: Verdict, log: String, seconds: Double
    public init(lines: [CheckLine], verdict: Verdict, log: String, seconds: Double) { self.lines = lines; self.verdict = verdict; self.log = log; self.seconds = seconds }
    public var ok: Bool { verdict == .passed && !lines.isEmpty && lines.allSatisfy(\.passed) } }

/// A disposable working copy of a training codebase, with local-only Git and a staged pipeline.
public struct LabBench: Sendable {
    public let folder: URL
    public let repo: Bool
    public init(id: String, files: [String: String], history: [Lab.Commit] = [], root: URL? = nil) async throws {
        let base = Paths.ensure((root ?? Paths.support.appending(path: "Labs")))
        folder = base.appending(path: "\(id)-\(UUID().uuidString.prefix(6))")
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        repo = true
        _ = await git(["init", "-q", "-b", "main"])
        func save(_ m: String) async throws { guard await commit(m) else { throw DBError(description: "The lab history could not be written.") } }
        if history.isEmpty { try write(files); try await save("Starting point") }
        else { for h in history { try write(h.files); try await save(h.message) }; try write(files); if !(await git(["status", "--porcelain", "-uall"]).out.isEmpty) { try await save("Current state") } }
    }
    public init(existing: URL) { folder = existing; repo = FileManager.default.fileExists(atPath: existing.appending(path: ".git").path) }

    public func write(_ files: [String: String]) throws {
        for (p, b) in files {
            let parts = p.split(separator: "/", omittingEmptySubsequences: false)
            guard !p.isEmpty, !parts.contains(where: { $0.isEmpty || $0 == "." || $0 == ".." || $0 == ".git" }), !p.contains("\0") else { throw DBError(description: "Refused a path outside the lab: \(p)") }
            let u = folder.appending(path: p), up = u.deletingLastPathComponent(), root = folder.resolvingSymlinksInPath().path
            // The nearest existing parent must really be inside the lab, even if someone planted a link.
            var near = up; while !FileManager.default.fileExists(atPath: near.path), near.path.count > folder.path.count { near.deleteLastPathComponent() }
            let real = near.resolvingSymlinksInPath().path
            guard real == root || real.hasPrefix(root + "/"), (try? FileManager.default.destinationOfSymbolicLink(atPath: u.path)) == nil else { throw DBError(description: "Refused a path outside the lab: \(p)") }
            try FileManager.default.createDirectory(at: up, withIntermediateDirectories: true)
            try b.write(to: u, atomically: true, encoding: .utf8)
        }
    }
    public func read(_ p: String) -> String { (try? String(contentsOf: folder.appending(path: p), encoding: .utf8)) ?? "" }
    public func files() -> [String] {
        guard let e = FileManager.default.enumerator(at: folder, includingPropertiesForKeys: [.isRegularFileKey], options: .skipsHiddenFiles) else { return [] }
        let base = folder.resolvingSymlinksInPath().path + "/"
        return e.compactMap { $0 as? URL }.filter { (try? $0.resourceValues(forKeys: [.isRegularFileKey]).isRegularFile) == true && !$0.path.contains("__pycache__") && $0.lastPathComponent != "_check.py" }.map { $0.resolvingSymlinksInPath().path.replacingOccurrences(of: base, with: "") }.sorted()
    }

    /// Git with hooks, remotes, pagers and personal configuration switched off.
    @discardableResult public func git(_ args: [String]) async -> ProcessOutcome {
        var env = ToolLocator.baseEnvironment
        env.merge(["GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null", "GIT_TERMINAL_PROMPT": "0", "GIT_PAGER": "cat", "GIT_EDITOR": "true", "GIT_AUTHOR_NAME": "Learner", "GIT_AUTHOR_EMAIL": "learner@localhost",
                   "GIT_COMMITTER_NAME": "Learner", "GIT_COMMITTER_EMAIL": "learner@localhost", "GIT_ALLOW_PROTOCOL": "none", "GIT_CEILING_DIRECTORIES": folder.deletingLastPathComponent().path]) { $1 }
        return await SupervisedProcess(ProcessSpec("/usr/bin/git", ["-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false", "-c", "core.fsmonitor=false"] + args, environment: env, directory: folder, wall: 15)).run()
    }
    @discardableResult public func commit(_ message: String) async -> Bool { guard await git(["add", "-A", "--", ".", ":(exclude)_check.py"]).exitCode == 0 else { return false }; return await git(["commit", "-q", "--allow-empty", "-m", message]).exitCode == 0 }
    public func diff() async -> String { await git(["add", "-AN", "--", ".", ":(exclude)_check.py"]); return await git(["diff", "--no-color", "HEAD"]).out }
    public struct LogEntry: Sendable, Identifiable, Hashable { public var id: String, message: String, date: String }
    public func log() async -> [LogEntry] { await git(["log", "--pretty=format:%h%x09%s%x09%cr"]).out.split(separator: "\n").map { let f = $0.split(separator: "\t", omittingEmptySubsequences: false).map(String.init); return .init(id: f[0], message: f.count > 1 ? f[1] : "", date: f.count > 2 ? f[2] : "") } }
    public func show(_ rev: String) async -> String { await git(["show", "--no-color", "--stat", "-p", rev]).out }

    /// The lab's files as they were at one revision, in a separate throwaway folder.
    public func checkout(_ rev: String) async -> URL? {
        guard rev.wholeMatch(of: /[0-9a-f]{4,40}/) != nil else { return nil }
        let d = Paths.ensure(Paths.runs.appending(path: "rev-\(rev)-\(UUID().uuidString.prefix(6))"))
        for f in await git(["ls-tree", "-r", "--name-only", rev]).out.split(separator: "\n").map(String.init) {
            let u = d.appending(path: f); Paths.ensure(u.deletingLastPathComponent()); try? await git(["show", "\(rev):\(f)"]).stdout.write(to: u)
        }
        return d
    }

    /// Runs one check script in a clean copy, so undeclared files and caches cannot help.
    public func check(_ script: String, timeout: Double, clean: Bool = true) async -> CheckReport {
        guard let py = await ToolLocator.shared.locate(ToolSpec("python3")) else { return .init(lines: [], verdict: .missingTool, log: "Lab checks need Python 3.", seconds: 0) }
        let fm = FileManager.default, dir = clean ? Paths.runs.appending(path: UUID().uuidString) : folder
        if clean {
            Paths.ensure(dir)
            for f in files() { let t = dir.appending(path: f); Paths.ensure(t.deletingLastPathComponent()); try? fm.copyItem(at: folder.appending(path: f), to: t) }
        }
        defer { if clean { try? fm.removeItem(at: dir) } }
        try? script.write(to: dir.appending(path: "_check.py"), atomically: true, encoding: .utf8)
        let o = await SupervisedProcess(ProcessSpec(py.path, ["-B", "_check.py"], environment: ToolLocator.baseEnvironment, directory: dir, wall: timeout)).run()
        if !clean { try? fm.removeItem(at: dir.appending(path: "_check.py")) }
        var lines: [CheckLine] = []
        for l in o.out.split(separator: "\n") {
            if l.hasPrefix("PASS ") { lines.append(.init(id: lines.count, name: String(l.dropFirst(5)), passed: true, reason: "")) }
            else if l.hasPrefix("FAIL ") { let r = l.dropFirst(5), k = r.firstIndex(of: ":"); lines.append(.init(id: lines.count, name: String(k.map { r[..<$0] } ?? r), passed: false, reason: k.map { r[r.index(after: $0)...].trimmingCharacters(in: .whitespaces) } ?? "")) }
        }
        let v: Verdict = o.cancelled ? .cancelled : o.timedOut ? .timeout : o.exitCode == 0 && lines.allSatisfy(\.passed) && !lines.isEmpty ? .passed : lines.isEmpty ? .runtimeError : .wrongAnswer
        return .init(lines: lines, verdict: v, log: String((o.out + o.err).suffix(4000)), seconds: o.wall)
    }
}

public struct PipelineStage: Sendable, Identifiable, Hashable {
    public enum State: String, Sendable { case waiting, running, passed, failed, skipped, blocked }
    public var id: String, title: String, needs: [String], required: Bool, state: State = .waiting, seconds = 0.0, log = ""
    public init(_ id: String, _ title: String, needs: [String] = [], required: Bool = true) { self.id = id; self.title = title; self.needs = needs; self.required = required }
}
public struct Pipeline: Sendable {
    public var stages: [PipelineStage]
    public init(_ s: [PipelineStage]) { stages = s }
    public static let standard = Pipeline([.init("build", "Build"), .init("format", "Formatting", required: false), .init("static", "Static checks", needs: ["build"]), .init("unit", "Unit tests", needs: ["build"]),
                                           .init("integration", "Held-out behaviour", needs: ["unit"]), .init("package", "Clean-folder rehearsal", needs: ["integration"])])
    /// A skipped or blocked required stage can never look green.
    public var verdict: PipelineStage.State {
        let r = stages.filter(\.required)
        return r.contains { $0.state == .failed } ? .failed : r.contains { $0.state == .skipped || $0.state == .blocked } ? .blocked : r.allSatisfy { $0.state == .passed } ? .passed : .waiting
    }
    nonisolated(nonsending) public mutating func run(onlyFailed: Bool = false, _ body: nonisolated(nonsending) (String) async -> (Bool?, Double, String), update: (Pipeline) -> Void = { _ in }) async {
        for i in stages.indices {
            if onlyFailed && stages[i].state == .passed { continue }
            guard stages[i].needs.allSatisfy({ n in stages.first { $0.id == n }?.state == .passed }) else { stages[i].state = .blocked; stages[i].log = "Waiting for an earlier stage that did not pass."; update(self); continue }
            stages[i].state = .running; update(self)
            let (ok, s, log) = await body(stages[i].id)
            stages[i].state = ok == nil ? .skipped : ok! ? .passed : .failed; stages[i].seconds = s; stages[i].log = log
            update(self)
        }
    }
}
