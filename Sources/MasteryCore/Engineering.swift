import Foundation

// Arithmetic and simulations used by the design studio, incident room and rollout lab.

public struct Capacity: Sendable, Equatable {
    public var people = 20_000.0, perDay = 12.0, peakFactor = 15.0, bytesPerRequest = 2000.0, days = 30.0, replicas = 1.0
    public init() {}
    public var requestsPerDay: Double { people * perDay }
    public var meanPerSecond: Double { requestsPerDay / 86400 }
    public var peakPerSecond: Double { meanPerSecond * peakFactor }
    public var storedBytes: Double { requestsPerDay * bytesPerRequest * days * replicas }
    public var decimalGB: Double { storedBytes / 1e9 }
    public var binaryGiB: Double { storedBytes / 1_073_741_824 }
    public var peakMegabitsPerSecond: Double { peakPerSecond * bytesPerRequest * 8 / 1e6 }
}
public struct ErrorBudget: Sendable {
    public var objective: Double, total: Int, failures: Int
    public init(objective: Double, total: Int, failures: Int) { self.objective = objective; self.total = total; self.failures = failures }
    public var allowed: Int { Int(((1 - objective) * Double(total)).rounded()) }
    public var successRate: Double { total == 0 ? 0 : Double(total - failures) / Double(total) }
    public var remaining: Int { allowed - failures }
    public var met: Bool { failures <= allowed }
}
public enum Stats {
    public static func percentile(_ x: [Double], _ p: Double) -> Double? { guard !x.isEmpty else { return nil }; let s = x.sorted(); return s[min(s.count - 1, max(0, Int((p / 100 * Double(s.count)).rounded(.up)) - 1))] }
    public static func mean(_ x: [Double]) -> Double? { x.isEmpty ? nil : x.reduce(0, +) / Double(x.count) }
    public static func median(_ x: [Double]) -> Double? { guard !x.isEmpty else { return nil }; let s = x.sorted(), n = s.count; return n % 2 == 1 ? s[n / 2] : (s[n / 2 - 1] + s[n / 2]) / 2 }
    public static func spread(_ x: [Double]) -> Double? { guard let m = median(x) else { return nil }; return median(x.map { abs($0 - m) }) }
}
public enum Rollout {
    public enum Decision: String, Sendable { case proceed, halt, inconclusive }
    /// Two-proportion comparison with a minimum-events guard. Small samples never look like success.
    public static func compare(baselineOK: Int, baselineTotal: Int, candidateOK: Int, candidateTotal: Int, tolerance: Double = 0.002) -> (Decision, String) {
        guard baselineTotal >= 1000, candidateTotal >= 1000 else { return (.inconclusive, "Fewer than 1,000 requests on one side. Wait for more traffic before deciding.") }
        let p = 1 - Double(baselineOK) / Double(baselineTotal), q = 1 - Double(candidateOK) / Double(candidateTotal)
        let pool = Double(baselineTotal - baselineOK + candidateTotal - candidateOK) / Double(baselineTotal + candidateTotal)
        let se = (pool * (1 - pool) * (1 / Double(baselineTotal) + 1 / Double(candidateTotal))).squareRoot()
        let d = q - p
        if se > 0, d / se > 2.58 { return (.halt, "The new version fails more often, by \((d * 100).formatted(.number.precision(.fractionLength(2)))) points, beyond what chance explains.") }
        if d + 1.96 * se > tolerance { return (.inconclusive, "A harmful difference of \((tolerance * 100).formatted()) points is not ruled out yet.") }
        return (.proceed, "No harmful difference larger than \((tolerance * 100).formatted()) points is consistent with this sample.")
    }
}

public struct SplitMix: RandomNumberGenerator, Sendable {
    private var s: UInt64
    public init(_ seed: UInt64) { s = seed }
    public mutating func next() -> UInt64 { s &+= 0x9E3779B97F4A7C15; var z = s; z = (z ^ (z >> 30)) &* 0xBF58476D1CE4E5B9; z = (z ^ (z >> 27)) &* 0x94D049BB133111EB; return z ^ (z >> 31) }
}

/// A single-queue service in virtual time. Every number is simulated and labelled so in the interface.
public struct ServiceSim: Sendable {
    public struct Config: Sendable, Equatable {
        public var seed: UInt64 = 7, seconds = 60, arrivalsPerSecond = 40.0, workers = 4, serviceMs = 80.0, queueLimit = 200, timeoutMs = 1000.0
        public var retries = 0, outageStart = -1, outageEnd = -1, coldStartMs = 0.0
        public init() {}
    }
    public struct Tick: Sendable, Identifiable { public var id: Int; public var arrived = 0, ok = 0, rejected = 0, timedOut = 0, retried = 0, depth = 0; public var p50 = 0.0, p95 = 0.0 }
    public struct Output: Sendable { public var ticks: [Tick]; public var latencies: [Double]; public var ok: Int, failed: Int, attempts: Int }

    public static func run(_ c: Config) -> Output {
        var g = SplitMix(c.seed)
        struct Job { var born: Double, enqueued: Double, tries: Int }
        var arrivals: [(Double, Job)] = [], t = 0.0
        while t < Double(c.seconds) { t += -log(1 - Double.random(in: 0..<1, using: &g)) / max(0.01, c.arrivalsPerSecond); if t < Double(c.seconds) { arrivals.append((t, Job(born: t, enqueued: t, tries: 0))) } }
        var ticks = (0..<c.seconds).map { Tick(id: $0) }, lat: [[Double]] = Array(repeating: [], count: c.seconds), all: [Double] = []
        var free = Array(repeating: 0.0, count: max(1, c.workers)), warm = Array(repeating: c.coldStartMs <= 0, count: max(1, c.workers)), starts: [Double] = []
        var ok = 0, failed = 0, attempts = 0, i = 0
        func bin(_ x: Double) -> Int { min(c.seconds - 1, max(0, Int(x))) }
        while i < arrivals.count {
            var (now, job) = arrivals[i]; i += 1
            attempts += 1; ticks[bin(now)].arrived += 1
            starts.removeAll { $0 <= now }
            let down = c.outageStart >= 0 && now >= Double(c.outageStart) && now < Double(c.outageEnd)
            func retry(_ at: Double) {
                if job.tries < c.retries { job.tries += 1; let next = at + 0.05 * pow(2, Double(job.tries)); job.enqueued = next; ticks[bin(at)].retried += 1
                    let k = arrivals[i...].firstIndex { $0.0 > next } ?? arrivals.count; arrivals.insert((next, job), at: k) } else { failed += 1 }
            }
            if starts.count >= c.queueLimit { ticks[bin(now)].rejected += 1; retry(now); continue }
            let w = free.indices.min { free[$0] < free[$1] }!
            let start = max(now, free[w])
            var service = c.serviceMs / 1000 * (0.5 + Double.random(in: 0..<1, using: &g))
            if !warm[w] { service += c.coldStartMs / 1000; warm[w] = true }
            free[w] = start + (down ? 0.005 : service)
            starts.append(start)
            let end = free[w], waited = (end - now) * 1000
            ticks[bin(now)].depth = max(ticks[bin(now)].depth, starts.count { $0 > now })
            if down { retry(end) } else if waited > c.timeoutMs { ticks[bin(now)].timedOut += 1; retry(now + c.timeoutMs / 1000) }
            else { ok += 1; ticks[bin(end)].ok += 1; let l = (end - job.born) * 1000; lat[bin(end)].append(l); all.append(l) }
        }
        for k in ticks.indices { ticks[k].p50 = Stats.percentile(lat[k], 50) ?? 0; ticks[k].p95 = Stats.percentile(lat[k], 95) ?? 0 }
        return .init(ticks: ticks, latencies: all, ok: ok, failed: failed, attempts: attempts)
    }
}

/// The acknowledgement that never arrived: a queue consumer you can crash at any point.
public struct QueueSim: Sendable {
    public enum Strategy: String, Sendable, CaseIterable { case naive, memory, ackFirst, separateReceipt, transactional
        public var title: String { switch self { case .naive: "Count every delivery"; case .memory: "Remember ids in memory"; case .ackFirst: "Acknowledge first"; case .separateReceipt: "Save the receipt, then count"; case .transactional: "Receipt and count together" } } }
    public enum Crash: String, Sendable, CaseIterable { case none, beforeWrites, betweenWrites, beforeAck
        public var title: String { switch self { case .none: "No crash"; case .beforeWrites: "Before any write"; case .betweenWrites: "Between the writes"; case .beforeAck: "After saving, before the acknowledgement" } } }
    public enum Outcome: String, Sendable { case applied, duplicate, crashed, conflict }
    public private(set) var count = 0
    public private(set) var receipts: [String: String] = [:]
    public private(set) var acked: [String] = []
    private var memory: Set<String> = []
    public private(set) var log: [String] = []
    public let strategy: Strategy
    public init(_ s: Strategy) { strategy = s }
    public mutating func restart() { memory = []; log.append("Worker restarts. Memory is empty, saved data stays.") }
    @discardableResult public mutating func deliver(_ id: String, payload: String = "", crash: Crash = .none) -> Outcome {
        func note(_ s: String) { log.append(s) }
        if strategy == .ackFirst { acked.append(id); note("\(id): acknowledged") }
        if crash == .beforeWrites { note("\(id): crash before any write"); return .crashed }
        switch strategy {
        case .naive, .ackFirst: count += 1; note("\(id): count is \(count)")
        case .memory: if memory.contains(id) { note("\(id): already in memory, skipped"); acked.append(id); return .duplicate }; memory.insert(id); count += 1; note("\(id): count is \(count)")
        case .separateReceipt:
            if receipts[id] != nil { note("\(id): receipt found, skipped"); acked.append(id); return .duplicate }
            receipts[id] = payload; note("\(id): receipt saved")
            if crash == .betweenWrites { note("\(id): crash between the writes, the count is lost"); return .crashed }
            count += 1; note("\(id): count is \(count)")
        case .transactional:
            if let p = receipts[id] {
                if p != payload { note("\(id): same id, different content. Conflict raised."); return .conflict }
                note("\(id): receipt found, skipped"); acked.append(id); return .duplicate
            }
            if crash == .betweenWrites { note("\(id): crash inside the transaction, both writes roll back"); return .crashed }
            receipts[id] = payload; count += 1; note("\(id): receipt and count \(count) saved together")
        }
        if crash == .beforeAck || (crash == .betweenWrites && strategy != .separateReceipt) { note("\(id): crash before the acknowledgement"); return .crashed }
        if strategy != .ackFirst { acked.append(id); note("\(id): acknowledged") }
        return .applied
    }
}
