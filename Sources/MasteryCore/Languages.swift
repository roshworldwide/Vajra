import Foundation

public enum Capability: String, CaseIterable, Codable, Sendable {
    case edit, highlight, run, live, stdin, project, packages, tests, formatter, lsp, debugger, trace, lessons
}
public enum DiagnosticStyle: String, Codable, Sendable { case gcc, rust, python, node, go, swift, ruby, jvm, generic }

public struct ToolSpec: Codable, Sendable, Hashable {
    public var name: String
    public var versionArguments: [String]
    public var candidates: [String]
    public init(_ name: String, _ v: [String] = ["--version"], candidates: [String] = []) { self.name = name; versionArguments = v; self.candidates = candidates }
    /// Only the name is needed in a hand-written file.
    public init(from d: Decoder) throws { let c = try d.container(keyedBy: CodingKeys.self); name = try c.decode(String.self, forKey: .name); versionArguments = try c.decodeIfPresent([String].self, forKey: .versionArguments) ?? ["--version"]; candidates = try c.decodeIfPresent([String].self, forKey: .candidates) ?? [] }
}

/// A versioned, declarative language definition. Arguments are arrays, never shell strings.
/// Placeholders: {src} {exe} {dir} {stem} and {tool} for the resolved primary tool.
public struct LanguageAdapter: Codable, Sendable, Identifiable {
    public static let schema = 1
    public var id: LanguageID
    public var name: String
    public var version = 1
    public var aliases: [String] = []
    public var extensions: [String]
    public var fileName: String
    public var tools: [ToolSpec] = []
    public var build: [String]? = nil
    public var run: [String]
    public var environment: [String: String] = [:]
    public var diagnostics: DiagnosticStyle = .generic
    public var quietMilliseconds = 350
    public var liveByDefault = true
    public var template: String
    public var fixture: String
    public var fixtureInput = "5\n"
    public var fixtureOutput = "15"
    public var formatter: [String]? = nil
    /// A slower build that stops at the first memory mistake or undefined arithmetic.
    public var check: [String]? = nil
    public var server: [String]? = nil
    public var debugAdapter = false
    public var install: String
    public var note = ""
    public var lineComment = "//"
    public var isExecutable: Bool { !run.isEmpty }
    static let sanitizers = ["-fsanitize=address,undefined", "-fno-sanitize-recover=all", "-fno-omit-frame-pointer"]

    /// Structural checks for a manifest before anything from it is ever launched.
    public func problems() -> [String] {
        var p: [String] = []
        if id.range(of: "^[a-z][a-z0-9+#-]*$", options: .regularExpression) == nil { p.append("id must be lowercase letters, digits, + # -") }
        if extensions.isEmpty { p.append("at least one extension is required") }
        if fileName.contains("/") || fileName.contains("..") { p.append("fileName must not contain a path") }
        for a in (build ?? []) + run where a.contains("{") {
            for m in a.matches(of: /\{(\w+)\}/) where !["src", "exe", "dir", "stem", "tool"].contains(String(m.1)) && !tools.contains(where: { $0.name == m.1 }) {
                p.append("unknown placeholder {\(m.1)}")
            }
        }
        if let f = run.first, !f.hasPrefix("{") { p.append("run must start with {tool} or {exe}") }
        if (build ?? []).contains(where: { ["sh", "bash", "zsh", "-c"].contains($0) }) { p.append("shell command strings are not allowed") }
        return p
    }
}

public struct LanguageRegistry: Sendable {
    public let adapters: [LanguageAdapter]
    private let index: [String: LanguageAdapter]
    public init(adapters: [LanguageAdapter]) {
        self.adapters = adapters
        var m: [String: LanguageAdapter] = [:]
        for a in adapters { for k in [a.id] + a.aliases { m[k] = m[k] ?? a } }
        index = m
    }
    public func adapter(_ id: String) -> LanguageAdapter? { index[id.lowercased()] }
    public func adapter(forFile name: String) -> LanguageAdapter? {
        let e = (name as NSString).pathExtension.lowercased()
        return adapters.first { $0.extensions.contains(e) }
    }
    public static let primary = ["python", "cpp", "rust"]

    /// Imported manifests are data until a person reviews and trusts them. Returned inactive on purpose.
    public static func decodeManifest(_ d: Data) throws -> (LanguageAdapter, [String]) {
        // A hand-written file names only what matters. Everything it leaves out gets the usual value; the required keys stay required.
        let blank = LanguageAdapter(id: "", name: "", extensions: [], fileName: "", run: [], template: "", fixture: "", install: "")
        guard let given = try JSONSerialization.jsonObject(with: d) as? [String: Any], var full = try JSONSerialization.jsonObject(with: JSONEncoder().encode(blank)) as? [String: Any] else { throw CocoaError(.propertyListReadCorrupt) }
        let absent = ["id", "name", "extensions", "fileName", "run", "template", "fixture"].filter { given[$0] == nil }
        full.merge(given) { $1 }; let a = try JSONDecoder().decode(LanguageAdapter.self, from: JSONSerialization.data(withJSONObject: full))
        return (a, absent.map { "\($0) is missing" } + a.problems())
    }

    public static let builtin: [LanguageAdapter] = {
        func L(_ id: String, _ name: String, _ ext: [String], _ file: String, tools: [ToolSpec], build: [String]? = nil, run: [String],
               diag: DiagnosticStyle = .generic, quiet: Int = 350, live: Bool = true, template: String, fixture: String, install: String,
               _ more: (inout LanguageAdapter) -> Void = { _ in }) -> LanguageAdapter {
            var a = LanguageAdapter(id: id, name: name, extensions: ext, fileName: file, tools: tools, build: build, run: run,
                                    diagnostics: diag, quietMilliseconds: quiet, liveByDefault: live, template: template, fixture: fixture, install: install)
            more(&a); return a
        }
        let llvm = "Install Apple's command line tools: run `xcode-select --install`."
        func brew(_ f: String) -> String { "Install with Homebrew: `brew install \(f)`." }
        return [
            L("python", "Python", ["py"], "practice.py", tools: [ToolSpec("python3")], run: ["{tool}", "-u", "-B", "{src}"], diag: .python,
              template: "limit = 5\ntotal = 0\n\nfor number in range(1, limit + 1):\n    total += number\n\nprint(total)\n",
              fixture: "n = int(input())\nprint(sum(range(1, n + 1)))\n", install: "Install Python 3 from python.org or `brew install python`.") {
                $0.aliases = ["py", "python3"]; $0.lineComment = "#"; $0.server = ["pyright-langserver", "--stdio"] },
            L("cpp", "C++", ["cpp", "cc", "cxx", "hpp"], "practice.cpp", tools: [ToolSpec("clang++")],
              build: ["{tool}", "-std=c++20", "-O1", "-g", "-Wall", "-Wextra", "-fno-color-diagnostics", "{src}", "-o", "{exe}"], run: ["{exe}"], diag: .gcc, quiet: 900,
              template: "#include <iostream>\n\nint main() {\n    int limit = 5;\n    int total = 0;\n\n    for (int number = 1; number <= limit; ++number) {\n        total += number;\n    }\n\n    std::cout << total << '\\n';\n}\n",
              fixture: "#include <iostream>\nint main() { long long n, t = 0; std::cin >> n; while (n) t += n--; std::cout << t << '\\n'; }\n", install: llvm) {
                $0.check = $0.build.map { $0 + LanguageAdapter.sanitizers }; $0.aliases = ["c++", "cxx"]; $0.server = ["clangd"]; $0.formatter = ["clang-format", "{src}"]; $0.debugAdapter = true },
            L("rust", "Rust", ["rs"], "practice.rs", tools: [ToolSpec("rustc")],
              build: ["{tool}", "--edition=2021", "--crate-name", "practice", "-C", "debuginfo=1", "-C", "opt-level=1", "-C", "overflow-checks=on", "--color=never", "{src}", "-o", "{exe}"], run: ["{exe}"], diag: .rust, quiet: 900,
              template: "fn main() {\n    let limit = 5;\n    let mut total = 0;\n\n    for number in 1..=limit {\n        total += number;\n    }\n\n    println!(\"{total}\");\n}\n",
              fixture: "fn main() {\n    let mut s = String::new();\n    std::io::stdin().read_line(&mut s).unwrap();\n    let n: u64 = s.trim().parse().unwrap();\n    println!(\"{}\", (1..=n).sum::<u64>());\n}\n",
              install: "Install rustup from rustup.rs.") {
                $0.aliases = ["rs"]; $0.server = ["rust-analyzer"]; $0.formatter = ["rustfmt", "--emit", "stdout"]; $0.debugAdapter = true },
            L("c", "C", ["c", "h"], "practice.c", tools: [ToolSpec("clang")],
              build: ["{tool}", "-std=c17", "-O1", "-g", "-Wall", "-Wextra", "-fno-color-diagnostics", "{src}", "-o", "{exe}"], run: ["{exe}"], diag: .gcc, quiet: 900,
              template: "#include <stdio.h>\n\nint main(void) {\n    int limit = 5, total = 0;\n    for (int n = 1; n <= limit; ++n) total += n;\n    printf(\"%d\\n\", total);\n}\n",
              fixture: "#include <stdio.h>\nint main(void) { long n, t = 0; if (scanf(\"%ld\", &n) != 1) return 1; while (n) t += n--; printf(\"%ld\\n\", t); }\n", install: llvm) {
                $0.check = $0.build.map { $0 + LanguageAdapter.sanitizers }; $0.server = ["clangd"]; $0.formatter = ["clang-format", "{src}"]; $0.debugAdapter = true },
            L("swift", "Swift", ["swift"], "practice.swift", tools: [ToolSpec("swiftc")],
              build: ["{tool}", "-Onone", "-g", "-module-name", "practice", "{src}", "-o", "{exe}"], run: ["{exe}"], diag: .swift, quiet: 900,
              template: "let limit = 5\nvar total = 0\n\nfor number in 1...limit {\n    total += number\n}\n\nprint(total)\n",
              fixture: "let n = Int(readLine()!)!\nprint((1...n).reduce(0, +))\n", install: llvm) {
                $0.server = ["sourcekit-lsp"]; $0.formatter = ["swift-format", "format", "{src}"]; $0.debugAdapter = true },
            L("javascript", "JavaScript", ["js", "mjs", "cjs"], "practice.js", tools: [ToolSpec("node")], run: ["{tool}", "{src}"], diag: .node,
              template: "const limit = 5;\nlet total = 0;\n\nfor (let number = 1; number <= limit; number++) {\n  total += number;\n}\n\nconsole.log(total);\n",
              fixture: "const n = Number(require('fs').readFileSync(0, 'utf8'));\nlet t = 0;\nfor (let i = 1; i <= n; i++) t += i;\nconsole.log(t);\n", install: "Install Node.js from nodejs.org.") { $0.aliases = ["js", "node"] },
            L("typescript", "TypeScript", ["ts", "mts"], "practice.ts", tools: [ToolSpec("node")], run: ["{tool}", "--no-warnings", "{src}"], diag: .node,
              template: "const limit: number = 5;\nlet total = 0;\n\nfor (let n = 1; n <= limit; n++) total += n;\n\nconsole.log(total);\n",
              fixture: "import { readFileSync } from 'node:fs';\nconst n: number = Number(readFileSync(0, 'utf8'));\nlet t: number = 0;\nfor (let i = 1; i <= n; i++) t += i;\nconsole.log(t);\n", install: "Needs Node.js 23.6 or later.") {
                $0.aliases = ["ts"]; $0.note = "Node removes the types and runs the program. It does not check them." },
            L("go", "Go", ["go"], "practice.go", tools: [ToolSpec("go", ["version"])], build: ["{tool}", "build", "-o", "{exe}", "{src}"], run: ["{exe}"], diag: .go, quiet: 900,
              template: "package main\n\nimport \"fmt\"\n\nfunc main() {\n\tlimit, total := 5, 0\n\tfor n := 1; n <= limit; n++ {\n\t\ttotal += n\n\t}\n\tfmt.Println(total)\n}\n",
              fixture: "package main\n\nimport \"fmt\"\n\nfunc main() {\n\tvar n, t int\n\tfmt.Scan(&n)\n\tfor i := 1; i <= n; i++ {\n\t\tt += i\n\t}\n\tfmt.Println(t)\n}\n", install: "Install Go from go.dev.") {
                $0.environment = ["GOPROXY": "off", "GOTOOLCHAIN": "local", "GOFLAGS": "-mod=mod", "GO111MODULE": "off"]; $0.formatter = ["gofmt", "{src}"]
                $0.note = "Module downloads stay off until you allow them for a project." },
            L("ruby", "Ruby", ["rb"], "practice.rb", tools: [ToolSpec("ruby")], run: ["{tool}", "{src}"], diag: .ruby,
              template: "limit = 5\ntotal = (1..limit).sum\nputs total\n", fixture: "n = gets.to_i\nputs (1..n).sum\n", install: brew("ruby")) { $0.lineComment = "#" },
            L("perl", "Perl", ["pl"], "practice.pl", tools: [ToolSpec("perl")], run: ["{tool}", "{src}"],
              template: "my ($limit, $total) = (5, 0);\n$total += $_ for 1..$limit;\nprint \"$total\\n\";\n", fixture: "my $n = <STDIN>; my $t = 0; $t += $_ for 1..$n; print \"$t\\n\";\n", install: brew("perl")) { $0.lineComment = "#" },
            L("bash", "Bash", ["sh", "bash"], "practice.sh", tools: [ToolSpec("bash")], run: ["{tool}", "--noprofile", "--norc", "{src}"], live: false,
              template: "limit=5\ntotal=0\nfor ((n = 1; n <= limit; n++)); do\n  ((total += n))\ndone\necho \"$total\"\n",
              fixture: "read -r n\nt=0\nfor ((i = 1; i <= n; i++)); do ((t += i)); done\necho \"$t\"\n", install: "Bash ships with macOS.") {
                $0.aliases = ["shell", "sh"]; $0.lineComment = "#"; $0.note = "Shell scripts can change your files, so Live starts off." },
            L("zsh", "Zsh", ["zsh"], "practice.zsh", tools: [ToolSpec("zsh")], run: ["{tool}", "-f", "{src}"], live: false,
              template: "limit=5\ntotal=0\nfor n in {1..$limit}; do (( total += n )); done\nprint $total\n",
              fixture: "read -r n\nt=0\nfor i in {1..$n}; do (( t += i )); done\nprint $t\n", install: "Zsh ships with macOS.") { $0.lineComment = "#"; $0.note = "Shell scripts can change your files, so Live starts off." },
            L("sql", "SQL", ["sql"], "practice.sql", tools: [], run: ["{tool}"], template: "CREATE TABLE study(day INTEGER, minutes INTEGER);\nINSERT INTO study VALUES (1, 20), (2, 35), (3, 15);\n\nSELECT day, SUM(minutes) OVER (ORDER BY day) AS so_far\nFROM study;\n",
              fixture: "WITH RECURSIVE c(i) AS (SELECT 1 UNION ALL SELECT i + 1 FROM c WHERE i < 5) SELECT SUM(i) FROM c;\n", install: "Built into the app.") {
                $0.lineComment = "--"; $0.note = "Runs in a throwaway in-memory SQLite database. Attaching files and loading extensions are blocked." },
            L("html", "HTML", ["html", "htm"], "index.html", tools: [], run: [], template: "<!doctype html>\n<title>Preview</title>\n<style>body { font: 17px system-ui; margin: 40px }</style>\n<h1>Hello, Roshan</h1>\n<p>Edit this page and watch it change.</p>\n",
              fixture: "", install: "Built into the app.") { $0.lineComment = "<!--"; $0.note = "Shown in an isolated preview with the network off." },
            L("objc", "Objective-C", ["m"], "practice.m", tools: [ToolSpec("clang")], build: ["{tool}", "-fobjc-arc", "-g", "-fno-color-diagnostics", "-framework", "Foundation", "{src}", "-o", "{exe}"], run: ["{exe}"], diag: .gcc, quiet: 900,
              template: "#import <Foundation/Foundation.h>\n\nint main(void) {\n    @autoreleasepool {\n        int total = 0;\n        for (int n = 1; n <= 5; n++) total += n;\n        printf(\"%d\\n\", total);\n    }\n}\n",
              fixture: "#import <Foundation/Foundation.h>\nint main(void) { @autoreleasepool { int n, t = 0; scanf(\"%d\", &n); for (NSInteger i = 1; i <= n; i++) t += (int)i; printf(\"%d\\n\", t); } }\n", install: llvm) {
                $0.check = $0.build.map { $0 + LanguageAdapter.sanitizers } },
            L("java", "Java", ["java"], "Practice.java", tools: [ToolSpec("java", ["-version"], candidates: ["/opt/homebrew/opt/openjdk/bin/java"])], run: ["{tool}", "{src}"], diag: .jvm, quiet: 900,
              template: "public class Practice {\n    public static void main(String[] args) {\n        int total = 0;\n        for (int n = 1; n <= 5; n++) total += n;\n        System.out.println(total);\n    }\n}\n",
              fixture: "import java.util.*;\npublic class Practice { public static void main(String[] a) { int n = new Scanner(System.in).nextInt(), t = 0; for (int i = 1; i <= n; i++) t += i; System.out.println(t); } }\n", install: brew("openjdk")),
            L("kotlin", "Kotlin", ["kt", "kts"], "practice.kt", tools: [ToolSpec("kotlinc", ["-version"]), ToolSpec("java", ["-version"])], build: ["{tool}", "{src}", "-include-runtime", "-d", "{dir}/practice.jar"], run: ["{java}", "-jar", "{dir}/practice.jar"], diag: .jvm, quiet: 1500,
              template: "fun main() {\n    println((1..5).sum())\n}\n", fixture: "fun main() { val n = readLine()!!.toInt(); println((1..n).sum()) }\n", install: brew("kotlin")),
            L("scala", "Scala", ["scala", "sc"], "practice.scala", tools: [ToolSpec("scala", ["-version"])], run: ["{tool}", "{src}"], diag: .jvm, quiet: 1500,
              template: "@main def run() = println((1 to 5).sum)\n", fixture: "@main def run() = { val n = scala.io.StdIn.readInt(); println((1 to n).sum) }\n", install: brew("scala")),
            L("csharp", "C#", ["cs"], "practice.cs", tools: [ToolSpec("dotnet")], run: ["{tool}", "run", "{src}"], diag: .generic, quiet: 1500,
              template: "var total = 0;\nfor (var n = 1; n <= 5; n++) total += n;\nConsole.WriteLine(total);\n", fixture: "var n = int.Parse(Console.ReadLine()!); var t = 0; for (var i = 1; i <= n; i++) t += i; Console.WriteLine(t);\n", install: "Needs the .NET 10 SDK or later for single files.") {
                $0.aliases = ["cs", "c#"]; $0.environment = ["DOTNET_CLI_TELEMETRY_OPTOUT": "1", "DOTNET_NOLOGO": "1"] },
            L("fsharp", "F#", ["fsx", "fs"], "practice.fsx", tools: [ToolSpec("dotnet")], run: ["{tool}", "fsi", "{src}"], quiet: 1500,
              template: "printfn \"%d\" (List.sum [1..5])\n", fixture: "let n = int (System.Console.ReadLine())\nprintfn \"%d\" (List.sum [1..n])\n", install: "Needs the .NET SDK.") { $0.aliases = ["fs", "f#"]; $0.environment = ["DOTNET_CLI_TELEMETRY_OPTOUT": "1"] },
            L("php", "PHP", ["php"], "practice.php", tools: [ToolSpec("php")], run: ["{tool}", "-n", "{src}"], template: "<?php\necho array_sum(range(1, 5)), \"\\n\";\n", fixture: "<?php\n$n = (int) fgets(STDIN);\necho array_sum(range(1, $n)), \"\\n\";\n", install: brew("php")),
            L("lua", "Lua", ["lua"], "practice.lua", tools: [ToolSpec("lua", ["-v"])], run: ["{tool}", "{src}"], template: "local total = 0\nfor n = 1, 5 do total = total + n end\nprint(total)\n", fixture: "local n = io.read('n')\nlocal t = 0\nfor i = 1, n do t = t + i end\nprint(t)\n", install: brew("lua")) { $0.lineComment = "--" },
            L("r", "R", ["r"], "practice.R", tools: [ToolSpec("Rscript")], run: ["{tool}", "--vanilla", "{src}"], template: "cat(sum(1:5), \"\\n\")\n", fixture: "n <- as.integer(readLines('stdin', n = 1))\ncat(sum(1:n), '\\n')\n", install: brew("r")) { $0.lineComment = "#" },
            L("julia", "Julia", ["jl"], "practice.jl", tools: [ToolSpec("julia")], run: ["{tool}", "--startup-file=no", "{src}"], quiet: 900, template: "println(sum(1:5))\n", fixture: "n = parse(Int, readline())\nprintln(sum(1:n))\n", install: brew("julia")) { $0.lineComment = "#" },
            L("dart", "Dart", ["dart"], "practice.dart", tools: [ToolSpec("dart")], run: ["{tool}", "run", "{src}"], quiet: 900, template: "void main() {\n  var total = 0;\n  for (var n = 1; n <= 5; n++) total += n;\n  print(total);\n}\n", fixture: "import 'dart:io';\nvoid main() { final n = int.parse(stdin.readLineSync()!); var t = 0; for (var i = 1; i <= n; i++) t += i; print(t); }\n", install: brew("dart")),
            L("zig", "Zig", ["zig"], "practice.zig", tools: [ToolSpec("zig", ["version"])], build: ["{tool}", "build-exe", "{src}", "-femit-bin={exe}"], run: ["{exe}"], diag: .gcc, quiet: 1200, template: "const std = @import(\"std\");\n\npub fn main() void {\n    var total: u32 = 0;\n    for (1..6) |n| total += @intCast(n);\n    std.debug.print(\"{d}\\n\", .{total});\n}\n", fixture: "const std = @import(\"std\");\npub fn main() void { var t: u32 = 0; for (1..6) |n| t += @intCast(n); std.debug.print(\"{d}\\n\", .{t}); }\n", install: brew("zig")) { $0.note = "std.debug.print writes to standard error." },
            L("haskell", "Haskell", ["hs"], "practice.hs", tools: [ToolSpec("runghc")], run: ["{tool}", "{src}"], diag: .gcc, quiet: 1200, template: "main :: IO ()\nmain = print (sum [1 .. 5 :: Int])\n", fixture: "main :: IO ()\nmain = do\n  n <- readLn :: IO Int\n  print (sum [1 .. n])\n", install: brew("ghc")) { $0.lineComment = "--" },
            L("ocaml", "OCaml", ["ml"], "practice.ml", tools: [ToolSpec("ocaml", ["-version"])], run: ["{tool}", "{src}"], template: "let () = print_int (List.fold_left (+) 0 [1; 2; 3; 4; 5]); print_newline ()\n", fixture: "let () = let n = read_int () in let t = ref 0 in for i = 1 to n do t := !t + i done; print_int !t; print_newline ()\n", install: brew("ocaml")) { $0.lineComment = "(*" },
            L("elixir", "Elixir", ["exs", "ex"], "practice.exs", tools: [ToolSpec("elixir")], run: ["{tool}", "{src}"], quiet: 900, template: "IO.puts(Enum.sum(1..5))\n", fixture: "n = IO.gets(\"\") |> String.trim() |> String.to_integer()\nIO.puts(Enum.sum(1..n))\n", install: brew("elixir")) { $0.lineComment = "#" },
            L("erlang", "Erlang", ["erl", "escript"], "practice.escript", tools: [ToolSpec("escript", ["-h"])], run: ["{tool}", "{src}"], quiet: 900, template: "#!/usr/bin/env escript\nmain(_) -> io:format(\"~p~n\", [lists:sum(lists:seq(1, 5))]).\n", fixture: "#!/usr/bin/env escript\nmain(_) -> {ok, [N]} = io:fread(\"\", \"~d\"), io:format(\"~p~n\", [lists:sum(lists:seq(1, N))]).\n", install: brew("erlang")) { $0.lineComment = "%" },
            L("clojure", "Clojure", ["clj"], "practice.clj", tools: [ToolSpec("clojure", ["--version"])], run: ["{tool}", "-M", "{src}"], quiet: 1500, template: "(println (reduce + (range 1 6)))\n", fixture: "(let [n (parse-long (read-line))] (println (reduce + (range 1 (inc n)))))\n", install: brew("clojure/tools/clojure")) { $0.lineComment = ";" },
            L("fortran", "Fortran", ["f90", "f95"], "practice.f90", tools: [ToolSpec("gfortran")], build: ["{tool}", "{src}", "-o", "{exe}"], run: ["{exe}"], diag: .gcc, quiet: 900, template: "program practice\n  integer :: n, total = 0\n  do n = 1, 5\n    total = total + n\n  end do\n  print '(I0)', total\nend program\n", fixture: "program p\n  integer :: n, i, t = 0\n  read *, n\n  do i = 1, n\n    t = t + i\n  end do\n  print '(I0)', t\nend program\n", install: brew("gcc")) { $0.lineComment = "!" },
            L("nim", "Nim", ["nim"], "practice.nim", tools: [ToolSpec("nim")], build: ["{tool}", "c", "--hints:off", "-o:{exe}", "{src}"], run: ["{exe}"], quiet: 1200, template: "var total = 0\nfor n in 1..5: total += n\necho total\n", fixture: "import strutils\nlet n = parseInt(readLine(stdin))\nvar t = 0\nfor i in 1..n: t += i\necho t\n", install: brew("nim")) { $0.lineComment = "#" },
            L("css", "CSS", ["css"], "style.css", tools: [], run: [], template: "body {\n  font: 17px system-ui;\n}\n", fixture: "", install: "") { $0.note = "Data and style files open for editing. They do not run on their own." },
            L("markdown", "Markdown", ["md"], "note.md", tools: [], run: [], template: "# Note\n", fixture: "", install: ""),
            L("json", "JSON", ["json"], "data.json", tools: [], run: [], template: "{}\n", fixture: "", install: "") { $0.note = "Checked for valid structure as you type." },
            L("yaml", "YAML", ["yml", "yaml"], "data.yaml", tools: [], run: [], template: "", fixture: "", install: "") { $0.lineComment = "#" },
            L("toml", "TOML", ["toml"], "data.toml", tools: [], run: [], template: "", fixture: "", install: "") { $0.lineComment = "#" },
            L("text", "Plain text", ["txt", "csv", "log"], "note.txt", tools: [], run: [], template: "", fixture: "", install: ""),
        ]
    }()
}

public struct ResolvedTool: Sendable, Codable, Equatable {
    public var name: String
    public var path: String
    public var version: String
    public var source: String
}

/// Finds tools without a shell. Finder gives apps a short PATH, so the usual developer folders are searched directly.
public actor ToolLocator {
    public static let shared = ToolLocator()
    private var cache: [String: ResolvedTool?] = [:]
    private var overrides: [String: String] = [:]
    private var hidden: Set<String> = []
    public init() {}

    public static var searchPaths: [String] {
        let h = NSHomeDirectory()
        return ["/opt/homebrew/bin", "/usr/local/bin", "\(h)/.cargo/bin", "/usr/bin", "/bin", "/opt/homebrew/opt/openjdk/bin", "\(h)/.dotnet", "/usr/local/share/dotnet",
                "\(h)/.local/bin", "/usr/local/go/bin", "\(h)/.bun/bin", "\(h)/.ghcup/bin", "\(h)/.juliaup/bin"]
    }
    public static var baseEnvironment: [String: String] {
        ["PATH": searchPaths.joined(separator: ":") + ":/usr/sbin:/sbin", "HOME": NSHomeDirectory(), "LANG": "en_US.UTF-8", "LC_ALL": "en_US.UTF-8",
         "TERM": "dumb", "NO_COLOR": "1", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"]
    }
    public func setOverride(_ tool: String, path: String?) { overrides[tool] = path; cache[tool] = nil }
    /// Test hook: pretend a tool is not installed.
    public func hide(_ tool: String, _ on: Bool) { if on { hidden.insert(tool) } else { hidden.remove(tool) }; cache[tool] = nil }
    public func refresh() { cache = [:] }

    public func locate(_ spec: ToolSpec) async -> ResolvedTool? {
        if hidden.contains(spec.name) { return nil }
        if let hit = cache[spec.name] { return hit }
        var found: ResolvedTool?
        let fm = FileManager.default
        var tries: [(String, String)] = []
        if let o = overrides[spec.name] { tries.append((o, "chosen by you")) }
        tries += spec.candidates.map { ($0, "known location") }
        tries += Self.searchPaths.map { ("\($0)/\(spec.name)", $0) }
        let dir = Paths.ensure(Paths.caches.appending(path: "probe"))
        for (p, src) in tries where fm.isExecutableFile(atPath: p) {
            let r = await SupervisedProcess(ProcessSpec(p, spec.versionArguments, environment: Self.baseEnvironment, directory: dir, wall: 12, outputLimit: 8192)).run()
            guard r.exitCode == 0 || (spec.name == "escript" && r.launchError == nil) else { continue }   // e.g. the /usr/bin/java stub exits 1
            let text = (r.out + "\n" + r.err).split(separator: "\n").map { $0.trimmingCharacters(in: .whitespaces) }.first { $0.contains(where: \.isNumber) } ?? ""
            found = ResolvedTool(name: spec.name, path: p, version: String(text.prefix(90)), source: src)
            break
        }
        if found == nil, !hidden.contains(spec.name) {
            // Xcode-only tools such as clangd, sourcekit-lsp and lldb-dap.
            let r = await SupervisedProcess(ProcessSpec("/usr/bin/xcrun", ["-f", spec.name], environment: Self.baseEnvironment, directory: dir, wall: 12)).run()
            let p = r.out.trimmingCharacters(in: .whitespacesAndNewlines)
            if r.exitCode == 0, fm.isExecutableFile(atPath: p) { found = ResolvedTool(name: spec.name, path: p, version: "", source: "Xcode") }
        }
        cache[spec.name] = .some(found)
        return found
    }
}
