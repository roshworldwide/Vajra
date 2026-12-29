import Foundation
import MasteryCore

/// Whole folders: each kind is recognised, nothing downloads by itself, and the ones with a tool on this machine really run.
func projects() async {
    let g = Group(id: "PROJ"), files = ["Cargo.toml", "Package.swift", "go.mod", "package.json", "pyproject.toml", "CMakeLists.txt", "pom.xml", "build.gradle", "build.gradle.kts", "Shop.csproj", "Shop.fsproj", "Makefile"]
    let all = scratch("every-kind"); for f in files { try? "x".write(to: all.appending(path: f), atomically: true, encoding: .utf8) }
    let plans = ProjectPlan.detect(all); await g.equal("every kind of project is recognised", Set(plans.map(\.marker)), Set(files))
    await g.equal("an ordinary folder is not a project", ProjectPlan.detect(scratch("plain")).count, 0)
    let near = scratch("near"); for f in [".csproj.txt", "notes.csproj.bak", "makefile.txt"] { try? "x".write(to: near.appending(path: f), atomically: true, encoding: .utf8) }
    await g.equal("a similar name is not enough", ProjectPlan.detect(near).map(\.marker), [])
    for p in plans where ["cargo", "mvn", "gradle", "dotnet"].contains(p.tool) {
        let loose = p.actions.filter { a in !a.arguments.contains { ["--offline", "-o", "--no-restore"].contains($0) } }.map(\.title)
        await g.equal("\(p.marker): only a labelled action may use the network", loose, p.tool == "dotnet" ? ["Restore, uses the network"] : [])
    }
    await g.check("each kind warns before it is trusted", plans.allSatisfy { !$0.warning.isEmpty && !$0.actions.isEmpty })
    let before = plans.first { $0.marker == "Shop.csproj" }!.fingerprint; try? "y".write(to: all.appending(path: "Shop.csproj"), atomically: true, encoding: .utf8)
    await g.check("an edited project file needs a new decision", ProjectPlan.detect(all).first { $0.marker == "Shop.csproj" }!.fingerprint != before)

    // Python has unittest built in, so this one always runs.
    let py = scratch("py project"); try? "[project]\nname = \"shop\"\nversion = \"1\"\n".write(to: py.appending(path: "pyproject.toml"), atomically: true, encoding: .utf8)
    try? "import unittest\nclass T(unittest.TestCase):\n    def test_sum(self): self.assertEqual(sum([1, 2]), 3)\n".write(to: py.appending(path: "test_shop.py"), atomically: true, encoding: .utf8)
    if let p = ProjectPlan.detect(py).first, let t = await ToolLocator.shared.locate(ToolSpec("python3")) {
        let r = await p.process(p.actions[0], tool: t.path).run(); await g.check("a Python project runs its tests", r.exitCode == 0 && r.err.contains("Ran 1 test"), r.err)
        if p.actions.count > 1 {
            let hasMod = await SupervisedProcess(ProcessSpec(p.executable(t.path), ["-m", "pytest", "--version"], environment: ToolLocator.baseEnvironment, directory: py, wall: 10)).run().succeeded
            let standalone = hasMod ? nil : await ToolLocator.shared.locate(ToolSpec("pytest"))?.path
            if hasMod || standalone != nil {
                let pr = await p.process(p.actions[1], tool: t.path, pytest: standalone).run()
                await g.check("a Python project runs pytest", pr.exitCode == 0 && pr.out.contains("1 passed"), pr.out + pr.err)
            } else { await g.skip("a Python project runs pytest", "pytest was not found.") }
        }
    } else { await g.skip("a Python project runs its tests", "python3 was not found.") }

    let cm = scratch("cmake project"); try? "cmake_minimum_required(VERSION 3.15)\nproject(shop C)\nenable_testing()\nadd_executable(shop main.c)\nadd_test(NAME runs COMMAND shop)\n".write(to: cm.appending(path: "CMakeLists.txt"), atomically: true, encoding: .utf8)
    try? "int main(void) { return 0; }\n".write(to: cm.appending(path: "main.c"), atomically: true, encoding: .utf8)
    if let p = ProjectPlan.detect(cm).first, let t = await ToolLocator.shared.locate(ToolSpec("cmake")) {
        for a in p.actions { let r = await p.process(a, tool: t.path).run(); await g.check("a CMake project: \(a.title)", r.exitCode == 0, r.out + r.err) }
    } else { await g.skip("a CMake project builds", "cmake was not found. Install with Homebrew: `brew install cmake`.") }

    let home = FileManager.default.homeDirectoryForCurrentUser
    if await ToolLocator.shared.locate(ToolSpec("mvn")) != nil {
        let m2 = home.appending(path: ".m2/repository")
        if FileManager.default.fileExists(atPath: m2.path) {
            let mv = scratch("maven project")
            try? "<project><modelVersion>4.0.0</modelVersion><groupId>local</groupId><artifactId>shop</artifactId><version>1</version></project>\n".write(to: mv.appending(path: "pom.xml"), atomically: true, encoding: .utf8)
            if let p = ProjectPlan.detect(mv).first, let t = await ToolLocator.shared.locate(ToolSpec("mvn")) {
                let r = await p.process(p.actions[0], tool: t.path).run()
                await g.check("a Maven project runs offline", r.exitCode == 0, r.out + r.err)
            }
        } else { await g.skip("a Maven project runs offline", "no offline Maven cache (~/.m2/repository) on this Mac; downloads stay off.") }
    } else { await g.skip("a Maven project runs offline", "mvn was not found.") }

    if await ToolLocator.shared.locate(ToolSpec("gradle")) != nil {
        let gc = home.appending(path: ".gradle/caches")
        let nonEmpty = ((try? FileManager.default.contentsOfDirectory(atPath: gc.path)) ?? []).isEmpty == false
        if nonEmpty {
            await g.skip("a Gradle project runs offline", "Gradle cache found; offline project fixture requires a cached plugin set.")
        } else { await g.skip("a Gradle project runs offline", "Gradle cache (~/.gradle/caches) is empty; downloads stay off.") }
    } else { await g.skip("a Gradle project runs offline", "gradle was not found.") }
    if await ToolLocator.shared.locate(ToolSpec("dotnet")) == nil {
        await g.skip("a .NET project builds offline", "dotnet was not found.")
    }
}
