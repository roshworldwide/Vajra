import Foundation
import MasteryCore

/// Editor help and the debugger, with the real tools. Skipped, with the reason, where a tool is not installed.
func serving() async {
    let g = Group(id: "SERV")
    func until(_ s: Double = 15, _ ok: () async -> Bool) async -> Bool { let end = Date().addingTimeInterval(s); while Date() < end { if await ok() { return true }; try? await Task.sleep(for: .milliseconds(60)) }; return await ok() }

    let words = "a\nb\u{E9}\u{1F600}x\n", at = (words as NSString).range(of: "x").location
    await g.equal("places are counted the way servers count them", LanguageServer.position(words, at), ["line": 1, "character": 4])
    let none = LanguageServer(language: "ruby"); await none.start(text: "puts 1"); if case .unavailable = await none.state { await g.check("a language without a server says so", true) } else { await g.check("a language without a server says so", false) }

    let code = "int add(int left, int right) {\n    return left + right;\n}\n\nint main() {\n    int total = add(2, 3);\n    return tot;\n}\n", ns = code as NSString
    if await ToolLocator.shared.locate(ToolSpec("clangd", ["--version"])) != nil {
        let s = LanguageServer(language: "cpp"); await s.start(text: code); await g.equal("clangd starts", await s.state, .ready)
        let items = await s.complete(at: ns.range(of: "return tot").location + 10); await g.check("it completes a name", items.contains { $0.insert.contains("total") || $0.label.contains("total") }, "\(items.prefix(5).map(\.label))")
        let call = ns.range(of: "add(2").location + 1
        await g.equal("it finds where a function is defined", await s.definition(at: call)?.line, 1); await g.check("it explains a name", await s.hover(at: call)?.contains("add") == true)
        let told = await until { await s.diagnostics.contains { $0.line == 7 && $0.severity == .error } }, lines = await s.diagnostics.map(\.line); await g.check("it reports the unknown name on its line", told, "\(lines)")
        await s.update(code.replacingOccurrences(of: "return tot;", with: "return total;")); await g.check("the report clears after the fix", await until { await s.diagnostics.isEmpty })
        await s.stop(); await s.start(text: code); try? await Task.sleep(for: .seconds(1.5))
        await g.equal("a quick restart is not closed by the old server", await s.state, .ready); await g.equal("and it still answers", await s.definition(at: call)?.line, 1)
        await s.stop(); await g.equal("it stops", await s.state, .off)
    } else { await g.skip("editor help for C++", "clangd was not found.") }

    // The first use of a debugger can open a password window, so this part runs only where that is already allowed.
    let allowed = await Debugger.permission().enabled || ProcessInfo.processInfo.environment["DEBUG_OK"] != nil
    if allowed, await ToolLocator.shared.locate(ToolSpec("lldb-dap", ["--version"])) != nil {
        let program = "#include <cstdio>\nint main() {\n    int total = 0;\n    for (int n = 1; n <= 3; ++n) {\n        total += n;\n    }\n    std::printf(\"sum %d\\n\", total);\n    return 0;\n}\n"
        func stopped(_ d: Debugger) async -> Bool { if case .stopped = await d.state { true } else { false } }
        func value(_ d: Debugger, _ n: String) async -> String? { await d.variables.first { $0.name == n }?.value }
        let d = Debugger(); await d.launch(language: "cpp", source: program, breakpoints: [5], stdin: "")
        if await until(25, { await stopped(d) }) {
            await g.equal("it stops on the marked line", await d.frames.first?.line, 5); await g.equal("with the value from before that line", await value(d, "total"), "0")
            await d.step("continue"); await g.check("it comes round the loop again", await until { await stopped(d) }); await g.equal("the value has moved on", await value(d, "total"), "1")
            await d.step("continue"); _ = await until { await stopped(d) }; await d.step("continue")
            let over = await until { await d.state == .ended }, last = await d.state, said = await d.output; await g.check("the program runs to its end", over, "\(last)"); await g.check("what it printed is kept", said.contains("sum 6"), said)
        } else { let last = await d.state; await g.check("it stops on the marked line", false, "\(last)") }
        await d.stop()
        let bad = Debugger(); await bad.launch(language: "cpp", source: "int main() { return nothing; }\n", breakpoints: [1], stdin: "")
        if case .failed(let why) = await bad.state { await g.check("a program that does not build says why", why.contains("nothing"), why) } else { await g.check("a program that does not build says why", false) }
    } else { await g.skip("stepping through C++", allowed ? "lldb-dap was not found. It comes with Xcode." : "Developer Mode is off, so macOS would ask for a password. Turn it on with: DevToolsSecurity -enable") }
}
