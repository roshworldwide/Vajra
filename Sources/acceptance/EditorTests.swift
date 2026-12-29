import Foundation
import MasteryCore

/// Snippets become real programs here, and the memory check has to find mistakes that an ordinary run misses.
func snip() async {
    let g = Group(id: "SNIP")
    func x(_ w: String, _ l: String, _ fill: String, indent: String = "    ") async -> String {
        guard let e = Snippets.expand(w, language: l, indent: indent, unit: "    ") else { await g.check("\(l) \(w) exists", false); return "" }
        let i = String.Index(utf16Offset: e.caret, in: e.text); return e.text[..<i] + fill + e.text[i...]
    }
    func inner(_ l: String, _ p: [(String, String)], open: String = "    {\n    ", close: String = "\n    }\n") async -> String { var s = ""; for (w, f) in p { s += open + (await x(w, l, f)) + close }; return s }
    func top(_ l: String, _ p: [(String, String)]) async -> String { var s = ""; for (w, f) in p { s += await x(w, l, f, indent: "") + "\n" }; return s }
    var programs: [(String, String, Set<String>, String)] = []
    let py = await top("python", [("fori", "2"), ("fore", "[1, 2]"), ("ife", "True"), ("wh", "False"), ("fn", "thing"), ("cls", "Thing"), ("tryx", "int(\"x\")"), ("ints", ""), ("main", "print(thing(), type(Thing()).__name__, numbers)")])
    programs.append(("python", py, ["fori", "fore", "ife", "wh", "fn", "cls", "tryx", "ints", "main"], "[4, 5, 6, 7]"))
    let cb = await inner("cpp", [("fori", "2"), ("fore", "std::vector<int>{1, 2}"), ("ife", "true"), ("wh", "false"), ("vec", "\n    std::cout << values.size() << \" ok\\n\";")])
    programs.append(("cpp", "#include <iostream>\n#include <vector>\n" + (await top("cpp", [("fn", "thing"), ("st", "Thing"), ("main", "Thing t; (void)t; (void)thing();\n" + cb)])), ["fori", "fore", "ife", "wh", "vec", "fn", "st", "main"], "4 ok"))
    let c = await inner("c", [("fori", "2"), ("ife", "1"), ("wh", "0")])
    programs.append(("c", "#include <stdio.h>\n" + (await top("c", [("fn", "thing"), ("st", "Thing { int a; }; struct Other"), ("main", "printf(\"%d ok\\n\", thing());\n" + c)])).replacingOccurrences(of: "struct Other {\n}", with: "struct Other { int b; }"), ["fori", "ife", "wh", "fn", "st", "main"], "0 ok"))
    let rs = await inner("rust", [("fori", "2"), ("fore", "vec![1, 2]"), ("ife", "true"), ("wh", "false"), ("mat", "1"), ("line", "\n    println!(\"{} ok\", line.trim());")])
    programs.append(("rust", await top("rust", [("fn", "thing"), ("st", "Thing"), ("main", "thing(); let _t = Thing {};\n" + rs)]), ["fori", "fore", "ife", "wh", "mat", "line", "fn", "st", "main"], "4 5 6 7 ok"))
    let sw = await inner("swift", [("fori", "2"), ("fore", "[1, 2]"), ("ife", "Bool(true)"), ("wh", "Bool(false)"), ("gua", "Bool(true)"), ("swi", "1")], open: "    do {\n    ")
    programs.append(("swift", (await top("swift", [("fn", "thing"), ("st", "Thing")])) + "func all() {\n" + sw + "}\nthing(); all(); _ = Thing(); print(\"swift ok\")\n", ["fori", "fore", "ife", "wh", "gua", "swi", "fn", "st"], "swift ok"))
    let js = await inner("javascript", [("fori", "2"), ("fore", "[1, 2]"), ("ife", "true"), ("wh", "false"), ("lines", "\n    console.log(lines.length, 'ok');")])
    programs.append(("javascript", (await top("javascript", [("fn", "thing"), ("cls", "Thing")])) + js + "thing(); new Thing();\n", ["fori", "fore", "ife", "wh", "lines", "fn", "cls"], "1 'ok'".replacingOccurrences(of: "'", with: "")))
    let go = await inner("go", [("fori", "2"), ("fore", "[]int{1, 2}"), ("ife", "true"), ("err", "return")])
    programs.append(("go", "package main\n\nimport \"fmt\"\n\n" + (await top("go", [("fn", "thing"), ("st", "Thing")])) + "func main() {\n    var err error\n    thing()\n    _ = Thing{}\n" + go + "    fmt.Println(\"go ok\")\n}\n", ["fori", "fore", "ife", "err", "fn", "st"], "go ok"))
    let jv = await inner("java", [("fori", "2"), ("fore", "java.util.List.of(1, 2)"), ("ife", "true"), ("wh", "thing() > 0")])
    programs.append(("java", "public class Practice {\n" + (await top("java", [("fn", "thing"), ("main", "System.out.println(\"java ok\");\n" + jv)])) + "}\n", ["fori", "fore", "ife", "wh", "fn", "main"], "java ok"))
    programs.append(("ruby", (await top("ruby", [("fore", "[1, 2]"), ("ife", "true"), ("wh", "false"), ("fn", "thing"), ("cls", "Thing")])) + "thing; Thing.new; puts 'ruby ok'\n", ["fore", "ife", "wh", "fn", "cls"], "ruby ok"))
    programs.append(("bash", (await top("bash", [("fore", "1 2"), ("ife", "1 -eq 1"), ("wh", " \"$line\""), ("fn", "thing")])) + "thing; echo bash ok\n", ["fore", "ife", "wh", "fn"], "bash ok"))
    programs.append(("sql", "CREATE TABLE table_name (name TEXT);\n" + (await top("sql", [("cre", "things"), ("ins", "table_name"), ("sel", "count(*) AS n")])), ["cre", "ins", "sel"], "1"))
    await withTaskGroup(of: Void.self) { t in
        for (l, s, used, want) in programs { t.addTask {
            await g.equal("\(l) every snippet is in the program", Set(Snippets.all(l).map(\.id)).symmetricDifference(used).sorted(), [])
            let r = await run(l, s, .text("4 5 6 7\n"), doc: "snip-\(l)"); await g.check("\(l) snippets run", r.verdict == .passed && r.stdout.contains(want), "\(r.verdict) \(r.stdout) \(r.buildLog.prefix(500)) \(r.stderr.prefix(300))")
        } }
    }
    await g.check("an ordinary word stays an ordinary word", Snippets.expand("total", language: "python", indent: "", unit: "    ") == nil)
    await g.check("inner lines follow the indent", Snippets.expand("fori", language: "python", indent: "  ", unit: "  ")?.text == "for i in range():\n    pass")

    // Each mistake with its line, the words the message must hold, and the explanation it must reach.
    let bugs: [(String, String, String, Int, String)] = [
        ("cpp", "outside a list", "#include <iostream>\nint main() {\n    int* a = new int[3]{1, 2, 3};\n    int i = 3;\n    std::cout << a[i] << '\\n';\n    delete[] a;\n}\n", 5, "just outside its list"),
        ("cpp", "after it was freed", "#include <iostream>\nint main() {\n    int* a = new int(4);\n    delete a;\n    std::cout << *a << '\\n';\n}\n", 5, "already given back"),
        ("cpp", "freed twice", "int main() {\n    int* a = new int(4);\n    int* b = a;\n    delete a;\n    delete b;\n}\n", 5, "given back twice"),
        ("c", "too big for int", "#include <stdio.h>\nint main(void) {\n    int big = 2147483647, one = 1;\n    int sum = big + one;\n    printf(\"%d\\n\", sum);\n}\n", 4, "does not fit"),
        ("objc", "outside an array", "#include <stdio.h>\nint main(void) {\n    int a[3] = {1, 2, 3}; volatile int i = 3;\n    printf(\"%d\\n\", a[i]);\n}\n", 4, "just outside its list")]
    await withTaskGroup(of: Void.self) { t in
        for (n, b) in bugs.enumerated() { t.addTask {
            let r = await Runner.shared.execute(RunRequest(document: "check\(n)", language: b.0, source: b.2, kind: .check)); let d = r.diagnostics.first { $0.severity == .error }
            await g.check("\(b.0) \(b.1): stopped", r.verdict == .runtimeError, "\(r.verdict) \(r.buildLog.prefix(300))"); await g.equal("\(b.0) \(b.1): the line", d?.line, b.3)
            let e = d.flatMap { Explanation.explain($0, language: b.0) }; await g.check("\(b.0) \(b.1): explained", e?.what.contains(b.4) == true, "\(d?.message ?? "none") -> \(e?.what ?? "none") | \(r.stderr.prefix(500))")
        } }
        t.addTask { let r = await Runner.shared.execute(RunRequest(document: "clean", language: "cpp", source: loops["cpp"]!("5"), kind: .check)); await g.check("a correct program passes the memory check", r.verdict == .passed && r.stdout == "15\n", "\(r.verdict) \(r.stderr.prefix(300))") }
        t.addTask { let r = await Runner.shared.execute(RunRequest(document: "none", language: "python", source: "print(1)", kind: .check)); await g.equal("a language without the check says so", r.verdict, .missingTool) }
    }
}
