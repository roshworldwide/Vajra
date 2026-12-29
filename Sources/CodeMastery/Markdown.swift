import AppKit
import MasteryCore
import SwiftUI

/// A small, safe Markdown renderer: text, headings, lists, checklists, tables, quotes, rules and code that can run.
struct Markdown: View {
    enum Block { case heading(Int, String), text(String), list([(Int, String, Bool?)]), code(String, String), quote(String), table([[String]]), rule, image(String, String) }
    let blocks: [Block]
    var onLink: ((String) -> Void)?, onRun: ((String, String) -> Void)?
    var size: CGFloat = 15
    init(_ s: String, size: CGFloat = 15, onLink: ((String) -> Void)? = nil, onRun: ((String, String) -> Void)? = nil) { blocks = Self.parse(s); self.size = size; self.onLink = onLink; self.onRun = onRun }
    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            ForEach(Array(blocks.enumerated()), id: \.offset) { _, b in
                switch b {
                case .heading(let n, let t): inline(t).font(n == 1 ? Type.display(24) : n == 2 ? Type.body(18, .semibold) : Type.body(15, .semibold)).padding(.top, n == 1 ? 4 : 10).accessibilityAddTraits(.isHeader)
                case .text(let t): inline(t).font(Type.body(size)).lineSpacing(5)
                case .list(let l): VStack(alignment: .leading, spacing: 6) { ForEach(Array(l.enumerated()), id: \.offset) { i, x in HStack(alignment: .firstTextBaseline, spacing: 9) { if let c = x.2 { Image(systemName: c ? "checkmark.circle.fill" : "circle").font(.system(size: size - 2)).foregroundStyle(c ? Ink.pass : Ink.third) } else { Text(x.0 > 0 ? "\(x.0)." : "–").foregroundStyle(Ink.third).monospacedDigit() }; inline(x.1).lineSpacing(4) }.font(Type.body(size)) } }
                case .code(let lang, let c): CodeBlock(code: c, language: lang, onRun: onRun)
                case .quote(let t): inline(t).font(Type.body(size)).foregroundStyle(Ink.second).padding(.leading, 14).hairline(.leading)
                case .table(let r): Grid(alignment: .leading, horizontalSpacing: 24, verticalSpacing: 8) { ForEach(Array(r.enumerated()), id: \.offset) { i, row in GridRow { ForEach(Array(row.enumerated()), id: \.offset) { inline($1).font(Type.body(size - 1, i == 0 ? .semibold : .regular)) } }; if i == 0 { Divider() } } }
                case .rule: Divider()
                case .image(let alt, let p): if let i = NSImage(contentsOfFile: p) { Image(nsImage: i).resizable().scaledToFit().frame(maxHeight: 360).accessibilityLabel(alt) } else { Text("Image not found: \(alt)").font(Type.body(13)).foregroundStyle(Ink.third) }
                }
            }
        }.textSelection(.enabled).environment(\.openURL, OpenURLAction { u in
            if u.scheme == "note" { onLink?(u.host(percentEncoded: false).map { $0 + u.path(percentEncoded: false) }?.removingPercentEncoding ?? String(u.absoluteString.dropFirst(7)).removingPercentEncoding ?? ""); return .handled }
            return ["http", "https"].contains(u.scheme ?? "") ? .systemAction : .discarded
        })
    }
    private func inline(_ s: String) -> Text { Text(Self.attributed(s, size)) }
    static func attributed(_ s: String, _ size: CGFloat = 15) -> AttributedString {
        let linked = s.replacing(/\[\[([^\]|]+)(?:\|([^\]]*))?\]\]/) { m in "[\(m.2 ?? m.1)](note://\(String(m.1).addingPercentEncoding(withAllowedCharacters: .alphanumerics) ?? ""))" }
        var a = (try? AttributedString(markdown: linked, options: .init(interpretedSyntax: .inlineOnlyPreservingWhitespace))) ?? AttributedString(s)
        for r in a.runs { if r.inlinePresentationIntent?.contains(.code) == true { a[r.range].font = Type.code(size - 1); a[r.range].foregroundColor = Ink.ion }; if r.link != nil { a[r.range].foregroundColor = Ink.ice } }
        return a
    }
    static func parse(_ s: String) -> [Block] {
        var out: [Block] = [], para: [String] = [], list: [(Int, String, Bool?)] = [], quote: [String] = []
        func flush() { if !para.isEmpty { out.append(.text(para.joined(separator: "\n"))); para = [] }; if !list.isEmpty { out.append(.list(list)); list = [] }; if !quote.isEmpty { out.append(.quote(quote.joined(separator: "\n"))); quote = [] } }
        let lines = s.replacingOccurrences(of: "\r\n", with: "\n").components(separatedBy: "\n"); var i = 0
        while i < lines.count {
            let l = lines[i], t = l.trimmingCharacters(in: .whitespaces)
            if t.hasPrefix("```") { flush(); var c: [String] = []; i += 1; while i < lines.count, !lines[i].trimmingCharacters(in: .whitespaces).hasPrefix("```") { c.append(lines[i]); i += 1 }; out.append(.code(String(t.dropFirst(3)).trimmingCharacters(in: .whitespaces), c.joined(separator: "\n"))) }
            else if t.isEmpty { flush() }
            else if let m = t.firstMatch(of: /^(#{1,6}) (.+)$/) { flush(); out.append(.heading(m.1.count, String(m.2))) }
            else if t == "---" || t == "***" { flush(); out.append(.rule) }
            else if let m = t.firstMatch(of: /^!\[([^\]]*)\]\(([^)]+)\)$/) { flush(); out.append(.image(String(m.1), String(m.2))) }
            else if t.hasPrefix("|"), t.hasSuffix("|") { flush(); var r: [[String]] = []; while i < lines.count, lines[i].trimmingCharacters(in: .whitespaces).hasPrefix("|") { let c = lines[i].trimmingCharacters(in: .whitespaces).dropFirst().dropLast().components(separatedBy: "|").map { $0.trimmingCharacters(in: .whitespaces) }; if !c.allSatisfy({ !$0.isEmpty && $0.allSatisfy { "-: ".contains($0) } }) { r.append(c) }; i += 1 }; out.append(.table(r)); continue }
            else if let m = t.firstMatch(of: /^[-*] \[([ xX])\] (.*)$/) { if !para.isEmpty { flush() }; list.append((0, String(m.2), m.1 != " ")) }
            else if let m = t.firstMatch(of: /^[-*] (.*)$/) { if !para.isEmpty { flush() }; list.append((0, String(m.1), nil)) }
            else if let m = t.firstMatch(of: /^(\d+)[.)] (.*)$/) { if !para.isEmpty { flush() }; list.append((Int(m.1) ?? 1, String(m.2), nil)) }
            else if t.hasPrefix(">") { if !para.isEmpty { flush() }; quote.append(String(t.dropFirst()).trimmingCharacters(in: .whitespaces)) }
            else if !list.isEmpty && l.hasPrefix("  ") { list[list.count - 1].1 += "\n" + t }
            else { if !list.isEmpty || !quote.isEmpty { flush() }; para.append(t) }
            i += 1
        }
        flush(); return out
    }
}
/// One line of text with inline code and emphasis. Percent signs and braces stay exactly as written.
struct Rich: View { let s: String, size: CGFloat; init(_ s: String, _ size: CGFloat = 15) { self.s = s; self.size = size }; var body: some View { Text(Markdown.attributed(s, size)).font(Type.body(size)) } }

struct CodeBlock: View {
    let code: String, language: String; var onRun: ((String, String) -> Void)?, size: CGFloat = 13, numbered = false, highlight: Set<Int> = []
    @State private var hover = false
    var body: some View {
        ScrollView(.horizontal) { CodeText(code: code, language: language, size: size, numbered: numbered, highlight: highlight).padding(14) }.scrollIndicators(.never).frame(maxWidth: .infinity, alignment: .leading)
            .background(RoundedRectangle(cornerRadius: 12).fill(Ink.fill))
            .overlay(alignment: .topTrailing) { if hover { HStack(spacing: 10) { if let onRun, LanguageRegistry.shared.adapter(language)?.isExecutable == true { Button("Run") { onRun(language, code) }.buttonStyle(BareButton(active: true)) }; Button { NSPasteboard.general.clearContents(); NSPasteboard.general.setString(code, forType: .string) } label: { Image(systemName: "doc.on.doc") }.buttonStyle(BareButton()).accessibilityLabel("Copy code") }.font(Type.body(12)).padding(10) } }
            .onHover { hover = $0 }
    }
}
/// Static highlighted code.
struct CodeText: View {
    let code: String, language: String; var size: CGFloat = 13, numbered = false, highlight: Set<Int> = []
    var body: some View {
        let lines = Self.paint(code.hasSuffix("\n") ? String(code.dropLast()) : code, language)
        VStack(alignment: .leading, spacing: 5) { ForEach(Array(lines.enumerated()), id: \.offset) { i, l in HStack(spacing: 14) { if numbered { Text("\(i + 1)").foregroundStyle(highlight.contains(i + 1) ? Ink.ion : Ink.third).frame(width: 22, alignment: .trailing) }; Text(l).fixedSize() }.opacity(highlight.isEmpty || highlight.contains(i + 1) ? 1 : 0.42) } }.font(Type.code(size)).textSelection(.enabled)
    }
    static func paint(_ s: String, _ lang: String) -> [AttributedString] {
        let h = Highlighter(language: LanguageRegistry.shared.adapter(lang)?.id ?? lang); var st = LineState.normal
        return s.components(separatedBy: "\n").map { l in
            let u = Array(l.utf16); let (t, n) = h.tokenize(u, state: st); st = n
            let a = NSMutableAttributedString(string: l.isEmpty ? " " : l)
            for x in t where x.start + x.length <= a.length { a.addAttribute(.foregroundColor, value: EditorController.color(x.kind, vivid: AppModel.shared.settings.vivid), range: NSRange(location: x.start, length: x.length)) }
            var r = AttributedString(a.string)
            a.enumerateAttribute(.foregroundColor, in: NSRange(location: 0, length: a.length)) { v, g, _ in if let c = v as? NSColor, let q = Range(g, in: r) { r[q].foregroundColor = Color(nsColor: c) } }
            return r
        }
    }
}
