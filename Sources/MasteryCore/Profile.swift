import Foundation

public struct Doc: Sendable, Identifiable, Hashable {
    public var id = UUID().uuidString
    public var title: String, language: String, path: String?
    public var body: String, stdin = "", revision = 0, savedDigest = ""
    public var selection = 0, selectionLength = 0, open = true, position = 0, trusted = true, live = true
    public var item: String?, lastResult: String?, updated = Date()
    public init(title: String, language: String, path: String? = nil, body: String, stdin: String = "", item: String? = nil, trusted: Bool = true, live: Bool = true) {
        self.title = title; self.language = language; self.path = path; self.body = body; self.stdin = stdin; self.item = item; self.trusted = trusted; self.live = live
        savedDigest = path == nil ? "" : digest(body)
    }
    public var dirty: Bool { path != nil && savedDigest != digest(body) }
}
public struct Note: Sendable, Identifiable, Hashable, Codable {
    public var id = UUID().uuidString, title: String, body: String, folder = "", tags: [String] = [], pinned = false, deleted = false, created = Date(), updated = Date()
    public init(title: String, body: String, folder: String = "", tags: [String] = []) { self.title = title; self.body = body; self.folder = folder; self.tags = tags }
    /// Links are `[[Title]]` or `[[id|label]]`; ids survive renames.
    public var links: [String] { body.matches(of: /\[\[([^\]|]+)(?:\|[^\]]*)?\]\]/).map { String($0.1) } }
}
public struct MistakeRecord: Codable, Sendable, Identifiable, Hashable {
    public var id = UUID().uuidString, title: String, category: String, item: String?, language: String
    public var reproducer: String, input: String, expected: String, actual: String
    public var belief: String, cause: String, fix: String, rule: String, confidence: Int?, retest: Date?, created: Date, resolved = false, misconception: String?
    public static let categories = ["boundary", "state", "overflow", "ownership", "complexity", "invalid assumption", "input parsing", "other"]
    public init(title: String, category: String, item: String? = nil, language: String, reproducer: String = "", input: String = "", expected: String = "", actual: String = "", belief: String = "", cause: String = "", fix: String = "", rule: String = "", confidence: Int? = nil, retest: Date? = nil, created: Date, misconception: String? = nil) {
        self.title = title; self.category = category; self.item = item; self.language = language; self.reproducer = reproducer; self.input = input; self.expected = expected; self.actual = actual
        self.belief = belief; self.cause = cause; self.fix = fix; self.rule = rule; self.confidence = confidence; self.retest = retest; self.created = created; self.misconception = misconception
    }
}

/// One learner's private record. Raw events are append-only; every status is recomputed from them.
public final class Profile: @unchecked Sendable {
    public let name: String
    public let folder: URL
    public let db: Database
    public let clock: WallClock
    private let enc = JSONEncoder(), dec = JSONDecoder()

    public init(name: String, root: URL? = nil, clock: WallClock = SystemClock()) throws {
        self.name = name; self.clock = clock
        let safe = name.replacingOccurrences(of: "[^A-Za-z0-9 _-]", with: "_", options: .regularExpression)
        folder = Paths.ensure((root ?? Paths.support.appending(path: "Profiles")).appending(path: safe))
        db = try Database(url: folder.appending(path: "learner.sqlite"))
    }
    public static func names() -> [String] { ((try? FileManager.default.contentsOfDirectory(atPath: Paths.support.appending(path: "Profiles").path)) ?? []).filter { !$0.hasPrefix(".") }.sorted() }

    // MARK: Events
    public func record<T: Encodable>(_ kind: String, subject: String, _ payload: T, id: String = UUID().uuidString, at: Date? = nil) throws {
        try db.run("INSERT OR IGNORE INTO events VALUES(?,?,?,?,?)", [.text(id), .real((at ?? clock.now()).timeIntervalSince1970), .text(kind), .text(subject), .text(String(decoding: try enc.encode(payload), as: UTF8.self))])
    }
    public func events<T: Decodable>(_ kind: String, as: T.Type, subject: String? = nil) -> [T] {
        let rows = (try? subject == nil ? db.query("SELECT payload FROM events WHERE kind=? ORDER BY ts, rowid", [.text(kind)]) : db.query("SELECT payload FROM events WHERE kind=? AND subject=? ORDER BY ts, rowid", [.text(kind), .text(subject!)])) ?? []
        return rows.compactMap { $0["payload"]?.string }.compactMap { try? dec.decode(T.self, from: Data($0.utf8)) }
    }
    /// Removes one kind of record. Callers keep a verified copy first.
    public func clear(_ what: String) throws {
        try db.transaction {
            switch what {
            case "notes": try db.run("DELETE FROM note_revisions"); try db.run("DELETE FROM notes")
            case "programs": try db.run("DELETE FROM doc_revisions"); try db.run("DELETE FROM documents")
            case "progress": try db.run("DELETE FROM events"); try db.run("DELETE FROM kv WHERE key NOT IN ('settings','keys','welcomed','tools','adapters','trusted','bookmarks','route','startBand')")
            default: throw DBError(description: "Unknown kind of record.")
            }
        }
    }
    public func count(_ kind: String) -> Int { (try? db.query("SELECT COUNT(*) n FROM events WHERE kind=?", [.text(kind)]).first?["n"]?.int) ?? 0 }

    public func save(_ a: Attempt) throws { try record("attempt", subject: a.item, a, id: a.id, at: a.at) }
    /// Raw attempts with the learner's own corrections applied on top. The original rows never change.
    public func attempts() -> [Attempt] {
        let fixes = Dictionary(events("correction", as: Correction.self).map { ($0.attempt, $0) }, uniquingKeysWith: { _, b in b })
        return events("attempt", as: Attempt.self).map { a in
            guard let f = fixes[a.id] else { return a }
            var a = a
            if let h = f.outsideHelp { a.outsideHelp = h }
            if let o = f.outcome { a.outcome = o }
            if let s = f.score { a.score = s }
            if let m = f.activeSeconds { a.activeSeconds = m }
            return a
        }
    }
    public struct Correction: Codable, Sendable { public var attempt: String, outsideHelp: Bool?, outcome: AttemptOutcome?, score: Double?, activeSeconds: Double?, reason: String
        public init(attempt: String, outsideHelp: Bool? = nil, outcome: AttemptOutcome? = nil, score: Double? = nil, activeSeconds: Double? = nil, reason: String) { self.attempt = attempt; self.outsideHelp = outsideHelp; self.outcome = outcome; self.score = score; self.activeSeconds = activeSeconds; self.reason = reason } }
    public func correct(_ c: Correction) throws { try record("correction", subject: c.attempt, c) }

    /// Families and items whose answers or statements were seen. Exposure is permanent within a history.
    public struct Exposure: Codable, Sendable { public var item: String, family: String, kind: String, at: Date
        public init(item: String, family: String, kind: String, at: Date) { self.item = item; self.family = family; self.kind = kind; self.at = at } }
    public func expose(_ item: String, family: String, kind: String) throws { try record("exposure", subject: item, Exposure(item: item, family: family, kind: kind, at: clock.now())) }
    public func exposures() -> [Exposure] { events("exposure", as: Exposure.self) }
    public func answerSeen(item: String, family: String) -> Bool { exposures().contains { $0.kind == "solution" && ($0.item == item || $0.family == family) } }
    public func familiesSeen() -> Set<String> { Set(exposures().map(\.family)).union(attempts().map(\.family)) }

    public func skillStates(settings: SchedulerSettings = .init()) -> [String: SkillState] {
        var m = Scheduler.replay(attempts(), settings: settings)
        for d in events("defer", as: Deferral.self) where m[d.skill]?.due.map({ $0 < d.until }) == true && (m[d.skill]?.lastIndependent ?? .distantPast) < d.at { m[d.skill]!.due = d.until }
        for r in events("resetSkill", as: Deferral.self) { m[r.skill] = Scheduler.replay(attempts().filter { $0.skill == r.skill && $0.at > r.at }, settings: settings)[r.skill] }
        return m
    }
    public struct Deferral: Codable, Sendable { public var skill: String, until: Date, at: Date, reason: String; public init(skill: String, until: Date, at: Date, reason: String) { self.skill = skill; self.until = until; self.at = at; self.reason = reason } }

    // MARK: Preferences
    public func set<T: Encodable>(_ key: String, _ v: T) { if let d = try? enc.encode([v]) { _ = try? db.run("INSERT INTO kv VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", [.text(key), .text(String(decoding: d, as: UTF8.self))]) } }
    public func get<T: Decodable>(_ key: String, _ d: T) -> T { (try? db.query("SELECT value FROM kv WHERE key=?", [.text(key)]).first?["value"]?.string).flatMap { try? dec.decode([T].self, from: Data($0.utf8)).first } ?? d }

    // MARK: Documents
    public func save(_ d: Doc) throws {
        try db.run("""
        INSERT INTO documents(id,title,language,path,body,stdin,revision,saved_digest,selection,selection_length,is_open,position,updated,trusted,item,live,last_result) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        ON CONFLICT(id) DO UPDATE SET title=excluded.title,language=excluded.language,path=excluded.path,body=excluded.body,stdin=excluded.stdin,revision=excluded.revision,saved_digest=excluded.saved_digest,selection=excluded.selection,
        selection_length=excluded.selection_length,is_open=excluded.is_open,position=excluded.position,updated=excluded.updated,trusted=excluded.trusted,item=excluded.item,live=excluded.live,last_result=excluded.last_result
        """, [.text(d.id), .text(d.title), .text(d.language), d.path.map(SQLValue.text) ?? .null, .text(d.body), .text(d.stdin), .int(d.revision), .text(d.savedDigest), .int(d.selection), .int(d.selectionLength), .int(d.open ? 1 : 0), .int(d.position),
              .real(clock.now().timeIntervalSince1970), .int(d.trusted ? 1 : 0), d.item.map(SQLValue.text) ?? .null, .int(d.live ? 1 : 0), d.lastResult.map(SQLValue.text) ?? .null])
    }
    public func documents(openOnly: Bool = false) -> [Doc] {
        ((try? db.query("SELECT * FROM documents \(openOnly ? "WHERE is_open=1" : "") ORDER BY position, updated")) ?? []).map { r in
            var d = Doc(title: r["title"]?.string ?? "", language: r["language"]?.string ?? "text", path: r["path"]?.string, body: r["body"]?.string ?? "", stdin: r["stdin"]?.string ?? "", item: r["item"]?.string, trusted: r["trusted"]?.int == 1, live: r["live"]?.int == 1)
            d.id = r["id"]?.string ?? d.id; d.revision = r["revision"]?.int ?? 0; d.savedDigest = r["saved_digest"]?.string ?? ""; d.selection = r["selection"]?.int ?? 0; d.selectionLength = r["selection_length"]?.int ?? 0
            d.open = r["is_open"]?.int == 1; d.position = r["position"]?.int ?? 0; d.lastResult = r["last_result"]?.string; d.updated = Date(timeIntervalSince1970: r["updated"]?.double ?? 0)
            return d
        }
    }
    public func delete(document id: String) throws { try db.run("DELETE FROM documents WHERE id=?", [.text(id)]) }
    public func snapshot(_ d: Doc, label: String = "") throws {
        let last = try db.query("SELECT body FROM doc_revisions WHERE document_id=? ORDER BY id DESC LIMIT 1", [.text(d.id)]).first?["body"]?.string
        guard last != d.body || !label.isEmpty else { return }
        try db.run("INSERT INTO doc_revisions(document_id,ts,label,body) VALUES(?,?,?,?)", [.text(d.id), .real(clock.now().timeIntervalSince1970), .text(label), .text(d.body)])
        try db.run("DELETE FROM doc_revisions WHERE document_id=? AND label='' AND id NOT IN (SELECT id FROM doc_revisions WHERE document_id=? ORDER BY id DESC LIMIT 60)", [.text(d.id), .text(d.id)])
    }
    public struct Revision: Sendable, Identifiable { public var id: Int, at: Date, label: String, body: String }
    public func revisions(document id: String) -> [Revision] { ((try? db.query("SELECT * FROM doc_revisions WHERE document_id=? ORDER BY id DESC", [.text(id)])) ?? []).map { Revision(id: $0["id"]!.int!, at: Date(timeIntervalSince1970: $0["ts"]!.double!), label: $0["label"]!.string!, body: $0["body"]!.string!) } }

    // MARK: Notes
    public func save(_ n: Note) throws {
        try db.transaction {
            if let old = try db.query("SELECT body FROM notes WHERE id=?", [.text(n.id)]).first?["body"]?.string, old != n.body {
                try db.run("INSERT INTO note_revisions(note_id,ts,body) VALUES(?,?,?)", [.text(n.id), .real(clock.now().timeIntervalSince1970), .text(old)])
                try db.run("DELETE FROM note_revisions WHERE note_id=? AND id NOT IN (SELECT id FROM note_revisions WHERE note_id=? ORDER BY id DESC LIMIT 40)", [.text(n.id), .text(n.id)])
            }
            try db.run("INSERT INTO notes(id,title,body,folder,tags,created,updated,pinned,deleted) VALUES(?,?,?,?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET title=excluded.title,body=excluded.body,folder=excluded.folder,tags=excluded.tags,updated=excluded.updated,pinned=excluded.pinned,deleted=excluded.deleted",
                       [.text(n.id), .text(n.title), .text(n.body), .text(n.folder), .text(n.tags.joined(separator: ",")), .real(n.created.timeIntervalSince1970), .real(clock.now().timeIntervalSince1970), .int(n.pinned ? 1 : 0), .int(n.deleted ? 1 : 0)])
        }
    }
    public func notes(includeDeleted: Bool = false) -> [Note] {
        ((try? db.query("SELECT * FROM notes \(includeDeleted ? "" : "WHERE deleted=0") ORDER BY pinned DESC, updated DESC")) ?? []).map { r in
            var n = Note(title: r["title"]?.string ?? "", body: r["body"]?.string ?? "", folder: r["folder"]?.string ?? "", tags: (r["tags"]?.string ?? "").split(separator: ",").map(String.init))
            n.id = r["id"]?.string ?? n.id; n.pinned = r["pinned"]?.int == 1; n.deleted = r["deleted"]?.int == 1
            n.created = Date(timeIntervalSince1970: r["created"]?.double ?? 0); n.updated = Date(timeIntervalSince1970: r["updated"]?.double ?? 0); return n
        }
    }
    public func backlinks(to n: Note) -> [Note] { notes().filter { $0.id != n.id && ($0.links.contains(n.title) || $0.links.contains(n.id)) } }
    public func brokenLinks() -> [(Note, String)] { let all = notes(), k = Set(all.map(\.title)).union(all.map(\.id)); return all.flatMap { n in n.links.filter { !k.contains($0) }.map { (n, $0) } } }
    /// Renaming updates every `[[Old title]]` link in one transaction-safe pass.
    public func rename(_ n: Note, to title: String) throws {
        for var m in backlinks(to: n) { m.body = m.body.replacingOccurrences(of: "[[\(n.title)]]", with: "[[\(title)]]").replacingOccurrences(of: "[[\(n.title)|", with: "[[\(title)|"); try save(m) }
        var x = n; x.title = title; try save(x)
    }

    // MARK: Mistakes and cases
    public func save(_ m: MistakeRecord) throws { try record("mistake", subject: m.id, m) }
    public func mistakes() -> [MistakeRecord] {
        var latest: [String: MistakeRecord] = [:], order: [String] = []
        for m in events("mistake", as: MistakeRecord.self) { if latest[m.id] == nil { order.append(m.id) }; latest[m.id] = m }
        return order.reversed().compactMap { latest[$0] }
    }
    public func save(cases: [TestCase], owner: String) throws {
        try db.transaction {
            try db.run("DELETE FROM cases WHERE owner=?", [.text(owner)])
            for (i, c) in cases.enumerated() { try db.run("INSERT INTO cases VALUES(?,?,?,?,?,?,?,?,?)", [.text(c.id), .text(owner), .int(i), .text(c.name), .text(c.input), .text(c.expected), .text(c.comparison.rawValue), .int(c.enabled ? 1 : 0), .int(c.pinned ? 1 : 0)]) }
        }
    }
    public func cases(owner: String) -> [TestCase] {
        ((try? db.query("SELECT * FROM cases WHERE owner=? ORDER BY position", [.text(owner)])) ?? []).map { TestCase(id: $0["id"]!.string!, name: $0["name"]!.string!, input: $0["input"]!.string!, expected: $0["expected"]!.string!, comparison: Comparison(rawValue: $0["comparison"]!.string!) ?? .lines, enabled: $0["enabled"]?.int == 1, pinned: $0["pinned"]?.int == 1) }
    }
    public func save(_ c: Contest) { set("contest.\(c.id)", c); var ids = get("contests", [String]()); if !ids.contains(c.id) { ids.append(c.id); set("contests", ids) } }
    public func contests() -> [Contest] { get("contests", [String]()).compactMap { get("contest.\($0)", Optional<Contest>.none) } }
}

// MARK: - Backup and restore

public struct BackupManifest: Codable, Sendable {
    public var format: Int
    public var schema: Int
    public var created: Date
    public var profile: String
    public var files: [String: String]
    public var counts: [String: Int]
}
public enum Backup {
    /// A folder package with a consistent database copy, readable notes and a checksum for every file.
    public static func export(_ p: Profile, to dst: URL) throws -> BackupManifest {
        let fm = FileManager.default, tmp = dst.deletingLastPathComponent().appending(path: ".\(dst.lastPathComponent).partial")
        try? fm.removeItem(at: tmp)
        try fm.createDirectory(at: tmp.appending(path: "notes"), withIntermediateDirectories: true)
        try p.db.backup(to: tmp.appending(path: "learner.sqlite"))
        for n in p.notes() { try "# \(n.title)\n\n\(n.body)\n".write(to: tmp.appending(path: "notes/\(n.id).md"), atomically: true, encoding: .utf8) }
        var files: [String: String] = [:]
        for f in ["learner.sqlite"] + p.notes().map({ "notes/\($0.id).md" }) { files[f] = try sha(tmp.appending(path: f)) }
        let m = BackupManifest(format: 1, schema: p.db.version, created: p.clock.now(), profile: p.name, files: files, counts: tableCounts(p.db))
        try JSONEncoder().encode(m).write(to: tmp.appending(path: "manifest.json"))
        _ = try verify(tmp)
        if fm.fileExists(atPath: dst.path) { throw DBError(description: "A backup already exists there. Nothing was overwritten.") }
        try fm.moveItem(at: tmp, to: dst)
        return m
    }
    static func tableCounts(_ d: Database) -> [String: Int] { Dictionary(uniqueKeysWithValues: ["events", "notes", "note_revisions", "documents", "doc_revisions", "cases", "kv"].map { ($0, (try? d.query("SELECT COUNT(*) n FROM \($0)").first?["n"]?.int) ?? 0) }) }
    static func sha(_ u: URL) throws -> String { digest(try Data(contentsOf: u).base64EncodedString()) }

    /// Checks names, links, sizes, checksums and schema before anything is copied.
    public static func verify(_ src: URL) throws -> BackupManifest {
        let m = try JSONDecoder().decode(BackupManifest.self, from: Data(contentsOf: src.appending(path: "manifest.json")))
        guard m.format == 1 else { throw DBError(description: "This backup uses format \(m.format), which this version cannot read.") }
        guard m.schema <= Database.schemaVersion else { throw DBError(description: "This backup comes from a newer version of the app.") }
        guard m.files["learner.sqlite"] != nil else { throw DBError(description: "The backup has no database.") }
        for (f, h) in m.files {
            guard !f.hasPrefix("/"), !f.split(separator: "/").contains(".."), f.wholeMatch(of: /learner\.sqlite|notes\/[A-Za-z0-9-]+\.md/) != nil else { throw DBError(description: "Unsafe file name in the backup: \(f)") }
            let u = src.appending(path: f)
            let v = try u.resourceValues(forKeys: [.isSymbolicLinkKey, .isRegularFileKey, .fileSizeKey])
            guard v.isSymbolicLink != true, v.isRegularFile == true, (v.fileSize ?? 0) < 2 << 30 else { throw DBError(description: "\(f) is not an ordinary file.") }
            guard try sha(u) == h else { throw DBError(description: "\(f) does not match its checksum.") }
        }
        return m
    }
    /// Restores into a new profile name. An existing profile is never replaced.
    public static func restore(_ src: URL, as name: String, root: URL? = nil, clock: WallClock = SystemClock()) throws -> Profile {
        let m = try verify(src)
        let folder = (root ?? Paths.support.appending(path: "Profiles")).appending(path: name)
        guard !FileManager.default.fileExists(atPath: folder.path) else { throw DBError(description: "A profile named \(name) already exists. Choose another name.") }
        Paths.ensure(folder)
        try FileManager.default.copyItem(at: src.appending(path: "learner.sqlite"), to: folder.appending(path: "learner.sqlite"))
        let p = try Profile(name: name, root: root, clock: clock)
        guard p.db.integrity() == "ok" else { throw DBError(description: "The restored database is damaged.") }
        guard m.schema < Database.schemaVersion || tableCounts(p.db) == m.counts else { throw DBError(description: "The restored record counts do not match the backup.") }
        return p
    }
}

// MARK: - Workspace files

public enum Workspace {
    public struct Conflict: Error, Sendable { public var disk: String }
    /// Atomic save that refuses to overwrite a file someone else changed.
    public static func save(_ d: inout Doc, to url: URL, force: Bool = false) throws {
        if !force, FileManager.default.fileExists(atPath: url.path) {
            let disk = try String(contentsOf: url, encoding: .utf8)
            if digest(disk) != d.savedDigest && disk != d.body { throw Conflict(disk: disk) }
        }
        let real = url.resolvingSymlinksInPath()
        let attrs = try? FileManager.default.attributesOfItem(atPath: real.path)
        try Data(d.body.utf8).write(to: real, options: .atomic)
        if let m = attrs?[.posixPermissions] { try? FileManager.default.setAttributes([.posixPermissions: m], ofItemAtPath: real.path) }
        d.path = url.path; d.savedDigest = digest(d.body); d.title = url.lastPathComponent
    }
    public struct ImportItem: Codable, Sendable { public var from: String, to: String, sha: String, status: String }
    static let allowed: Set<String> = ["py", "cpp", "cc", "c", "h", "hpp", "rs", "swift", "js", "ts", "go", "java", "kt", "rb", "sql", "html", "css", "md", "txt", "json", "csv", "toml", "yaml", "yml", "sh", "zsh"]
    static let skipped: Set<String> = ["node_modules", "target", "build", "dist", "__pycache__", "venv", "DerivedData", "Pods"]

    static func real(_ u: URL) -> String { guard let c = realpath(u.path, nil) else { return u.standardizedFileURL.path }; defer { free(c) }; return String(cString: c) }

    /// What an import would do. Dot-folders, tasks, executables, links that leave the folder and dependency trees are never copied.
    public static func preview(from src: URL, to dst: URL) -> [ImportItem] {
        // macOS reports one folder as both /var/… and /private/var/…, so paths are compared only in their real form.
        let fm = FileManager.default, base = real(src)
        var out: [ImportItem] = []
        guard let e = fm.enumerator(at: src, includingPropertiesForKeys: [.isSymbolicLinkKey, .isDirectoryKey, .fileSizeKey], options: .producesRelativePathURLs) else { return [] }
        while let u = e.nextObject() as? URL {
            let rel = u.relativePath, n = u.lastPathComponent
            let v = try? u.resourceValues(forKeys: [.isSymbolicLinkKey, .isDirectoryKey, .fileSizeKey])
            if v?.isDirectory == true { if n.hasPrefix(".") || skipped.contains(n) { e.skipDescendants(); out.append(.init(from: rel, to: "", sha: "", status: "skipped folder")) }; continue }
            if n.hasPrefix(".") { if n != ".DS_Store" { out.append(.init(from: rel, to: "", sha: "", status: "skipped hidden file")) }; continue }
            if v?.isSymbolicLink == true, !real(u).hasPrefix(base + "/") { out.append(.init(from: rel, to: "", sha: "", status: "skipped outside link")); continue }
            guard allowed.contains(u.pathExtension.lowercased()), (v?.fileSize ?? 0) < 5 << 20, let d = try? Data(contentsOf: u) else { out.append(.init(from: rel, to: "", sha: "", status: "skipped type or size")); continue }
            let h = digest(d.base64EncodedString()), t = dst.appending(path: rel)
            if let x = try? Data(contentsOf: t) {
                if digest(x.base64EncodedString()) == h { out.append(.init(from: rel, to: rel, sha: h, status: "already there")) }
                else { let k = "\((rel as NSString).deletingPathExtension) (imported).\(u.pathExtension)"; out.append(.init(from: rel, to: k, sha: h, status: "copy beside the existing file")) }
            } else { out.append(.init(from: rel, to: rel, sha: h, status: "copy")) }
        }
        return out.sorted { $0.from < $1.from }
    }
    public static func perform(_ items: [ImportItem], from src: URL, to dst: URL) throws -> URL {
        let fm = FileManager.default
        for i in items where i.status.hasPrefix("copy") {
            let t = dst.appending(path: i.to)
            guard t.standardizedFileURL.path.hasPrefix(dst.standardizedFileURL.path + "/") else { throw DBError(description: "Refused a path outside the workspace: \(i.to)") }
            try fm.createDirectory(at: t.deletingLastPathComponent(), withIntermediateDirectories: true)
            guard !fm.fileExists(atPath: t.path) else { continue }
            try fm.copyItem(at: src.appending(path: i.from).resolvingSymlinksInPath(), to: t)
            guard digest(try Data(contentsOf: t).base64EncodedString()) == i.sha else { throw DBError(description: "\(i.to) did not copy correctly.") }
        }
        let m = Paths.ensure(Paths.support.appending(path: "Imports")).appending(path: "import-\(Int(Date().timeIntervalSince1970))-\(UUID().uuidString.prefix(6)).json")
        let e = JSONEncoder(); e.outputFormatting = [.prettyPrinted, .sortedKeys]
        try e.encode(["source": [ImportItem(from: src.path, to: dst.path, sha: "", status: "root")], "items": items]).write(to: m)
        return m
    }
    /// Removes only files this import created and that are still unchanged.
    public static func undo(_ manifest: URL) throws -> (removed: Int, kept: Int) {
        let m = try JSONDecoder().decode([String: [ImportItem]].self, from: Data(contentsOf: manifest)), dst = URL(filePath: m["source"]![0].to)
        var r = 0, k = 0
        for i in m["items"] ?? [] where i.status.hasPrefix("copy") {
            let t = dst.appending(path: i.to)
            if let d = try? Data(contentsOf: t), digest(d.base64EncodedString()) == i.sha { try FileManager.default.removeItem(at: t); r += 1 } else { k += 1 }
        }
        return (r, k)
    }
}

// MARK: - Line diff

public enum Diff {
    public enum Kind: Sendable { case same, added, removed }
    public struct Line: Sendable, Identifiable { public var id: Int, kind: Kind, text: String, old: Int?, new: Int? }
    public static func lines(_ a: String, _ b: String) -> [Line] {
        let x = a.components(separatedBy: "\n"), y = b.components(separatedBy: "\n")
        let d = y.difference(from: x)
        var removed: Set<Int> = [], added: Set<Int> = []
        for c in d { switch c { case .remove(let o, _, _): removed.insert(o); case .insert(let o, _, _): added.insert(o) } }
        var out: [Line] = [], i = 0, j = 0
        while i < x.count || j < y.count {
            if i < x.count, removed.contains(i) { out.append(.init(id: out.count, kind: .removed, text: x[i], old: i + 1, new: nil)); i += 1 }
            else if j < y.count, added.contains(j) { out.append(.init(id: out.count, kind: .added, text: y[j], old: nil, new: j + 1)); j += 1 }
            else { out.append(.init(id: out.count, kind: .same, text: j < y.count ? y[j] : x[i], old: i + 1, new: j + 1)); i += 1; j += 1 }
        }
        return out
    }
}
