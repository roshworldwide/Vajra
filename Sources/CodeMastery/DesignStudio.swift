import Charts
import MasteryCore
import SwiftUI

struct DesignDoc: Codable, Equatable, Identifiable {
    var id = UUID().uuidString, title = "Untitled design", brief = "", simplest = "", model = "", api = "", flow = "", alternatives = "", failure = "", cost = "", signals = "", rollout = "", broke: [Int: Bool] = [:], twist = "", summary = ""
    var people = 20_000.0, perDay = 12.0, peak = 15.0, bytes = 2000.0, days = 30.0, copies = 1.0
}
struct DesignView: View {
    @Environment(AppModel.self) private var app
    enum Tab: String, CaseIterable { case design = "Design", incident = "Incidents", queue = "Lost message", service = "Under load", rollout = "Rollout", bridge = "Bridges" }
    private var tab: Binding<Tab> { app.tab("design", .design) }
    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            Tabs(items: Tab.allCases.map { ($0, $0.rawValue) }, selection: tab).padding(.leading, app.lead(40)).padding(.top, 18).padding(.bottom, 6)
            switch tab.wrappedValue { case .design: DesignDesk(); case .incident: Shelf(items: app.extras.incidents, title: \.title, empty: "Incidents arrive with the extra library.") { IncidentView(x: $0) }; case .queue: QueueRoom(); case .service: ServiceRoom(); case .rollout: RolloutRoom(); case .bridge: Shelf(items: app.extras.bridges, title: { "\($0.idea) → \($0.task)" }, empty: "Bridges arrive with the extra library.") { BridgeView(b: $0) } }
        }.frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
    }
}
/// A plain amount that you can type or nudge.
struct Amount: View { let label: String; @Binding var value: Double; var unit = ""
    var body: some View { VStack(alignment: .leading, spacing: 3) { Text(label).font(Type.body(12)).foregroundStyle(Ink.second); HStack(alignment: .firstTextBaseline, spacing: 5) { TextField(label, value: $value, format: .number).textFieldStyle(.plain).font(Type.display(20)).monospacedDigit().frame(width: 104); if !unit.isEmpty { Text(unit).font(Type.body(12)).foregroundStyle(Ink.third) } } } } }

struct DesignDesk: View {
    @Environment(AppModel.self) private var app
    @State private var all: [DesignDoc] = []
    @State private var pick: String?
    var body: some View {
        HStack(spacing: 0) {
            ScrollView { VStack(alignment: .leading, spacing: 0) {
                Button { let d = DesignDoc(); all.append(d); pick = d.id } label: { Label("Blank design", systemImage: "plus").font(Type.body(13)) }.buttonStyle(RowButton())
                ForEach(all) { d in Button { pick = d.id } label: { Text(d.title).font(Type.body(13.5, pick == d.id ? .semibold : .regular)) }.buttonStyle(RowButton(selected: pick == d.id)) }
                let fresh = app.extras.briefs.filter { b in !all.contains { $0.brief == b.id } }; if !fresh.isEmpty { Text("Briefs").font(Type.body(12, .medium)).foregroundStyle(Ink.second).padding(.leading, 12).padding(.top, 16).padding(.bottom, 4); ForEach(fresh) { b in Button { var d = DesignDoc(); d.title = b.title; d.brief = b.id; d.people = b.people; d.perDay = b.per_day; d.peak = b.peak; d.bytes = b.bytes; d.days = b.days; all.append(d); pick = d.id } label: { Text(b.title).font(Type.body(13.5)).foregroundStyle(Ink.second) }.buttonStyle(RowButton()) } }
            }.padding(12) }.frame(width: 230)
            if let i = all.firstIndex(where: { $0.id == pick }) { ScrollView { page($all[i]).padding(36).frame(maxWidth: 800, alignment: .leading).frame(maxWidth: .infinity, alignment: .leading) }.hairline(.leading).id(all[i].id) } else { EmptyNote(title: "Start with the simplest thing that could work", detail: "Pick a brief or bring your own. Add machinery only when a number says you need it.").frame(maxWidth: .infinity, maxHeight: .infinity) }
        }.onAppear { all = app.profile.get("designs", [DesignDoc]()); pick = pick ?? all.first?.id }.onChange(of: all) { app.profile.set("designs", all) }
    }
    private func page(_ d: Binding<DesignDoc>) -> some View {
        let b = app.extras.briefs.first { $0.id == d.wrappedValue.brief }, v = d.wrappedValue; var c = Capacity(); c.people = v.people; c.perDay = v.perDay; c.peakFactor = v.peak; c.bytesPerRequest = v.bytes; c.days = v.days; c.replicas = v.copies
        return VStack(alignment: .leading, spacing: 20) {
            TextField("Title", text: d.title).textFieldStyle(.plain).font(Type.display(28)); if let b { Markdown(b.brief, size: 15); Text("Ask before you draw").font(Type.body(14, .semibold)); ForEach(b.ask, id: \.self) { Rich("• " + $0, 14).foregroundStyle(Ink.second) } }
            Text("What are the numbers?").font(Type.body(16, .semibold))
            FlowMarksLayout(spacing: 22) { Amount(label: "Active people", value: d.people); Amount(label: "Requests each, a day", value: d.perDay); Amount(label: "Peak over average", value: d.peak, unit: "×"); Amount(label: "Stored for each request", value: d.bytes, unit: "bytes"); Amount(label: "Kept for", value: d.days, unit: "days"); Amount(label: "Copies", value: d.copies) }
            CapacityMath(c: c)
            Writing(label: "The simplest design that could work", text: d.simplest, lines: 5)
            if v.simplest.count > 60 {
                Writing(label: "What are the things, and what must always be true about them?", text: d.model, lines: 4); Writing(label: "Two example requests with their answers", text: d.api, lines: 5, mono: true); Writing(label: "How data moves, one step per line", text: d.flow, lines: 5); FlowDrawing(text: v.flow)
                Writing(label: "One alternative, and why you did not choose it", text: d.alternatives, lines: 4); Writing(label: "What breaks first, and what people see when it does", text: d.failure, lines: 4); Writing(label: "What it costs to run, in money and attention", text: d.cost, lines: 3); Writing(label: "How will you know it works?", text: d.signals, lines: 3); Writing(label: "How it goes out, and how it comes back", text: d.rollout, lines: 3)
                if let b { Text("Then something changed").font(Type.body(16, .semibold)); Markdown(b.twist, size: 15); Text("Which assumption broke?").font(Type.body(14)).foregroundStyle(Ink.second); ChoiceList(items: b.broke, picked: d.broke); Writing(label: "What you would change now", text: d.twist, lines: 4); Disclosure(title: "One simple design", text: b.simplest); Text("Read it once more for these").font(Type.body(14, .semibold)); ForEach(b.review, id: \.self) { Rich("• " + $0, 14).foregroundStyle(Ink.second) } }
                Writing(label: "Explain it to someone who does not write software", text: d.summary, lines: 3)
            } else { Text("The rest opens once you have written that down.").font(Type.body(13)).foregroundStyle(Ink.third) }
            Text("There is no automatic grade for a design. Naming a technology is not a reason for it.").font(Type.body(12)).foregroundStyle(Ink.third)
        }
    }
}
struct CapacityMath: View { let c: Capacity
    private func n(_ x: Double, _ d: Int = 2) -> String { x.formatted(.number.precision(.fractionLength(0...d))) }
    var body: some View { Grid(alignment: .leading, horizontalSpacing: 22, verticalSpacing: 8) {
        row("In a day", "\(n(c.people)) × \(n(c.perDay))", "\(n(c.requestsPerDay)) requests"); row("Average", "\(n(c.requestsPerDay)) ÷ 86,400", "\(n(c.meanPerSecond)) a second"); row("Peak, assumed", "\(n(c.meanPerSecond)) × \(n(c.peakFactor))", "\(n(c.peakPerSecond)) a second")
        row("Stored", "\(n(c.requestsPerDay)) × \(n(c.bytesPerRequest)) × \(n(c.days))\(c.replicas == 1 ? "" : " × \(n(c.replicas))")", "\(n(c.decimalGB)) GB, or \(n(c.binaryGiB)) GiB"); row("Traffic at peak", "\(n(c.peakPerSecond)) × \(n(c.bytesPerRequest)) × 8", "\(n(c.peakMegabitsPerSecond)) megabits a second")
    }.padding(18).background(RoundedRectangle(cornerRadius: 16).fill(Ink.fill)) }
    private func row(_ a: String, _ b: String, _ c: String) -> some View { GridRow { Text(a).font(Type.body(13)).foregroundStyle(Ink.second); Text(b).font(Type.code(12)).foregroundStyle(Ink.third); Text(c).font(Type.body(14, .medium)).monospacedDigit().contentTransition(.numericText()) } } }
/// Draws “A -> B: note” lines as boxes and arrows. The text itself is the accessible version.
struct FlowDrawing: View { let text: String
    var body: some View { let steps = text.split(separator: "\n").compactMap { l -> (String, String, String)? in let p = l.replacing("→", with: "->").components(separatedBy: "->"); guard p.count == 2 else { return nil }; let q = p[1].split(separator: ":", maxSplits: 1).map { $0.trimmingCharacters(in: .whitespaces) }; return (p[0].trimmingCharacters(in: .whitespaces), q.first ?? "", q.count > 1 ? q[1] : "") }
        if !steps.isEmpty { ScrollView(.horizontal) { VStack(alignment: .leading, spacing: 10) { ForEach(Array(steps.enumerated()), id: \.offset) { _, s in HStack(spacing: 0) { box(s.0); VStack(spacing: 2) { Text(s.2.isEmpty ? " " : s.2).font(Type.body(11)).foregroundStyle(Ink.second); HStack(spacing: 0) { Rectangle().fill(Ink.ion).frame(height: 1.2); Image(systemName: "chevron.right").font(.system(size: 9, weight: .bold)).foregroundStyle(Ink.ion).padding(.leading, -4) } }.frame(minWidth: 110).fixedSize(horizontal: true, vertical: false).padding(.horizontal, 6).padding(.bottom, 14); box(s.1) } } } }.accessibilityHidden(true) } else { Text("Write lines like: phone -> server: save booking").font(Type.body(12)).foregroundStyle(Ink.third) } }
    private func box(_ t: String) -> some View { Text(t).font(Type.body(13, .medium)).padding(.horizontal, 14).padding(.vertical, 9).background(RoundedRectangle(cornerRadius: 11).strokeBorder(Ink.line)).background(RoundedRectangle(cornerRadius: 11).fill(Ink.fill)) } }
struct ChoiceList: View { let items: [Extras.Choice]; @Binding var picked: [Int: Bool]
    var body: some View { VStack(alignment: .leading, spacing: 0) { ForEach(Array(items.enumerated()), id: \.offset) { i, c in Button { withAnimation(.settle) { picked[i] = true } } label: { VStack(alignment: .leading, spacing: 4) { HStack(alignment: .firstTextBaseline, spacing: 11) { Image(systemName: picked[i] == nil ? "circle" : c.right ? "checkmark.circle.fill" : "xmark.circle.fill").foregroundStyle(picked[i] == nil ? Ink.third : c.right ? Ink.pass : Ink.fail); Rich(c.text, 14.5).multilineTextAlignment(.leading) }; if picked[i] != nil { Rich(c.why, 13).foregroundStyle(Ink.second).multilineTextAlignment(.leading).padding(.leading, 26) } } }.buttonStyle(RowButton(selected: picked[i] != nil)) } }.padding(.leading, -12) } }

// MARK: Incidents
struct IncidentState: Codable, Equatable { var clues = 3, impact: [Int: Bool] = [:], moves: [String] = [], cause: [Int: Bool] = [:], verify: [Int: Bool] = [:], prevent: [Int: Bool] = [:], plain = "", tech = "", owner = "", proof = "", done = false }
struct IncidentView: View {
    @Environment(AppModel.self) private var app
    let x: Extras.Incident
    @State private var s = IncidentState()
    private var mitigated: Bool { s.moves.contains { m in x.moves.first { $0.id == m }.map { $0.stage == "mitigate" && $0.good } ?? false } }
    var body: some View {
        ScrollView { VStack(alignment: .leading, spacing: 20) {
            Text(x.title).font(Type.display(28)); Text("Simulated").font(Type.body(12)).foregroundStyle(Ink.third); Markdown(x.brief, size: 15)
            LazyVGrid(columns: [GridItem(.adaptive(minimum: 230), spacing: 14)], spacing: 14) { ForEach(x.series, id: \.name) { q in VStack(alignment: .leading, spacing: 8) { HStack(alignment: .firstTextBaseline) { Text(q.name).font(Type.body(13)); Spacer(); Text("\((q.values.last ?? 0).formatted()) \(q.unit)").font(Type.body(13, .semibold)).monospacedDigit() }; Chart(Array(q.values.enumerated()), id: \.offset) { LineMark(x: .value("Time", $0.offset), y: .value(q.unit, $0.element)).foregroundStyle(Ink.ion).interpolationMethod(.monotone) }.chartXAxis(.hidden).chartYAxis { AxisMarks(values: .automatic(desiredCount: 3)) { AxisValueLabel().font(Type.body(10)) } }.frame(height: 80).accessibilityLabel("\(q.name): from \(q.values.first?.formatted() ?? "") to \(q.values.last?.formatted() ?? "") \(q.unit)") }.padding(14).background(RoundedRectangle(cornerRadius: 14).fill(Ink.fill)) } }
            VStack(alignment: .leading, spacing: 0) { ForEach(x.clues.prefix(s.clues)) { c in HStack(alignment: .firstTextBaseline, spacing: 14) { Text(c.at).font(Type.code(12)).foregroundStyle(Ink.third).frame(width: 54, alignment: .leading); Text(c.kind).font(Type.body(12)).foregroundStyle(Ink.second).frame(width: 64, alignment: .leading); Rich(c.text, 14).textSelection(.enabled); if s.done && c.noise { Text("Noise").font(Type.body(11)).foregroundStyle(Ink.third) } }.padding(.vertical, 6) }; if s.clues < x.clues.count { Button("Look further") { withAnimation(.settle) { s.clues += 2 } }.buttonStyle(QuietButton()).padding(.top, 8) } }
            head("Who is affected, and how badly?"); ChoiceList(items: x.impact, picked: $s.impact)
            head("What do you do?"); Text("You may stop the harm before you know the cause.").font(Type.body(13)).foregroundStyle(Ink.second)
            VStack(alignment: .leading, spacing: 0) { ForEach(x.moves) { m in let used = s.moves.contains(m.id); Button { if !used { withAnimation(.settle) { s.moves.append(m.id); if m.stage == "investigate" { s.clues = min(x.clues.count, s.clues + 1) } } } } label: { VStack(alignment: .leading, spacing: 4) { HStack { Rich(m.title, 14.5); Spacer(); Text(m.reversible ? "Can be undone" : "Cannot be undone").font(Type.body(11.5)).foregroundStyle(m.reversible ? Ink.third : Ink.warn) }; if used { Rich(m.result, 13).foregroundStyle(m.good ? Ink.pass : Ink.warn).multilineTextAlignment(.leading) } } }.buttonStyle(RowButton(selected: used)) } }.padding(.leading, -12)
            if mitigated {
                head("Did it work?"); ChoiceList(items: x.verify, picked: $s.verify); head("What was the cause?"); ChoiceList(items: x.cause, picked: $s.cause); head("What stops it from happening again?"); ChoiceList(items: x.prevention, picked: $s.prevent)
                Writing(label: "Tell the people affected, in plain words", text: $s.plain, lines: 3); Writing(label: "For the next maintainer: timeline, cause, evidence and what you are still unsure of", text: $s.tech, lines: 5)
                HStack(spacing: 14) { TextField("Who owns the prevention (a role)", text: $s.owner); TextField("When and how it will be checked", text: $s.proof) }.textFieldStyle(.roundedBorder).font(Type.body(13))
                Button("Close the incident") { withAnimation(.settle) { s.done = true }; try? app.profile.record("incident", subject: x.id, ["moves": s.moves.joined(separator: ","), "plain": s.plain, "technical": s.tech, "owner": s.owner, "check": s.proof]) }.buttonStyle(PrimaryButton()).disabled(s.plain.count < 40 || s.tech.count < 60 || s.owner.isEmpty || s.proof.isEmpty)
                if s.done { head("One good summary"); Markdown(x.model_summary, size: 14.5); head("A test that would have caught it"); CodeBlock(code: x.test, language: "python") { _, c in Task { let r = await Runner.shared.execute(RunRequest(session: "incident", document: "test", language: "python", source: c)); app.toast = r.stdout.trimmingCharacters(in: .whitespacesAndNewlines) } }; head("A week later"); Markdown(x.followup, size: 14.5); Button("Start this incident again") { s = IncidentState() }.buttonStyle(QuietButton()) }
            } else if s.moves.count > 2 { Text("People are still affected. What could you undo right now?").font(Type.body(14)).foregroundStyle(Ink.warn) }
        }.padding(36).frame(maxWidth: 820, alignment: .leading).frame(maxWidth: .infinity, alignment: .leading) }.onAppear { s = app.profile.get("incident.\(x.id)", IncidentState()) }.onChange(of: s) { app.profile.set("incident.\(x.id)", s) }
    }
    private func head(_ t: String) -> some View { Text(t).font(Type.body(16, .semibold)).padding(.top, 6) }
}

// MARK: The acknowledgement that never arrived
struct QueueRoom: View {
    @Environment(AppModel.self) private var app
    @State private var way = QueueSim.Strategy.naive
    @State private var crash = QueueSim.Crash.beforeAck
    @State private var sim = QueueSim(.naive)
    @State private var guess = ""
    @State private var played = false
    @State private var more = ""
    var body: some View {
        ScrollView { VStack(alignment: .leading, spacing: 18) {
            Text("The acknowledgement that never arrived").font(Type.display(28)).fixedSize(horizontal: false, vertical: true)
            Text("You own a counter of finished study sessions. Each session should count once. The queue may deliver a message again, and the worker may stop at any moment.").font(Type.body(15)).foregroundStyle(Ink.second).fixedSize(horizontal: false, vertical: true)
            Text("Session A arrives and is saved. The worker stops before it says so. It restarts. A arrives again. B arrives. B arrives once more.").font(Type.body(15)).fixedSize(horizontal: false, vertical: true)
            if !played { HStack { TextField("What does the counter show?", text: $guess).textFieldStyle(.plain).font(Type.display(22)).foregroundStyle(Ink.ion).frame(width: 380).padding(.bottom, 6).hairline(.bottom).onSubmit(play); Button("Play it") { play() }.buttonStyle(QuietButton()) } }
            else {
                HStack(alignment: .firstTextBaseline, spacing: 18) { Text("\(sim.count)").font(Type.display(96, .ultraLight)).foregroundStyle(sim.count == 2 ? Ink.pass : Ink.fail).contentTransition(.numericText()); VStack(alignment: .leading, spacing: 4) { Text(sim.count == 2 ? "Two sessions, counted once each." : "Two sessions happened."); if !guess.isEmpty { Text("You said \(guess).") } }.font(Type.body(15)).foregroundStyle(Ink.second) }
                VStack(alignment: .leading, spacing: 5) { ForEach(Array(sim.log.enumerated()), id: \.offset) { i, l in HStack(alignment: .firstTextBaseline, spacing: 12) { Text("\(i + 1)").font(Type.code(12)).foregroundStyle(Ink.third).frame(width: 20, alignment: .trailing); Text(l).font(Type.body(14)) } } }
                Text("Change how the worker remembers").font(Type.body(15, .semibold)); FlowMarksLayout(spacing: 8) { ForEach(QueueSim.Strategy.allCases, id: \.self) { w in Button(w.title) { way = w; play() }.buttonStyle(QuietButton(tint: way == w ? Ink.ion : Ink.text)) } }
                Text("Stop it somewhere else").font(Type.body(15, .semibold)); FlowMarksLayout(spacing: 8) { ForEach(QueueSim.Crash.allCases, id: \.self) { c in Button(c.title) { crash = c; play() }.buttonStyle(QuietButton(tint: crash == c ? Ink.ion : Ink.text)) } }
                HStack { Button("Send A again with different content") { withAnimation(.settle) { let r = sim.deliver("A", payload: "other"); more = r == .conflict ? "The same id carried different content. This worker reports it instead of guessing." : "This worker did not notice that the content changed." } }.buttonStyle(QuietButton()); Button("Send a new session, C") { withAnimation(.settle) { sim.deliver("C") } }.buttonStyle(QuietButton()) }; if !more.isEmpty { Text(more).font(Type.body(14)).foregroundStyle(Ink.second) }
                if way == .transactional && sim.count >= 2 { VStack(alignment: .leading, spacing: 8) { Text("Now the effect happens in someone else's service").font(Type.body(15, .semibold)); Text("Why does this argument stop working?").font(Type.body(14)).foregroundStyle(Ink.second); Disclosure(title: "Think first, then open", text: "The receipt and the effect no longer share one transaction. After a lost reply you cannot know whether the effect happened. You need a key the other service promises to treat once, or a way to ask it later what it did, and an honest “unknown” state until then. Without one of those, nobody can promise exactly once.") } }
            }
        }.padding(36).frame(maxWidth: 780, alignment: .leading).frame(maxWidth: .infinity, alignment: .leading) }
    }
    private func play() { withAnimation(.settle) { var q = QueueSim(way); q.deliver("A", crash: crash); if crash != .none { q.restart() }; if crash != .none || true { q.deliver("A") }; q.deliver("B"); q.deliver("B"); sim = q; played = true; more = "" } }
}

// MARK: Load and rollout
struct ServiceRoom: View {
    @State private var c = ServiceSim.Config()
    @State private var out = ServiceSim.run(.init())
    var body: some View {
        ScrollView { VStack(alignment: .leading, spacing: 20) {
            Text("What people feel under load").font(Type.display(28)); Text("Simulated with a fixed seed. These are not measurements of your Mac.").font(Type.body(13)).foregroundStyle(Ink.second)
            let l = out.latencies, p = { (q: Double) in Stats.percentile(l, q).map { "\(Int($0)) ms" } ?? "–" }
            HStack(alignment: .firstTextBaseline, spacing: 34) { big(p(50), "half are faster"); big(p(95), "19 of 20 are faster"); big(p(99), "99 of 100 are faster"); big((Double(out.ok) / Double(max(1, out.ok + out.failed))).formatted(.percent.precision(.fractionLength(0...2))), "answered") }
            Chart { ForEach(out.ticks) { t in LineMark(x: .value("Second", t.id), y: .value("ms", t.p95), series: .value("s", "19 of 20")).foregroundStyle(Ink.ion); LineMark(x: .value("Second", t.id), y: .value("ms", t.p50), series: .value("s", "half")).foregroundStyle(Ink.ice) } }.chartYAxisLabel("milliseconds").frame(height: 170).accessibilityLabel("Time to answer over \(c.seconds) seconds")
            Chart(out.ticks) { t in AreaMark(x: .value("Second", t.id), y: .value("Waiting", t.depth)).foregroundStyle(Ink.peach.opacity(0.4)); BarMark(x: .value("Second", t.id), y: .value("Failed", -(t.rejected + t.timedOut))).foregroundStyle(Ink.fail) }.chartYAxisLabel("waiting above, failed below").frame(height: 110)
            FlowMarksLayout(spacing: 24) { knob("Arrivals a second", $c.arrivalsPerSecond, 1...200); knob("Work for each, ms", $c.serviceMs, 5...400); knob("Give up after, ms", $c.timeoutMs, 100...5000); knob("Cold start, ms", $c.coldStartMs, 0...3000)
                Stepper("Workers: \(c.workers)", value: $c.workers, in: 1...32); Stepper("Retries: \(c.retries)", value: $c.retries, in: 0...5); Stepper("Waiting room: \(c.queueLimit)", value: $c.queueLimit, in: 0...1000, step: 20); Toggle("Dependency down for 10 seconds", isOn: Binding(get: { c.outageStart >= 0 }, set: { c.outageStart = $0 ? 20 : -1; c.outageEnd = $0 ? 30 : -1 })).toggleStyle(.checkbox) }.font(Type.body(13))
            let busy = c.arrivalsPerSecond * c.serviceMs / 1000 / Double(c.workers); Text("The workers are asked for \(busy.formatted(.percent.precision(.fractionLength(0)))) of what they can do. \(busy >= 1 ? "The line can only grow." : busy > 0.8 ? "Small bursts already cause long waits." : "There is room for bursts.") \(c.retries > 0 ? "\(out.attempts) attempts were made for \(out.ok + out.failed) requests." : "")").font(Type.body(14)).foregroundStyle(Ink.second).fixedSize(horizontal: false, vertical: true)
        }.padding(36).frame(maxWidth: 860, alignment: .leading).frame(maxWidth: .infinity, alignment: .leading) }.onChange(of: c) { withAnimation(.settle) { out = ServiceSim.run(c) } }
    }
    private func big(_ a: String, _ b: String) -> some View { VStack(alignment: .leading, spacing: 2) { Text(a).font(Type.display(30, .ultraLight)).monospacedDigit().contentTransition(.numericText()); Text(b).font(Type.body(12)).foregroundStyle(Ink.second) } }
    private func knob(_ t: String, _ v: Binding<Double>, _ r: ClosedRange<Double>) -> some View { VStack(alignment: .leading, spacing: 2) { Text("\(t): \(Int(v.wrappedValue))"); Slider(value: v, in: r).frame(width: 190).accessibilityLabel(t) } }
}
struct RolloutRoom: View {
    @State private var a = (ok: 9990.0, all: 10000.0)
    @State private var b = (ok: 994.0, all: 1000.0)
    @State private var goal = 99.9
    @State private var seen = (all: 100_000.0, bad: 120.0)
    var body: some View {
        let r = Rollout.compare(baselineOK: Int(a.ok), baselineTotal: Int(a.all), candidateOK: Int(b.ok), candidateTotal: Int(b.all)), e = ErrorBudget(objective: goal / 100, total: Int(seen.all), failures: Int(seen.bad))
        ScrollView { VStack(alignment: .leading, spacing: 20) {
            Text("Should it go further?").font(Type.display(28)); HStack(spacing: 34) { Amount(label: "Current version, good", value: $a.ok); Amount(label: "of", value: $a.all); Amount(label: "New version, good", value: $b.ok); Amount(label: "of", value: $b.all) }
            Text(["proceed": "Go on", "halt": "Stop and go back", "inconclusive": "Too early to tell"][r.0.rawValue] ?? "").font(Type.display(44, .ultraLight)).foregroundStyle(r.0 == .proceed ? Ink.pass : r.0 == .halt ? Ink.fail : Ink.warn).contentTransition(.opacity); Text(r.1).font(Type.body(15)).foregroundStyle(Ink.second).fixedSize(horizontal: false, vertical: true)
            Text("How much failure is allowed?").font(Type.body(17, .semibold)).padding(.top, 14); HStack(spacing: 34) { Amount(label: "Promise", value: $goal, unit: "% succeed"); Amount(label: "Requests that count", value: $seen.all); Amount(label: "Failures so far", value: $seen.bad) }
            Text("\(e.allowed.formatted()) failures are allowed. \(e.met ? "\(e.remaining.formatted()) are left." : "That is \((-e.remaining).formatted()) too many.") \(e.successRate.formatted(.percent.precision(.fractionLength(0...3)))) succeeded.").font(Type.body(15)).foregroundStyle(e.met ? Ink.text : Ink.fail)
            Text("Decide in advance which requests count and over which days. An average can look fine while one in a hundred people wait ten seconds.").font(Type.body(13)).foregroundStyle(Ink.third).fixedSize(horizontal: false, vertical: true)
        }.padding(36).frame(maxWidth: 820, alignment: .leading).frame(maxWidth: .infinity, alignment: .leading) }
    }
}
/// One idea that is right in a contest and wrong in a product, until its assumption is repaired.
struct BridgeView: View {
    @Environment(AppModel.self) private var app
    let b: Extras.Bridge
    @State private var code: EditorController?
    @State private var out: String?
    @State private var ok = false
    var body: some View {
        ScrollView { VStack(alignment: .leading, spacing: 16) {
            Text(b.idea).font(Type.display(28)); Text(b.task).font(Type.body(16)).foregroundStyle(Ink.second); Rich(b.question, 18).fontWeight(.medium); HStack { if app.content?.exerciseByID[b.exercise] != nil { Button("The contest side") { app.open(b.exercise) }.buttonStyle(QuietButton()) }; if app.content?.labByID[b.lab] != nil { Button("The product side") { app.open(b.lab) }.buttonStyle(QuietButton()) } }
            if let e = code { Text("This was correct for the contest. Repair it for the product.").font(Type.body(14)).foregroundStyle(Ink.second); EditorHost(controller: e).frame(height: 300).background(RoundedRectangle(cornerRadius: 14).fill(Ink.fill.opacity(0.5))).clipShape(RoundedRectangle(cornerRadius: 14)); Button("Check it") { Task { await check(e.text) } }.buttonStyle(QuietButton(tint: Ink.ion)); if let o = out { Text(o).font(Type.code(12.5)).foregroundStyle(ok ? Ink.pass : Ink.second).textSelection(.enabled) } }
            Disclosure(title: "What the model leaves out", text: b.left_out); Disclosure(title: "The other way round", text: b.reverse); if ok { Disclosure2(title: "One repair") { CodeBlock(code: b.repaired, language: "python", onRun: nil) } }
        }.padding(36).frame(maxWidth: 780, alignment: .leading).frame(maxWidth: .infinity, alignment: .leading) }.onAppear { if !b.check.isEmpty, code == nil { let e = EditorController(text: app.profile.get("bridge.\(b.id)", b.broken), language: "python", style: app.settings.editor); e.onChange = { app.profile.set("bridge.\(b.id)", $0) }; code = e } }
    }
    private func check(_ s: String) async { out = "Running"; guard let k = try? await LabBench(id: "bridge", files: ["module.py": s], root: Paths.runs) else { return }; let r = await k.check(b.check, timeout: 15); try? FileManager.default.removeItem(at: k.folder); ok = r.ok; out = BenchModel.text(r); try? app.profile.record("bridge", subject: b.id, ["passed": "\(ok)", "source": digest(s)]) }
}
