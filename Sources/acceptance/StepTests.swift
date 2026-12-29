import Foundation
import MasteryCore

/// Prints a recording: `acceptance --steps rust special`, or `--steps rust path/to/file`.
func showSteps(_ lang: String, _ key: String) async {
    let src = VisualExample.list(lang).first { $0.key == key }?.source ?? (try? String(contentsOfFile: key, encoding: .utf8)) ?? ""
    let began = Date(); guard let t = await TraceEngine.record(RunRequest(language: lang, source: src, stdin: .text("5\n"))) else { print("no trace"); return }
    print(t.result.verdict, t.result.note ?? "", "\(t.steps.count) steps", String(format: "%.2fs", Date().timeIntervalSince(began)))
    for (i, s) in t.steps.prefix(400).enumerated() { print(s.event.prefix(4), "L\(s.line)", "d\(s.depth) f\(s.frame)", s.function, s.variables.sorted { $0.key < $1.key }.map { "\($0.key)=\($0.value.rows.map { "\($0)" } ?? $0.value.text)\($0.value.identity.map { "#\($0)" } ?? "")" }.joined(separator: " "), s.returned.map { "→\($0.text)" } ?? "", s.exception ?? "", "|", t.narration(at: i)) }
    print("OUT", t.output.debugDescription, "ERR", t.result.stderr.prefix(600), t.result.buildLog.prefix(1500), t.truncated ?? "")
}

func stepping() async {
    let g = Group(id: "STEP")
    let want = ["count": "15", "sort": "1245", "recursion": "24"]
    await withTaskGroup(of: Void.self) { group in
        var running = 0
        for e in VisualExample.all {
            if running >= 4 { await group.next(); running -= 1 }; running += 1
            group.addTask {
                let support = TraceEngine.support(e.language)
                guard let t = support == .example ? e.illustration() : await TraceEngine.record(RunRequest(language: e.language, source: e.source)) else { await g.check("\(e.id) plays", false, "no trace"); return }
                let label = support == .example ? Provenance.illustration : support == .structure ? .structure : .observed
                await g.check("\(e.id) plays and says where it comes from", t.steps.count > 3 && t.provenance == label && t.result.verdict == .passed, "\(t.steps.count) steps, \(t.result.verdict) \(t.result.note ?? "") \(t.result.stderr.prefix(300)) \(t.result.buildLog.prefix(500))")
                let lines = e.source.split(separator: "\n", omittingEmptySubsequences: false).count
                await g.check("\(e.id) every step has a real line and a sentence", t.steps.indices.allSatisfy { (1...lines).contains(t.steps[$0].line) && !t.narration(at: $0).isEmpty })
                let story = TraceStory(t, language: e.language), scenes = t.steps.indices.map { story.scene(at: $0) }
                await g.check("\(e.id) draws only recorded values, each cell with its own number", scenes.enumerated().allSatisfy { i, s in s.tiles.allSatisfy { x in Set(x.cells).count == x.cells.count && (x.value.cells.map { $0.count == x.cells.count } ?? true) && (x.handed || t.steps.contains { $0.variables.values.contains(x.value) }) && x.pointers.allSatisfy { x.cells.indices.contains($0.at) } } })
                if e.key == "sort", want[e.key] != nil, e.language != "sql" {
                    await g.check("\(e.id) points at cells", scenes.contains { $0.tiles.contains { !$0.pointers.isEmpty } })
                    if let a = scenes.last(where: { $0.tiles.contains { $0.value.cells?.count == 4 } })?.tiles.first(where: { $0.value.cells?.count == 4 }) { await g.check("\(e.id) ends in order", a.value.cells!.map { $0.filter(\.isNumber) } == ["1", "2", "4", "5"], a.value.text) }
                }
                if e.key == "recursion" { await g.check("\(e.id) call tree is one chain of four", story.calls.count >= 5 && story.calls.suffix(3).allSatisfy { $0.parent == $0.id - 1 && $0.end != nil && !$0.failed }, "\(story.calls.map { "\($0.name)(\($0.given)) \($0.back ?? "-")" })") }
                if let w = want[e.key], e.language != "sql" {
                    await g.equal("\(e.id) prints the right answer", t.output.filter(\.isNumber), w)
                    let seen = t.steps.flatMap { $0.variables.values }
                    if e.key == "sort" { await g.check("\(e.id) shows the list being sorted", seen.contains { $0.cells?.map { $0.filter(\.isNumber) } == ["5", "2", "4", "1"] } && seen.contains { $0.cells?.map { $0.filter(\.isNumber) } == ["1", "2", "4", "5"] }) }
                    if e.key == "count" { let totals = t.steps.compactMap { $0.variables.first { $0.key.lowercased() == "total" }?.value.text }; await g.check("\(e.id) shows every running total", ["0", "1", "3", "6", "10", "15"].allSatisfy(totals.contains), "\(totals)") }
                    if e.key == "recursion" { await g.equal("\(e.id) goes four calls deep", t.steps.map(\.depth).max(), 4); if !["bash", "zsh"].contains(e.language) { await g.equal("\(e.id) returns 1, 2, 6, 24", t.steps.filter { $0.event == "return" && $0.depth > 0 }.map { $0.returned?.text.filter(\.isNumber) ?? "-" }, ["1", "2", "6", "24"]) } }
                }
            }
        }
    }
    // A virtual machine that starts running before the recorder is ready leaves an empty recording. Once is luck, so ask eight times.
    if let e = VisualExample.all.first(where: { $0.language == "java" && $0.key == "recursion" }), await ToolLocator.shared.locate(ToolSpec("java", ["-version"])) != nil {
        var counts: [Int] = []; for _ in 0..<8 { counts.append(await TraceEngine.record(RunRequest(language: "java", source: e.source))?.steps.count ?? 0) }
        await g.check("java records the same steps every time", Set(counts).count == 1 && counts[0] > 3, "\(counts)")
    } else { await g.skip("java records the same steps every time", "no Java on this computer") }
    let covered = Set(VisualExample.all.map(\.language)); let missing = LanguageRegistry.builtin.map(\.id).filter { !covered.contains($0) }
    await g.check("every language in the app has something to watch", missing.isEmpty, missing.joined(separator: ", "))
}

/// Harder material: whole programs that nobody wrote with a recorder in mind, and programs that go wrong.
func steppingDeep() async {
    let g = Group(id: "STEP2")
    struct Sealed: Decodable, Sendable { struct Case: Decodable, Sendable { var i, o: String }; var cpp, rust: String?; var cases: [Case]? }
    var work: [(String, String, String, Sealed.Case)] = []
    let folder = project.appending(path: "Resources/content/sealed")
    for f in ((try? FileManager.default.contentsOfDirectory(atPath: folder.path)) ?? []).sorted() where f.hasPrefix("B") {
        guard let d = try? Data(contentsOf: folder.appending(path: f)), let m = try? JSONDecoder().decode([String: Sealed].self, from: d) else { continue }
        for (id, s) in m.sorted(by: { $0.key < $1.key }) { guard let c = s.cases?.first else { continue }; if let x = s.cpp { work.append((id, "cpp", x, c)) }; if let x = s.rust { work.append((id, "rust", x, c)) } }
    }
    let words: @Sendable (String) -> [String] = { s in s.split(whereSeparator: \.isWhitespace).map(String.init) }
    let bare = Box<[String]>([]), total = Box(0)
    await withTaskGroup(of: Void.self) { group in
        for (n, w) in work.enumerated() {
            if n >= 4 { await group.next() }
            group.addTask {
                guard let t = await TraceEngine.record(RunRequest(language: w.1, source: w.2, stdin: .text(w.3.i)), maxEvents: 3000) else { await g.check("\(w.0) \(w.1)", false, "no trace"); return }
                let a = words(t.output), b = words(w.3.o)
                await g.check("\(w.0) in \(w.1) records and still gives its answer", t.steps.count > 2 && (t.truncated == nil ? a == b : a.count <= b.count), "\(t.steps.count) steps, \(t.result.verdict) got \(a.prefix(8)) want \(b.prefix(8)) \(t.result.note ?? "") \(t.result.stderr.prefix(200)) \(t.result.buildLog.prefix(400))")
                let names = Set(t.steps.flatMap { $0.variables.keys }); total.update { $0 += 1 }; if names.count < 2 { bare.update { $0.append("\(w.0) \(w.1)") } }
            }
        }
    }
    await g.check("nearly every one shows its variables", total.value > 60 && bare.value.count * 20 < total.value, "\(bare.value) of \(total.value) show almost nothing")
    let fixtures = LanguageRegistry.builtin.filter { TraceEngine.support($0.id) == .recorded && $0.id != "sql" }
    for a in fixtures {
        guard let t = await TraceEngine.record(RunRequest(language: a.id, source: a.fixture, stdin: .text(a.fixtureInput))) else { await g.check("\(a.name) reads input while recording", false, "no trace"); continue }
        await g.equal("\(a.name) reads input while recording", t.output.trimmingCharacters(in: .whitespacesAndNewlines), a.fixtureOutput)
    }
    let broken: [(String, String, Int)] = [("cpp", "#include <iostream>\nint main() {\n    int total = 5\n    std::cout << total;\n}\n", 3), ("rust", "fn main() {\n    let name = String::from(\"Ada\");\n    let other = name;\n    println!(\"{} {}\", name, other);\n}\n", 4), ("c", "int main(void) {\n    printf(\"hi\\n\");\n    return 0;\n}\n", 2), ("swift", "let a = 5\nlet b: String = a\nprint(b)\n", 2), ("go", "package main\n\nfunc main() {\n\tunused := 3\n}\n", 4)]
    for (l, src, line) in broken { let t = await TraceEngine.record(RunRequest(language: l, source: src)); await g.check("\(l) reports its own mistake on its own line", t?.steps.isEmpty == true && t?.result.verdict == .compileError && t?.result.diagnostics.first { $0.severity == .error }?.line == line, "\(t?.result.verdict.rawValue ?? "none") \(t?.result.diagnostics.map { "\($0.line) \($0.message)" } ?? []) \(t?.result.buildLog.prefix(300) ?? "")") }
    let endless: [(String, String)] = [("cpp", "int main() {\n    long n = 0;\n    while (true) {\n        n += 1;\n    }\n}\n"), ("rust", "fn main() {\n    let mut n = 0u64;\n    loop {\n        n += 1;\n    }\n}\n"), ("javascript", "let n = 0;\nwhile (true) {\n  n += 1;\n}\n"), ("ruby", "n = 0\nwhile true\n  n += 1\nend\n"), ("bash", "n=0\nwhile true; do\n  n=$((n + 1))\ndone\n"), ("java", "public class Practice {\n    public static void main(String[] a) {\n        int n = 0;\n        while (true) {\n            n++;\n        }\n    }\n}\n"), ("go", "package main\n\nfunc main() {\n\tn := 0\n\tfor {\n\t\tn++\n\t}\n}\n"), ("swift", "var n = 0\nwhile true {\n    n += 1\n}\n")]
    for (l, src) in endless { let t = await TraceEngine.record(RunRequest(language: l, source: src), maxEvents: 400); await g.check("\(l) stops an endless loop and says so", t?.truncated != nil && (300...820).contains(t?.steps.count ?? 0), "\(t?.steps.count ?? -1) \(t?.truncated ?? "no note") \(t?.result.stderr.prefix(200) ?? "")") }
    let crash: [(String, String, Int)] = [("c", "#include <stdio.h>\nint main(void) {\n    int *p = 0;\n    printf(\"before\\n\");\n    *p = 4;\n    return 0;\n}\n", 5), ("rust", "fn main() {\n    let a = vec![1, 2];\n    let i = a.len();\n    println!(\"{}\", a[i]);\n}\n", 4), ("cpp", "#include <stdexcept>\nint half(int n) {\n    if (n % 2) throw std::runtime_error(\"odd\");\n    return n / 2;\n}\nint main() {\n    half(3);\n}\n", 3), ("go", "package main\n\nfunc main() {\n\ta := []int{1}\n\ti := 3\n\tprintln(a[i])\n}\n", 6), ("javascript", "const a = null;\nconsole.log(a.length);\n", 2), ("ruby", "a = 1\nb = a / 0\n", 2), ("java", "public class Practice {\n    public static void main(String[] x) {\n        int[] a = {1};\n        int i = 2;\n        System.out.println(a[i]);\n    }\n}\n", 5)]
    for (l, src, line) in crash { let t = await TraceEngine.record(RunRequest(language: l, source: src)); let x = t?.steps.first { $0.event == "exception" }; await g.check("\(l) shows where it fails", x?.line == line && t?.result.verdict == .runtimeError, "\(t?.steps.map { "\($0.event)\($0.line)" } ?? []) \(t?.result.verdict.rawValue ?? "") \(t?.result.stderr.prefix(200) ?? "")") }
    let un = await TraceEngine.record(RunRequest(language: "c", source: "int main(void) { return 0; }", trusted: false)); await g.check("untrusted code is never recorded", un == nil)
}
