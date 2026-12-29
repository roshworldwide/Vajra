import Foundation

/// Short words that open into the shape of a statement. `$0` marks where the caret lands.
/// They hold syntax only, never an algorithm, and they are off wherever completion is off.
public enum Snippets {
    public struct Snippet: Sendable, Identifiable { public let id: String; public let title: String; public let body: String }
    public static func all(_ language: String) -> [Snippet] { table[language] ?? table[same[language] ?? ""] ?? [] }
    /// The text to insert and the caret offset (in UTF-16 units), with inner lines indented like the line they start on.
    public static func expand(_ word: String, language: String, indent: String, unit: String) -> (text: String, caret: Int)? {
        guard let s = all(language).first(where: { $0.id == word }) else { return nil }
        let t = s.body.replacingOccurrences(of: "\t", with: unit).replacingOccurrences(of: "\n", with: "\n" + indent)
        guard let r = t.range(of: "$0") else { return (t, t.utf16.count) }
        return (t.replacingCharacters(in: r, with: ""), t[..<r.lowerBound].utf16.count)
    }
    private static let same = ["typescript": "javascript", "objc": "c", "zsh": "bash"]
    private static func s(_ p: [(String, String, String)]) -> [Snippet] { p.map { Snippet(id: $0.0, title: $0.1, body: $0.2) } }
    private static let table: [String: [Snippet]] = [
        "python": s([("fori", "Count with a loop", "for i in range($0):\n\tpass"), ("fore", "Visit each item", "for item in $0:\n\tpass"), ("ife", "If and else", "if $0:\n\tpass\nelse:\n\tpass"), ("wh", "While loop", "while $0:\n\tpass"), ("fn", "Function", "def $0():\n\treturn None"), ("cls", "Class", "class $0:\n\tdef __init__(self):\n\t\tpass"), ("tryx", "Try and except", "try:\n\t$0\nexcept ValueError as error:\n\tprint(error)"), ("ints", "Read whole numbers", "numbers = list(map(int, input().split()))$0"), ("main", "Main block", "if __name__ == \"__main__\":\n\t$0")]),
        "cpp": s([("fori", "Count with a loop", "for (int i = 0; i < $0; ++i) {\n}"), ("fore", "Visit each item", "for (const auto& item : $0) {\n}"), ("ife", "If and else", "if ($0) {\n} else {\n}"), ("wh", "While loop", "while ($0) {\n}"), ("fn", "Function", "int $0() {\n\treturn 0;\n}"), ("st", "Struct", "struct $0 {\n};"), ("main", "Main function", "int main() {\n\t$0\n}"), ("vec", "Read a list", "int n;\nstd::cin >> n;\nstd::vector<int> values(n);\nfor (auto& v : values) std::cin >> v;$0")]),
        "c": s([("fori", "Count with a loop", "for (int i = 0; i < $0; ++i) {\n}"), ("ife", "If and else", "if ($0) {\n} else {\n}"), ("wh", "While loop", "while ($0) {\n}"), ("fn", "Function", "int $0(void) {\n\treturn 0;\n}"), ("st", "Struct", "struct $0 {\n};"), ("main", "Main function", "int main(void) {\n\t$0\n\treturn 0;\n}")]),
        "rust": s([("fori", "Count with a loop", "for i in 0..$0 {\n}"), ("fore", "Visit each item", "for item in &$0 {\n}"), ("ife", "If and else", "if $0 {\n} else {\n}"), ("wh", "While loop", "while $0 {\n}"), ("fn", "Function", "fn $0() {\n}"), ("st", "Struct", "struct $0 {\n}"), ("mat", "Match", "match $0 {\n\t_ => {}\n}"), ("main", "Main function", "fn main() {\n\t$0\n}"), ("line", "Read a line", "let mut line = String::new();\nstd::io::stdin().read_line(&mut line).expect(\"input\");$0")]),
        "swift": s([("fori", "Count with a loop", "for i in 0..<$0 {\n}"), ("fore", "Visit each item", "for item in $0 {\n}"), ("ife", "If and else", "if $0 {\n} else {\n}"), ("wh", "While loop", "while $0 {\n}"), ("fn", "Function", "func $0() {\n}"), ("st", "Struct", "struct $0 {\n}"), ("gua", "Guard", "guard $0 else { return }"), ("swi", "Switch", "switch $0 {\ndefault: break\n}")]),
        "javascript": s([("fori", "Count with a loop", "for (let i = 0; i < $0; i++) {\n}"), ("fore", "Visit each item", "for (const item of $0) {\n}"), ("ife", "If and else", "if ($0) {\n} else {\n}"), ("wh", "While loop", "while ($0) {\n}"), ("fn", "Function", "function $0() {\n}"), ("cls", "Class", "class $0 {\n\tconstructor() {\n\t}\n}"), ("lines", "Read every line", "const lines = require('fs').readFileSync(0, 'utf8').trim().split('\\n');$0")]),
        "go": s([("fori", "Count with a loop", "for i := 0; i < $0; i++ {\n}"), ("fore", "Visit each item", "for i, item := range $0 {\n\t_, _ = i, item\n}"), ("ife", "If and else", "if $0 {\n} else {\n}"), ("fn", "Function", "func $0() {\n}"), ("st", "Struct", "type $0 struct {\n}"), ("err", "Check an error", "if err != nil {\n\t$0\n}")]),
        "java": s([("fori", "Count with a loop", "for (int i = 0; i < $0; i++) {\n}"), ("fore", "Visit each item", "for (var item : $0) {\n}"), ("ife", "If and else", "if ($0) {\n} else {\n}"), ("wh", "While loop", "while ($0) {\n}"), ("fn", "Method", "static int $0() {\n\treturn 0;\n}"), ("main", "Main method", "public static void main(String[] args) {\n\t$0\n}")]),
        "ruby": s([("fore", "Visit each item", "$0.each do |item|\nend"), ("ife", "If and else", "if $0\nelse\nend"), ("wh", "While loop", "while $0\nend"), ("fn", "Method", "def $0\nend"), ("cls", "Class", "class $0\nend")]),
        "bash": s([("fore", "Visit each item", "for item in $0; do\n\t:\ndone"), ("ife", "If and else", "if [[ $0 ]]; then\n\t:\nelse\n\t:\nfi"), ("wh", "Read each line", "while IFS= read -r line; do\n\t:$0\ndone"), ("fn", "Function", "$0() {\n\t:\n}")]),
        "sql": s([("sel", "Read rows", "SELECT $0\nFROM table_name\nWHERE 1 = 1;"), ("ins", "Add a row", "INSERT INTO $0 (name) VALUES ('');"), ("cre", "Create a table", "CREATE TABLE $0 (\n\tid INTEGER PRIMARY KEY\n);")]),
    ]
}
