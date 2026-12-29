import Foundation

public enum DiagnosticParser {
    public static func parse(_ text: String, style: DiagnosticStyle, fileName: String) -> [Diagnostic] {
        var out: [Diagnostic] = []
        let lines = text.components(separatedBy: "\n")
        func mine(_ path: Substring) -> Bool { (String(path) as NSString).lastPathComponent == fileName }
        func add(_ l: Int, _ c: Int, _ s: Diagnostic.Severity, _ m: String, _ code: String = "") {
            guard out.count < 200, !out.contains(where: { $0.line == l && $0.message == m }) else { return }
            out.append(Diagnostic(file: fileName, line: l, column: c, severity: s, message: m.trimmingCharacters(in: .whitespaces), code: code))
        }
        switch style {
        case .gcc, .swift, .go:
            for l in lines {
                if let m = l.firstMatch(of: /^(.+?):(\d+):(\d+): (?:(fatal error|error|warning|note): )?(.+)$/), mine(m.1) {
                    let sev: Diagnostic.Severity = m.4 == "warning" ? .warning : m.4 == "note" ? .note : .error
                    add(Int(m.2)!, Int(m.3)!, sev, String(m.5))
                }
            }
            // A memory check names the kind of mistake once, then lists the calls that led to it. The first call in this file is the place to look.
            if let e = text.firstMatch(of: /ERROR: AddressSanitizer: ([\w-]+)/), let f = text.matches(of: /#\d+ 0x[0-9a-f]+ in .+? (\/?\S+?):(\d+)(?::(\d+))?(?=\s|$)/).first(where: { mine($0.1) }) {
                add(Int(f.2)!, Int(f.3 ?? "1") ?? 1, .error, "memory check: " + e.1, "ASAN")
            }
        case .rust:
            var pending: (Diagnostic.Severity, String, String)?
            for l in lines {
                if let m = l.firstMatch(of: /^(error|warning)(?:\[(E\d+)\])?: (.+)$/) {
                    pending = (m.1 == "error" ? .error : .warning, String(m.3), String(m.2 ?? ""))
                } else if let m = l.firstMatch(of: /^\s*--> (.+?):(\d+):(\d+)/), let p = pending {
                    if mine(m.1) { add(Int(m.2)!, Int(m.3)!, p.0, p.1, p.2) }
                    pending = nil
                } else if let m = l.firstMatch(of: /panicked at (?:.*[\/ ])?([^\/ ]+\.rs):(\d+):(\d+)/), mine(m.1) {
                    let i = lines.firstIndex(of: l)!
                    add(Int(m.2)!, Int(m.3)!, .error, i + 1 < lines.count ? "panic: " + lines[i + 1] : "panic")
                }
            }
        case .python:
            var at: (Int, Int)?
            for (i, l) in lines.enumerated() {
                if let m = l.firstMatch(of: /^\s*File "(.+?)", line (\d+)/), mine(m.1) {
                    var col = 1
                    // The caret line sits two rows below, under an echo of the source with its indent removed.
                    for j in (i + 1)..<min(i + 4, lines.count) where lines[j].contains("^") && lines[j].allSatisfy({ " ^~".contains($0) }) {
                        col = max(1, lines[j].prefix { $0 != "^" && $0 != "~" }.count - 3)
                    }
                    at = (Int(m.2)!, col)
                } else if let m = l.firstMatch(of: /^(\w*(?:Error|Exception|Interrupt|Exit|Warning|StopIteration))(?:: (.*))?$/), let p = at {
                    add(p.0, p.1, .error, m.2.map { "\(m.1): \($0)" } ?? String(m.1), String(m.1))
                }
            }
        case .node:
            for (i, l) in lines.enumerated() {
                if let m = l.firstMatch(of: /^(?:file:\/\/)?(.+?):(\d+)(?::(\d+))?$/), mine(m.1), let e = lines[i...].first(where: { $0.contains(/^\w*Error(:| \[)/) }) {
                    add(Int(m.2)!, Int(m.3 ?? "1") ?? 1, .error, e)
                }
            }
        case .ruby:
            for l in lines { if let m = l.firstMatch(of: /^(.+?):(\d+):(?:in .+?: )?(.+)$/), mine(m.1) { add(Int(m.2)!, 1, .error, String(m.3)) } }
        case .jvm, .generic:
            for l in lines { if let m = l.firstMatch(of: /([^\s:(]+)[:(](\d+)(?:[:,](\d+))?\)?:? *(?:(error|warning)\b)?:? *(.*)$/), mine(m.1) { add(Int(m.2)!, Int(m.3 ?? "1") ?? 1, m.4 == "warning" ? .warning : .error, String(m.5)) } }
        }
        return out.sorted { ($0.severity == .error ? 0 : 1, $0.line) < ($1.severity == .error ? 0 : 1, $1.line) }
    }
}

/// Plain-English help for real compiler and runtime messages. The raw message always stays visible next to it.
public struct Explanation: Sendable, Equatable {
    public var what: String
    public var why: String
    public var check: String
    public var example: String
    public var misconception: String?
    public var category: Category
    public enum Category: String, Sendable { case source, build, runtime, missingTool, permission, app }

    private struct Rule: @unchecked Sendable { let langs: Set<String>; let pattern: Regex<AnyRegexOutput>; let make: @Sendable ([String]) -> Explanation }

    public static func explain(_ d: Diagnostic, language: String) -> Explanation? {
        for r in rules where r.langs.contains(language) || r.langs.isEmpty {
            if let m = (d.code + " " + d.message).firstMatch(of: r.pattern) {
                return r.make(m.output.map { $0.substring.map(String.init) ?? "" })
            }
        }
        return nil
    }
    private static func rule(_ langs: String, _ p: String, _ cat: Category, what: String, why: String, check: String, ex: String, mis: String? = nil) -> Rule {
        Rule(langs: Set(langs.split(separator: " ").map(String.init)), pattern: try! Regex(p)) { g in
            func f(_ s: String) -> String { var s = s; for i in g.indices { s = s.replacingOccurrences(of: "$\(i)", with: g[i]) }; return s }
            return Explanation(what: f(what), why: f(why), check: f(check), example: ex, misconception: mis, category: cat)
        }
    }
    private static let rules: [Rule] = [
        rule("python", "expected an indented block", .source, what: "Python expected indented lines here.", why: "A line ending in `:` opens a block, and the block is whatever is indented under it. Nothing is indented yet.", check: "Indent the lines that belong inside by four spaces.", ex: "for n in range(3):\n    print(n)", mis: "block-structure"),
        rule("python", "unexpected indent", .source, what: "This line is indented, but no block was opened above it.", why: "Indentation has meaning in Python. An extra space at the start says “inside a block”.", check: "Line it up with the line above, or add the missing `:` line.", ex: "total = 0\nprint(total)", mis: "block-structure"),
        rule("python", "unindent does not match", .source, what: "The indentation steps back to a column that no open block uses.", why: "Blocks must line up exactly. Mixing tabs and spaces often causes this.", check: "Turn on whitespace marks and compare this line with the one that opened the block.", ex: "if ready:\n    go()\nstop()", mis: "block-structure"),
        rule("python", "expected ':'", .source, what: "The line needs a `:` at the end.", why: "`if`, `for`, `while`, `def` and `else` all open a block with a colon.", check: "Add `:` at the end of this line.", ex: "while total < goal:"),
        rule("python", "Maybe you meant '==' or ':=' instead of '='", .source, what: "You used `=` where a question was expected.", why: "`=` stores a value. `==` asks whether two values are equal.", check: "Use `==` inside the condition.", ex: "if answer == 4:", mis: "equality-vs-assignment"),
        rule("python", "'(.)' was never closed", .source, what: "The bracket `$1` is opened and never closed.", why: "Python keeps reading past the line looking for the partner, so later lines look wrong too.", check: "Find the matching place for the closing bracket.", ex: "print(sum([1, 2, 3]))"),
        rule("python", "unterminated string", .source, what: "The text has an opening quote and no closing quote.", why: "Without the second quote, Python cannot tell where the text ends.", check: "Close it with the same kind of quote you opened with.", ex: "print(\"done\")"),
        rule("python", "NameError: name '(.+?)' is not defined", .runtime, what: "Python reached `$1` before anything was stored under that name.", why: "The name may be misspelled, assigned later, or created only inside a function.", check: "Search for the first place `$1` gets a value. Compare the spelling and capital letters.", ex: "total = 0\nprint(total)", mis: "undefined-name"),
        rule("python", "UnboundLocalError", .runtime, what: "The function reads a variable before giving it a value.", why: "Assigning to a name anywhere in a function makes it local to the whole function.", check: "Pass the value in as a parameter, or set it at the top of the function.", ex: "def add(total, n):\n    return total + n", mis: "scope"),
        rule("python", "TypeError: can only concatenate str|TypeError: unsupported operand type\\(s\\) for (.+?): '(\\w+)' and '(\\w+)'", .runtime, what: "The two values have types that cannot be combined this way.", why: "`input()` always gives text. `\"2\" + 3` mixes text with a number.", check: "Convert first: `int(...)` to calculate, `str(...)` to join.", ex: "n = int(input())\nprint(n + 3)", mis: "text-vs-number"),
        rule("python", "ValueError: invalid literal for int\\(\\) with base 10: (.*)", .runtime, what: "`int()` was given $1, which is not a whole number.", why: "The input line may be empty, hold several numbers, or contain a decimal point.", check: "Print `repr(line)` before converting. Several numbers on a line need `.split()`.", ex: "a, b = map(int, input().split())", mis: "input-contract"),
        rule("python", "ValueError: (not enough|too many) values to unpack", .runtime, what: "The number of names on the left does not match the number of values on the right.", why: "Each value needs exactly one name.", check: "Count the items on that input line.", ex: "a, b = input().split()", mis: "input-contract"),
        rule("python", "IndexError", .runtime, what: "The position is outside the list or text.", why: "A list of length n has positions 0 to n − 1. The last item is at n − 1.", check: "Print the length and the index just before this line. Try the empty list.", ex: "last = items[len(items) - 1]", mis: "inclusive-bounds"),
        rule("python", "KeyError: (.*)", .runtime, what: "The dictionary has no key $1.", why: "Reading a missing key is an error, unlike adding one.", check: "Use `.get(key, 0)` for counts, or test `key in d` first.", ex: "count[w] = count.get(w, 0) + 1", mis: "missing-key"),
        rule("python", "ZeroDivisionError", .runtime, what: "The program divided by zero.", why: "Some input makes the divisor 0. An empty list has length 0.", check: "Decide what the answer should be in that case and handle it before dividing.", ex: "mean = total / n if n else 0", mis: "impossible-state"),
        rule("python", "RecursionError", .runtime, what: "The function kept calling itself until Python stopped it.", why: "Either the base case is never reached, or the input is deeper than about 1000 calls.", check: "Check that every call moves closer to the base case. Use a loop for deep inputs.", ex: "def f(n):\n    return 1 if n == 0 else n * f(n - 1)", mis: "recursion-state"),
        rule("python", "EOFError", .runtime, what: "The program asked for more input than there was.", why: "`input()` ran after the last line was used.", check: "Compare the number of `input()` calls with the lines in the Input tab.", ex: "import sys\nlines = sys.stdin.read().split()", mis: "input-contract"),
        rule("python", "AttributeError: '(.+?)' object has no attribute '(.+?)'", .runtime, what: "A `$1` value has nothing called `$2`.", why: "The value may be a different type than you expect. `None` often means a function returned nothing.", check: "Print `type(...)` of the value before the dot.", ex: "items.sort()      # returns None\nitems = sorted(items)", mis: "return-vs-mutate"),
        rule("python", "ModuleNotFoundError: No module named '(.+?)'", .missingTool, what: "Python cannot find the module `$1`.", why: "It is not part of Python, or it belongs to a different Python installation.", check: "Check the interpreter in Languages. Nothing is installed for you automatically.", ex: "import math"),
        rule("python", "PermissionError", .permission, what: "macOS refused access to that file.", why: "The file or folder is protected, or belongs to another account.", check: "Use a file inside your workspace.", ex: "open(\"notes.txt\")"),
        rule("python", "SyntaxError", .source, what: "Python could not read this line.", why: "Something on this line or just before it breaks the grammar.", check: "Look at the caret position, then at the end of the previous line for a missing bracket, quote or comma.", ex: "print(\"ok\")"),
        rule("cpp c objc", "memory check: heap-buffer-overflow|memory check: stack-buffer-overflow|memory check: global-buffer-overflow|memory check: container-overflow|runtime error: (?:load|store|reference|member).+insufficient space|runtime error: index .+ out of bounds", .runtime, what: "This line touches a place just outside its list.", why: "A list of n items has positions 0 to n − 1. Without the check, the program would read or change a neighbour and carry on.", check: "Print the index and the length just before this line.", ex: "for (int i = 0; i < n; ++i) total += a[i];"),
        rule("cpp c objc", "memory check: heap-use-after-free|memory check: stack-use-after-(scope|return)", .runtime, what: "This line uses memory that was already given back.", why: "A pointer or reference can outlive the thing it points to. The address still exists, but it no longer belongs to you.", check: "Find where the value was freed or went out of scope. Keep the owner alive longer, or copy the value.", ex: "std::vector<int> v = make();\nint first = v[0];"),
        rule("cpp c objc", "memory check: attempting|memory check: (double-free|bad-free|alloc-dealloc-mismatch)", .runtime, what: "Memory was given back twice, or in the wrong way.", why: "Every allocation needs exactly one matching release.", check: "Let one owner release it. In C++, `std::vector` and `std::unique_ptr` do this for you.", ex: "auto p = std::make_unique<int>(4);"),
        rule("cpp c objc", "runtime error: signed integer overflow: (.+?) cannot be represented in type '(.+?)'", .runtime, what: "`$1` does not fit in `$2`.", why: "Going past the end of a signed type is undefined behaviour: the compiler may assume it never happens.", check: "Use a wider type before the calculation, not after it.", ex: "long long total = 1LL * a * b;"),
        rule("cpp c objc", "runtime error: (shift|division by zero|load of null|member|store to null|null pointer)", .runtime, what: "This line does something C and C++ leave undefined.", why: "Undefined behaviour can appear to work, then break with another compiler or another input.", check: "Read the exact message below. Test the value before this line uses it.", ex: "if (b != 0) result = a / b;"),
        rule("cpp c objc", "expected ';'", .source, what: "A semicolon is missing.", why: "C-family languages end each statement with `;`. The compiler notices at the next token, so the gap is often at the end of the line above.", check: "Add `;` where the message points.", ex: "int total = 0;"),
        rule("cpp c objc", "use of undeclared identifier '(.+?)'", .source, what: "The compiler has not seen a declaration of `$1`.", why: "It may be misspelled, declared later, out of scope, or missing its header or `std::`.", check: "Look for the declaration above this line. Standard names need `std::` and an `#include`.", ex: "#include <vector>\nstd::vector<int> v;", mis: "undefined-name"),
        rule("cpp c objc", "no matching function for call to '(.+?)'", .build, what: "No version of `$1` accepts these arguments.", why: "The number or the types of the arguments do not match any declaration.", check: "Read the notes below the error. Each lists one candidate and why it was rejected.", ex: "std::max(a, b);  // both the same type"),
        rule("cpp c objc", "using the result of an assignment as a condition", .source, what: "The condition stores a value instead of comparing.", why: "`=` assigns. The condition is then true for every nonzero value.", check: "Use `==`.", ex: "if (x == 4)", mis: "equality-vs-assignment"),
        rule("cpp c objc", "implicit conversion|integer overflow|overflow in expression", .build, what: "A value may not fit in the type that receives it.", why: "`int` holds about ±2.1 billion. Results outside a signed type's range are undefined behaviour.", check: "Use `long long`, and convert before multiplying, not after.", ex: "long long area = 1LL * w * h;", mis: "overflow"),
        rule("cpp c objc", "comparison of integers of different signs", .build, what: "A signed number is compared with an unsigned one.", why: "`size()` is unsigned. A negative `int` turns into a huge value in the comparison.", check: "Use `std::ssize(v)` or a `size_t` loop variable.", ex: "for (int i = 0; i < std::ssize(v); ++i)", mis: "overflow"),
        rule("cpp c objc", "undefined symbol|linker command failed", .build, what: "The code compiled, but a function body is missing at link time.", why: "A function was declared and never defined, or its file was not included in the build.", check: "Find the definition of the named symbol. A program also needs exactly one `main`.", ex: "int main() { return 0; }"),
        rule("cpp c objc", "uninitialized", .build, what: "A variable is read before it has a value.", why: "Local variables in C++ start with whatever was in memory.", check: "Give it a starting value where it is declared.", ex: "int total = 0;", mis: "uninitialized"),
        rule("cpp c objc", "file not found", .build, what: "A header could not be found.", why: "The name is misspelled or the library is not installed.", check: "Standard headers have no `.h` in C++: `<vector>`.", ex: "#include <vector>"),
        rule("rust", "E0382", .source, what: "The value was moved and then used again.", why: "Types that own memory, such as `String` and `Vec`, have one owner. Passing or assigning moves ownership.", check: "Borrow with `&value` if you only need to look, or `.clone()` if you need a second copy.", ex: "let name = String::from(\"Ada\");\ngreet(&name);\nprintln!(\"{name}\");", mis: "ownership"),
        rule("rust", "E0502|E0499", .source, what: "The value is borrowed in two ways at once.", why: "Rust allows many readers or one writer, never both at the same time.", check: "Finish using the first borrow before starting the second.", ex: "let first = v[0];   // copy, borrow ends\nv.push(first);", mis: "aliasing"),
        rule("rust", "E0384", .source, what: "A variable without `mut` is assigned twice.", why: "Variables are fixed unless you say otherwise.", check: "Write `let mut` if the value should change.", ex: "let mut total = 0;"),
        rule("rust", "E0308", .source, what: "The types do not match.", why: "Rust never converts numbers silently. A stray `;` also turns a value into `()`.", check: "Compare “expected” with “found”. Convert with `as` or `.into()`, or remove the semicolon.", ex: "let n = count as u64;", mis: "integer-width"),
        rule("rust", "E0425", .source, what: "Rust cannot find that name here.", why: "It is misspelled, out of scope, or needs a `use` line.", check: "Look at the closest `{ }` around the declaration.", ex: "let total = 0;\nprintln!(\"{total}\");", mis: "undefined-name"),
        rule("rust", "E0277", .source, what: "The type is missing an ability this code needs.", why: "Operations such as `+`, `==` or `{}` printing come from traits. Indexing needs `usize`.", check: "Read which trait is named, then convert the value or derive the trait.", ex: "#[derive(Debug)]\nstruct Point { x: i32 }"),
        rule("rust", "E0106|E0597|E0505|E0515", .source, what: "A reference would outlive the value it points to.", why: "Rust checks that borrowed data stays alive for as long as the borrow is used.", check: "Return an owned value, or keep the owner alive longer.", ex: "fn name() -> String { String::from(\"Ada\") }", mis: "ownership"),
        rule("rust", "attempt to (add|subtract|multiply|negate) with overflow", .runtime, what: "The calculation left the range of its integer type.", why: "Unsigned types cannot go below 0, and `i32` stops at about ±2.1 billion.", check: "Use a wider or signed type, or `checked_$1`.", ex: "let area = w as i64 * h as i64;", mis: "overflow"),
        rule("rust", "index out of bounds: the len is (\\d+) but the index is (\\d+)", .runtime, what: "Position $2 does not exist in a list of length $1.", why: "Positions run from 0 to length − 1.", check: "Use `.get(i)` to handle a missing position, and check the loop bounds.", ex: "for i in 0..v.len()", mis: "inclusive-bounds"),
        rule("rust", "called `(Option|Result)::unwrap\\(\\)`", .runtime, what: "`unwrap()` was called on an empty or failed value.", why: "`unwrap` says “this cannot fail”. This time it did.", check: "Match both cases, or use `expect` with a message that names the assumption.", ex: "let n: i64 = line.trim().parse().unwrap_or(0);", mis: "impossible-state"),
        rule("rust", "expected `;`|expected one of", .source, what: "The compiler expected different punctuation here.", why: "A `;`, comma or brace is missing just before this point.", check: "Look at the end of the previous line.", ex: "let total = 0;"),
        rule("swift", "cannot find '(.+?)' in scope", .source, what: "Swift cannot see anything called `$1` here.", why: "It is misspelled, declared later in another scope, or needs an import.", check: "Look for its declaration above this line.", ex: "var total = 0"),
        rule("swift", "cannot assign to value: '(.+?)' is a 'let' constant", .source, what: "`$1` is a constant.", why: "`let` fixes a value. `var` lets it change.", check: "Declare it with `var`.", ex: "var total = 0"),
        rule("javascript typescript", "ReferenceError: (.+?) is not defined", .runtime, what: "`$1` was used before it was declared.", why: "The name may be misspelled or out of scope.", check: "Declare it with `let` or `const` first.", ex: "let total = 0;", mis: "undefined-name"),
        rule("javascript typescript", "TypeError: Cannot read properties of (undefined|null)", .runtime, what: "The value before the dot is `$1`.", why: "Reading a missing array element or property gives `undefined` with no error, and the next step fails.", check: "Log the value one step earlier.", ex: "const first = items[0] ?? 0;", mis: "missing-key"),
    ]

    public static func forVerdict(_ v: Verdict, _ r: RunResult, language: String) -> Explanation? {
        switch v {
        case .timeout: Explanation(what: "The program was still running after the time limit, so it was stopped.", why: "A loop may never reach its stop condition, or the program is waiting for input that never comes.", check: "Which line changes the loop condition? Try a very small input. A slow program is not a wrong answer.", example: "while total < goal:\n    day += 1\n    total += day", misconception: "termination", category: .runtime)
        case .outputLimit: Explanation(what: "The program printed more than the output limit.", why: "A print inside a loop that does not end fills the console quickly.", check: "Look at the last few lines before the cut. What should have changed between them?", example: "for n in range(5):\n    print(n)", misconception: "termination", category: .runtime)
        case .missingTool: Explanation(what: r.note, why: "This language needs a tool that is not installed on this Mac.", check: "Open Languages to see what is missing and the official way to get it. Everything else keeps working.", example: "", misconception: nil, category: .missingTool)
        case .runtimeError where r.signal == SIGSEGV || r.signal == SIGBUS: Explanation(what: "The program touched memory it does not own and macOS stopped it.", why: "Common causes are an index past the end, a pointer to something that no longer exists, or very deep recursion.", check: "Check every index on the path that ran. Run a diagnostic build with the address sanitizer for the exact line.", example: "v.at(i)  // throws instead of corrupting memory", misconception: "inclusive-bounds", category: .runtime)
        case .runtimeError where r.signal == SIGABRT: Explanation(what: "The program stopped itself.", why: "An exception was not caught, or a check failed.", check: "Read the last line of the error output. It names the exception.", example: "", misconception: nil, category: .runtime)
        case .untrusted: Explanation(what: "This code is not trusted yet, so it did not run.", why: "Programs can read and change your files. Imported code waits for your decision.", check: "Read the code, then choose Trust and run.", example: "", misconception: nil, category: .permission)
        default: nil
        }
    }
}
