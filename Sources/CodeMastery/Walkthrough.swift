import MasteryCore
import SwiftUI

struct TourStepInfo {
    let eyebrow: String
    let title: String
    let detail: String
    let keys: [String]
}

enum Walkthrough {
    static let steps: [TourStepInfo] = [
        TourStepInfo(
            eyebrow: "Welcome to Vajra",
            title: "Change a number. Watch what happens.",
            detail: "Write and run code right here — everything runs on this Mac, and nothing leaves it.",
            keys: ["⌘↩"]
        ),
        TourStepInfo(
            eyebrow: "Live Threads",
            title: "Follow the amber thread",
            detail: "Each result sits level with the line that produced it. Drag the strip below — or use the arrow keys — to rewind any value.",
            keys: ["⌥⌘←", "⌥⌘→", "⌥Space"]
        ),
        TourStepInfo(
            eyebrow: "Visualizer",
            title: "Watch memory move",
            detail: "Step through 23 demos built from real execution. See swaps, indices, and recursion unfold in plain words.",
            keys: []
        ),
        TourStepInfo(
            eyebrow: "Today & Learn",
            title: "One calm next step, every day",
            detail: "Explore 162 lessons, 338 exercises, 72 labs, and 10 projects across 14 bands — with Review, Mistakes, and Notebook offline.",
            keys: []
        ),
        TourStepInfo(
            eyebrow: "Ready to build",
            title: "Your tools. Your Mac. Your pace.",
            detail: "Jump anywhere with Commands, check which compilers are installed here, and tune contrast or text size anytime in Settings.",
            keys: ["⇧⌘P", "⌘,", "⌘B"]
        ),
    ]
}

struct TourProgressBar: View {
    let current: Int
    let total: Int
    var body: some View {
        HStack(spacing: 5) {
            ForEach(0..<total, id: \.self) { i in
                Capsule(style: .circular)
                    .fill(i <= current ? AnyShapeStyle(Ink.ion) : AnyShapeStyle(Ink.fill))
                    .frame(height: 3)
            }
        }
        .accessibilityElement(children: .ignore)
        .accessibilityLabel("Step \(current + 1) of \(total)")
    }
}

struct TourCard: View {
    @Environment(AppModel.self) private var app
    let step: Int
    var body: some View {
        let info = Walkthrough.steps[max(0, min(Walkthrough.steps.count - 1, step))]
        let last = step >= Walkthrough.steps.count - 1
        VStack(alignment: .leading, spacing: 12) {
            HStack(alignment: .center, spacing: 12) {
                Text("\(info.eyebrow.uppercased()) · \(step + 1) OF \(Walkthrough.steps.count)")
                    .font(Type.body(11, .semibold))
                    .tracking(0.8)
                    .foregroundStyle(Ink.ion)
                Spacer(minLength: 8)
                Button("Skip tour") { app.finishTour() }
                    .buttonStyle(BareButton())
                    .font(Type.body(12))
                    .accessibilityLabel("Skip tour")
            }
            TourProgressBar(current: step, total: Walkthrough.steps.count)
            VStack(alignment: .leading, spacing: 5) {
                Text(info.title)
                    .font(Type.display(20, .medium))
                    .fixedSize(horizontal: false, vertical: true)
                    .accessibilityAddTraits(.isHeader)
                Text(info.detail)
                    .font(Type.body(13))
                    .foregroundStyle(Ink.second)
                    .fixedSize(horizontal: false, vertical: true)
            }
            HStack(spacing: 10) {
                if !info.keys.isEmpty {
                    HStack(spacing: 6) {
                        ForEach(info.keys, id: \.self) { Key($0) }
                    }
                }
                Spacer(minLength: 8)
                if step > 0 {
                    Button("Back") { app.moveTour(-1) }
                        .buttonStyle(QuietButton())
                }
                Button(last ? "Start coding" : "Next") {
                    if last { app.finishTour() } else { app.moveTour(1) }
                }
                .buttonStyle(PrimaryButton())
            }
        }
        .padding(.horizontal, 22)
        .padding(.vertical, 18)
        .frame(maxWidth: 560)
        .background(RoundedRectangle(cornerRadius: 24, style: .continuous).fill(Ink.raised.opacity(0.97)))
        .overlay(RoundedRectangle(cornerRadius: 24, style: .continuous).strokeBorder(Ink.line))
        .shadow(color: .black.opacity(0.38), radius: 30, y: 12)
        .onKeyPress(.escape) { app.finishTour(); return .handled }
        .transition(.move(edge: .bottom).combined(with: .opacity))
    }
}
