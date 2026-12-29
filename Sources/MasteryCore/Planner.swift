import Foundation

/// A suggestion for where to start. It judges nobody and can be skipped, repeated or ignored.
public enum Placement {
    public struct Result: Codable, Sendable, Equatable { public var band: String, right: [String: Int], asked: [String: Int], missed: [String], at: Date }
    /// Start at the first band that was not answered completely. Later lucky answers never jump over a gap.
    public static func result(_ items: [Extras.PlacementItem], answers: [String: Int], at: Date) -> Result {
        let bands = Set(items.map(\.band)).sorted(), wrong = items.filter { answers[$0.id] != $0.answer }
        let first = bands.first { b in wrong.contains { $0.band == b } }, last = bands.last.flatMap { l in Band.all.firstIndex { $0.id == l } }.map { Band.all[min($0 + 1, Band.all.count - 1)].id }
        return Result(band: first ?? last ?? "B00", right: Dictionary(grouping: items.filter { answers[$0.id] == $0.answer }, by: \.kind).mapValues(\.count), asked: Dictionary(grouping: items, by: \.kind).mapValues(\.count), missed: wrong.map(\.id), at: at)
    }
}

public struct PlanItem: Codable, Sendable, Identifiable, Hashable {
    public enum State: String, Codable, Sendable { case open, done, skipped, left }
    public var id = UUID().uuidString, item: String, title: String, kind: String, minutes: Int, state = State.open, moved = false
    public init(item: String, title: String, kind: String, minutes: Int) { self.item = item; self.title = title; self.kind = kind; self.minutes = minutes }
}
public struct PlanDay: Codable, Sendable, Identifiable, Hashable { public var id: String { date }; public var date: String, minutes: Int, items: [PlanItem]
    public var planned: Int { items.filter { $0.state == .open || $0.state == .done }.map(\.minutes).reduce(0, +) } }
public struct WeekPlan: Codable, Sendable, Equatable {
    public struct Change: Codable, Sendable, Hashable { public var at: Date, text: String }
    public var days: [PlanDay], log: [Change]
}

/// A week that can be edited. Missed work never piles up: at most one task moves on, the rest returns to the path.
public enum Planner {
    public struct Offer: Sendable { public var item: String, title: String, kind: String, minutes: Int, due: String?
        public init(item: String, title: String, kind: String, minutes: Int, due: String? = nil) { self.item = item; self.title = title; self.kind = kind; self.minutes = minutes; self.due = due } }
    static func calendar(_ zone: String) -> Calendar { var c = Calendar(identifier: .gregorian); c.timeZone = TimeZone(identifier: zone) ?? .current; return c }
    public static func key(_ d: Date, zone: String) -> String { let c = calendar(zone).dateComponents([.year, .month, .day], from: d); return String(format: "%04d-%02d-%02d", c.year!, c.month!, c.day!) }
    public static func date(_ key: String, zone: String) -> Date? { let p = key.split(separator: "-").compactMap { Int($0) }; guard p.count == 3 else { return nil }; return calendar(zone).date(from: DateComponents(year: p[0], month: p[1], day: p[2])) }
    /// Monday is 0.
    public static func weekday(_ key: String, zone: String) -> Int { date(key, zone: zone).map { (calendar(zone).component(.weekday, from: $0) + 5) % 7 } ?? 0 }

    public static func make(from start: Date, zone: String, minutes: [Int], offers: [Offer], build share: Double, away: Int = 0) -> WeekPlan {
        let c = calendar(zone), first = c.startOfDay(for: start); var pool = offers, days: [PlanDay] = [], log = [WeekPlan.Change(at: start, text: "Planned from what is due, your path and the time you gave each day.")], built = 0.0, all = 0.0, resumed = away < 7
        if !resumed { log.append(.init(at: start, text: "You were away for \(away) days. The first day is a short check, so the plan starts from what you still know.")) }
        for n in 0..<7 {
            let k = key(c.date(byAdding: .day, value: n, to: first)!, zone: zone), m = minutes[weekday(k, zone: zone)]; var day = PlanDay(date: k, minutes: m, items: []), left = m
            func take(_ i: Int) { let o = pool.remove(at: i); day.items.append(PlanItem(item: o.item, title: o.title, kind: o.kind, minutes: o.minutes)); left -= o.minutes; if o.kind == "Build" { built += Double(o.minutes) }; all += Double(o.minutes) }
            guard m > 0 else { days.append(day); continue }
            var review = resumed ? min(10, m) : m, count = 0
            while let i = pool.firstIndex(where: { o in (o.kind == "Recall" || o.kind == "Repair") && (o.due.map { $0 <= k } ?? false) && o.minutes <= min(review, left) }), count < 3 { review -= pool[i].minutes; count += 1; take(i) }
            if !resumed { resumed = true; if count > 0 { days.append(day); continue } }
            while day.items.count < 5 {
                let want = all == 0 ? share > 0.5 : built / all < share
                func next(_ b: Bool) -> Int? { pool.firstIndex { ($0.kind == "Build") == b && $0.kind != "Recall" && $0.kind != "Repair" && $0.minutes <= left } }
                guard let i = next(want) ?? next(!want) else { break }; take(i)
            }
            days.append(day)
        }
        return WeekPlan(days: days, log: log)
    }
    /// Marks what is finished and deals with days that have passed.
    public static func refresh(_ p: WeekPlan, now: Date, zone: String, done: Set<String>) -> WeekPlan {
        var p = p; let today = key(now, zone: zone), rank = ["Repair": 0, "Recall": 1, "Transfer": 2, "Learn": 3, "Build": 4]
        for d in p.days.indices { for i in p.days[d].items.indices where p.days[d].items[i].state == .open && done.contains(p.days[d].items[i].item) { p.days[d].items[i].state = .done } }
        for d in p.days.indices where p.days[d].date < today {
            let open = p.days[d].items.indices.filter { p.days[d].items[$0].state == .open }; guard !open.isEmpty else { continue }
            let best = open.min { (rank[p.days[d].items[$0].kind] ?? 9, $0) < (rank[p.days[d].items[$1].kind] ?? 9, $1) }!, x = p.days[d].items[best], name = weekdayName(p.days[d].date, zone: zone)
            for i in open { p.days[d].items[i].state = .left }
            if !x.moved, let t = p.days.indices.first(where: { p.days[$0].date >= today && p.days[$0].minutes > 0 && !p.days[$0].items.contains(where: \.moved) && Double(p.days[$0].planned + x.minutes) <= Double(p.days[$0].minutes) * 1.5 }) {
                var y = x; y.id = UUID().uuidString; y.moved = true; p.days[t].items.insert(y, at: 0)
                p.log.append(.init(at: now, text: "\(name) passed without “\(x.title)”. It moved to \(weekdayName(p.days[t].date, zone: zone)). \(open.count > 1 ? "The other \(open.count - 1 == 1 ? "task" : "\(open.count - 1) tasks") went back to your path." : "")".trimmingCharacters(in: .whitespaces)))
            } else { p.log.append(.init(at: now, text: "\(name) passed with \(open.count == 1 ? "one open task" : "\(open.count) open tasks"). Nothing was piled onto another day. The work stays on your path.")) }
        }
        return p
    }
    public static func skip(_ id: String, in p: WeekPlan, now: Date) -> WeekPlan { var p = p; for d in p.days.indices { for i in p.days[d].items.indices where p.days[d].items[i].id == id { p.days[d].items[i].state = .skipped; p.log.append(.init(at: now, text: "You skipped “\(p.days[d].items[i].title)”.")) } }; return p }
    public static func move(_ id: String, to date: String, in p: WeekPlan, now: Date, zone: String) -> WeekPlan {
        var p = p; guard let t = p.days.firstIndex(where: { $0.date == date }), let d = p.days.firstIndex(where: { $0.items.contains { $0.id == id } }), d != t, let i = p.days[d].items.firstIndex(where: { $0.id == id }) else { return p }
        let x = p.days[d].items.remove(at: i); p.days[t].items.append(x); p.log.append(.init(at: now, text: "You moved “\(x.title)” to \(weekdayName(date, zone: zone)).")); return p
    }
    public static func weekdayName(_ k: String, zone: String) -> String { ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"][weekday(k, zone: zone)] }
    public static func checklist(_ p: WeekPlan, zone: String) -> String {
        p.days.map { d in "\(weekdayName(d.date, zone: zone)) \(d.date)" + (d.minutes == 0 ? "\n    Rest" : d.items.filter { $0.state != .left }.map { "\n    [\($0.state == .done ? "x" : " ")] \($0.kind): \($0.title), \($0.minutes) min\($0.state == .skipped ? " (skipped)" : "")" }.joined()) }.joined(separator: "\n\n") + "\n"
    }
    /// A calendar file following RFC 5545. The learner adds it to a calendar; the app never reads or writes one.
    public static func ics(_ p: WeekPlan, hour: Int, minute: Int = 0, now: Date, zone: String) -> String {
        let f = DateFormatter(); f.locale = Locale(identifier: "en_US_POSIX"); f.timeZone = TimeZone(identifier: "UTC"); f.dateFormat = "yyyyMMdd'T'HHmmss'Z'"
        func esc(_ s: String) -> String { s.replacing("\\", with: "\\\\").replacing(";", with: "\\;").replacing(",", with: "\\,").replacing("\n", with: "\\n") }
        func fold(_ s: String) -> String { var out = "", n = 0; for ch in s { let b = String(ch).utf8.count; if n + b > 74 { out += "\r\n "; n = 1 }; out.append(ch); n += b }; return out }
        var l = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Code Mastery//Weekly plan//EN", "CALSCALE:GREGORIAN"]
        for d in p.days where d.minutes > 0 && !d.items.isEmpty {
            guard let day = date(d.date, zone: zone), let s = calendar(zone).date(bySettingHour: hour, minute: minute, second: 0, of: day) else { continue }
            let open = d.items.filter { $0.state == .open || $0.state == .done }
            l += ["BEGIN:VEVENT", "UID:\(d.date)@codemastery.local", "DTSTAMP:\(f.string(from: now))", "DTSTART:\(f.string(from: s))", "DTEND:\(f.string(from: s.addingTimeInterval(Double(d.minutes) * 60)))", "SUMMARY:Code Mastery\\, \(d.minutes) min", "DESCRIPTION:" + esc(open.map { "\($0.kind): \($0.title) (\($0.minutes) min)" }.joined(separator: "\n")), "END:VEVENT"]
        }
        return (l + ["END:VCALENDAR"]).map(fold).joined(separator: "\r\n") + "\r\n"
    }
}
