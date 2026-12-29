import MasteryCore
import SwiftUI

struct LearnView: View {
    @Environment(AppModel.self) private var app
    @State private var pick = ""
    @State private var sky = SkyState()
    var body: some View {
        if let c = app.content {
            let sel = pick.isEmpty ? app.nextLesson.map { String($0.prefix(3)) } ?? "B00" : pick
            HStack(spacing: 0) {
                ScrollView { VStack(alignment: .leading, spacing: 1) {
                    Text("Solve").font(Type.body(13, .semibold)).foregroundStyle(Ink.second).padding(.leading, 12).padding(.top, 62).padding(.bottom, 6)
                    ForEach(Band.all) { b in row(b, sel) }
                    Text("Build").font(Type.body(13, .semibold)).foregroundStyle(Ink.second).padding(.leading, 12).padding(.top, 22).padding(.bottom, 6)
                    ForEach(Band.strands) { b in row(b, sel) }
                }.padding(.horizontal, 12).padding(.bottom, 30) }.frame(width: 268).scrollIndicators(.never)
                if let b = (Band.all + Band.strands).first(where: { $0.id == sel }) { BandDetail(b: b).id(b.id).frame(maxWidth: .infinity, maxHeight: .infinity).hairline(.leading) }
            }
            .background(alignment: .topTrailing) { if !app.narrow { SkyView(stars: SkyMap.stars(c.index, app: app), state: sky, center: CGPoint(x: 0.80, y: 0.22), scale: 0.42, focus: sel).opacity(0.75).mask(LinearGradient(stops: [.init(color: .clear, location: 0.42), .init(color: .black, location: 0.8)], startPoint: .leading, endPoint: .trailing)).allowsHitTesting(false).ignoresSafeArea() } }
        } else { MissingContent() }
    }
    private func row(_ b: Band, _ sel: String) -> some View {
        let ls = app.content!.index.lessons.filter { $0.group == b.id }, n = ls.count { app.lessonDone($0.id) }
        return Button { withAnimation(.settle) { pick = b.id } } label: {
            HStack { VStack(alignment: .leading, spacing: 1) { Text(b.title).font(Type.body(14, sel == b.id ? .semibold : .regular)); Text(b.target).font(Type.body(11)).foregroundStyle(Ink.third) }; Spacer(); if n > 0 { Text("\(n)/\(ls.count)").font(Type.body(11)).monospacedDigit().foregroundStyle(n == ls.count ? Ink.pass : Ink.second) } }
        }.buttonStyle(RowButton(selected: sel == b.id)).accessibilityAddTraits(sel == b.id ? .isSelected : [])
    }
}
struct BandDetail: View {
    @Environment(AppModel.self) private var app
    let b: Band
    var body: some View {
        let c = app.content!, ls = c.index.lessons.filter { $0.group == b.id }, ex = c.index.exercises.filter { $0.group == b.id && !$0.sealed }, xs = c.index.labs.filter { $0.group == b.id }, next = ls.first { !app.lessonDone($0.id) }
        ScrollView {
            VStack(alignment: .leading, spacing: 0) {
                Text(b.target).font(Type.body(13)).foregroundStyle(Ink.second)
                Text(b.title).font(Type.display(38)).padding(.top, 4)
                Text(b.summary).font(Type.body(15)).foregroundStyle(Ink.second).padding(.top, 8).frame(maxWidth: 460, alignment: .leading)
                if let n = next { HStack(spacing: 12) { Button(app.studied(n.id) ? "Continue \(n.title)" : "Start \(n.title)") { app.open(n.id) }.buttonStyle(PrimaryButton()); if b.id.hasPrefix("B"), b.id != "B00" { Button("I know this already") { app.testOut(b.id) }.buttonStyle(BareButton()).font(Type.body(13)) } }.padding(.top, 20) }
                SectionTitle("Lessons").padding(.top, 20)
                ForEach(ls) { l in Button { app.open(l.id) } label: { HStack(spacing: 14) { StatusDot(s: app.skills[l.skill]?.status ?? .new); VStack(alignment: .leading, spacing: 2) { Text(l.title).font(Type.body(15)); Rich(l.objective, 12).foregroundStyle(Ink.third).lineLimit(1) }; Spacer(); if !l.verified { Text("Provisional").font(Type.body(12)).foregroundStyle(Ink.warn) }; Text("\(l.minutes) min").font(Type.body(12)).monospacedDigit().foregroundStyle(Ink.third) } }.buttonStyle(RowButton()) }.padding(.leading, -12)
                if !ex.isEmpty { SectionTitle("Practice"); LazyVGrid(columns: [GridItem(.adaptive(minimum: 250), spacing: 6)], alignment: .leading, spacing: 2) { ForEach(ex) { e in Button { app.open(e.id) } label: { HStack(spacing: 10) { Image(systemName: app.solved(e.id) ? "checkmark" : "circle").font(.system(size: 10)).foregroundStyle(app.solved(e.id) ? Ink.pass : Ink.third); Text(e.title).font(Type.body(13.5)).lineLimit(1) } }.buttonStyle(RowButton()) } }.padding(.leading, -12) }
                if !xs.isEmpty { SectionTitle("Labs"); ForEach(xs) { x in Button { app.open(x.id) } label: { HStack(spacing: 12) { Image(systemName: app.solved(x.id) ? "checkmark" : "circle").font(.system(size: 10)).foregroundStyle(app.solved(x.id) ? Ink.pass : Ink.third); Text(x.sealed && !app.solved(x.id) ? (x.slot == "transfer" ? "A different codebase" : "On your own") : x.title).font(Type.body(14)); Text(labKind(x.slot)).font(Type.body(12)).foregroundStyle(Ink.third); Spacer(); Text("\(x.minutes) min").font(Type.body(12)).monospacedDigit().foregroundStyle(Ink.third) } }.buttonStyle(RowButton()) }.padding(.leading, -12) }
                if b.id.hasPrefix("B") {
                    let k = app.checkpoint(b.id)
                    SectionTitle("Checkpoint")
                    Text(b.evidence.isEmpty ? "" : "What it shows: \(b.evidence.lowercasedFirst).").font(Type.body(14)).foregroundStyle(Ink.second)
                    ForEach(k.reasons, id: \.self) { Text($0).font(Type.body(13)).foregroundStyle(Ink.second).padding(.top, 4) }
                    HStack(spacing: 12) { Button(k.state == .notStarted ? "Try three unseen problems" : "Next set of three") { app.startCheckpoint(b.id) }.buttonStyle(QuietButton()).disabled(k.state == .insufficientItems); Text(["notStarted": "Not started", "building": "In progress", "provisional": "Provisional", "ready": "Ready to move on", "insufficientItems": "Needs new problems"][k.state.rawValue] ?? "").font(Type.body(13)).foregroundStyle(k.state == .ready ? Ink.pass : Ink.third) }.padding(.top, 12)
                }
            }.frame(maxWidth: 780, alignment: .leading).padding(.horizontal, 40).padding(.top, 62).padding(.bottom, 60).frame(maxWidth: .infinity, alignment: .leading)
        }
    }
}
func labKind(_ s: String) -> String { ["reading": "Read", "implement": "Build", "repair": "Repair", "testdesign": "Design a test", "unassisted": "Unassisted", "transfer": "Transfer"][s] ?? s }
extension String { var lowercasedFirst: String { prefix(1).lowercased() + dropFirst() } }
struct StatusDot: View { let s: SkillStatus
    var body: some View { ZStack { Circle().strokeBorder(tint.opacity(s == .new ? 0.6 : 1), lineWidth: 1.4); if s != .new { Circle().trim(from: 0, to: fill).stroke(tint, lineWidth: 4.5).rotationEffect(.degrees(-90)).padding(3.6) } }.frame(width: 14, height: 14).accessibilityLabel(s.title).help(s.title) }
    private var fill: Double { switch s { case .new: 0; case .learning: 0.25; case .assisted: 0.5; case .independent: 0.75; case .retained: 1; case .needsReview: 0.4 } }
    private var tint: Color { switch s { case .new: Ink.third; case .learning: Ink.ice; case .assisted: Ink.peach; case .independent: Ink.ion; case .retained: Ink.pass; case .needsReview: Ink.warn } } }

extension AppModel {
    func solved(_ id: String) -> Bool { attempts.contains { $0.item == id && $0.outcome == .passed } }
    func studied(_ id: String) -> Bool { profile.get("lesson.\(id)", LessonState()).at > 0 }
    /// Moving ahead is always allowed. It is recorded as a choice, not as proof.
    func testOut(_ band: String) { startCheckpoint(band) }
    func checkpoint(_ band: String) -> Checkpoint {
        guard let c = content else { return Checkpoint(state: .notStarted, reasons: []) }
        let mine = attempts.filter { $0.item.hasPrefix(band) && $0.counts }, tries = mine.filter { $0.slot == "checkpoint" }
        // Only the first judged try on each problem in a set counts.
        let sets = Dictionary(grouping: tries, by: \.session).map { k, v in BandProgress.SetResult(k, Dictionary(grouping: v, by: \.item).values.compactMap { $0.min { $0.at < $1.at } }) }.sorted { ($0.attempts.first?.at ?? .distantPast) < ($1.attempts.first?.at ?? .distantPast) }
        let left = c.index.exercises.count { $0.group == band && ["checkpoint", "reserve"].contains($0.slot) && !familiesSeen.contains($0.family) && $0.verified }
        return BandProgress.evaluate(sets: sets, proofs: profile.get("proofs.\(band)", 0), delayed: mine.filter { $0.slot == "transfer" }, needsProof: band >= "B02", eligibleUnseen: left, bypass: band < startBand && sets.isEmpty)
    }
    func startCheckpoint(_ band: String) {
        guard let c = content else { return }
        if let k = contest, !k.finished { toast = "Finish the round you have open first."; route = .arena; return }
        var fam: Set<String> = [], items: [String] = []
        for e in c.index.exercises where e.group == band && ["checkpoint", "reserve"].contains(e.slot) && e.verified && !familiesSeen.contains(e.family) && !fam.contains(e.family) { fam.insert(e.family); items.append(e.id); if items.count == 3 { break } }
        guard items.count == 3 else { toast = "Only \(items.count) unseen problems are left at this level. Practice is open, but a blind check needs three."; return }
        startRound(ContestProfile(id: "checkpoint", title: "Checkpoint: \(Band.all.first { $0.id == band }?.title ?? band)", scoring: .solvedPenalty, minutes: 0, problems: 3), items)
    }
    func startRound(_ p: ContestProfile, _ items: [String]) {
        var k = Contest(profile: p, items: items); k.events = [ContestEvent(at: now, kind: .start)]; contest = k
        for i in items { if let e = content?.exerciseByID[i] { expose(e, "assigned"); resetSolver(i) } }
        route = .arena
    }
}
