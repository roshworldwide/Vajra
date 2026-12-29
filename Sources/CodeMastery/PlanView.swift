import AppKit
import MasteryCore
import SwiftUI
import UserNotifications

struct Reminder: Codable, Equatable { var on = false, hour = 18, minute = 0 }

extension AppModel {
    /// Minutes for Monday to Sunday. Zero is a rest day.
    var weekMinutes: [Int] { get { let m = profile.get("weekMinutes", [Int]()); return m.count == 7 ? m : [settings.minutes, settings.minutes, settings.minutes, 0, settings.minutes, settings.minutes, 0] } set { profile.set("weekMinutes", newValue) } }
    var awayDays: Int { attempts.last.map { Int(now.timeIntervalSince($0.at) / 86400) } ?? 0 }
    func planOffers() -> [Planner.Offer] {
        guard let c = content else { return [] }
        let done = Set(attempts.filter { $0.outcome == .passed }.map(\.item)); var out: [Planner.Offer] = []
        for s in skills.values.filter({ $0.due != nil }).sorted(by: { ($0.due!, $0.skill) < ($1.due!, $1.skill) }) {
            guard let e = c.index.exercises.first(where: { $0.skill == s.skill && !done.contains($0.id) && !$0.sealed }) ?? c.index.exercises.first(where: { $0.skill == s.skill && $0.slot == "transfer" && !done.contains($0.id) }) else { continue }
            out.append(.init(item: e.id, title: e.title, kind: s.status == .needsReview ? "Repair" : "Recall", minutes: s.status == .needsReview ? min(10, e.minutes) : min(5, e.minutes), due: Planner.key(s.due!, zone: zone)))
        }
        let used = Set(out.map(\.item))
        for l in c.index.lessons.filter({ $0.id.hasPrefix("B") && $0.id >= startBand && !done.contains($0.exit) }).prefix(14) { out.append(.init(item: l.id, title: l.title, kind: "Learn", minutes: l.minutes)); if let e = c.exerciseByID[l.exit], !used.contains(e.id) { out.append(.init(item: e.id, title: e.title, kind: "Solve", minutes: e.minutes)) } }
        for b in c.index.labs.filter({ !done.contains($0.id) && !$0.sealed }).prefix(10) { out.append(.init(item: b.id, title: b.title, kind: "Build", minutes: b.minutes)) }
        return out
    }
    /// The stored week, brought up to today. A finished week is replaced by a new one.
    func week() -> WeekPlan {
        let done = Set(attempts.filter { $0.outcome == .passed }.map(\.item)).union(content?.index.lessons.filter { lessonDone($0.id) }.map(\.id) ?? [])
        if let p = profile.get("week", Optional<WeekPlan>.none), let last = p.days.last, last.date >= Planner.key(now, zone: zone) { let q = Planner.refresh(p, now: now, zone: zone, done: done); if q != p { profile.set("week", q) }; return q }
        return newWeek()
    }
    @discardableResult func newWeek() -> WeekPlan { let p = Planner.make(from: now, zone: zone, minutes: weekMinutes, offers: planOffers(), build: buildGoal, away: awayDays); profile.set("week", p); return p }
    func exportCalendar(_ p: WeekPlan) {
        let r = profile.get("reminder", Reminder()), s = NSSavePanel(); s.nameFieldStringValue = "Code Mastery week.ics"; guard s.runModal() == .OK, let u = s.url else { return }
        do { try Planner.ics(p, hour: r.hour, minute: r.minute, now: now, zone: zone).write(to: u, atomically: true, encoding: .utf8); toast = "Saved. Open the file to add it to a calendar." } catch { toast = "Not saved. \(error.localizedDescription)" }
    }
    func printWeek(_ p: WeekPlan) {
        let t = NSTextView(frame: NSRect(x: 0, y: 0, width: 468, height: 648)); t.string = "Code Mastery\n\n" + Planner.checklist(p, zone: zone); t.font = .monospacedSystemFont(ofSize: 11, weight: .regular); t.textColor = .black; t.backgroundColor = .white
        let o = NSPrintOperation(view: t); o.jobTitle = "Code Mastery week"; if let w = NSApp.keyWindow { o.runModal(for: w, delegate: nil, didRun: nil, contextInfo: nil) } else { o.run() }
    }
    /// Reminders stay off until they are asked for. macOS asks for its own permission.
    func setReminder(_ r: Reminder) {
        profile.set("reminder", r); guard Bundle.main.bundleIdentifier != nil else { return }
        let c = UNUserNotificationCenter.current(), ids = (0..<7).map { "week.\($0)" }; c.removePendingNotificationRequests(withIdentifiers: ids); guard r.on else { return }
        let m = weekMinutes
        Task {
            guard (try? await c.requestAuthorization(options: [.alert, .sound])) == true else { var x = r; x.on = false; profile.set("reminder", x); toast = "macOS did not allow notifications. You can change that in System Settings, Notifications."; return }
            for d in 0..<7 where m[d] > 0 {
                let n = UNMutableNotificationContent(); n.title = "Code Mastery"; n.body = "Today’s plan takes about \(m[d]) minutes."; var when = DateComponents(); when.weekday = (d + 1) % 7 + 1; when.hour = r.hour; when.minute = r.minute
                try? await c.add(UNNotificationRequest(identifier: ids[d], content: n, trigger: UNCalendarNotificationTrigger(dateMatching: when, repeats: true)))
            }
        }
    }
}

struct WeekPlanPane: View {
    @Environment(AppModel.self) private var app
    @State private var p: WeekPlan?
    @State private var reminder = Reminder()
    @State private var placing = false
    @State private var why = false
    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            HStack(alignment: .firstTextBaseline) { PageTitle(title: "Your week", note: "Change anything. Missed work never piles up: one task moves on, the rest waits on your path."); Spacer(minLength: 20)
                Button("Why did it change?") { why = true }.buttonStyle(QuietButton()).popover(isPresented: $why, arrowEdge: .bottom) { changes } }
            if let p { ScrollView(.horizontal, showsIndicators: false) { HStack(alignment: .top, spacing: 0) { ForEach(Array(p.days.enumerated()), id: \.offset) { n, d in column(d).hairline(n == 0 ? .top : .leading) } }.hairline(.top) }.padding(.top, 18) }
            HStack(spacing: 10) {
                Button("Plan again") { p = app.newWeek() }; Button("Print…") { if let p { app.printWeek(p) } }; Button("Save for a calendar…") { if let p { app.exportCalendar(p) } }
                Spacer()
                Toggle("Remind me at", isOn: $reminder.on).toggleStyle(.switch).controlSize(.small).font(Type.body(13))
                DatePicker("Time", selection: Binding(get: { Calendar.current.date(bySettingHour: reminder.hour, minute: reminder.minute, second: 0, of: Date()) ?? Date() }, set: { d in let c = Calendar.current.dateComponents([.hour, .minute], from: d); reminder.hour = c.hour ?? 18; reminder.minute = c.minute ?? 0 }), displayedComponents: .hourAndMinute).labelsHidden().fixedSize()
            }.buttonStyle(QuietButton()).padding(.top, 20)
            SectionTitle("Where to start").padding(.top, 18)
            HStack(alignment: .top) { Text(placed).font(Type.body(14.5)).foregroundStyle(Ink.second).fixedSize(horizontal: false, vertical: true); Spacer(minLength: 24); Button(app.profile.get("placement", Optional<Placement.Result>.none) == nil ? "Find my level" : "Try it again") { placing = true }.buttonStyle(QuietButton()).disabled(app.extras.placement.isEmpty) }
            if !app.extras.week.isEmpty { SectionTitle("The first seven days").padding(.top, 18); DayList(days: app.extras.week, key: "firstweek") }
            if !app.extras.plan.isEmpty { SectionTitle("Twenty-eight days").padding(.top, 18); Text("An optional rhythm of solving, building and rest. It promises no rating.").font(Type.body(13)).foregroundStyle(Ink.second).padding(.bottom, 6); DayList(days: app.extras.plan, key: "plan28") }
        }
        .onAppear { p = app.week(); reminder = app.profile.get("reminder", Reminder()) }
        .onChange(of: reminder) { _, r in if r != app.profile.get("reminder", Reminder()) { app.setReminder(r) } }
        .sheet(isPresented: $placing) { PlacementSheet() }
    }
    private var placed: String {
        guard let r = app.profile.get("placement", Optional<Placement.Result>.none) else { return "Sixteen short questions, about ten minutes. Skip it if you are new: the first lesson assumes nothing." }
        return "On \(r.at.formatted(date: .abbreviated, time: .omitted)) the questions pointed to \(Band.all.first { $0.id == r.band }?.title ?? r.band). Your path starts at \(Band.all.first { $0.id == app.startBand }?.title ?? app.startBand)."
    }
    private var changes: some View { ScrollView { VStack(alignment: .leading, spacing: 12) { ForEach(Array((p?.log ?? []).reversed().enumerated()), id: \.offset) { _, c in VStack(alignment: .leading, spacing: 2) { Text(c.at.formatted(date: .abbreviated, time: .shortened)).font(Type.body(11)).foregroundStyle(Ink.third); Text(c.text).font(Type.body(13)).fixedSize(horizontal: false, vertical: true) } } }.padding(18).frame(width: 340, alignment: .leading) }.frame(maxHeight: 320) }
    private func column(_ d: PlanDay) -> some View {
        let today = d.date == Planner.key(app.now, zone: app.zone), w = Planner.weekday(d.date, zone: app.zone)
        return VStack(alignment: .leading, spacing: 10) {
            HStack(spacing: 6) { Text(Planner.weekdayName(d.date, zone: app.zone).prefix(3)).font(Type.body(13, today ? .semibold : .regular)).foregroundStyle(today ? Ink.ion : Ink.text); Spacer(minLength: 0)
                Menu(d.minutes == 0 ? "Rest" : "\(d.minutes) min") { ForEach([0, 15, 30, 45, 60, 90, 120], id: \.self) { m in Button(m == 0 ? "Rest" : "\(m) minutes") { var x = app.weekMinutes; x[w] = m; app.weekMinutes = x; p = app.newWeek(); if reminder.on { app.setReminder(reminder) } } } }.menuStyle(.borderlessButton).menuIndicator(.hidden).fixedSize().font(Type.body(11.5)).foregroundStyle(Ink.second)
            }
            ForEach(d.items.filter { $0.state != .left }) { x in
                Button { app.open(x.item) } label: { VStack(alignment: .leading, spacing: 3) { HStack(spacing: 5) { if x.state == .done { Image(systemName: "checkmark").font(.system(size: 9, weight: .bold)).foregroundStyle(Ink.pass) }; Text(x.moved ? "\(x.kind), moved" : x.kind).font(Type.body(11)).foregroundStyle(Ink.third); Spacer(minLength: 0); Text("\(x.minutes)").font(Type.body(11)).monospacedDigit().foregroundStyle(Ink.third) }
                    Text(x.title).font(Type.body(12.5)).foregroundStyle(x.state == .open ? Ink.text : Ink.third).strikethrough(x.state == .skipped).lineLimit(3).fixedSize(horizontal: false, vertical: true).multilineTextAlignment(.leading) }.frame(maxWidth: .infinity, alignment: .leading).padding(9).background(Ink.fill, in: .rect(cornerRadius: 10)).contentShape(.rect) }
                    .buttonStyle(.plain).accessibilityLabel("\(x.kind), \(x.title), \(x.minutes) minutes, \(x.state.rawValue)")
                    .contextMenu { if x.state == .open { Button("Skip") { edit { Planner.skip(x.id, in: $0, now: app.now) } }; Menu("Move to") { ForEach((p?.days ?? []).filter { $0.date != d.date && $0.date >= Planner.key(app.now, zone: app.zone) }) { t in Button(Planner.weekdayName(t.date, zone: app.zone)) { edit { Planner.move(x.id, to: t.date, in: $0, now: app.now, zone: app.zone) } } } } } }
            }
            if d.minutes == 0 { Text("Nothing is due.").font(Type.body(12)).foregroundStyle(Ink.third) }
        }.padding(.horizontal, 10).padding(.vertical, 14).frame(width: 138, alignment: .topLeading).frame(maxHeight: .infinity, alignment: .topLeading)
    }
    private func edit(_ f: (WeekPlan) -> WeekPlan) { if let q = p { let r = f(q); app.profile.set("week", r); p = r } }
}

/// A written plan. A day is ticked only by hand, because its last step happens away from the app.
struct DayList: View {
    @Environment(AppModel.self) private var app
    let days: [Extras.Day], key: String
    @State private var ticked: Set<String> = []
    @State private var open: String?
    var body: some View {
        VStack(alignment: .leading, spacing: 0) { ForEach(days) { d in VStack(alignment: .leading, spacing: 0) {
            Button { withAnimation(.settle) { open = open == d.id ? nil : d.id } } label: { HStack(spacing: 12) { Image(systemName: ticked.contains(d.id) ? "checkmark.circle.fill" : "circle").foregroundStyle(ticked.contains(d.id) ? Ink.ion : Ink.third); Text(d.title).font(Type.body(14)); Spacer(); Image(systemName: "chevron.right").font(.system(size: 10, weight: .semibold)).foregroundStyle(Ink.third).rotationEffect(.degrees(open == d.id ? 90 : 0)) } }.buttonStyle(RowButton()).accessibilityValue(ticked.contains(d.id) ? "done" : "open")
            if open == d.id { VStack(alignment: .leading, spacing: 12) {
                part("Solve", d.solve); part("Build", d.build); part("Check", d.check)
                if !d.items.isEmpty { FlowMarksLayout(spacing: 8) { ForEach(d.items, id: \.self) { i in Button(name(i)) { app.open(i) }.buttonStyle(QuietButton()) } } }
                Button(ticked.contains(d.id) ? "Not done after all" : "I did this day") { if !ticked.insert(d.id).inserted { ticked.remove(d.id) }; app.profile.set("days.\(key)", Array(ticked)) }.buttonStyle(BareButton()).font(Type.body(13))
            }.padding(.leading, 40).padding(.trailing, 12).padding(.top, 6).padding(.bottom, 20).frame(maxWidth: .infinity, alignment: .leading) }
        } } }.padding(.horizontal, -12).onAppear { ticked = Set(app.profile.get("days.\(key)", [String]())) }
    }
    private func name(_ i: String) -> String { app.content?.lessonByID[i]?.title ?? app.content?.exerciseByID[i]?.title ?? app.content?.labByID[i]?.title ?? i }
    @ViewBuilder private func part(_ t: String, _ s: String) -> some View { if !s.isEmpty { HStack(alignment: .firstTextBaseline, spacing: 14) { Text(t).font(Type.body(12.5)).foregroundStyle(Ink.third).frame(width: 40, alignment: .leading); Rich(s, 14.5).fixedSize(horizontal: false, vertical: true) } } }
}

struct PlacementSheet: View {
    @Environment(AppModel.self) private var app
    @Environment(\.dismiss) private var dismiss
    @State private var at = 0
    @State private var answers: [String: Int] = [:]
    @State private var result: Placement.Result?
    var body: some View {
        let q = app.extras.placement
        VStack(alignment: .leading, spacing: 0) {
            HStack { Text(result == nil ? "\(min(at + 1, q.count)) of \(q.count)" : "Your starting point").font(Type.body(13)).monospacedDigit().foregroundStyle(Ink.second); Spacer(); Button("Close") { dismiss() }.buttonStyle(BareButton()).keyboardShortcut(.cancelAction) }.padding(.horizontal, 28).padding(.top, 20)
            ScrollView { if let r = result { outcome(r) } else if q.indices.contains(at) { question(q[at]) } }
        }.frame(width: 660, height: 580).background(Ink.surface)
    }
    private func question(_ x: Extras.PlacementItem) -> some View {
        VStack(alignment: .leading, spacing: 16) {
            Rich(x.q, 19).lineSpacing(4).fixedSize(horizontal: false, vertical: true); if !x.code.isEmpty { CodeText(code: x.code, language: "python").padding(16).frame(maxWidth: .infinity, alignment: .leading).background(Ink.fill, in: .rect(cornerRadius: 12)) }
            VStack(spacing: 8) { ForEach(Array(x.options.enumerated()), id: \.offset) { i, o in Button { answers[x.id] = i; next() } label: { HStack(spacing: 12) { Key("\(i + 1)"); if o.contains("\n") { CodeText(code: o, language: "python") } else { Rich(o, 15) }; Spacer() } }.buttonStyle(RowButton()).keyboardShortcut(KeyEquivalent(Character("\(i + 1)")), modifiers: []) } }
            Button("I don’t know this yet") { answers[x.id] = nil; next() }.buttonStyle(QuietButton()).keyboardShortcut("0", modifiers: []).help("Press 0")
        }.padding(28).id(x.id).transition(.opacity)
    }
    private func next() { withAnimation(.quick) { if at + 1 < app.extras.placement.count { at += 1 } else { let r = Placement.result(app.extras.placement, answers: answers, at: app.now); app.profile.set("placement", r); result = r } } }
    private func outcome(_ r: Placement.Result) -> some View {
        let b = Band.all.first { $0.id == r.band }
        return VStack(alignment: .leading, spacing: 14) {
            Text(b?.title ?? r.band).font(Type.display(34)); Text((b?.summary ?? "") + " Everything before it stays open, and you can start anywhere.").font(Type.body(15)).foregroundStyle(Ink.second).fixedSize(horizontal: false, vertical: true)
            HStack(spacing: 28) { ForEach(["read", "write", "debug", "reason"].filter { r.asked[$0] != nil }, id: \.self) { k in VStack(alignment: .leading, spacing: 2) { Text("\(r.right[k] ?? 0) of \(r.asked[k] ?? 0)").font(Type.display(22)).monospacedDigit(); Text(["read": "Reading", "write": "Writing", "debug": "Debugging", "reason": "Reasoning"][k]!).font(Type.body(12)).foregroundStyle(Ink.second) } } }.padding(.vertical, 6)
            HStack(spacing: 10) { Button("Start there") { app.profile.set("startBand", r.band); app.refresh(); app.newWeek(); dismiss(); app.route = .today }.buttonStyle(PrimaryButton()); Button("Start from the beginning") { app.profile.set("startBand", "B00"); app.refresh(); app.newWeek(); dismiss(); app.route = .today }.buttonStyle(QuietButton()) }
            Text("Sixteen questions about ideas, written in Python. They say little about your skill in another language, and nothing about your ability.").font(Type.body(12.5)).foregroundStyle(Ink.third).fixedSize(horizontal: false, vertical: true)
            if !r.missed.isEmpty { SectionTitle("The ones you missed"); ForEach(app.extras.placement.filter { r.missed.contains($0.id) }) { x in VStack(alignment: .leading, spacing: 6) { Rich(x.q, 14); Rich("**\(x.options[x.answer])** " + x.why, 13.5).foregroundStyle(Ink.second) }.fixedSize(horizontal: false, vertical: true).padding(.bottom, 12) } }
        }.padding(28)
    }
}
