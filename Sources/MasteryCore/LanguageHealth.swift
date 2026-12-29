import Foundation
import Synchronization

/// The outcome of really running an adapter's sample program. Nothing is called tested without one of these.
public struct AdapterProbe: Codable, Sendable, Equatable {
    public var at: Date, passed: Bool, detail: String, tools: [ResolvedTool]
    public init(at: Date, passed: Bool, detail: String, tools: [ResolvedTool]) { self.at = at; self.passed = passed; self.detail = detail; self.tools = tools }
}
public struct CapabilityCell: Sendable, Equatable {
    public enum State: String, Sendable { case works, ready, missing, no }
    public var state: State, reason: String
}
public enum LanguageHealth {
    static let highlighted: Set<String> = ["python", "cpp", "c", "objc", "rust", "swift", "javascript", "typescript", "go", "java", "kotlin", "scala", "csharp", "dart", "zig", "php", "fsharp", "sql", "html", "css", "ruby", "perl", "bash", "zsh", "r", "julia", "elixir", "nim", "yaml", "toml", "haskell", "lua", "ocaml", "clojure", "erlang", "fortran", "json", "markdown"]
    /// Runs the sample through the same runner the editor uses.
    public static func probe(_ a: LanguageAdapter, locator: ToolLocator = .shared, runner: Runner = .shared, at: Date = Date()) async -> AdapterProbe {
        var found: [ResolvedTool] = []
        for t in a.tools { guard let r = await locator.locate(t) else { return AdapterProbe(at: at, passed: false, detail: "`\(t.name)` was not found. \(a.install)", tools: found) }; found.append(r) }
        guard a.isExecutable else { return AdapterProbe(at: at, passed: true, detail: "Edited here, not run.", tools: found) }
        let r = await runner.execute(RunRequest(session: "probe-\(a.id)", document: "probe-\(a.id)", language: a.id, source: a.fixture, stdin: .text(a.fixtureInput), policy: .project))
        let ok = r.verdict == .passed && Comparison.tokens.matches(r.stdout, a.fixtureOutput)
        return AdapterProbe(at: at, passed: ok, detail: ok ? "The sample printed the right answer in \(Int(r.runSeconds * 1000)) ms." : r.verdict == .passed ? "The sample printed “\(r.stdout.prefix(60))” instead of “\(a.fixtureOutput)”." : "\(r.verdict.title). \((r.stderr.isEmpty ? r.buildLog : r.stderr).prefix(200))", tools: found)
    }
    /// What works today, one honest reason for each cell.
    public static func cell(_ a: LanguageAdapter, _ c: Capability, probe: AdapterProbe?, tools: Set<String>, lessons: Int) -> CapabilityCell {
        func when(_ yes: Bool, _ why: String, else no: String) -> CapabilityCell {
            guard yes else { return .init(state: .no, reason: no) }
            if probe == nil, !tools.isEmpty, let t = a.tools.first(where: { !tools.contains($0.name) }) { return .init(state: .missing, reason: "\(t.name) was not found. \(a.install)") }
            guard let p = probe else { return .init(state: .ready, reason: "\(why) Not tested on this Mac yet.") }
            return .init(state: p.passed ? .works : .missing, reason: p.passed ? why : p.detail)
        }
        let sql = a.id == "sql"
        switch c {
        case .edit: return .init(state: .works, reason: "Opens, edits and saves .\(a.extensions.first ?? "txt") files.")
        case .highlight: return highlighted.contains(a.id) ? .init(state: .works, reason: "Colored as you type.") : .init(state: .no, reason: "Shown as plain text.")
        case .run: return when(a.isExecutable, "Runs a single file.", else: "This is a data format, not a program.")
        case .live: return when(a.isExecutable && a.liveByDefault, "Runs \(a.quietMilliseconds) ms after you stop typing.", else: a.isExecutable ? "Off by default, because each run could change files. Press Run instead." : "Nothing to run.")
        case .stdin: return when(a.isExecutable && !sql, "Takes typed or prepared input.", else: sql ? "Statements carry their own data." : "Nothing to run.")
        case .project: let m = ProjectPlan.markers.filter { $0.languages.contains(a.id) }.map(\.file); return when(!m.isEmpty, "Runs a trusted folder that has \(m.joined(separator: " or ")).", else: "Single files only.")
        case .packages: return ["python", "javascript", "typescript"].contains(a.id) ? .init(state: .no, reason: "Uses what is already installed. The app never installs packages.") : ProjectPlan.markers.contains { $0.languages.contains(a.id) } ? when(true, "Uses packages already downloaded. Downloads stay off.", else: "") : .init(state: .no, reason: "Not handled.")
        case .tests: return when(a.isExecutable && !sql, "Input and answer cases, on every language.", else: "No test cases for this format.")
        case .formatter: guard let f = a.formatter?.first else { return .init(state: .no, reason: "No formatter is set up.") }; return tools.contains(f) ? .init(state: .works, reason: "Uses \(f).") : .init(state: .missing, reason: "\(f) is not installed.")
        case .lsp: guard let s = a.server?.first else { return .init(state: .no, reason: "Suggestions come from your own code and a word list.") }; return tools.contains(s) ? .init(state: .works, reason: "Uses \(s) for hints and definitions.") : .init(state: .missing, reason: "\(s) is not installed.")
        case .debugger: guard a.debugAdapter else { return .init(state: .no, reason: a.id == "python" ? "Use the recording, which steps both ways." : "No debugger is connected.") }; return tools.contains("lldb-dap") ? .init(state: .works, reason: "Breakpoints and stepping with LLDB. macOS may ask for permission.") : .init(state: .missing, reason: "lldb-dap is not installed.")
        case .trace: return TraceEngine.supports(a.id) ? when(true, "Records every line and value.", else: "") : .init(state: .no, reason: TraceEngine.unsupportedReason(a.id))
        case .lessons: return lessons > 0 ? .init(state: .works, reason: "\(lessons) lessons include it.") : .init(state: .no, reason: "No lessons. The practice problems still accept it.")
        }
    }
}

/// Languages the learner added and trusted by hand. A manifest on disk is never active by itself.
extension LanguageRegistry {
    private static let current = Mutex(LanguageRegistry(adapters: builtin))
    public static var shared: LanguageRegistry { current.withLock { $0 } }
    public static func activate(_ trusted: [LanguageAdapter]) {
        let own = Set(builtin.map(\.id)), extra = trusted.filter { !own.contains($0.id) && $0.problems().isEmpty }
        current.withLock { $0 = LanguageRegistry(adapters: builtin + extra) }
    }
}

/// How to run a whole folder. Finding a marker file never runs anything.
public struct ProjectPlan: Sendable, Equatable, Identifiable {
    public struct Marker: Sendable { public var file: String, languages: [String], tool: String, actions: [Action], warning: String }
    public struct Action: Sendable, Equatable, Hashable { public var title: String, arguments: [String]; init(_ t: String, _ a: [String]) { title = t; arguments = a } }
    public var id: String { folder.path + marker }
    public var folder: URL, marker: String, tool: String, actions: [Action], warning: String
    public static let markers: [Marker] = [
        .init(file: "Cargo.toml", languages: ["rust"], tool: "cargo", actions: [.init("Run", ["run", "--offline"]), .init("Test", ["test", "--offline"]), .init("Check", ["check", "--offline"])], warning: "A build script in this folder can run any program."),
        .init(file: "Package.swift", languages: ["swift"], tool: "swift", actions: [.init("Run", ["run", "--disable-automatic-resolution"]), .init("Test", ["test", "--disable-automatic-resolution"]), .init("Build", ["build", "--disable-automatic-resolution"])], warning: "The package file itself is a program, and plug-ins can run others."),
        .init(file: "go.mod", languages: ["go"], tool: "go", actions: [.init("Run", ["run", "."]), .init("Test", ["test", "./..."])], warning: "The program runs with your permissions. Module downloads stay off."),
        .init(file: "package.json", languages: ["javascript", "typescript"], tool: "node", actions: [.init("Run", ["."]), .init("Test", ["--test"])], warning: "Only node is started. Scripts listed in package.json are not run."),
        .init(file: "pyproject.toml", languages: ["python"], tool: "python3", actions: [.init("Test", ["-m", "unittest", "discover", "-v"]), .init("Test with pytest", ["-m", "pytest"])], warning: "Test files can do anything your account can do."),
        .init(file: "CMakeLists.txt", languages: ["c", "cpp"], tool: "cmake", actions: [.init("Configure", ["-S", ".", "-B", "build"]), .init("Build", ["--build", "build"]), .init("Test", ["--build", "build", "--target", "test"])], warning: "A CMake file can run commands and download things. Results go into a folder named build."),
        .init(file: "pom.xml", languages: ["java"], tool: "mvn", actions: [.init("Test", ["-o", "-B", "test"]), .init("Package", ["-o", "-B", "package"])], warning: "Maven plug-ins can run any program. Downloads stay off."),
        .init(file: "build.gradle", languages: ["java"], tool: "gradle", actions: [.init("Run", ["--offline", "run"]), .init("Test", ["--offline", "test"])], warning: "The build file itself is a program. Downloads stay off."),
        .init(file: "build.gradle.kts", languages: ["kotlin", "java"], tool: "gradle", actions: [.init("Run", ["--offline", "run"]), .init("Test", ["--offline", "test"])], warning: "The build file itself is a program. Downloads stay off."),
        .init(file: "*.csproj", languages: ["csharp"], tool: "dotnet", actions: [.init("Run", ["run", "--no-restore"]), .init("Test", ["test", "--no-restore"]), .init("Restore, uses the network", ["restore"])], warning: "A project file can run any program while it builds."),
        .init(file: "*.fsproj", languages: ["fsharp"], tool: "dotnet", actions: [.init("Run", ["run", "--no-restore"]), .init("Test", ["test", "--no-restore"]), .init("Restore, uses the network", ["restore"])], warning: "A project file can run any program while it builds."),
        .init(file: "Makefile", languages: ["c", "cpp"], tool: "make", actions: [.init("Build", []), .init("Test", ["test"])], warning: "A Makefile runs shell commands. Read it first."),
    ]
    /// A marker such as `*.csproj` stands for any file with that ending, and the plan then names the file it found.
    public static func detect(_ folder: URL) -> [ProjectPlan] {
        let names = ((try? FileManager.default.contentsOfDirectory(atPath: folder.path)) ?? []).sorted()
        return markers.flatMap { m in names.filter { m.file.hasPrefix("*") ? $0.hasSuffix(m.file.dropFirst()) && $0.count >= m.file.count : $0 == m.file }.map { ProjectPlan(folder: folder, marker: $0, tool: m.tool, actions: m.actions, warning: m.warning) } }
    }
    /// Covers the marker file, so an edited build description needs a new decision.
    public var fingerprint: String { digest(folder.resolvingSymlinksInPath().path + "\n" + ((try? String(contentsOf: folder.appending(path: marker), encoding: .utf8)) ?? "")) }
    /// A project's own virtual environment is used when it has one.
    public func executable(_ found: String) -> String { let v = folder.appending(path: ".venv/bin/python3").path; return tool == "python3" && FileManager.default.isExecutableFile(atPath: v) ? v : found }
    public func process(_ a: Action, tool path: String, pytest: String? = nil) -> SupervisedProcess {
        var e = ToolLocator.baseEnvironment; e["CARGO_NET_OFFLINE"] = "true"; e["GOFLAGS"] = "-mod=mod"; e["GOPROXY"] = "off"; e["GOTOOLCHAIN"] = "local"; e["DOTNET_CLI_TELEMETRY_OPTOUT"] = "1"; e["DOTNET_NOLOGO"] = "1"
        if tool == "python3", a.arguments == ["-m", "pytest"], let pytest {
            let vpy = folder.appending(path: ".venv/bin/pytest").path
            return SupervisedProcess(ProcessSpec(FileManager.default.isExecutableFile(atPath: vpy) ? vpy : pytest, [], environment: e, directory: folder, wall: 300, outputLimit: 4 << 20))
        }
        return SupervisedProcess(ProcessSpec(executable(path), a.arguments, environment: e, directory: folder, wall: 300, outputLimit: 4 << 20))
    }
}
