import Foundation
import MasteryCore

private func store(_ g: Group) async -> ContentStore? { do { return try ContentStore(root: contentRoot) } catch { await g.check("the content pack opens", false, "\(error)"); return nil } }
private func python(_ code: String, files: [String: String] = [:], args: [String] = [], wall: Double = 60) async -> ProcessOutcome {
    let d = scratch("py"); for (n, t) in files.merging(["main.py": code], uniquingKeysWith: { $1 }) { try? t.write(to: d.appending(path: n), atomically: true, encoding: .utf8) }
    let t = await ToolLocator.shared.locate(ToolSpec("python3")); return await SupervisedProcess(ProcessSpec(t?.path ?? "/usr/bin/python3", ["-B", "main.py"] + args, environment: ToolLocator.baseEnvironment, directory: d, wall: wall, outputLimit: 4 << 20)).run()
}

func a13() async {
    let g = Group(id: "A13"); guard let c = await store(g) else { return }
    let inv = try? JSONSerialization.jsonObject(with: Data(contentsOf: contentRoot.appending(path: "inventory.json"))) as? [String: Any]
    await g.equal("the builder ran every program and found no problem", (inv?["problems"] as? [Any])?.count, 0)
    await g.check("every item is verified", c.index.lessons.allSatisfy(\.verified) && c.index.exercises.allSatisfy(\.verified) && c.index.labs.allSatisfy(\.verified) && c.index.projects.allSatisfy(\.verified))
    // A fresh sample through the app's own runner, spread over all bands: reference passes, wrong programs fail.
    let pick = Dictionary(grouping: c.index.exercises.filter { $0.slot != "contrast" }, by: \.group).sorted { $0.key < $1.key }.compactMap { $0.value.sorted { $0.id < $1.id }.dropFirst(3).first }
    await withTaskGroup(of: Void.self) { t in for (n, x) in pick.enumerated() { if n > 3 { await t.next() }; t.addTask {
        guard let e = c.exercise(x.id), let k = try? c.sealed(exercise: x.id, for: .judging) else { return await g.check("\(x.id) opens", false) }
        let r = await TestLab.run(TestLab.cases(for: e, sealed: k), language: "python", source: k.solution, document: x.id, checker: k.checker, tolerance: e.float_tol); await g.check("\(x.id) reference", r.allPassed, "\(r.verdict)")
        for w in k.wrong.prefix(1) { let r = await TestLab.run(TestLab.cases(for: e, sealed: k), language: "python", source: w.code, document: x.id + "w", checker: k.checker, tolerance: e.float_tol); await g.check("\(x.id) “\(w.label)” is caught", !r.allPassed) } } } }
    var seen: Set<String> = [], path: Set<String> = [], cycle: String?; let pre = Dictionary(uniqueKeysWithValues: c.index.lessons.map { ($0.id, $0.prereqs) })
    func walk(_ i: String) { if path.contains(i) { cycle = i; return }; if !seen.insert(i).inserted { return }; path.insert(i); pre[i]?.forEach(walk); path.remove(i) }; pre.keys.sorted().forEach(walk)
    await g.check("no circular prerequisites", cycle == nil, cycle ?? ""); let known = Set(pre.keys).union(c.exerciseByID.keys).union(c.labByID.keys); let lost = (c.index.lessons.flatMap(\.prereqs) + c.index.exercises.flatMap(\.prereqs) + c.index.labs.flatMap(\.prereqs)).filter { !known.contains($0) }; await g.check("no missing prerequisites", lost.isEmpty, "\(Set(lost).sorted().prefix(8))")
    let all = LanguageRegistry.builtin.filter(\.isExecutable); var ran = 0
    await withTaskGroup(of: (String, AdapterProbe).self) { t in for (n, a) in all.enumerated() { if n > 2, let r = await t.next() { ran += await report(r) }; t.addTask { (a.name, await LanguageHealth.probe(a)) } }; for await r in t { ran += await report(r) } }
    func report(_ r: (String, AdapterProbe)) async -> Int { if r.1.passed { await g.check("\(r.0) ran its sample", true); return 1 }; if r.1.detail.contains("not found") { await g.skip("\(r.0) sample", r.1.detail) } else { await g.check("\(r.0) sample", false, r.1.detail) }; return 0 }
    await g.check("the three main languages and more ran", ran >= 10, "\(ran)")
    for a in LanguageRegistry.builtin { let p = a.problems(); await g.check("\(a.id) definition is sound", p.isEmpty, p.joined(separator: ", ")) }
}

func a17() async {
    let g = Group(id: "A17"); guard let c = await store(g) else { return }; let want = ["guided": 8, "checkpoint": 6, "transfer": 3, "reserve": 3]
    for b in Band.all { let l = c.index.lessons.filter { $0.id.hasPrefix(b.id) }, e = c.index.exercises.filter { $0.group == b.id }, n = Dictionary(grouping: e, by: \.slot).mapValues(\.count)
        await g.check("\(b.id) has 8 lessons and 24 exercises in the right parts", l.count >= 8 && e.count >= 24 && want.allSatisfy { (n[$0.key] ?? 0) >= $0.value } && (n["debug"] ?? 0) + (n["contrast"] ?? 0) >= 4, "\(l.count) lessons, \(n)")
        await g.check("\(b.id) families are its own", Set(e.map(\.family)).count == e.count, "\(e.count - Set(e.map(\.family)).count) repeated"); await g.check("\(b.id) has a separate check for every answer", e.allSatisfy(\.oracle_checked)) }
    await g.check("at least 112 lessons and 336 exercises on the path", c.index.lessons.count { $0.id.hasPrefix("B") } >= 112 && c.index.exercises.count >= 336, "\(c.index.exercises.count)")
    var empty: [String] = []; for l in c.index.lessons { guard let x = c.lesson(l.id) else { empty.append(l.id); continue }; if [x.first, x.build, x.reason, x.code, x.retrieve.q, x.predict.a, x.mistake.repair, x.card.back].contains(where: { $0.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty }) || x.checks.count < 2 || x.lines.isEmpty { empty.append(l.id) } }; await g.check("no lesson has an empty part", empty.isEmpty, "\(empty)")
    var bad: [String] = [], tri = 0; for e in c.index.exercises { guard let k = try? c.sealed(exercise: e.id, for: .judging) else { bad.append(e.id); continue }; if e.slot != "contrast", k.solution.isEmpty || k.oracle.isEmpty || k.hints.count < 4 || k.proof.isEmpty { bad.append(e.id) }; if k.cpp != nil, k.rust != nil { tri += 1 } }; await g.check("every exercise has a reference, an oracle, hints and a proof", bad.isEmpty, "\(bad)"); await g.check("some references exist in three languages", tri >= 28, "\(tri)")
}

func a20() async {
    let g = Group(id: "A20"); guard let c = await store(g), let p = try? Profile(name: "Seen", root: scratch("seen")) else { return }; let e = c.index.exercises.first { $0.id.hasPrefix("B02") && $0.slot == "reserve" }!
    try? p.expose("renamed-copy", family: e.family, kind: "solution"); await g.check("a renamed copy of a shown solution is not unseen", p.answerSeen(item: e.id, family: e.family) && p.familiesSeen().contains(e.family))
    var a = att(e.id, 0, fam: e.family); a.exposed = p.answerSeen(item: e.id, family: e.family); await g.check("a pass after seeing it is not independent", !a.independent)
    for x in c.index.exercises where x.id.hasPrefix("B02") { try? p.expose(x.id, family: x.family, kind: "opened") }; let left = c.index.exercises.filter { $0.id.hasPrefix("B02") && !p.familiesSeen().contains($0.family) }.count
    let r = BandProgress.evaluate(sets: [], proofs: 0, delayed: [], needsProof: false, eligibleUnseen: left); await g.check("with nothing unseen left there is not enough evidence", left == 0 && r.state == .insufficientItems, "\(r.state) \(r.reasons)")
}

private func judge(_ code: String, _ e: Exercise, _ k: SealedExercise) async -> Bool { await TestLab.run(TestLab.cases(for: e, sealed: k), language: "python", source: code, document: "a27", checker: k.checker, tolerance: e.float_tol).allPassed }
func a27() async {
    let g = Group(id: "A27"), f = project.appending(path: "Content/checks/teams_oracle.py"); guard let c = await store(g), FileManager.default.fileExists(atPath: f.path) else { return await g.check("the comparison program exists", false) }
    // Run from its own place, so it always reads the programs that are shipped.
    let r = await python("import runpy, sys\nsys.argv = [sys.argv[1]]\nrunpy.run_path(sys.argv[0], run_name='__main__')\n", args: [f.path], wall: 170)
    await g.check("at least 1,000 legal histories agree with direct simulation", r.exitCode == 0 && r.out.contains("differences: 0") && (Int(r.out.firstMatch(of: /histories compared: (\d+)/)?.1 ?? "") ?? 0) >= 1000, String((r.out + r.err).suffix(500)))
    await g.check("two active conflicts at once are part of the histories", r.out.contains("two_conflicts"))
    // The bug that forgets one of two active conflicts must not survive the shipped tests.
    if let e = c.exercise("B10-E02"), let k = try? c.sealed(exercise: "B10-E02", for: .judging), let w = k.wrong.first(where: { $0.code.count > 0 && $0.label.contains("second one is still up") }) {
        let bad = await judge(w.code, e, k), good = await judge(k.solution, e, k); await g.equal("the correct program passes", good, true); await g.equal("the lost-conflict bug is caught", bad, false)
    } else { await g.check("the lost-conflict bug is on file", false) }
}

func a28() async {
    let g = Group(id: "A28"); guard let c = await store(g) else { return }; let e = c.index.exercises.first { $0.id.hasPrefix("B05") && $0.slot == "guided" }!
    await g.check("found by title in practice", c.search(e.title).contains { $0.id == e.id }); c.setRestricted(true)
    let word = e.title.components(separatedBy: " ").max { $0.count < $1.count } ?? e.title; await g.check("a title finds nothing during a round", c.search(e.title).isEmpty && c.search(word).allSatisfy { !$0.title.contains(word) }); await g.check("searching by number does not show the title", c.search(e.id).allSatisfy { $0.title != e.title && !$0.detail.contains(e.skill) }); await g.check("lessons and projects cannot be found", c.search("a").allSatisfy { $0.kind == "Exercise" })
    for r in [ContentStore.Reason.hint, .reveal] { do { _ = try c.sealed(exercise: e.id, for: r); await g.check("\(r) is refused", false) } catch { await g.check("\(r) is refused", true) } }; await g.check("judging still works", (try? c.sealed(exercise: e.id, for: .judging)) != nil); c.setRestricted(false); await g.check("everything returns afterwards", (try? c.sealed(exercise: e.id, for: .hint)) != nil)
}

func a34() async {
    let g = Group(id: "A34"); guard let c = await store(g) else { return }; let ids = c.index.lessons.map(\.id) + c.index.exercises.map(\.id) + c.index.labs.map(\.id) + c.index.projects.map(\.id); await g.equal("every id is unique", Set(ids).count, ids.count)
    let labs = c.index.labs; for s in Band.strands { let l = c.index.lessons.filter { $0.id.hasPrefix(s.id) }, x = labs.filter { $0.id.hasPrefix(s.id) }; await g.check("\(s.id) has 4 lessons and 6 labs, one of each kind", l.count >= 4 && Set(x.map(\.slot)).isSuperset(of: ["reading", "implement", "repair", "testdesign", "unassisted", "transfer"]), "\(l.count), \(x.map(\.slot))") }
    await g.check("at least 48 engineering lessons and 72 labs", c.index.lessons.count { $0.id.hasPrefix("E") } >= 48 && labs.count >= 72, "\(labs.count)"); let f = c.index.exercises.map(\.family) + labs.map(\.family); await g.equal("no task is a disguised copy of another", Set(f).count, f.count)
    var leak: [String] = [], place: [String] = []; let marks = ["TODO:", "TBD", "FIXME", "lorem ipsum", "PLACEHOLDER", "coming soon"]   // a sample note that says "TODO call the plumber" is data
    /// Every field name outside a glossary, whose words are chosen by the author.
    func keys(_ x: Any) -> [String] { if let d = x as? [String: Any] { return d.flatMap { [$0.key] + ($0.key == "glossary" ? [] : keys($0.value)) } }; return (x as? [Any])?.flatMap(keys) ?? [] }
    for f in (try? FileManager.default.contentsOfDirectory(at: contentRoot, includingPropertiesForKeys: nil)) ?? [] where f.pathExtension == "json" { let t = (try? String(contentsOf: f, encoding: .utf8)) ?? ""; if f.lastPathComponent != "extras.json", let o = try? JSONSerialization.jsonObject(with: Data(t.utf8)) { for k in Set(keys(o)).intersection(["oracle", "heldout", "gen_src", "proof", "wrong"]) { leak.append("\(f.lastPathComponent) \(k)") } }; for m in marks where t.contains(m) { place.append("\(f.lastPathComponent) \(m)") } }
    await g.check("no answers in the open files", leak.isEmpty, "\(leak)"); await g.check("no placeholder text", place.isEmpty, "\(place)")
    var shown: [String] = []; for e in c.index.exercises { if let x = c.exercise(e.id), let k = try? c.sealed(exercise: e.id, for: .judging), k.solution.count > 60, (x.statement + (x.starter ?? "")).contains(k.solution.trimmingCharacters(in: .whitespacesAndNewlines)) { shown.append(e.id) } }; await g.check("no statement contains its solution", shown.isEmpty, "\(shown)")
}

func a39() async {
    let g = Group(id: "A39"); guard let c = await store(g) else { return }; let x = Extras.load(contentRoot).0
    await g.check("reviews include sound and harmful patches", x.patches.count >= 12 && x.patches.contains(where: \.good) && x.patches.contains { !$0.good }, "\(x.patches.count)")
    for p in x.patches { let r = await python(p.check, files: ["module.py": p.after]), ok = r.exitCode == 0 && !r.out.contains("FAIL"); await g.check("“\(p.title)” is judged by evidence", ok == p.good, String(r.out.suffix(200))) }
    // A right but unfamiliar implementation passes, an elegant wrong one does not.
    guard let lab = c.index.labs.first(where: { $0.slot == "repair" && $0.id.hasPrefix("E02") }).flatMap({ c.lab($0.id) }), let k = try? c.sealed(lab: lab.id, for: .judging), let held = k.heldout else { return await g.check("a repair lab", false) }
    for (n, f, want) in [("the reference", k.solution, true)] + k.wrong.map({ ("“\($0.label.prefix(60))”", $0.files, false) }) { if let b = try? await LabBench(id: lab.id, files: lab.files.merging(f) { $1 }, root: Paths.runs) { let v = await b.check(held, timeout: lab.timeout); await g.equal("\(lab.id), \(n)", v.ok, want); try? FileManager.default.removeItem(at: b.folder) } else { await g.check("\(lab.id) opens", false) } }
}

func a41() async {
    let g = Group(id: "A41"), d = scratch("schema"), u = d.appending(path: "s.sqlite"); guard let v = try? Database(url: u, migrateTo: 2) else { return await g.check("fixture", false) }
    for i in 0..<50 { _ = try? v.run("INSERT INTO notes(id,title,body,created,updated) VALUES(?,?,?,1,1)", [.text("n\(i)"), .text("Note \(i)"), .text("Body")]) }; let before = (try? v.query("SELECT COUNT(*) n FROM notes"))?.first?["n"]?.int; await g.equal("a populated older schema", before, 50)
    do { try v.transaction { try v.run("ALTER TABLE notes ADD COLUMN half TEXT"); try v.run("UPDATE notes SET half='x'"); try v.run("INSERT INTO no_such_table VALUES(1)") }; await g.check("the broken migration fails", false) } catch { await g.check("the broken migration fails", true) }
    await g.check("and leaves nothing behind", (try? v.query("SELECT half FROM notes")) == nil && (try? v.query("SELECT COUNT(*) n FROM notes"))?.first?["n"]?.int == 50); await g.equal("old readers still work", (try? v.query("SELECT title FROM notes WHERE id='n7'"))?.first?["title"]?.string, "Note 7")
    if let n = try? Database(url: u) { await g.check("the real migration then succeeds", n.version == Database.schemaVersion && n.integrity() == "ok" && (try? n.query("SELECT COUNT(*) n FROM notes"))?.first?["n"]?.int == 50) } else { await g.check("migrates", false) }
    let copies = ((try? FileManager.default.contentsOfDirectory(atPath: d.path)) ?? []).filter { $0 != "s.sqlite" && !$0.hasSuffix("-wal") && !$0.hasSuffix("-shm") }; await g.check("a copy was kept from before", !copies.isEmpty, "\(copies)")
    guard let c = await store(g) else { return }; for s in ["E05", "E10"] { guard let l = c.index.labs.first(where: { $0.id.hasPrefix(s) && $0.slot == "implement" }).flatMap({ c.lab($0.id) }), let k = try? c.sealed(lab: l.id, for: .judging), let b = try? await LabBench(id: l.id, files: l.files.merging(k.solution) { $1 }, root: Paths.runs) else { await g.check("\(s) lab opens", false); continue }; let r = await b.check(k.heldout ?? l.visible ?? "", timeout: l.timeout); await g.check("\(l.id) held-out checks", r.ok, "\(r)".prefix(300).description); try? FileManager.default.removeItem(at: b.folder) }
}

func a44() async {
    let g = Group(id: "A44"), x = Extras.load(contentRoot).0.incidents; await g.check("at least five incidents", x.count >= 5, "\(x.count)")
    for i in x { let safe = i.moves.first { $0.stage == "mitigate" && $0.good && $0.reversible }; await g.check("“\(i.title)” has noise, a safe way to stop the harm and a tempting wrong one", i.clues.contains(where: \.noise) && safe != nil && i.moves.contains { !$0.good }); let r = await python(i.test); await g.check("“\(i.title)”: its test catches the original fault", r.exitCode == 0 && r.out.contains("caught"), String((r.out + r.err).suffix(200))); await g.check("“\(i.title)” has a follow-up and one good write-up", i.followup.count > 40 && i.model_summary.count > 200) }
}

func a45() async {
    let g = Group(id: "A45"); guard let c = await store(g) else { return }; let p = c.projects(), caps = p.filter { $0.id.hasPrefix("C") }; await g.check("six projects and four capstones", p.count >= 10 && caps.count == 4, "\(p.map(\.id))")
    for x in caps { await g.check("\(x.id) has a later change request with its own check", x.maintenance.map { $0.brief.count > 80 && $0.check.count > 80 } ?? false); if let m = x.maintenance, let b = try? await LabBench(id: x.id, files: x.files, root: Paths.runs) { let r = await b.check(m.check, timeout: x.timeout); await g.check("\(x.id): the untouched starter does not already satisfy it", !r.ok); try? FileManager.default.removeItem(at: b.folder) } }
}

func a47() async {
    let g = Group(id: "A47"), x = Extras.load(contentRoot).0.bridges; await g.check("ten bridges", x.count >= 10, "\(x.count)")
    for b in x where !b.check.isEmpty { let bad = await python(b.check, files: ["module.py": b.broken]), ok = await python(b.check, files: ["module.py": b.repaired]); await g.check("“\(b.idea)”: contest-right code fails in the product, the repair passes", (bad.exitCode != 0 || bad.out.contains("FAIL")) && ok.exitCode == 0 && !ok.out.contains("FAIL"), String((bad.out + ok.out).suffix(200))) }; await g.check("each names what the model leaves out and the way back", x.allSatisfy { $0.left_out.count > 40 && $0.reverse.count > 40 })
}

func a49() async {
    let g = Group(id: "A49"), x = Extras.load(contentRoot).0; await g.check("eight interviews with working branches", x.interviews.count >= 8, "\(x.interviews.count)")
    for t in x.interviews { let n = Dictionary(uniqueKeysWithValues: t.nodes.map { ($0.id, $0) }); var ends = 0, lost = 0; func walk(_ i: String, _ d: Int) { if i == "end" { ends += 1; return }; guard d < 30, let k = n[i] else { lost += 1; return }; for o in k.options.prefix(3) { if ends + lost < 400 { walk(o.next, d + 1) } } }; walk(t.start, 0); await g.check("“\(t.title)” can always be finished", ends > 1 && lost == 0, "\(ends) \(lost)") }
    let wrong = x.patches.filter { !$0.good }; await g.check("plausible false claims are among the patches", wrong.count >= 6 && wrong.allSatisfy { $0.claim.count > 30 }); await g.check("no text promises a hiring result", !x.interviews.contains { t in t.nodes.contains { n in n.options.contains { $0.note.lowercased().contains("you would be hired") } } })
}

func a51() async {
    let g = Group(id: "A51"), root = scratch("upgrade"), dir = root.appending(path: "Learner"); try? FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true)
    guard let v = try? Database(url: dir.appending(path: "learner.sqlite"), migrateTo: 2) else { return await g.check("old profile", false) }; let e = JSONEncoder(); e.dateEncodingStrategy = .secondsSince1970
    for i in 0..<3 { var a = att("OLD-\(i)", Double(i * 8), slot: i == 2 ? "transfer" : "guided"); a.id = "old\(i)"; if let d = try? e.encode(a) { _ = try? v.run("INSERT INTO events VALUES(?,?,?,?,?)", [.text(a.id), .real(a.at.timeIntervalSince1970), .text("attempt"), .text(a.item), .text(String(decoding: d, as: UTF8.self))]) } }
    _ = try? v.run("INSERT INTO notes(id,title,body,created,updated) VALUES('a','Loops','See [[Maps]]',1,1)"); _ = try? v.run("INSERT INTO notes(id,title,body,created,updated) VALUES('b','Maps','x',1,1)"); _ = try? v.run("INSERT INTO documents(id,title,language,body,updated) VALUES('d','half.py','python','print(',1)")
    guard let p = try? Profile(name: "Learner", root: root) else { return await g.check("the old profile opens", false) }
    await g.equal("schema brought forward", p.db.version, Database.schemaVersion); await g.equal("attempts on old content are kept", p.attempts().map(\.item), ["OLD-0", "OLD-1", "OLD-2"]); await g.check("earlier mastery is still there", p.skillStates().values.first.map { $0.firstIndependent != nil } ?? false); await g.equal("links still work", p.backlinks(to: p.notes().first { $0.title == "Maps" }!).map(\.title), ["Loops"]); await g.equal("the open draft is there", p.documents().first?.body, "print(")
    if let u = try? { let u = root.appending(path: "x.codemastery"); _ = try Backup.export(p, to: u); return u }(), let q = try? Backup.restore(u, as: "Second Mac", root: root) { await g.equal("export and restore keep the history", q.attempts().map(\.id), p.attempts().map(\.id)) } else { await g.check("export and restore", false) }
}
