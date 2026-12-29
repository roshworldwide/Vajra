import Darwin
import Foundation

public enum OutputStream: Sendable { case stdout, stderr, events }

public struct ProcessSpec: Sendable {
    public enum Input: Sendable { case none, data(Data), interactive }
    public var executable: String
    public var arguments: [String]
    public var environment: [String: String]
    public var directory: URL
    public var input: Input = .none
    public var terminal = false
    public var wall: Double = 5
    public var outputLimit = 1 << 20
    public var cpuSeconds = 0
    public var eventChannel = false
    /// Off for long-lived servers, whose output is consumed as it arrives and never stored.
    public var retain = true
    public init(_ executable: String, _ arguments: [String], environment: [String: String], directory: URL,
                input: Input = .none, terminal: Bool = false, wall: Double = 5, outputLimit: Int = 1 << 20,
                cpuSeconds: Int = 0, eventChannel: Bool = false) {
        self.executable = executable; self.arguments = arguments; self.environment = environment; self.directory = directory
        self.input = input; self.terminal = terminal; self.wall = wall; self.outputLimit = outputLimit
        self.cpuSeconds = cpuSeconds; self.eventChannel = eventChannel
    }
}

public struct ProcessOutcome: Sendable {
    public var exitCode: Int32?
    public var signal: Int32?
    public var launchError: Int32?
    public var stdout = Data()
    public var stderr = Data()
    public var events = Data()
    public var truncated = false
    public var timedOut = false
    public var cancelled = false
    public var wall = 0.0
    public var cpu = 0.0
    public var peakMemory = 0
    public var childPID: pid_t = 0
    public var out: String { String(decoding: stdout, as: UTF8.self) }
    public var err: String { String(decoding: stderr, as: UTF8.self) }
    public var succeeded: Bool { exitCode == 0 && !timedOut && !cancelled && launchError == nil }
}

/// Runs one program under `cmguard`, drains its pipes on a private thread and never blocks the caller.
public final class SupervisedProcess: @unchecked Sendable {
    public typealias Chunk = @Sendable (OutputStream, Data) -> Void
    private let spec: ProcessSpec
    private let onChunk: Chunk?
    private let lock = NSLock()
    private var wakeRead: Int32 = -1, wakeWrite: Int32 = -1
    private var stopRequested = false, interruptRequested = false, eofRequested = false
    private var pendingInput = Data()

    /// Set by the app (bundle helper) or tests (build folder). Read-only after launch.
    nonisolated(unsafe) public static var guardPath: String = {
        let name = "cmguard"
        let here = Bundle.main.executableURL?.deletingLastPathComponent()
        for c in [here?.appending(path: name), here?.deletingLastPathComponent().appending(path: "Helpers/\(name)")].compactMap({ $0 })
        where FileManager.default.isExecutableFile(atPath: c.path) { return c.path }
        return "/nonexistent/cmguard"
    }()

    public init(_ spec: ProcessSpec, onChunk: Chunk? = nil) {
        self.spec = spec; self.onChunk = onChunk
        var p: [Int32] = [0, 0]
        if pipe(&p) == 0 { wakeRead = p[0]; wakeWrite = p[1]; for f in p { cloexec(f); nonblock(f) } }
    }
    deinit { if wakeRead >= 0 { close(wakeRead); close(wakeWrite) } }

    public func stop() { lock.withLock { stopRequested = true }; wake() }
    public func interrupt() { lock.withLock { interruptRequested = true }; wake() }
    public func send(_ s: String) { lock.withLock { pendingInput.append(Data(s.utf8)) }; wake() }
    public func sendEOF() { lock.withLock { eofRequested = true }; wake() }
    private func wake() { var b: UInt8 = 1; _ = write(wakeWrite, &b, 1) }

    public func run() async -> ProcessOutcome {
        await withTaskCancellationHandler {
            await withCheckedContinuation { (c: CheckedContinuation<ProcessOutcome, Never>) in
                let t = Thread { c.resume(returning: self.runBlocking()) }
                t.stackSize = 1 << 19; t.name = "cm.process"; t.qualityOfService = .userInitiated
                t.start()
            }
        } onCancel: { stop() }
    }

    public func runBlocking() -> ProcessOutcome {
        var r = ProcessOutcome()
        let t0 = DispatchTime.now().uptimeNanoseconds
        func elapsed() -> Double { Double(DispatchTime.now().uptimeNanoseconds - t0) / 1e9 }
        if lock.withLock({ stopRequested }) { r.cancelled = true; return r }

        func makePipe() -> (Int32, Int32) { var p: [Int32] = [-1, -1]; _ = pipe(&p); for f in p { cloexec(f) }; return (p[0], p[1]) }
        var inRead: Int32 = -1, inWrite: Int32 = -1, outRead: Int32 = -1, outWrite: Int32 = -1, errRead: Int32 = -1, errWrite: Int32 = -1
        var evRead: Int32 = -1, evWrite: Int32 = -1
        if spec.terminal {
            var m: Int32 = 0, s: Int32 = 0
            var size = winsize(ws_row: 40, ws_col: 100, ws_xpixel: 0, ws_ypixel: 0)
            guard openpty(&m, &s, nil, nil, &size) == 0 else { r.launchError = errno; return r }
            cloexec(m); cloexec(s)
            outRead = m; inWrite = dup(m); cloexec(inWrite); outWrite = s; inRead = dup(s); errWrite = dup(s)
        } else {
            (outRead, outWrite) = makePipe(); (errRead, errWrite) = makePipe()
            if case .none = spec.input { inRead = open("/dev/null", O_RDONLY | O_CLOEXEC) } else { (inRead, inWrite) = makePipe() }
        }
        if spec.eventChannel { (evRead, evWrite) = makePipe() }
        let (ctlRead, ctlWrite) = makePipe()
        for f in [inWrite, outRead, errRead, evRead, ctlRead] where f >= 0 { nonblock(f) }
        if inWrite >= 0 { _ = fcntl(inWrite, F_SETNOSIGPIPE, 1) }

        var acts: posix_spawn_file_actions_t?
        posix_spawn_file_actions_init(&acts)
        // Park the sources above the target range first so no dup2 overwrites another source.
        var sources: [(Int32, Int32)] = [(inRead, 0), (outWrite, 1), (errWrite, 2), (ctlWrite, 3)]
        if evWrite >= 0 { sources.append((evWrite, 4)) }
        for (i, s) in sources.enumerated() { posix_spawn_file_actions_adddup2(&acts, s.0, Int32(200 + i)) }
        for (i, s) in sources.enumerated() { posix_spawn_file_actions_adddup2(&acts, Int32(200 + i), s.1); posix_spawn_file_actions_addclose(&acts, Int32(200 + i)) }
        posix_spawn_file_actions_addchdir_np(&acts, spec.directory.path)
        var attr: posix_spawnattr_t?
        posix_spawnattr_init(&attr)
        posix_spawnattr_setflags(&attr, Int16(POSIX_SPAWN_CLOEXEC_DEFAULT | POSIX_SPAWN_SETPGROUP | POSIX_SPAWN_SETSIGMASK))
        posix_spawnattr_setpgroup(&attr, 0)
        var mask = sigset_t(); sigemptyset(&mask); posix_spawnattr_setsigmask(&attr, &mask)
        defer { posix_spawn_file_actions_destroy(&acts); posix_spawnattr_destroy(&attr) }

        let args = [Self.guardPath, "\(getpid())", spec.terminal ? "1" : "0", "\(spec.cpuSeconds)", "300", "--", spec.executable] + spec.arguments
        var argv: [UnsafeMutablePointer<CChar>?] = args.map { strdup($0) } + [nil]
        var envp: [UnsafeMutablePointer<CChar>?] = spec.environment.sorted { $0.key < $1.key }.map { strdup("\($0.key)=\($0.value)") } + [nil]
        defer { for p in argv + envp { free(p) } }
        var gpid: pid_t = 0
        let rc = posix_spawn(&gpid, Self.guardPath, &acts, &attr, &argv, &envp)
        for f in [inRead, outWrite, errWrite, evWrite, ctlWrite] where f >= 0 { close(f) }
        var open_: Set<Int32> = Set([outRead, errRead, evRead, ctlRead].filter { $0 >= 0 })
        func shut(_ f: Int32) { if open_.remove(f) != nil { close(f) } }
        func shutInput() { if inWrite >= 0 { close(inWrite); inWrite = -1 } }
        if rc != 0 { for f in open_ { close(f) }; shutInput(); r.launchError = rc; return r }

        var toWrite = Data(), closeWhenDrained = false
        if case .data(let d) = spec.input { toWrite = d; closeWhenDrained = true }
        var control = Data(), ending = false, endedAt = 0.0, exitSeen = 0.0
        func requestEnd() { if !ending { ending = true; endedAt = elapsed(); kill(gpid, SIGTERM) } }
        var buf = [UInt8](repeating: 0, count: 65536)
        var pastLimit = 0

        while !open_.isEmpty {
            let flags: (Bool, Bool, Bool, Data) = lock.withLock {
                let d = pendingInput; pendingInput = Data()
                let i = interruptRequested; interruptRequested = false
                return (stopRequested, i, eofRequested, d)
            }
            if flags.0 && !ending { r.cancelled = true; requestEnd() }
            if flags.1 { kill(gpid, SIGINT) }
            toWrite.append(flags.3)
            if flags.2 && !closeWhenDrained {
                if spec.terminal { toWrite.append(4) } else { closeWhenDrained = true }
                lock.withLock { eofRequested = false }
            }
            if toWrite.isEmpty && closeWhenDrained { shutInput() }

            var fds = open_.map { pollfd(fd: $0, events: Int16(POLLIN), revents: 0) }
            fds.append(pollfd(fd: wakeRead, events: Int16(POLLIN), revents: 0))
            if inWrite >= 0 && !toWrite.isEmpty { fds.append(pollfd(fd: inWrite, events: Int16(POLLOUT), revents: 0)) }
            let now = elapsed()
            var wait = spec.wall - now
            if ending { wait = min(0.25, max(0.01, endedAt + 2.5 - now)) }
            if exitSeen > 0 { wait = min(max(wait, 0), max(0, exitSeen + 0.25 - now)) }
            let n = poll(&fds, nfds_t(fds.count), Int32(max(0, min(wait, 3600)) * 1000) + 1)
            if n < 0 && errno != EINTR { break }
            for f in fds where f.revents != 0 {
                if f.fd == wakeRead { while read(wakeRead, &buf, 64) > 0 {}; continue }
                if f.fd == inWrite && f.events == Int16(POLLOUT) {
                    let w = toWrite.withUnsafeBytes { write(inWrite, $0.baseAddress, min($0.count, 65536)) }
                    if w > 0 { toWrite = Data(toWrite.dropFirst(w)) } else if w < 0 && errno != EAGAIN { toWrite = Data(); shutInput() }
                    continue
                }
                let got = read(f.fd, &buf, buf.count)
                if got <= 0 { if got == 0 || errno != EAGAIN { shut(f.fd) }; continue }
                let d = Data(buf[0..<got])
                if f.fd == ctlRead {
                    control.append(d)
                    if String(decoding: control, as: UTF8.self).contains("\nE ") || control.first == 69 { exitSeen = elapsed() }
                    continue
                }
                if f.fd == evRead { if r.events.count < 32 << 20 { r.events.append(d); onChunk?(.events, d) }; continue }
                let isErr = f.fd == errRead
                if !spec.retain { onChunk?(isErr ? .stderr : .stdout, d); continue }
                let room = spec.outputLimit - (isErr ? r.stderr.count : r.stdout.count)
                let kept = Data(d.prefix(max(0, room)))
                if !kept.isEmpty { if isErr { r.stderr.append(kept) } else { r.stdout.append(kept) }; onChunk?(isErr ? .stderr : .stdout, kept) }
                if kept.count < d.count { r.truncated = true; pastLimit += d.count - kept.count; requestEnd() }
            }
            let t = elapsed()
            if t >= spec.wall && !ending && exitSeen == 0 { r.timedOut = true; requestEnd() }
            if exitSeen > 0 && t > exitSeen + 0.25 { break }
            if ending && t > endedAt + 2.5 {
                if let p = controlPID(control) { killpg(p, SIGKILL) }
                kill(gpid, SIGKILL); break
            }
        }
        for f in open_ { close(f) }
        shutInput()
        var st: Int32 = 0
        while waitpid(gpid, &st, 0) < 0 && errno == EINTR {}
        r.wall = elapsed()
        for line in String(decoding: control, as: UTF8.self).split(separator: "\n") {
            let p = line.split(separator: " ")
            switch p.first {
            case "P": r.childPID = pid_t(p[1]) ?? 0
            case "F": r.launchError = Int32(p[1])
            case "E" where p.count == 5:
                let s = Int32(p[1]) ?? 0
                if s & 0x7f == 0 { r.exitCode = (s >> 8) & 0xff } else { r.signal = s & 0x7f }
                r.peakMemory = Int(p[2]) ?? 0
                r.cpu = (Double(p[3]) ?? 0) / 1e6 + (Double(p[4]) ?? 0) / 1e6
            default: break
            }
        }
        if r.childPID == 0 && r.launchError == nil { r.launchError = ECHILD }
        return r
    }
}

private func controlPID(_ d: Data) -> pid_t? {
    String(decoding: d, as: UTF8.self).split(separator: "\n").first { $0.hasPrefix("P ") }.flatMap { pid_t($0.dropFirst(2)) }.flatMap { $0 > 1 ? $0 : nil }
}
private func cloexec(_ f: Int32) { if f >= 0 { _ = fcntl(f, F_SETFD, FD_CLOEXEC) } }
private func nonblock(_ f: Int32) { if f >= 0 { _ = fcntl(f, F_SETFL, fcntl(f, F_GETFL) | O_NONBLOCK) } }

/// Turns arbitrary byte chunks into text without splitting a UTF-8 scalar across chunks.
public struct UTF8Stream: Sendable {
    private var tail = Data()
    public init() {}
    public mutating func feed(_ d: Data) -> String {
        tail.append(d)
        var keep = 0
        let b = [UInt8](tail.suffix(4))
        for back in stride(from: 1, through: min(3, b.count), by: 1) {
            let c = b[b.count - back]
            if c & 0xC0 == 0x80 { continue }
            let need = c >= 0xF0 ? 4 : c >= 0xE0 ? 3 : c >= 0xC0 ? 2 : 1
            if need > back { keep = back }
            break
        }
        let ready = tail.prefix(tail.count - keep)
        tail = Data(tail.suffix(keep))
        return String(decoding: ready, as: UTF8.self)
    }
    public mutating func finish() -> String { let s = String(decoding: tail, as: UTF8.self); tail = Data(); return s }
}

/// Removes terminal control sequences so program output cannot restyle or rewrite the console.
public func stripANSI(_ s: String) -> String {
    guard s.unicodeScalars.contains(where: { $0.value == 27 || $0.value == 8 || $0.value == 7 }) else { return s }
    var out = String.UnicodeScalarView(), it = s.unicodeScalars.makeIterator()
    while let c = it.next() {
        guard c.value == 27 else { if c.value != 7 && c.value != 8 { out.append(c) }; continue }
        guard let n = it.next() else { break }
        if n == "[" { while let x = it.next(), !(0x40...0x7E).contains(x.value) {} }
        else if n == "]" { while let x = it.next(), x.value != 7 { if x.value == 27 { _ = it.next(); break } } }
    }
    return String(out)
}
