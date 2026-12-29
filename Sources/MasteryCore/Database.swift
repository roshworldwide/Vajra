import Foundation
import SQLite3

public struct DBError: Error, CustomStringConvertible, LocalizedError { public let description: String
    public init(description: String) { self.description = description }; public var errorDescription: String? { description } }
public enum SQLValue: Sendable { case text(String), real(Double), int(Int), null }
private let transient = unsafeBitCast(-1, to: sqlite3_destructor_type.self)

/// System SQLite behind one lock. WAL, foreign keys, ordered migrations with a verified backup first.
public final class Database: @unchecked Sendable {
    public static let schemaVersion = 3
    private var db: OpaquePointer?
    private let lock = NSRecursiveLock()
    public let url: URL
    public private(set) var migrationLog: [String] = []

    public init(url: URL, migrateTo target: Int = Database.schemaVersion) throws {
        self.url = url
        Paths.ensure(url.deletingLastPathComponent())
        guard sqlite3_open_v2(url.path, &db, SQLITE_OPEN_READWRITE | SQLITE_OPEN_CREATE | SQLITE_OPEN_FULLMUTEX, nil) == SQLITE_OK else { throw DBError(description: "Cannot open \(url.lastPathComponent)") }
        sqlite3_busy_timeout(db, 3000)
        try exec("PRAGMA journal_mode=WAL; PRAGMA foreign_keys=ON; PRAGMA synchronous=NORMAL;")
        try migrate(to: target)
    }
    deinit { sqlite3_close_v2(db) }

    public func exec(_ sql: String) throws {
        try lock.withLock {
            var e: UnsafeMutablePointer<CChar>?
            if sqlite3_exec(db, sql, nil, nil, &e) != SQLITE_OK { let m = e.map { String(cString: $0) } ?? "SQL error"; sqlite3_free(e); throw DBError(description: m) }
        }
    }
    @discardableResult public func run(_ sql: String, _ args: [SQLValue] = []) throws -> Int { _ = try query(sql, args); return Int(sqlite3_changes(db)) }
    public func query(_ sql: String, _ args: [SQLValue] = []) throws -> [[String: SQLValue]] {
        try lock.withLock {
            var st: OpaquePointer?
            guard sqlite3_prepare_v2(db, sql, -1, &st, nil) == SQLITE_OK else { throw DBError(description: String(cString: sqlite3_errmsg(db)) + " in " + sql.prefix(80)) }
            defer { sqlite3_finalize(st) }
            for (i, a) in args.enumerated() {
                let k = Int32(i + 1)
                switch a {
                case .text(let s): sqlite3_bind_text(st, k, s, -1, transient)
                case .real(let d): sqlite3_bind_double(st, k, d)
                case .int(let n): sqlite3_bind_int64(st, k, Int64(n))
                case .null: sqlite3_bind_null(st, k)
                }
            }
            var rows: [[String: SQLValue]] = []
            while true {
                let s = sqlite3_step(st)
                if s == SQLITE_DONE { return rows }
                guard s == SQLITE_ROW else { throw DBError(description: String(cString: sqlite3_errmsg(db))) }
                var r: [String: SQLValue] = [:]
                for c in 0..<sqlite3_column_count(st) {
                    let n = String(cString: sqlite3_column_name(st, c))
                    switch sqlite3_column_type(st, c) {
                    case SQLITE_INTEGER: r[n] = .int(Int(sqlite3_column_int64(st, c)))
                    case SQLITE_FLOAT: r[n] = .real(sqlite3_column_double(st, c))
                    case SQLITE_NULL: r[n] = .null
                    default: r[n] = .text(String(cString: sqlite3_column_text(st, c)))
                    }
                }
                rows.append(r)
            }
        }
    }
    public func transaction(_ body: () throws -> Void) throws {
        try lock.withLock {
            try exec("BEGIN IMMEDIATE")
            do { try body(); try exec("COMMIT") } catch { try? exec("ROLLBACK"); throw error }
        }
    }
    public var version: Int { (try? query("PRAGMA user_version").first?["user_version"]?.int) ?? 0 }
    public func integrity() -> String { (try? query("PRAGMA integrity_check").first?.values.first?.string) ?? "unreadable" }

    /// Consistent copy that includes changes still in the write-ahead log.
    public func backup(to dst: URL) throws {
        try lock.withLock {
            var out: OpaquePointer?
            guard sqlite3_open(dst.path, &out) == SQLITE_OK else { throw DBError(description: "Cannot create a backup file") }
            defer { sqlite3_close(out) }
            guard let b = sqlite3_backup_init(out, "main", db, "main") else { throw DBError(description: "Backup could not start") }
            let rc = sqlite3_backup_step(b, -1)
            sqlite3_backup_finish(b)
            guard rc == SQLITE_DONE else { throw DBError(description: "Backup did not finish (\(rc))") }
            sqlite3_exec(out, "PRAGMA journal_mode=DELETE", nil, nil, nil)
        }
    }

    static let migrations: [String] = [
        """
        CREATE TABLE events(id TEXT PRIMARY KEY, ts REAL NOT NULL, kind TEXT NOT NULL, subject TEXT NOT NULL, payload TEXT NOT NULL);
        CREATE INDEX events_kind ON events(kind, ts);
        CREATE TABLE notes(id TEXT PRIMARY KEY, title TEXT NOT NULL, body TEXT NOT NULL, folder TEXT NOT NULL DEFAULT '', tags TEXT NOT NULL DEFAULT '', created REAL NOT NULL, updated REAL NOT NULL);
        CREATE TABLE kv(key TEXT PRIMARY KEY, value TEXT NOT NULL);
        """,
        """
        ALTER TABLE notes ADD COLUMN pinned INTEGER NOT NULL DEFAULT 0;
        ALTER TABLE notes ADD COLUMN deleted INTEGER NOT NULL DEFAULT 0;
        CREATE TABLE note_revisions(id INTEGER PRIMARY KEY, note_id TEXT NOT NULL REFERENCES notes(id) ON DELETE CASCADE, ts REAL NOT NULL, body TEXT NOT NULL);
        CREATE TABLE documents(id TEXT PRIMARY KEY, title TEXT NOT NULL, language TEXT NOT NULL, path TEXT, body TEXT NOT NULL, stdin TEXT NOT NULL DEFAULT '', revision INTEGER NOT NULL DEFAULT 0,
          saved_digest TEXT NOT NULL DEFAULT '', selection INTEGER NOT NULL DEFAULT 0, selection_length INTEGER NOT NULL DEFAULT 0, is_open INTEGER NOT NULL DEFAULT 1, position INTEGER NOT NULL DEFAULT 0, updated REAL NOT NULL);
        CREATE TABLE doc_revisions(id INTEGER PRIMARY KEY, document_id TEXT NOT NULL REFERENCES documents(id) ON DELETE CASCADE, ts REAL NOT NULL, label TEXT NOT NULL DEFAULT '', body TEXT NOT NULL);
        """,
        """
        ALTER TABLE documents ADD COLUMN trusted INTEGER NOT NULL DEFAULT 1;
        ALTER TABLE documents ADD COLUMN item TEXT;
        ALTER TABLE documents ADD COLUMN live INTEGER NOT NULL DEFAULT 1;
        ALTER TABLE documents ADD COLUMN last_result TEXT;
        CREATE TABLE cases(id TEXT PRIMARY KEY, owner TEXT NOT NULL, position INTEGER NOT NULL, name TEXT NOT NULL, input TEXT NOT NULL, expected TEXT NOT NULL, comparison TEXT NOT NULL DEFAULT 'lines', enabled INTEGER NOT NULL DEFAULT 1, pinned INTEGER NOT NULL DEFAULT 0);
        CREATE INDEX cases_owner ON cases(owner, position);
        CREATE INDEX events_subject ON events(subject, ts);
        """,
    ]
    private func migrate(to target: Int) throws {
        let from = version
        guard from <= Self.schemaVersion else { throw DBError(description: "This profile was made by a newer version (schema \(from)). It was left untouched.") }
        guard from < target else { return }
        var saved: URL?
        if from > 0 {
            let b = url.deletingLastPathComponent().appending(path: "before-migration-v\(from)-\(Int(Date().timeIntervalSince1970)).sqlite")
            try backup(to: b); saved = b
            migrationLog.append("Backed up schema \(from) to \(b.lastPathComponent)")
        }
        do {
            try transaction {
                for v in from..<target { try exec(Self.migrations[v]); migrationLog.append("Applied migration \(v + 1)") }
                try exec("PRAGMA user_version=\(target)")
            }
            guard integrity() == "ok" else { throw DBError(description: "integrity check failed") }
        } catch { throw DBError(description: "Upgrade stopped and was rolled back: \(error). Your data is unchanged\(saved.map { " and a copy is in \($0.lastPathComponent)" } ?? "").") }
    }
}
public extension SQLValue {
    var string: String? { if case .text(let s) = self { s } else { nil } }
    var int: Int? { if case .int(let n) = self { n } else if case .real(let d) = self { Int(d) } else { nil } }
    var double: Double? { if case .real(let d) = self { d } else if case .int(let n) = self { Double(n) } else { nil } }
}
