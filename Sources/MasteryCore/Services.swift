import Foundation

/// Minimal framed JSON-RPC used by both the language-server and debug-adapter clients.
final class FramedPeer: @unchecked Sendable {
    private let lock = NSLock()
    private var buffer = Data()
    private var process: SupervisedProcess!
    private let onMessage: @Sendable ([String: Any]) -> Void
    private(set) var running = true

    init(executable: String, arguments: [String], environment: [String: String], directory: URL, onMessage: @escaping @Sendable ([String: Any]) -> Void, onExit: @escaping @Sendable (ProcessOutcome) -> Void) {
        self.onMessage = onMessage
        var spec = ProcessSpec(executable, arguments, environment: environment, directory: directory, input: .interactive, wall: 86400)
        spec.retain = false
        process = SupervisedProcess(spec) { [weak self] s, d in if s == .stdout { self?.feed(d) } }
        let p = process!
        Task.detached { let o = await p.run(); self.lock.withLock { self.running = false }; onExit(o) }
    }
    private func feed(_ d: Data) {
        var ready: [[String: Any]] = []
        lock.withLock {
            buffer.append(d)
            while let r = buffer.range(of: Data("\r\n\r\n".utf8)) {
                let head = String(decoding: buffer[buffer.startIndex..<r.lowerBound], as: UTF8.self)
                guard let n = head.split(separator: "\r\n").first(where: { $0.lowercased().hasPrefix("content-length:") }).flatMap({ Int($0.dropFirst(15).trimmingCharacters(in: .whitespaces)) }), n < 64 << 20 else { buffer = Data(); return }
                guard buffer.distance(from: r.upperBound, to: buffer.endIndex) >= n else { return }
                let e = buffer.index(r.upperBound, offsetBy: n)
                if let o = try? JSONSerialization.jsonObject(with: buffer[r.upperBound..<e]) as? [String: Any] { ready.append(o) }
                buffer = Data(buffer[e...])
            }
        }
        ready.forEach(onMessage)
    }
    func send(_ o: [String: Any]) {
        guard let d = try? JSONSerialization.data(withJSONObject: o) else { return }
        process.send("Content-Length: \(d.count)\r\n\r\n" + String(decoding: d, as: UTF8.self))
    }
    func stop() { process.stop() }
}

public struct CompletionItem: Sendable, Hashable, Identifiable { public var id: String { label + detail }; public var label: String, detail: String, insert: String }
public struct LSPEdit: Sendable, Equatable { public var startLine: Int, startChar: Int, endLine: Int, endChar: Int, text: String }
public struct LSPRef: Sendable, Equatable, Identifiable { public var id: String { "\(line):\(column)" }; public var line: Int, column: Int, preview: String }
public struct SignatureInfo: Sendable, Equatable { public var label: String, documentation: String, parameters: [String], activeParameter: Int }
public struct CodeFix: Sendable, Equatable, Identifiable { public var id: String { title }; public var title: String, kind: String, edits: [LSPEdit] }

/// One managed language server for one scratch document. Starts on demand, backs off after crashes, stops when idle.
public actor LanguageServer {
    public enum State: Sendable, Equatable { case off, starting, ready, unavailable(String) }
    public private(set) var state = State.off
    public private(set) var capabilities: Set<String> = []
    private var peer: FramedPeer?
    private var next = 1
    private var waiting: [Int: CheckedContinuation<String?, Never>] = [:]
    private var crashes = 0, turn = 0
    private var version = 0
    private var uri = "", folder: URL?
    private var text = ""
    public private(set) var diagnostics: [Diagnostic] = []
    private var lastUse = Date()
    public let language: String
    public init(language: String) { self.language = language }

    public func start(text: String) async {
        guard peer == nil, crashes < 3, let a = LanguageRegistry.shared.adapter(language), let cmd = a.server else { if peer == nil { state = .unavailable("No language server for this language.") }; return }
        guard let tool = await ToolLocator.shared.locate(ToolSpec(cmd[0], ["--version"])) else { state = .unavailable("`\(cmd[0])` is not installed. Basic editing still works."); return }
        if cmd[0] == "rust-analyzer" {
            let check = await SupervisedProcess(ProcessSpec(tool.path, ["--version"], environment: ToolLocator.baseEnvironment, directory: Paths.caches, wall: 5)).run()
            if !check.succeeded && (check.err + check.out).contains("Unknown binary") {
                state = .unavailable("`rust-analyzer` is not installed in this Rust toolchain. Add it with: `rustup component add rust-analyzer`."); return
            }
        }
        guard peer == nil else { return }
        state = .starting
        let dir = Paths.ensure(Paths.caches.appending(path: "lsp/\(language)-\(UUID().uuidString.prefix(6))")).resolvingSymlinksInPath(); folder = dir
        var file = dir.appending(path: a.fileName)
        if language == "rust" {
            Paths.ensure(dir.appending(path: "src")); file = dir.appending(path: "src/main.rs")
            try? "[package]\nname = \"practice\"\nversion = \"0.1.0\"\nedition = \"2021\"\n".write(to: dir.appending(path: "Cargo.toml"), atomically: true, encoding: .utf8)
        } else if ["cpp", "c"].contains(language) {
            let sdk = await SupervisedProcess(ProcessSpec("/usr/bin/xcrun", ["--show-sdk-path"], environment: ToolLocator.baseEnvironment, directory: dir)).run().out.trimmingCharacters(in: .whitespacesAndNewlines)
            try? "-std=\(language == "cpp" ? "c++20" : "c17")\n-Wall\n-Wextra\n-isysroot\n\(sdk)\n".write(to: dir.appending(path: "compile_flags.txt"), atomically: true, encoding: .utf8)
        }
        try? text.write(to: file, atomically: true, encoding: .utf8)
        uri = file.absoluteString; self.text = text; turn += 1; let mine = turn
        peer = FramedPeer(executable: tool.path, arguments: Array(cmd.dropFirst()), environment: ToolLocator.baseEnvironment, directory: dir,
                          onMessage: { m in let d = try? JSONSerialization.data(withJSONObject: m); Task { await self.receive(d ?? Data()) } }, onExit: { _ in Task { await self.exited(mine) } })
        let r = await request("initialize", ["processId": Int(getpid()), "rootUri": dir.absoluteString, "capabilities": ["textDocument": ["completion": ["completionItem": ["snippetSupport": false]], "hover": ["contentFormat": ["plaintext"]], "references": [:] as [String: Any], "signatureHelp": ["signatureInformation": ["documentationFormat": ["plaintext"], "parameterInformation": ["labelOffsetSupport": false]]], "codeAction": ["codeActionLiteralSupport": ["codeActionKind": ["valueSet": ["quickfix", "refactor"]]]], "publishDiagnostics": [:] as [String: Any], "rename": [:] as [String: Any]], "general": ["positionEncodings": ["utf-16"]]] as [String: Any]], timeout: 25)
        guard let r, let o = json(r) as? [String: Any], let c = o["capabilities"] as? [String: Any] else { await stop(); crashes += 1; state = .unavailable("The language server did not answer."); return }
        capabilities = Set(c.keys.filter { !((c[$0] as? Bool) == false) })
        notify("initialized", [:])
        version = 1
        notify("textDocument/didOpen", ["textDocument": ["uri": uri, "languageId": language, "version": version, "text": text]])
        state = .ready
    }
    private func json(_ s: String) -> Any? { try? JSONSerialization.jsonObject(with: Data(s.utf8), options: .fragmentsAllowed) }
    private func exited(_ t: Int) { guard t == turn else { return }; let was = state; peer = nil; for (_, c) in waiting { c.resume(returning: nil) }; waiting = [:]; if was == .ready || was == .starting { crashes += 1; state = .off } }
    public func stop() async { if let p = peer { state = .off; p.send(["jsonrpc": "2.0", "method": "exit"]); p.stop() }; peer = nil; for (_, c) in waiting { c.resume(returning: nil) }; waiting = [:]; if let f = folder { try? FileManager.default.removeItem(at: f) }; folder = nil }
    public func stopIfIdle(after s: Double = 300) async { if Date().timeIntervalSince(lastUse) > s { await stop() } }

    private func receive(_ d: Data) {
        guard let m = try? JSONSerialization.jsonObject(with: d) as? [String: Any] else { return }
        if let id = m["id"] as? Int, m["method"] == nil {
            let r = m["result"].flatMap { try? JSONSerialization.data(withJSONObject: $0, options: .fragmentsAllowed) }.map { String(decoding: $0, as: UTF8.self) }
            waiting.removeValue(forKey: id)?.resume(returning: r)
        } else if m["method"] as? String == "textDocument/publishDiagnostics", let p = m["params"] as? [String: Any], sameURI(p["uri"] as? String) {
            diagnostics = (p["diagnostics"] as? [[String: Any]] ?? []).compactMap { x in
                guard let r = x["range"] as? [String: Any], let s = r["start"] as? [String: Int] else { return nil }
                let v = x["severity"] as? Int ?? 1
                return Diagnostic(file: "", line: (s["line"] ?? 0) + 1, column: (s["character"] ?? 0) + 1, severity: v == 1 ? .error : v == 2 ? .warning : .note, message: x["message"] as? String ?? "", code: (x["code"] as? String) ?? "")
            }
        } else if let id = m["id"], m["method"] != nil { peer?.send(["jsonrpc": "2.0", "id": id, "result": NSNull()]) }
    }
    private func notify(_ m: String, _ p: [String: Any]) { peer?.send(["jsonrpc": "2.0", "method": m, "params": p]) }
    private func request(_ m: String, _ p: [String: Any], timeout: Double = 4) async -> String? {
        guard let peer else { return nil }
        lastUse = Date()
        let id = next; next += 1
        peer.send(["jsonrpc": "2.0", "id": id, "method": m, "params": p])
        Task { try? await Task.sleep(for: .seconds(timeout)); self.expire(id) }
        return await withCheckedContinuation { waiting[id] = $0 }
    }
    private func expire(_ id: Int) { waiting.removeValue(forKey: id)?.resume(returning: nil) }
    public func update(_ t: String) { guard state == .ready, t != text else { return }; text = t; version += 1; notify("textDocument/didChange", ["textDocument": ["uri": uri, "version": version], "contentChanges": [["text": t]]]) }

    /// LSP positions are UTF-16 lines and columns, the same units NSString uses.
    public static func position(_ t: String, _ offset: Int) -> [String: Int] {
        let s = t as NSString, o = min(offset, s.length); var line = 0, start = 0
        s.enumerateSubstrings(in: NSRange(location: 0, length: o), options: [.byLines, .substringNotRequired]) { _, _, r, _ in if r.location + r.length <= o, NSMaxRange(r) <= o, r.length >= 0 { if NSMaxRange(r) < o || (o > 0 && s.character(at: o - 1) == 10 && NSMaxRange(r) == o) { line += 1; start = NSMaxRange(r) } } }
        return ["line": line, "character": o - start]
    }
    private func at(_ o: Int) -> [String: Any] { ["textDocument": ["uri": uri], "position": Self.position(text, o)] }
    public func complete(at o: Int) async -> [CompletionItem] {
        guard state == .ready, let r = await request("textDocument/completion", at(o)), let j = json(r) else { return [] }
        let a = (j as? [String: Any])?["items"] as? [[String: Any]] ?? j as? [[String: Any]] ?? []
        return a.sorted { ($0["sortText"] as? String ?? "") < ($1["sortText"] as? String ?? "") }.prefix(40).map { x in
            let l = (x["label"] as? String ?? "").trimmingCharacters(in: .whitespaces)
            return CompletionItem(label: l, detail: x["detail"] as? String ?? "", insert: (x["textEdit"] as? [String: Any])?["newText"] as? String ?? x["insertText"] as? String ?? l)
        }
    }
    public func hover(at o: Int) async -> String? {
        guard state == .ready, let r = await request("textDocument/hover", at(o)), let j = json(r) as? [String: Any] else { return nil }
        return (j["contents"] as? [String: Any])?["value"] as? String ?? j["contents"] as? String
    }
    private func sameURI(_ other: String?) -> Bool {
        guard let other else { return false }
        if other == uri { return true }
        guard let a = URL(string: other), let b = URL(string: uri), a.isFileURL, b.isFileURL else { return false }
        return a.resolvingSymlinksInPath().standardizedFileURL.path == b.resolvingSymlinksInPath().standardizedFileURL.path
    }
    public func definition(at o: Int) async -> (line: Int, column: Int)? {
        guard state == .ready, let r = await request("textDocument/definition", at(o)), let j = json(r) else { return nil }
        let x = (j as? [[String: Any]])?.first ?? j as? [String: Any]
        guard sameURI(x?["uri"] as? String ?? x?["targetUri"] as? String), let s = ((x?["range"] ?? x?["targetSelectionRange"]) as? [String: Any])?["start"] as? [String: Int] else { return nil }
        return ((s["line"] ?? 0) + 1, (s["character"] ?? 0) + 1)
    }
    public func rename(at o: Int, to n: String) async -> [(range: (Int, Int, Int, Int), text: String)] {
        return await renameEdits(at: o, to: n).map { (($0.startLine, $0.startChar, $0.endLine, $0.endChar), $0.text) }
    }
    public func renameEdits(at o: Int, to n: String) async -> [LSPEdit] {
        guard state == .ready, let r = await request("textDocument/rename", at(o).merging(["newName": n]) { $1 }), let j = json(r) as? [String: Any] else { return [] }
        return extractEdits(from: j)
    }
    public func references(at o: Int, includeDeclaration: Bool = true) async -> [LSPRef] {
        guard state == .ready, let r = await request("textDocument/references", at(o).merging(["context": ["includeDeclaration": includeDeclaration]]) { $1 }), let j = json(r) as? [[String: Any]] else { return [] }
        let lines = text.components(separatedBy: "\n")
        return j.compactMap { x in
            guard sameURI(x["uri"] as? String), let s = (x["range"] as? [String: Any])?["start"] as? [String: Int] else { return nil }
            let l = s["line"] ?? 0, c = s["character"] ?? 0
            return LSPRef(line: l + 1, column: c + 1, preview: lines.indices.contains(l) ? lines[l].trimmingCharacters(in: .whitespaces) : "")
        }.sorted { ($0.line, $0.column) < ($1.line, $1.column) }
    }
    public func signatureHelp(at o: Int) async -> SignatureInfo? {
        guard state == .ready, let r = await request("textDocument/signatureHelp", at(o)), let j = json(r) as? [String: Any], let sigs = j["signatures"] as? [[String: Any]], !sigs.isEmpty else { return nil }
        let idx = min(max(0, j["activeSignature"] as? Int ?? 0), sigs.count - 1), sig = sigs[idx]
        let params = (sig["parameters"] as? [[String: Any]] ?? []).compactMap { p -> String? in
            if let l = p["label"] as? String { return l }
            if let a = p["label"] as? [Int], a.count == 2, let label = sig["label"] as? String {
                let ns = label as NSString; guard a[0] >= 0, a[1] <= ns.length, a[0] <= a[1] else { return nil }
                return ns.substring(with: NSRange(location: a[0], length: a[1] - a[0]))
            }
            return nil
        }
        let doc = (sig["documentation"] as? [String: Any])?["value"] as? String ?? sig["documentation"] as? String ?? ""
        return SignatureInfo(label: sig["label"] as? String ?? "", documentation: doc, parameters: params, activeParameter: sig["activeParameter"] as? Int ?? j["activeParameter"] as? Int ?? 0)
    }
    public func codeActions(at o: Int, diagnostics list: [Diagnostic]? = nil) async -> [CodeFix] {
        guard state == .ready else { return [] }
        let pos = Self.position(text, o)
        let diags = (list ?? diagnostics).map { d -> [String: Any] in
            ["range": ["start": ["line": max(0, d.line - 1), "character": max(0, d.column - 1)], "end": ["line": max(0, d.line - 1), "character": max(0, d.column)]], "severity": d.severity == .error ? 1 : d.severity == .warning ? 2 : 3, "message": d.message]
        }
        let params: [String: Any] = ["textDocument": ["uri": uri], "range": ["start": pos, "end": pos], "context": ["diagnostics": diags]]
        guard let r = await request("textDocument/codeAction", params), let items = json(r) as? [[String: Any]] else { return [] }
        return items.compactMap { x in
            guard let title = x["title"] as? String, let edit = x["edit"] as? [String: Any] else { return nil }
            let edits = extractEdits(from: edit); guard !edits.isEmpty else { return nil }
            return CodeFix(title: title, kind: x["kind"] as? String ?? "", edits: edits)
        }
    }
    private func extractEdits(from j: [String: Any]) -> [LSPEdit] {
        let changes = (j["changes"] as? [String: [[String: Any]]])?.first { sameURI($0.key) }?.value
        let edits = changes ?? (j["documentChanges"] as? [[String: Any]])?.first { sameURI(($0["textDocument"] as? [String: Any])?["uri"] as? String) }?["edits"] as? [[String: Any]] ?? []
        return edits.compactMap { e in guard let g = e["range"] as? [String: [String: Int]], let a = g["start"], let b = g["end"] else { return nil }; return LSPEdit(startLine: a["line"] ?? 0, startChar: a["character"] ?? 0, endLine: b["line"] ?? 0, endChar: b["character"] ?? 0, text: e["newText"] as? String ?? "") }
    }
    /// Applies LSP UTF-16 edits cleanly in reverse document order so every offset stays accurate.
    public static func applyEdits(_ edits: [LSPEdit], to text: String) -> String {
        let ns = NSMutableString(string: text)
        var lineStarts: [Int] = [0]
        let len = ns.length
        var buf = [UInt16](repeating: 0, count: len)
        if len > 0 { ns.getCharacters(&buf, range: NSRange(location: 0, length: len)) }
        for i in 0..<len where buf[i] == 10 { lineStarts.append(i + 1) }
        func offset(_ line: Int, _ char: Int) -> Int {
            guard line >= 0, line < lineStarts.count else { return len }
            let end = line + 1 < lineStarts.count ? lineStarts[line + 1] - 1 : len
            return min(max(lineStarts[line], lineStarts[line] + char), max(lineStarts[line], end))
        }
        let ranges = edits.map { (range: NSRange(location: offset($0.startLine, $0.startChar), length: max(0, offset($0.endLine, $0.endChar) - offset($0.startLine, $0.startChar))), text: $0.text) }
            .sorted { ($0.range.location, $0.range.length) > ($1.range.location, $1.range.length) }
        for r in ranges where NSMaxRange(r.range) <= ns.length { ns.replaceCharacters(in: r.range, with: r.text) }
        return ns as String
    }
}

/// Debug Adapter Protocol client for lldb-dap. macOS asks for permission the first time a debugger attaches.
public actor Debugger {
    public struct Frame: Sendable, Identifiable, Hashable { public var id: Int, name: String, line: Int }
    public struct Variable: Sendable, Identifiable, Hashable { public var id: String { name }; public var name: String, value: String, type: String }
    public enum State: Sendable, Equatable { case idle, launching, running, stopped(String), ended, failed(String) }
    public private(set) var state = State.idle
    public private(set) var frames: [Frame] = []
    public private(set) var variables: [Variable] = []
    public private(set) var output = ""
    public private(set) var capabilities: [String: Bool] = [:]
    private var peer: FramedPeer?, seq = 1, waiting: [Int: CheckedContinuation<String?, Never>] = [:], thread = 0, initialized = false, folder: URL?
    private var initWaiter: CheckedContinuation<Void, Never>?
    public init() {}

    /// Whether Developer Mode already allows debugging without a prompt.
    public static func permission() async -> (enabled: Bool, detail: String) {
        let o = await SupervisedProcess(ProcessSpec("/usr/sbin/DevToolsSecurity", ["-status"], environment: ToolLocator.baseEnvironment, directory: Paths.caches)).run()
        return (o.out.contains("enabled"), o.out.trimmingCharacters(in: .whitespacesAndNewlines))
    }
    public func handshake() async -> Bool {
        guard peer == nil, let t = await ToolLocator.shared.locate(ToolSpec("lldb-dap", ["--version"])) else { state = .failed("`lldb-dap` was not found. It comes with Xcode."); return false }
        let dir = Paths.ensure(Paths.runs.appending(path: UUID().uuidString)); folder = dir
        peer = FramedPeer(executable: t.path, arguments: [], environment: ToolLocator.baseEnvironment, directory: dir, onMessage: { m in let d = try? JSONSerialization.data(withJSONObject: m); Task { await self.receive(d ?? Data()) } }, onExit: { _ in Task { await self.exited() } })
        guard let r = await request("initialize", ["clientID": "codemastery", "adapterID": "lldb-dap", "linesStartAt1": true, "columnsStartAt1": true, "pathFormat": "path"]), let c = (try? JSONSerialization.jsonObject(with: Data(r.utf8))) as? [String: Any] else { return false }
        capabilities = c.compactMapValues { $0 as? Bool }
        return true
    }
    public func launch(language: String, source: String, breakpoints: [Int], stdin: String) async {
        state = .launching
        guard let a = LanguageRegistry.shared.adapter(language), a.debugAdapter, let b = a.build, let tool = await ToolLocator.shared.locate(a.tools[0]) else { state = .failed("Debugging is available for C, C++, Rust and Swift."); return }
        guard await handshake(), let dir = folder else { if case .failed = state {} else { state = .failed("The debugger did not start.") }; peer?.stop(); return }
        let src = dir.appending(path: a.fileName), exe = dir.appending(path: "program").path, inp = dir.appending(path: "stdin.txt")
        try? source.write(to: src, atomically: true, encoding: .utf8); try? stdin.write(to: inp, atomically: true, encoding: .utf8)
        let cmd = b.filter { $0 != "-O1" && $0 != "opt-level=1" }.map { $0.replacingOccurrences(of: "{tool}", with: tool.path).replacingOccurrences(of: "{src}", with: src.path).replacingOccurrences(of: "{exe}", with: exe) }
        let fixed = language == "rust" ? cmd.enumerated().filter { i, s in !(s == "-C" && i + 1 < cmd.count && cmd[i + 1] == "--color=never") && !(s == "-C" && i + 1 < cmd.count && cmd[i + 1] == "-C") }.map(\.element) : cmd
        let o = await SupervisedProcess(ProcessSpec(fixed[0], Array(fixed.dropFirst()), environment: ToolLocator.baseEnvironment, directory: dir, wall: 60)).run()
        guard o.succeeded else { state = .failed("Build error: \(o.err.prefix(300))"); stop(); return }
        Task { if await self.request("launch", ["program": exe, "cwd": dir.path, "stopOnEntry": false, "stdio": [inp.path, NSNull(), NSNull()], "disableASLR": false], timeout: 60) == nil { self.refused("The debugger did not start the program.") } }
        if !initialized { await withCheckedContinuation { initWaiter = $0 } }
        guard peer != nil, state == .launching else { return }
        _ = await request("setBreakpoints", ["source": ["path": src.path], "breakpoints": breakpoints.map { ["line": $0] }])
        _ = await request("configurationDone", [:])
        if state == .launching { state = .running }
    }
    private func refused(_ why: String) { guard state == .launching || state == .running else { return }; state = .failed(why); initWaiter?.resume(); initWaiter = nil; peer?.stop() }
    public func step(_ command: String) async { guard case .stopped = state else { return }; state = .running; _ = await request(command, ["threadId": thread]) }   // continue, next, stepIn, stepOut
    public func pause() async { _ = await request("pause", ["threadId": thread]) }
    public func select(frame: Int) async { await loadVariables(frame) }
    public func stop() { peer?.stop(); exited() }
    private func exited() { peer = nil; initWaiter?.resume(); initWaiter = nil; for (_, c) in waiting { c.resume(returning: nil) }; waiting = [:]; if let f = folder { try? FileManager.default.removeItem(at: f) }; folder = nil; if case .failed = state {} else { state = .ended } }
    private func receive(_ d: Data) async {
        guard let m = try? JSONSerialization.jsonObject(with: d) as? [String: Any] else { return }
        if m["type"] as? String == "response", let id = m["request_seq"] as? Int {
            if m["success"] as? Bool == false, let msg = m["message"] as? String, m["command"] as? String == "launch" { refused(msg) }
            let b = m["body"].flatMap { try? JSONSerialization.data(withJSONObject: $0) }.map { String(decoding: $0, as: UTF8.self) }
            waiting.removeValue(forKey: id)?.resume(returning: b ?? "{}")
        } else if m["type"] as? String == "event" {
            let b = m["body"] as? [String: Any] ?? [:]
            switch m["event"] as? String {
            case "initialized": initialized = true; initWaiter?.resume(); initWaiter = nil
            case "output": if (b["category"] as? String ?? "stdout") == "stdout" { output = String((output + (b["output"] as? String ?? "")).suffix(100_000)) }
            case "stopped": thread = b["threadId"] as? Int ?? thread; await loadStack(); state = .stopped(b["reason"] as? String ?? "")
            case "exited": state = .ended
            case "terminated": state = .ended; peer?.stop()   // otherwise each session would leave a debugger running
            default: break
            }
        }
    }
    private func loadStack() async {
        guard let r = await request("stackTrace", ["threadId": thread, "levels": 40]), let j = (try? JSONSerialization.jsonObject(with: Data(r.utf8))) as? [String: Any] else { return }
        frames = (j["stackFrames"] as? [[String: Any]] ?? []).map { Frame(id: $0["id"] as? Int ?? 0, name: $0["name"] as? String ?? "", line: $0["line"] as? Int ?? 0) }
        if let f = frames.first { await loadVariables(f.id) }
    }
    private func loadVariables(_ f: Int) async {
        guard let r = await request("scopes", ["frameId": f]), let j = (try? JSONSerialization.jsonObject(with: Data(r.utf8))) as? [String: Any], let s = (j["scopes"] as? [[String: Any]])?.first(where: { ($0["name"] as? String)?.contains("Local") == true }), let ref = s["variablesReference"] as? Int,
              let v = await request("variables", ["variablesReference": ref]), let k = (try? JSONSerialization.jsonObject(with: Data(v.utf8))) as? [String: Any] else { variables = []; return }
        variables = (k["variables"] as? [[String: Any]] ?? []).map { Variable(name: $0["name"] as? String ?? "", value: $0["value"] as? String ?? "unknown", type: $0["type"] as? String ?? "") }
    }
    private func request(_ c: String, _ a: [String: Any], timeout: Double = 15) async -> String? {
        guard let peer else { return nil }
        let id = seq; seq += 1
        peer.send(["seq": id, "type": "request", "command": c, "arguments": a])
        Task { try? await Task.sleep(for: .seconds(timeout)); self.expire(id) }
        return await withCheckedContinuation { waiting[id] = $0 }
    }
    private func expire(_ id: Int) { waiting.removeValue(forKey: id)?.resume(returning: nil) }
}
