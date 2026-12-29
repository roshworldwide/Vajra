import MasteryCore
import SwiftUI

/// One clear next action over the map of everything there is to learn.
struct TodayView: View {
    @Environment(AppModel.self) private var app
    @State private var sky = SkyState()
    @State private var why = false
    @State private var skipped: Set<String> = []
    var body: some View {
        @Bindable var app = app
        if let c = app.content {
            let plan = app.plan(app.settings.minutes).filter { !skipped.contains($0.id) }, main = plan.first { $0.candidate.slot == .new || $0.candidate.slot == .transfer } ?? plan.first
            let weak = app.weakest, build = app.nextBuild()
            ZStack(alignment: .topLeading) {
                SkyView(stars: SkyMap.stars(c.index, app: app), state: sky, center: CGPoint(x: 0.68, y: 0.50), scale: 0.50) { app.open($0.id) }
                    .mask(LinearGradient(stops: [.init(color: .clear, location: 0.40), .init(color: .black, location: 0.64)], startPoint: .leading, endPoint: .trailing)).ignoresSafeArea()   // the map never runs behind the words
                if let h = sky.hover { Text(h.star.title).font(Type.body(12, .medium)).padding(.horizontal, 10).padding(.vertical, 6).glass(12).position(x: h.at.x, y: h.at.y - 28).allowsHitTesting(false) }
                VStack(alignment: .leading, spacing: 0) {
                    Text(app.now.formatted(.dateTime.weekday(.wide).day().month(.wide))).font(Type.body(13)).foregroundStyle(Ink.second)
                    Spacer(minLength: 24)
                    if app.buildFirst, let b = build, !skipped.contains(b.id) {
                        Text(b.title).font(Type.display(42)).lineSpacing(2).fixedSize(horizontal: false, vertical: true)
                        Text("\(Int(app.fortnight.build * 100))% of your last \(Int(app.fortnight.minutes)) minutes went into building. You asked for about \(Int(app.buildGoal * 100))%, so today starts there.").font(Type.body(15)).foregroundStyle(Ink.second).fixedSize(horizontal: false, vertical: true).padding(.top, 12)
                        HStack(spacing: 12) { Button("Start, about \(b.minutes) min") { app.open(b.id) }.buttonStyle(PrimaryButton()).keyboardShortcut(.defaultAction); Button("Something else") { withAnimation(.settle) { _ = skipped.insert(b.id) } }.buttonStyle(BareButton()).font(Type.body(13)) }.padding(.top, 22)
                    } else if let m = main {
                        Text(m.candidate.title.isEmpty ? m.id : m.candidate.title).font(Type.display(42)).lineSpacing(2).fixedSize(horizontal: false, vertical: true)
                        Text(app.reason(m)).font(Type.body(15)).foregroundStyle(Ink.second).fixedSize(horizontal: false, vertical: true).padding(.top, 12)
                        HStack(spacing: 12) {
                            Button("Start, about \(m.candidate.minutes) min") { app.open(m.id) }.buttonStyle(PrimaryButton()).keyboardShortcut(.defaultAction)
                            Button("Why this?") { why = true }.buttonStyle(QuietButton()).popover(isPresented: $why, arrowEdge: .bottom) { WhyThis(r: m) { skipped.insert(m.id); why = false } }
                            Button("Something else") { withAnimation(.settle) { _ = skipped.insert(m.id) } }.buttonStyle(BareButton()).font(Type.body(13))
                        }.padding(.top, 22)
                    } else {
                        Text(skipped.isEmpty ? "Nothing is due" : "That is everything for \(app.settings.minutes) minutes").font(Type.display(34)).fixedSize(horizontal: false, vertical: true)
                        Text("Open the Playground and make something, or choose a longer session.").font(Type.body(15)).foregroundStyle(Ink.second).padding(.top, 10)
                        if !skipped.isEmpty { Button("Show them again") { skipped = [] }.buttonStyle(QuietButton()).padding(.top, 16) }
                    }
                    Spacer(minLength: 24)
                    VStack(alignment: .leading, spacing: 2) {
                        ForEach(plan.filter { $0.id != main?.id }.prefix(3)) { r in line(kind(r.candidate.slot), r.candidate.title, r.candidate.minutes) { app.open(r.id) } }
                        if let b = build { line("Build", b.title, b.minutes) { app.open(b.id) } }
                        if let w = weak { line("Repair", w.title, w.minutes) { app.open(w.id) } }
                        line("Continue", app.studio.tabs.max { $0.updated < $1.updated }?.title ?? "Playground", nil) { app.route = .playground }
                    }.padding(.leading, -12)
                    HStack(spacing: 14) { Text("I have").font(Type.body(13)).foregroundStyle(Ink.second); Tabs(items: [5, 15, 30, 60, 90].map { ($0, "\($0)") }, selection: $app.settings.minutes); Text("minutes").font(Type.body(13)).foregroundStyle(Ink.second); Button("Plan the week") { app.tabs["progress"] = "Plan"; app.route = .progress }.buttonStyle(BareButton()).font(Type.body(13)) }.padding(.top, 20)
                }.frame(width: 430, alignment: .leading).padding(.leading, 44).padding(.top, 60).padding(.bottom, 34)
            }
        } else { MissingContent() }
    }
    private func line(_ k: String, _ t: String, _ m: Int?, _ f: @escaping () -> Void) -> some View { Button(action: f) { HStack(spacing: 14) { Text(k).font(Type.body(13)).foregroundStyle(Ink.third).frame(width: 62, alignment: .leading); Text(t).font(Type.body(14)).lineLimit(1); Spacer(); if let m { Text("\(m) min").font(Type.body(12)).monospacedDigit().foregroundStyle(Ink.third) } } }.buttonStyle(RowButton()) }
    private func kind(_ s: Candidate.Slot) -> String { switch s { case .recall: "Recall"; case .repair: "Repair"; case .new: "Learn"; case .transfer: "Transfer" } }
}
/// The arithmetic behind a recommendation, with everything that was assumed.
struct WhyThis: View {
    @Environment(AppModel.self) private var app
    let r: Recommendation; let skip: () -> Void
    var body: some View {
        let w = app.settings.scheduler.weights
        VStack(alignment: .leading, spacing: 14) {
            Text("Score \(r.score.formatted(.number.precision(.fractionLength(0...1)))) of 100").font(Type.body(15, .semibold))
            Grid(alignment: .leading, horizontalSpacing: 14, verticalSpacing: 8) {
                ForEach(Array(Recommendation.names.enumerated()), id: \.offset) { i, n in GridRow {
                    Text(n); GeometryReader { g in ZStack(alignment: .leading) { Capsule(style: .circular).fill(Ink.fill); Capsule(style: .circular).fill(Ink.ion).frame(width: max(2, g.size.width * r.factors[i])) } }.frame(width: 110, height: 5)
                    Text("\(r.factors[i].formatted(.number.precision(.fractionLength(0...2)))) × \(w[i].formatted())").monospacedDigit().foregroundStyle(Ink.second); Text(r.assumed.contains(n) ? "no history yet" : "").foregroundStyle(Ink.third)
                } }
            }.font(Type.body(12))
            if let l = app.skills[r.candidate.skill]?.log.last { Text(l.text).font(Type.body(12)).foregroundStyle(Ink.second).fixedSize(horizontal: false, vertical: true) }
            HStack { Button("Not today") { app.deferSkill(r.candidate.skill, days: 1); skip() }.buttonStyle(QuietButton()); Button("Skip once") { skip() }.buttonStyle(BareButton()); Spacer() }.font(Type.body(13))
            Text("Version \(SchedulerSettings.version). You can change the weights in Settings.").font(Type.body(11)).foregroundStyle(Ink.third)
        }.padding(20).frame(width: 380)
    }
}
extension AppModel {
    func deferSkill(_ k: String, days: Int) { try? profile.record("defer", subject: k, Profile.Deferral(skill: k, until: Scheduler.due(after: now, days: days, zone: zone), at: now, reason: "Asked for later")); refresh() }
    func resetSkill(_ k: String) { try? profile.record("resetSkill", subject: k, Profile.Deferral(skill: k, until: now, at: now, reason: "Started again")); refresh() }
    /// A skill that lapsed or needed help, matched with an unsolved problem.
    var weakest: ContentIndex.E? {
        guard let c = content else { return nil }
        let done = Set(attempts.filter { $0.outcome == .passed }.map(\.item))
        let w = skills.values.filter { $0.status == .needsReview || $0.status == .assisted || ($0.status == .learning && $0.attempts > 0) }.sorted { ($0.gap, $1.skill) > ($1.gap, $0.skill) }
        for s in w { if let e = c.index.exercises.first(where: { $0.skill == s.skill && !done.contains($0.id) && !$0.sealed }) { return e } }
        return nil
    }
}

extension AppModel {
    /// Why this item, in a sentence.
    func reason(_ r: Recommendation) -> String {
        let c = r.candidate, st = skills[c.skill]
        switch c.slot {
        case .new: return attempts.isEmpty ? "Your first step. It takes a few minutes and ends with something you wrote yourself." : "The next idea on your path. " + (content?.lessonByID[c.id]?.objective ?? "")
        case .recall: let d = c.due.map { Scheduler.daysOverdue($0, now: now, zone: zone) } ?? 0; return "You solved this kind of problem \(st?.lastIndependent.map { "on \($0.formatted(.dateTime.day().month(.wide)))" } ?? "before"). It is \(d <= 0 ? "due today" : "\(d) day\(d == 1 ? "" : "s") past due"), so try a new one from memory."
        case .repair: return "This slipped last time. A different example will show whether it has settled."
        case .transfer: return "You can do this in the form you learned it. This asks for the same idea in an unfamiliar setting."
        }
    }
}
