import CryptoKit
import Foundation

// Stable value types shared across module boundaries.

public typealias LanguageID = String

public func digest(_ parts: String...) -> String { digest(parts) }
public func digest(_ parts: [String]) -> String {
    var h = SHA256()
    for p in parts { h.update(data: Data(p.utf8)); h.update(data: Data([0])) }
    return h.finalize().prefix(12).map { String(format: "%02x", $0) }.joined()
}

/// Injected so schedules can be tested across midnight, time zones and missed weeks.
public protocol WallClock: Sendable { func now() -> Date }
public struct SystemClock: WallClock { public init() {}; public func now() -> Date { Date() } }
/// Real time plus an offset, for checks that need to reach a later day. Attempts made on it are marked as simulated.
public final class AheadClock: WallClock, @unchecked Sendable {
    private let lock = NSLock(); private var ahead: TimeInterval = 0
    public init() {}
    public func now() -> Date { lock.withLock { Date().addingTimeInterval(ahead) } }
    public func advance(days: Double) { lock.withLock { ahead += days * 86400 } }
}
public final class TestClock: WallClock, @unchecked Sendable {
    private let lock = NSLock(); private var t: Date
    public init(_ t: Date) { self.t = t }
    public func now() -> Date { lock.withLock { t } }
    public func advance(days: Double = 0, minutes: Double = 0) { lock.withLock { t += days * 86400 + minutes * 60 } }
    public func set(_ d: Date) { lock.withLock { t = d } }
}

public enum RunKind: String, Codable, Sendable { case manual, live, test, trace, stress, build, probe, project, check }

public enum StdinSource: Codable, Sendable, Equatable {
    case none, text(String), interactive
    public var digestText: String {
        switch self { case .none: "∅"; case .text(let s): s; case .interactive: "tty" }
    }
}

public struct ResourcePolicy: Codable, Sendable, Equatable {
    public var wall: Double
    public var buildWall: Double
    public var outputBytes: Int
    public var cpuSeconds: Int
    public init(wall: Double = 5, buildWall: Double = 60, outputBytes: Int = 1 << 20, cpuSeconds: Int = 0) {
        self.wall = wall; self.buildWall = buildWall; self.outputBytes = outputBytes; self.cpuSeconds = cpuSeconds
    }
    public static let scratch = ResourcePolicy()
    public static let interactive = ResourcePolicy(wall: 1800)
    public static let project = ResourcePolicy(wall: 60, buildWall: 180, outputBytes: 4 << 20)
}

/// Everything that decides what a run means. Immutable once made.
public struct RunRequest: Sendable, Identifiable {
    public let id: UUID
    public let session: String
    public let document: String
    public let revision: Int
    public let language: LanguageID
    public let source: String
    public let sourceDigest: String
    public let fileName: String
    public let workingDirectory: URL?
    public let arguments: [String]
    public let stdin: StdinSource
    public let policy: ResourcePolicy
    public let kind: RunKind
    public let trusted: Bool

    public init(session: String = "scratch", document: String = "scratch", revision: Int = 0, language: LanguageID, source: String,
                fileName: String? = nil, workingDirectory: URL? = nil, arguments: [String] = [], stdin: StdinSource = .none,
                policy: ResourcePolicy = .scratch, kind: RunKind = .manual, trusted: Bool = true) {
        id = UUID(); self.session = session; self.document = document; self.revision = revision
        self.language = language; self.source = source; sourceDigest = digest(source)
        self.fileName = fileName ?? LanguageRegistry.shared.adapter(language)?.fileName ?? "main.txt"
        self.workingDirectory = workingDirectory; self.arguments = arguments; self.stdin = stdin
        self.policy = policy; self.kind = kind; self.trusted = trusted
    }
}

public enum RunPhase: String, Codable, Sendable { case waiting, preparing, compiling, running, awaitingInput, finished }

public enum RunEvent: Sendable {
    case phase(RunPhase)
    case stdout(String)
    case stderr(String)
    case diagnostics([Diagnostic])
}

public enum Verdict: String, Codable, Sendable, CaseIterable {
    case passed, wrongAnswer, compileError, runtimeError, timeout, outputLimit, cancelled, missingTool, untrusted, testerError
    public var title: String {
        switch self {
        case .passed: "Passed"; case .wrongAnswer: "Wrong answer"; case .compileError: "Build error"
        case .runtimeError: "Runtime error"; case .timeout: "Time limit"; case .outputLimit: "Output limit"
        case .cancelled: "Stopped"; case .missingTool: "Tool missing"; case .untrusted: "Not trusted"; case .testerError: "Tester error"
        }
    }
    public var symbol: String {
        switch self {
        case .passed: "checkmark"; case .wrongAnswer: "xmark"; case .compileError: "hammer"
        case .runtimeError: "bolt.trianglebadge.exclamationmark"; case .timeout: "clock.badge.exclamationmark"
        case .outputLimit: "text.badge.xmark"; case .cancelled: "stop"; case .missingTool: "wrench.and.screwdriver"
        case .untrusted: "lock"; case .testerError: "questionmark.diamond"
        }
    }
}

public struct Diagnostic: Sendable, Identifiable, Hashable, Codable {
    public enum Severity: String, Sendable, Codable { case error, warning, note }
    public var id: String { "\(file):\(line):\(column):\(message)" }
    public var file: String
    public var line: Int
    public var column: Int
    public var severity: Severity
    public var message: String
    public var code: String
    public init(file: String, line: Int, column: Int, severity: Severity, message: String, code: String = "") {
        self.file = file; self.line = line; self.column = column; self.severity = severity; self.message = message; self.code = code
    }
}

public struct RunResult: Sendable {
    public var requestID: UUID
    public var document: String
    public var revision: Int
    public var sourceDigest: String
    public var stdinDigest: String
    public var verdict: Verdict
    public var exitCode: Int32?
    public var signal: Int32?
    public var stdout: String
    public var stderr: String
    public var buildLog: String
    public var truncated: Bool
    public var diagnostics: [Diagnostic]
    public var queueSeconds: Double
    public var buildSeconds: Double
    public var runSeconds: Double
    public var peakMemory: Int
    public var cpuSeconds: Double
    public var usedCachedBuild: Bool
    public var toolchain: String
    public var command: [String]
    public var note: String

    public static func failure(_ r: RunRequest, _ v: Verdict, _ note: String) -> RunResult {
        RunResult(requestID: r.id, document: r.document, revision: r.revision, sourceDigest: r.sourceDigest,
                  stdinDigest: digest(r.stdin.digestText), verdict: v, exitCode: nil, signal: nil, stdout: "", stderr: "", buildLog: "",
                  truncated: false, diagnostics: [], queueSeconds: 0, buildSeconds: 0, runSeconds: 0, peakMemory: 0, cpuSeconds: 0,
                  usedCachedBuild: false, toolchain: "", command: [], note: note)
    }
    /// A result belongs on screen only while the document still holds the same revision and input.
    public func isCurrent(document: String, revision: Int, stdin: StdinSource) -> Bool {
        self.document == document && self.revision == revision && stdinDigest == digest(stdin.digestText)
    }
}

public enum Paths {
    nonisolated(unsafe) public static var overrideRoot: URL?   // set once at launch by tests
    public static var support: URL {
        if let r = overrideRoot { return ensure(r.appending(path: "Support")) }
        return ensure(FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0].appending(path: "CodeMastery"))
    }
    public static var caches: URL {
        if let r = overrideRoot { return ensure(r.appending(path: "Caches")) }
        return ensure(FileManager.default.urls(for: .cachesDirectory, in: .userDomainMask)[0].appending(path: "CodeMastery"))
    }
    public static var runs: URL { ensure(caches.appending(path: "runs")) }
    public static var builds: URL { ensure(caches.appending(path: "builds")) }
    @discardableResult public static func ensure(_ u: URL) -> URL {
        try? FileManager.default.createDirectory(at: u, withIntermediateDirectories: true); return u
    }
}
