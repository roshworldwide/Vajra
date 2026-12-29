import AppKit
import MasteryCore
import SwiftUI

extension NSAttributedString.Key { static let folded = NSAttributedString.Key("cm.folded") }

struct EditorStyle: Equatable {
    var size: CGFloat = 14, spacing: CGFloat = 5, font = "", wrap = true, whitespace = false, guides = true, tabWidth = 4, spaces = true, pairs = true, vivid = false
    var nsFont: NSFont { (font.isEmpty ? nil : NSFont(name: font, size: size)) ?? .monospacedSystemFont(ofSize: size, weight: .regular) }
}

/// Owns one document's text view, so undo history, selection and scroll position belong to the document.
final class EditorController: NSObject, NSTextViewDelegate, @preconcurrency NSLayoutManagerDelegate {
    let scroll = NSScrollView(), view: CodeTextView
    private(set) var language: String
    private var lexer: Highlighter
    private(set) var starts: [Int] = [0]
    private var states: [LineState] = [.normal]
    var onChange: ((String) -> Void)?, onSelect: (() -> Void)?, onComposing: ((Bool) -> Void)?, onScroll: (() -> Void)?
    var style = EditorStyle() { didSet { if style != oldValue { applyStyle() }; if style.vivid != oldValue.vivid { rescan(from: 0) } } }
    let undo = UndoManager()
    let hosts = NSHashTable<EditorSlot>.weakObjects()
    private var muted = false

    init(text: String, language: String, style: EditorStyle = .init()) {
        self.language = language; self.style = style; lexer = Highlighter(language: language)
        let storage = NSTextStorage(), layout = NSLayoutManager(), box = NSTextContainer(size: NSSize(width: 400, height: CGFloat.greatestFiniteMagnitude))
        layout.allowsNonContiguousLayout = true; storage.addLayoutManager(layout); layout.addTextContainer(box); box.lineFragmentPadding = 0
        view = CodeTextView(frame: NSRect(x: 0, y: 0, width: 400, height: 300), textContainer: box)
        super.init()
        view.owner = self; layout.delegate = self; view.delegate = self
        view.isRichText = false; view.allowsUndo = true; view.isAutomaticQuoteSubstitutionEnabled = false; view.isAutomaticDashSubstitutionEnabled = false; view.isAutomaticTextReplacementEnabled = false; view.isAutomaticSpellingCorrectionEnabled = false
        view.isContinuousSpellCheckingEnabled = false; view.isGrammarCheckingEnabled = false; view.isAutomaticLinkDetectionEnabled = false; view.isAutomaticDataDetectionEnabled = false; view.smartInsertDeleteEnabled = false; view.usesFontPanel = false
        view.drawsBackground = false; view.isVerticallyResizable = true; view.minSize = .zero; view.maxSize = NSSize(width: CGFloat.greatestFiniteMagnitude, height: CGFloat.greatestFiniteMagnitude)
        view.textContainerInset = NSSize(width: 0, height: 14); view.setAccessibilityLabel("Code editor")
        scroll.frame = NSRect(x: 0, y: 0, width: 400, height: 300); scroll.tile()   // the page starts exactly as large as its window, so growing keeps them equal
        scroll.documentView = view; scroll.drawsBackground = false; scroll.hasVerticalScroller = true; scroll.autohidesScrollers = true; scroll.scrollerStyle = .overlay; scroll.contentView.postsBoundsChangedNotifications = true
        muted = true; view.string = text; muted = false
        applyStyle(); rescan(from: 0)
        NotificationCenter.default.addObserver(forName: NSView.boundsDidChangeNotification, object: scroll.contentView, queue: .main) { [weak self] _ in MainActor.assumeIsolated { self?.view.needsDisplay = true; self?.onScroll?() } }
    }
    var text: String { view.string }
    var lineCount: Int { starts.count }
    func undoManager(for view: NSTextView) -> UndoManager? { undo }

    func setLanguage(_ l: String) { guard l != language else { return }; language = l; lexer = Highlighter(language: l); rescan(from: 0) }
    /// Replaces the document as one undoable edit.
    func replaceAll(_ s: String, undoable: Bool = true) {
        guard s != view.string else { return }
        view.breakUndoCoalescing()   // a whole replacement is its own undo step, never merged with the typing around it
        let r = NSRange(location: 0, length: (view.string as NSString).length)
        if undoable {
            // Give programmatic replacements their own balanced undo group without closing AppKit's open groups.
            let byEvent = undo.groupsByEvent
            undo.groupsByEvent = false
            undo.beginUndoGrouping()
            if view.shouldChangeText(in: r, replacementString: s) {
                view.textStorage?.replaceCharacters(in: r, with: NSAttributedString(string: s, attributes: view.typingAttributes))
                view.didChangeText()
            }
            undo.endUndoGrouping()
            undo.groupsByEvent = byEvent
        } else { muted = true; view.string = s; muted = false; undo.removeAllActions(); onChange?(s) }
        needsFullRescan = true
        applyStyle(); if !undoable { rescan(from: 0) }
    }
    private func applyStyle() {
        let p = NSMutableParagraphStyle(); p.lineSpacing = style.spacing
        let f = style.nsFont, w = (" " as NSString).size(withAttributes: [.font: f]).width
        p.defaultTabInterval = w * CGFloat(style.tabWidth); p.tabStops = []
        let a: [NSAttributedString.Key: Any] = [.font: f, .paragraphStyle: p, .foregroundColor: Ink.nsText]
        view.typingAttributes = a; view.defaultParagraphStyle = p; view.font = f
        view.textStorage?.addAttributes(a, range: NSRange(location: 0, length: view.textStorage?.length ?? 0))
        view.insertionPointColor = Ink.nsIon; view.selectedTextAttributes = [.backgroundColor: Ink.dyn(0x9C540A, 0xFFB454, 0.16, 0.20)]
        let box = view.textContainer!
        box.exclusionPaths = []; view.gutter = max(44, CGFloat("\(starts.count)".count) * w + 34)
        if style.wrap { box.widthTracksTextView = true; view.isHorizontallyResizable = false; view.autoresizingMask = [.width]; scroll.hasHorizontalScroller = false }
        else { box.widthTracksTextView = false; box.size = NSSize(width: 6000, height: CGFloat.greatestFiniteMagnitude); view.isHorizontallyResizable = true; scroll.hasHorizontalScroller = true }
        view.needsDisplay = true
    }

    // MARK: Lines and colour
    func line(at offset: Int) -> Int { var lo = 0, hi = starts.count; while lo + 1 < hi { let m = (lo + hi) / 2; if starts[m] <= offset { lo = m } else { hi = m } }; return lo + 1 }
    func range(ofLine n: Int) -> NSRange { guard n >= 1, n <= starts.count else { return NSRange(location: 0, length: 0) }; let s = starts[n - 1], e = n < starts.count ? starts[n] - 1 : (view.string as NSString).length; return NSRange(location: s, length: max(0, e - s)) }
    private func rescan(from offset: Int) {
        let s = view.string as NSString, n = s.length
        let oldCount = starts.count, old = states
        let full = needsFullRescan || starts.isEmpty || offset < 0 || offset > lastLength || n - lastLength != editLength - editOldLength
        let st: [Int], first: Int
        var fullBuf: [UInt16]?
        if full {
            var buf = [UInt16](repeating: 0, count: n); if n > 0 { s.getCharacters(&buf, range: NSRange(location: 0, length: n)) }
            var tmp: [Int] = [0]; tmp.reserveCapacity(max(oldCount + 8, n / 32))
            for i in 0..<n where buf[i] == 10 { tmp.append(i + 1) }
            st = tmp; fullBuf = buf
            first = max(0, line(at: min(max(0, offset), n)) - 2)
        } else {
            let delta = editLength - editOldLength
            let lo = max(0, line(at: min(offset, lastLength)) - 1)
            let oldEnd = offset + editOldLength
            var hi = lo + 1
            while hi < starts.count && starts[hi] <= oldEnd { hi += 1 }
            let startPos = starts[lo]
            let endNew = hi < starts.count ? max(startPos, starts[hi] + delta - 1) : n
            let len = max(0, min(n, endNew) - startPos)
            var seg = [UInt16](repeating: 0, count: len)
            if len > 0 { s.getCharacters(&seg, range: NSRange(location: startPos, length: len)) }
            var tmp: [Int] = []
            tmp.reserveCapacity(lo + 4 + (starts.count - hi))
            tmp.append(contentsOf: starts[0..<lo])
            tmp.append(startPos)
            for i in 0..<len where seg[i] == 10 { tmp.append(startPos + i + 1) }
            if hi < starts.count { for p in starts[hi...] { tmp.append(p + delta) } }
            st = tmp
            first = max(0, lo - 1)
        }
        let shift = st.count - oldCount
        starts = st; lastLength = n; needsFullRescan = true
        var new = full && offset == 0 ? [LineState.normal] : Array(old.prefix(first + 1))
        if new.isEmpty { new = [.normal] }
        guard let lm = view.layoutManager else { return }
        var k = min(first, new.count - 1), state = new[k]
        let touched = offset
        var lineBuf: [UInt16] = []
        while k < st.count {
            let a = st[k], b = k + 1 < st.count ? st[k + 1] - 1 : n
            let slice: [UInt16]
            if let fullBuf {
                slice = Array(fullBuf[a..<max(a, b)])
            } else {
                let len = max(0, b - a)
                if lineBuf.count < len { lineBuf = [UInt16](repeating: 0, count: len) }
                if len > 0 {
                    lineBuf.withUnsafeMutableBufferPointer { p in s.getCharacters(p.baseAddress!, range: NSRange(location: a, length: len)) }
                    slice = Array(lineBuf[0..<len])
                } else { slice = [] }
            }
            let (tokens, next) = lexer.tokenize(slice, state: state)
            lm.removeTemporaryAttribute(.foregroundColor, forCharacterRange: NSRange(location: a, length: max(0, min(n, b + 1) - a)))
            for t in tokens { lm.addTemporaryAttribute(.foregroundColor, value: Self.color(t.kind, vivid: style.vivid), forCharacterRange: NSRange(location: a + t.start, length: min(t.length, b - a - t.start))) }
            state = next; k += 1
            if new.count <= k { new.append(state) } else { new[k] = state }
            // Settled: this line starts after the edit and its state is what it was before.
            if (!full || touched > 0), k < st.count, st[k] > touched + editLength, k - shift >= 0, k - shift < old.count, old[k - shift] == state { new += old[(k - shift + 1)...]; break }
        }
        states = Array(new.prefix(st.count)); while states.count < st.count { states.append(.normal) }
        view.needsDisplay = true
    }
    private var editLength = 0, editOldLength = 0, lastLength = 0, needsFullRescan = true
    private static let word = Ink.dyn(0x3D4F6E, 0xB9C6DC), kind = Ink.dyn(0x5A4F72, 0xC9C2DA), quote = Ink.dyn(0x4A6143, 0xB7C9A9), number = Ink.dyn(0x7A5540, 0xD9BFA8)
    /// Quiet by default: hues close to the text, so the one bright thing beside the code is what the program did.
    static func color(_ k: TokenKind, vivid: Bool = false) -> NSColor {
        if vivid { return switch k { case .keyword: Ink.nsIce; case .type, .directive, .attribute: Ink.nsViolet; case .string: Ink.nsPass; case .number, .constant: Ink.nsRose; case .comment: Ink.nsThird; case .function: Ink.nsText; case .symbol: Ink.nsSecond } }
        return switch k { case .keyword: word; case .type, .directive, .attribute: kind; case .string: quote; case .number, .constant: number; case .comment: Ink.nsThird; case .function: Ink.nsText; case .symbol: Ink.nsSecond }
    }
    func textView(_ v: NSTextView, shouldChangeTextIn r: NSRange, replacementString s: String?) -> Bool { editStart = r.location; editOldLength = r.length; editLength = (s as NSString?)?.length ?? 0; needsFullRescan = false; return true }
    private var editStart = 0
    func textDidChange(_ n: Notification) { guard !muted else { return }; rescan(from: editStart); view.values = [:]; onChange?(view.string); onComposing?(view.hasMarkedText()); view.refreshCompletion() }
    func textViewDidChangeSelection(_ n: Notification) { view.needsDisplay = true; onSelect?() }
    /// Position of a line inside the visible editor, 0…1, for the wire.
    func fraction(ofLine n: Int) -> Float {
        guard let lm = view.layoutManager, let c = view.textContainer else { return 0.5 }
        let g = lm.glyphRange(forCharacterRange: NSRange(location: range(ofLine: n).location, length: 0), actualCharacterRange: nil)
        let y = lm.boundingRect(forGlyphRange: g, in: c).midY + view.textContainerInset.height - scroll.contentView.bounds.minY
        return Float(y / max(1, scroll.contentView.bounds.height))
    }
    func reveal(line n: Int, select: Bool = false) { let r = range(ofLine: n); view.scrollRangeToVisible(r); if select { view.setSelectedRange(r) } else { view.setSelectedRange(NSRange(location: r.location, length: 0)) } }
    var cursor: (line: Int, column: Int) { let o = view.selectedRange().location, l = line(at: o); return (l, o - starts[l - 1] + 1) }

    // MARK: Folding hides glyphs and never touches the text.
    func layoutManager(_ lm: NSLayoutManager, shouldGenerateGlyphs g: UnsafePointer<CGGlyph>, properties p: UnsafePointer<NSLayoutManager.GlyphProperty>, characterIndexes c: UnsafePointer<Int>, font: NSFont, forGlyphRange r: NSRange) -> Int {
        guard let ts = lm.textStorage, view.hasFolds else { return 0 }
        var q = Array(UnsafeBufferPointer(start: p, count: r.length)), any = false
        for i in 0..<r.length where c[i] < ts.length && ts.attribute(.folded, at: c[i], effectiveRange: nil) != nil { q[i] = .null; any = true }
        guard any else { return 0 }
        lm.setGlyphs(g, properties: q, characterIndexes: c, font: font, forGlyphRange: r); return r.length
    }
    func foldable(_ n: Int) -> NSRange? {
        func indent(_ k: Int) -> Int? { let s = (view.string as NSString).substring(with: range(ofLine: k)); return s.allSatisfy(\.isWhitespace) ? nil : s.prefix { $0 == " " || $0 == "\t" }.count }
        guard let a = indent(n), n < starts.count else { return nil }
        var e = n; for k in (n + 1)...starts.count { if let b = indent(k) { if b <= a { break }; e = k } }
        return e > n ? NSRange(location: NSMaxRange(range(ofLine: n)), length: NSMaxRange(range(ofLine: e)) - NSMaxRange(range(ofLine: n))) : nil
    }
    func toggleFold(_ n: Int) {
        guard let r = foldable(n), let ts = view.textStorage else { return }
        let on = ts.attribute(.folded, at: r.location, effectiveRange: nil) == nil
        if on { ts.addAttribute(.folded, value: true, range: r); view.folds.insert(n) } else { ts.removeAttribute(.folded, range: r); view.folds.remove(n) }
        view.layoutManager?.invalidateGlyphs(forCharacterRange: r, changeInLength: 0, actualCharacterRange: nil); view.layoutManager?.invalidateLayout(forCharacterRange: r, actualCharacterRange: nil); view.needsDisplay = true
    }
    func completions() -> [String] { let p = view.wordPrefix(); return p.isEmpty ? [] : lexer.completions(prefix: p, in: view.string) }
}

final class CodeTextView: NSTextView {
    weak var owner: EditorController?
    var gutter: CGFloat = 46 { didSet { if gutter != oldValue { needsDisplay = true; invalidateTextContainerOrigin() } } }
    /// Recorded values shown beside the lines that produced them.
    var values: [Int: String] = [:] { didSet { needsDisplay = true } }
    var active: Int? { didSet { needsDisplay = true } }
    var marks: [Int: Diagnostic.Severity] = [:] { didSet { needsDisplay = true } }
    var breakpoints: Set<Int> = [] { didSet { needsDisplay = true } }
    var bookmarks: Set<Int> = [] { didSet { needsDisplay = true } }
    var folds: Set<Int> = []
    var hasFolds: Bool { !folds.isEmpty }
    var carets: [NSRange] = [] { didSet { needsDisplay = true } }
    var suggestions: [String] = [], choice = 0
    var completionEnabled = true
    private lazy var popup = CompletionPopup()

    override var textContainerOrigin: NSPoint { NSPoint(x: gutter + 12, y: textContainerInset.height) }
    override func setFrameSize(_ s: NSSize) { super.setFrameSize(s); if owner?.style.wrap == true { textContainer?.widthTracksTextView = false; textContainer?.size = NSSize(width: max(60, s.width - gutter - 28), height: .greatestFiniteMagnitude) } }

    /// How often each line ran, drawn as a quiet warmth beside its number.
    var heat: [Int: Int] = [:] { didSet { if heat != oldValue { needsDisplay = true } } }
    /// The line's box down the page, and where its text ends.
    func lineRect(_ n: Int) -> NSRect? {
        guard n > 0, let o = owner, n <= o.lineCount, let r = rect(line: n), let lm = layoutManager, let c = textContainer else { return nil }
        let b = lm.boundingRect(forGlyphRange: lm.glyphRange(forCharacterRange: o.range(ofLine: n), actualCharacterRange: nil), in: c); return NSRect(x: 0, y: r.minY, width: b.maxX + textContainerOrigin.x, height: r.height)
    }
    /// Where a thread may start: past the text of a line, and past the value written beside it.
    func tail(_ n: Int) -> CGFloat? {
        guard let r = lineRect(n) else { return nil }; guard let v = values[n], let o = owner else { return r.width + 10 }
        return r.width + 32 + (v as NSString).size(withAttributes: [.font: NSFont.monospacedSystemFont(ofSize: o.style.nsFont.pointSize - 1.5, weight: .regular)]).width
    }
    private func rect(line n: Int) -> NSRect? {
        guard let o = owner, let lm = layoutManager, let c = textContainer else { return nil }
        let r = o.range(ofLine: n)
        if r.location >= (string as NSString).length { let e = lm.extraLineFragmentRect; if e.height > 0 { return NSRect(x: 0, y: e.minY + textContainerOrigin.y, width: bounds.width, height: e.height) } }
        let g = lm.glyphRange(forCharacterRange: NSRange(location: r.location, length: max(1, r.length)), actualCharacterRange: nil)
        guard g.length > 0 || r.length == 0 else { return nil }
        let b = lm.boundingRect(forGlyphRange: g, in: c)
        return NSRect(x: 0, y: b.minY + textContainerOrigin.y, width: bounds.width, height: max(b.height, 14))
    }
    override func drawBackground(in dirty: NSRect) {
        super.drawBackground(in: dirty)
        guard let o = owner, let lm = layoutManager, let c = textContainer else { return }
        let vis = visibleRect
        let gr = lm.glyphRange(forBoundingRect: NSRect(x: 0, y: vis.minY - textContainerOrigin.y, width: vis.width, height: vis.height), in: c)
        let cr = lm.characterRange(forGlyphRange: gr, actualGlyphRange: nil)
        let first = o.line(at: cr.location), last = o.line(at: NSMaxRange(cr)), f = o.style.nsFont
        let caret = selectedRange().location, now = o.line(at: caret)
        let space = (" " as NSString).size(withAttributes: [.font: f]).width
        let small = NSFont.monospacedDigitSystemFont(ofSize: max(10, f.pointSize - 2.5), weight: .regular)
        var guide = 0
        for n in first...max(first, last) {
            guard let r = rect(line: n), !hidden(n) else { continue }
            if n == active { Ink.nsIon.withAlphaComponent(0.13).setFill(); NSRect(x: vis.minX, y: r.minY - 2, width: vis.width, height: r.height + 1).fill(); Ink.nsIon.setFill(); NSRect(x: vis.minX, y: r.minY - 2, width: 2, height: r.height + 1).fill() }
            else if n == now && selectedRange().length == 0 && window?.firstResponder === self { Ink.nsFill.setFill(); NSRect(x: vis.minX, y: r.minY - 2, width: vis.width, height: r.height + 1).fill() }
            if let m = marks[n] { (m == .error ? Ink.nsFail : Ink.nsWarn).withAlphaComponent(0.12).setFill(); NSRect(x: vis.minX, y: r.minY - 2, width: vis.width, height: r.height + 1).fill() }
            let lr = o.range(ofLine: n), t = (string as NSString).substring(with: lr)
            if o.style.guides {
                let ind = t.prefix { $0 == " " || $0 == "\t" }.reduce(0) { $0 + ($1 == "\t" ? o.style.tabWidth : 1) }; if !t.allSatisfy(\.isWhitespace) { guide = ind }
                for k in stride(from: o.style.tabWidth, to: guide, by: o.style.tabWidth) { Ink.nsLine.setFill(); NSRect(x: textContainerOrigin.x + CGFloat(k) * space, y: r.minY - 2, width: 1, height: r.height + o.style.spacing).fill() }
            }
            if let k = heat[n] { let top = Double(heat.values.max() ?? 1), a = 0.18 + 0.72 * log(Double(k) + 1) / log(top + 1); Ink.nsIon.withAlphaComponent(a).setFill(); NSBezierPath(roundedRect: NSRect(x: vis.minX + gutter - 4, y: r.minY, width: 2.5, height: r.height - o.style.spacing), xRadius: 1.2, yRadius: 1.2).fill() }
            // Gutter: number, breakpoint, bookmark, fold.
            let col = marks[n] == .error ? Ink.nsFail : n == now || n == active ? Ink.nsText : Ink.nsThird.withAlphaComponent(0.8)
            let num = "\(n)" as NSString, a: [NSAttributedString.Key: Any] = [.font: small, .foregroundColor: col], sz = num.size(withAttributes: a)
            if breakpoints.contains(n) { Ink.nsFail.setFill(); NSBezierPath(ovalIn: NSRect(x: vis.minX + gutter - 18, y: r.minY + 4, width: 8, height: 8)).fill() } else { num.draw(at: NSPoint(x: vis.minX + gutter - 10 - sz.width, y: r.minY + (f.ascender - small.ascender) + 1), withAttributes: a) }
            if bookmarks.contains(n) { Ink.nsWarn.setFill(); NSRect(x: vis.minX + 5, y: r.minY + 3, width: 3, height: 10).fill() }
            if folds.contains(n) { ("⋯" as NSString).draw(at: NSPoint(x: textContainerOrigin.x + CGFloat(t.count + 1) * space, y: r.minY), withAttributes: [.font: f, .foregroundColor: Ink.nsIon]) }
            if o.style.whitespace { for (k, ch) in t.enumerated() where ch == " " || ch == "\t" { ((ch == " " ? "·" : "→") as NSString).draw(at: NSPoint(x: textContainerOrigin.x + CGFloat(k) * space, y: r.minY), withAttributes: [.font: f, .foregroundColor: Ink.nsThird.withAlphaComponent(0.5)]) } }
            if let v = values[n] {
                let end = lm.boundingRect(forGlyphRange: lm.glyphRange(forCharacterRange: NSRange(location: NSMaxRange(lr), length: 0), actualCharacterRange: nil), in: c)
                let used = lm.boundingRect(forGlyphRange: lm.glyphRange(forCharacterRange: lr, actualCharacterRange: nil), in: c)
                let x = max(used.maxX, end.minX) + textContainerOrigin.x + 22
                (v as NSString).draw(with: NSRect(x: x, y: r.maxY - r.height + 2, width: max(10, vis.maxX - x - 12), height: r.height), options: [.usesLineFragmentOrigin, .truncatesLastVisibleLine], attributes: [.font: NSFont.monospacedSystemFont(ofSize: f.pointSize - 1.5, weight: .regular), .foregroundColor: n == active ? Ink.nsIon : Ink.nsThird])
            }
        }
        for x in carets.dropFirst() where x.length == 0 { let g = lm.glyphRange(forCharacterRange: NSRange(location: min(x.location, max(0, (string as NSString).length - 1)), length: 0), actualCharacterRange: nil); let b = lm.boundingRect(forGlyphRange: g, in: c); Ink.nsIon.setFill(); NSRect(x: b.minX + textContainerOrigin.x, y: b.minY + textContainerOrigin.y, width: 1.5, height: b.height).fill() }
        // Matching bracket.
        if let m = matchingBracket() { for i in [m.0, m.1] { let g = lm.glyphRange(forCharacterRange: NSRange(location: i, length: 1), actualCharacterRange: nil); let b = lm.boundingRect(forGlyphRange: g, in: c).offsetBy(dx: textContainerOrigin.x, dy: textContainerOrigin.y); Ink.nsIon.withAlphaComponent(0.55).setStroke(); let p = NSBezierPath(roundedRect: NSRect(x: b.minX - 1, y: b.minY, width: b.width + 2, height: f.ascender - f.descender + 1), xRadius: 3, yRadius: 3); p.stroke() } }
    }
    private func hidden(_ n: Int) -> Bool { guard hasFolds, let o = owner, let ts = textStorage else { return false }; let r = o.range(ofLine: n); return r.location > 0 && r.location < ts.length && ts.attribute(.folded, at: r.location, effectiveRange: nil) != nil }
    func matchingBracket() -> (Int, Int)? {
        let s = string as NSString, i = selectedRange().location; guard selectedRange().length == 0 else { return nil }
        let open: [unichar: unichar] = [40: 41, 91: 93, 123: 125], close: [unichar: unichar] = [41: 40, 93: 91, 125: 123]
        for p in [i - 1, i] where p >= 0 && p < s.length {
            let c = s.character(at: p)
            if let e = open[c] { var d = 0, k = p; while k < min(s.length, p + 20000) { let x = s.character(at: k); if x == c { d += 1 } else if x == e { d -= 1; if d == 0 { return (p, k) } }; k += 1 } }
            if let e = close[c] { var d = 0, k = p; while k >= max(0, p - 20000) { let x = s.character(at: k); if x == c { d += 1 } else if x == e { d -= 1; if d == 0 { return (k, p) } }; k -= 1 } }
        }
        return nil
    }
    func jumpToBracket() { if let m = matchingBracket() { setSelectedRange(NSRange(location: abs(selectedRange().location - m.0) <= 1 ? m.1 : m.0, length: 0)); scrollRangeToVisible(selectedRange()) } }

    // MARK: Keys
    private var unit: String { owner?.style.spaces == false ? "\t" : String(repeating: " ", count: owner?.style.tabWidth ?? 4) }
    private func edit(_ r: NSRange, _ s: String, select: NSRange? = nil) { if shouldChangeText(in: r, replacementString: s) { textStorage?.replaceCharacters(in: r, with: NSAttributedString(string: s, attributes: typingAttributes)); didChangeText(); if let select { setSelectedRange(select) } } }
    private func lineBlock() -> NSRange { (string as NSString).lineRange(for: selectedRange()) }
    override func insertNewline(_ sender: Any?) {
        if acceptCompletion() { return }
        guard carets.isEmpty, let o = owner else { super.insertNewline(sender); return }
        let s = string as NSString, at = selectedRange(), ls = s.lineRange(for: NSRange(location: at.location, length: 0))
        let head = s.substring(with: NSRange(location: ls.location, length: at.location - ls.location)), indent = String(head.prefix { $0 == " " || $0 == "\t" }), t = head.trimmingCharacters(in: .whitespaces)
        let next = NSMaxRange(at) < s.length ? s.substring(with: NSRange(location: NSMaxRange(at), length: 1)) : ""
        let opens = t.hasSuffix("{") || t.hasSuffix("(") || t.hasSuffix("[") || (["python", "yaml"].contains(o.language) && t.hasSuffix(":"))
        if opens && ["}", ")", "]"].contains(next) { edit(at, "\n\(indent)\(unit)\n\(indent)", select: NSRange(location: at.location + 1 + (indent + unit).utf16.count, length: 0)); return }
        var extra = opens ? indent + unit : indent
        if o.language == "python", ["return", "break", "continue", "pass", "raise"].contains(where: { t == $0 || t.hasPrefix($0 + " ") }), extra.hasSuffix(unit) { extra.removeLast(unit.count) }
        insertText("\n" + extra, replacementRange: at)
    }
    override func insertTab(_ sender: Any?) {
        if acceptCompletion() || expandSnippet() { return }
        if selectedRange().length > 0, (string as NSString).substring(with: selectedRange()).contains("\n") { shift(true) } else { insertText(unit, replacementRange: selectedRange()) }
    }
    /// A snippet word alone on its line opens with Tab. Anything else keeps Tab's ordinary meaning.
    private func expandSnippet() -> Bool {
        guard completionEnabled, carets.isEmpty, !hasMarkedText(), selectedRange().length == 0, let o = owner else { return false }
        let s = string as NSString, at = selectedRange().location, line = s.lineRange(for: NSRange(location: at, length: 0)), head = s.substring(with: NSRange(location: line.location, length: at - line.location))
        let indent = String(head.prefix { $0 == " " || $0 == "\t" }), word = String(head.dropFirst(indent.count)), rest = s.substring(with: NSRange(location: at, length: NSMaxRange(line) - at))
        guard rest.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty, let x = Snippets.expand(word, language: o.language, indent: indent, unit: unit) else { return false }
        let from = at - word.utf16.count; edit(NSRange(location: from, length: word.utf16.count), x.text, select: NSRange(location: from + x.caret, length: 0)); return true
    }
    override func insertBacktab(_ sender: Any?) { shift(false) }
    func shift(_ right: Bool) {
        let r = lineBlock(), lines = (string as NSString).substring(with: r).components(separatedBy: "\n"), u = unit
        let out = lines.enumerated().map { i, l in i == lines.count - 1 && l.isEmpty ? l : right ? (l.isEmpty ? l : u + l) : l.hasPrefix(u) ? String(l.dropFirst(u.count)) : String(l.drop { $0 == " " }) }.joined(separator: "\n")
        edit(r, out, select: NSRange(location: r.location, length: max(0, out.utf16.count - (out.hasSuffix("\n") ? 1 : 0))))
    }
    func toggleComment() {
        guard let o = owner, let c = LanguageRegistry.shared.adapter(o.language)?.lineComment else { return }
        let r = lineBlock(), lines = (string as NSString).substring(with: r).components(separatedBy: "\n"), code = lines.filter { !$0.trimmingCharacters(in: .whitespaces).isEmpty }
        let all = !code.isEmpty && code.allSatisfy { $0.trimmingCharacters(in: .whitespaces).hasPrefix(c) }, ind = code.map { $0.prefix { $0 == " " }.count }.min() ?? 0
        let out = lines.map { l -> String in if l.trimmingCharacters(in: .whitespaces).isEmpty { return l }; if all { let k = l.range(of: c)!; var t = String(l[k.upperBound...]); if t.hasPrefix(" ") { t.removeFirst() }; return l[..<k.lowerBound] + t }; return l.prefix(ind) + c + " " + l.dropFirst(ind) }.joined(separator: "\n")
        edit(r, out, select: NSRange(location: r.location, length: max(0, out.utf16.count - (out.hasSuffix("\n") ? 1 : 0))))
    }
    func duplicateLine() { let r = lineBlock(), t = (string as NSString).substring(with: r); edit(NSRange(location: NSMaxRange(r), length: 0), t.hasSuffix("\n") ? t : "\n" + t, select: NSRange(location: selectedRange().location + t.utf16.count, length: 0)) }
    func moveLine(_ up: Bool) {
        let s = string as NSString, r = lineBlock()
        guard up ? r.location > 0 : NSMaxRange(r) < s.length else { return }
        let o = s.lineRange(for: NSRange(location: up ? r.location - 1 : NSMaxRange(r), length: 0)), whole = NSUnionRange(r, o)
        var a = s.substring(with: up ? o : r), b = s.substring(with: up ? r : o)
        if !b.hasSuffix("\n") { b += "\n"; if a.hasSuffix("\n") { a.removeLast() } }
        let off = selectedRange().location - r.location
        edit(whole, b + a, select: NSRange(location: (up ? whole.location : whole.location + b.utf16.count) + off, length: selectedRange().length))
    }
    override func insertText(_ x: Any, replacementRange r: NSRange) {
        let t = (x as? NSAttributedString)?.string ?? x as? String ?? ""
        if carets.count > 1 { multi(t); return }
        let sel = selectedRange(), s = string as NSString, pairs: [String: String] = ["(": ")", "[": "]", "{": "}", "\"": "\"", "'": "'"]
        if owner?.style.pairs != false, !hasMarkedText(), r.location == NSNotFound || r == sel {
            let next = NSMaxRange(sel) < s.length ? s.substring(with: NSRange(location: NSMaxRange(sel), length: 1)) : "", prev = sel.location > 0 ? s.substring(with: NSRange(location: sel.location - 1, length: 1)) : ""
            if sel.length == 0, t == next, [")", "]", "}", "\"", "'"].contains(t) { setSelectedRange(NSRange(location: sel.location + 1, length: 0)); return }
            if let c = pairs[t] {
                if sel.length > 0 { let inner = s.substring(with: sel); edit(sel, t + inner + c, select: NSRange(location: sel.location + 1, length: sel.length)); return }
                let quote = t == c, word = prev.first.map { $0.isLetter || $0.isNumber || $0 == "_" } ?? false
                if (next.isEmpty || " \n)]},;:".contains(next)) && !(quote && (word || prev == t || owner?.language == "rust" && t == "'")) { edit(sel, t + c, select: NSRange(location: sel.location + 1, length: 0)); return }
            }
            if t == "}", sel.length == 0 { let ls = s.lineRange(for: sel), head = s.substring(with: NSRange(location: ls.location, length: sel.location - ls.location)); if !head.isEmpty, head.allSatisfy({ $0 == " " }), head.count >= unit.count { edit(NSRange(location: sel.location - unit.count, length: unit.count), "}", select: NSRange(location: sel.location - unit.count + 1, length: 0)); return } }
        }
        super.insertText(x, replacementRange: r)
    }
    override func deleteBackward(_ sender: Any?) {
        if carets.count > 1 { multi(nil); return }
        let r = selectedRange(), s = string as NSString
        if r.length == 0, r.location > 0, r.location < s.length, ["()", "[]", "{}", "\"\"", "''"].contains(s.substring(with: NSRange(location: r.location - 1, length: 2))) { edit(NSRange(location: r.location - 1, length: 2), "", select: NSRange(location: r.location - 1, length: 0)); return }
        if r.length == 0, r.location > 0 { let ls = s.lineRange(for: r), head = s.substring(with: NSRange(location: ls.location, length: r.location - ls.location)); if head.count > 1, head.allSatisfy({ $0 == " " }) { let k = (head.count - 1) % unit.count + 1; edit(NSRange(location: r.location - k, length: k), "", select: NSRange(location: r.location - k, length: 0)); return } }
        super.deleteBackward(sender)
    }
    /// Select the next occurrence of the current word or selection, then edit all of them together.
    func addNextOccurrence() {
        let s = string as NSString
        if carets.isEmpty { var r = selectedRange(); if r.length == 0 { r = selectionRange(forProposedRange: r, granularity: .selectByWord) }; guard r.length > 0 else { return }; carets = [r]; setSelectedRange(r); return }
        let w = s.substring(with: carets[0]), from = NSMaxRange(carets.last!)
        var f = s.range(of: w, range: NSRange(location: from, length: s.length - from)); if f.location == NSNotFound { f = s.range(of: w) }
        if f.location != NSNotFound, !carets.contains(f) { carets.append(f); setSelectedRanges(carets.map(NSValue.init), affinity: .downstream, stillSelecting: false); scrollRangeToVisible(f) }
    }
    private func multi(_ t: String?) {
        undoManager?.beginUndoGrouping(); var shift = 0; var out: [NSRange] = []
        for c in carets.sorted(by: { $0.location < $1.location }) { var r = NSRange(location: c.location + shift, length: c.length); if t == nil && r.length == 0 && r.location > 0 { r = NSRange(location: r.location - 1, length: 1) }; let n = t ?? ""; edit(r, n); out.append(NSRange(location: r.location + n.utf16.count, length: 0)); shift += n.utf16.count - r.length }
        undoManager?.endUndoGrouping(); carets = out; if let f = out.first { setSelectedRange(f) }
    }
    override func cancelOperation(_ sender: Any?) { if popup.isVisible { popup.hide() } else if !carets.isEmpty { carets = []; setSelectedRange(NSRange(location: selectedRange().location, length: 0)) } else { super.cancelOperation(sender) } }
    override func mouseDown(with e: NSEvent) {
        carets = []; popup.hide()
        let p = convert(e.locationInWindow, from: nil)
        if p.x - visibleRect.minX < gutter, let o = owner { let i = characterIndexForInsertion(at: NSPoint(x: textContainerOrigin.x + 1, y: p.y)), n = o.line(at: i); if e.modifierFlags.contains(.option) { if bookmarks.contains(n) { bookmarks.remove(n) } else { bookmarks.insert(n) } } else if o.foldable(n) != nil, e.clickCount == 2 || folds.contains(n) { o.toggleFold(n) } else if e.clickCount == 1 { if breakpoints.contains(n) { breakpoints.remove(n) } else { breakpoints.insert(n) } }; return }
        super.mouseDown(with: e)
    }
    override func moveUp(_ s: Any?) { if popup.isVisible { popup.move(-1) } else { super.moveUp(s) } }
    override func moveDown(_ s: Any?) { if popup.isVisible { popup.move(1) } else { super.moveDown(s) } }
    override func resignFirstResponder() -> Bool { popup.hide(); needsDisplay = true; return super.resignFirstResponder() }
    override func becomeFirstResponder() -> Bool { needsDisplay = true; return super.becomeFirstResponder() }

    // MARK: Completion
    func wordPrefix() -> String { let s = string as NSString; var i = selectedRange().location; let e = i; while i > 0, let u = UnicodeScalar(s.character(at: i - 1)), CharacterSet.alphanumerics.contains(u) || u == "_" { i -= 1 }; let w = s.substring(with: NSRange(location: i, length: e - i)); return w.first?.isNumber == true ? "" : w }
    func refreshCompletion() {
        guard completionEnabled, !hasMarkedText(), selectedRange().length == 0, wordPrefix().count >= 2, let o = owner, window?.firstResponder === self else { popup.hide(); return }
        let c = o.completions(); guard !c.isEmpty, let w = window else { popup.hide(); return }
        popup.show(Array(c.prefix(6)), at: firstRect(forCharacterRange: NSRange(location: selectedRange().location - wordPrefix().utf16.count, length: 0), actualRange: nil), in: w)
    }
    private func acceptCompletion() -> Bool { guard popup.isVisible, popup.touched, let c = popup.current else { if popup.isVisible { popup.hide() }; return false }; let n = wordPrefix().utf16.count, at = selectedRange().location; popup.hide(); edit(NSRange(location: at - n, length: n), c, select: NSRange(location: at - n + c.utf16.count, length: 0)); popup.hide(); return true }
}

/// Suggestions stay out of the way: Return and Tab keep their normal meaning until you pick with an arrow key.
final class CompletionPopup {
    private let panel = NSPanel(contentRect: .zero, styleMask: [.borderless, .nonactivatingPanel], backing: .buffered, defer: true)
    private let stack = NSStackView()
    private var items: [String] = []; private(set) var index = -1
    var touched: Bool { index >= 0 }
    var isVisible: Bool { panel.isVisible }
    var current: String? { items.indices.contains(index) ? items[index] : nil }
    init() {
        panel.isOpaque = false; panel.backgroundColor = .clear; panel.hasShadow = true; panel.level = .popUpMenu
        let fx = NSVisualEffectView(); fx.material = .menu; fx.state = .active; fx.wantsLayer = true; fx.layer?.cornerRadius = 10; fx.layer?.masksToBounds = true
        stack.orientation = .vertical; stack.alignment = .leading; stack.spacing = 1; stack.edgeInsets = NSEdgeInsets(top: 6, left: 6, bottom: 6, right: 6); stack.translatesAutoresizingMaskIntoConstraints = false
        fx.addSubview(stack); NSLayoutConstraint.activate([stack.leadingAnchor.constraint(equalTo: fx.leadingAnchor), stack.trailingAnchor.constraint(equalTo: fx.trailingAnchor), stack.topAnchor.constraint(equalTo: fx.topAnchor), stack.bottomAnchor.constraint(equalTo: fx.bottomAnchor)])
        panel.contentView = fx
    }
    func show(_ i: [String], at r: NSRect, in w: NSWindow) { items = i; index = -1; render(); let s = stack.fittingSize; panel.setFrame(NSRect(x: r.minX - 12, y: r.minY - s.height - 4, width: max(180, s.width), height: s.height), display: true); if panel.parent == nil { w.addChildWindow(panel, ordered: .above) }; panel.orderFront(nil) }
    func hide() { guard panel.isVisible else { return }; panel.parent?.removeChildWindow(panel); panel.orderOut(nil); index = -1 }
    func move(_ d: Int) { index = min(items.count - 1, max(0, index + d)); render() }
    private func render() {
        stack.arrangedSubviews.forEach { $0.removeFromSuperview() }
        for (k, s) in items.enumerated() { let t = NSTextField(labelWithString: s); t.font = .monospacedSystemFont(ofSize: 12, weight: k == index ? .semibold : .regular); t.textColor = k == index ? Ink.nsIon : Ink.nsText; let b = NSView(); t.translatesAutoresizingMaskIntoConstraints = false; b.addSubview(t); NSLayoutConstraint.activate([t.leadingAnchor.constraint(equalTo: b.leadingAnchor, constant: 6), t.trailingAnchor.constraint(lessThanOrEqualTo: b.trailingAnchor, constant: -6), t.topAnchor.constraint(equalTo: b.topAnchor, constant: 3), t.bottomAnchor.constraint(equalTo: b.bottomAnchor, constant: -3)]); stack.addArrangedSubview(b) }
    }
}

/// The newest visible host owns the shared editor. A screen that is fading out can never take it back.
final class EditorSlot: NSView {
    static var count = 0
    let serial: Int
    init() { Self.count += 1; serial = Self.count; super.init(frame: .zero) }
    required init?(coder: NSCoder) { fatalError() }
    private weak var wanted: EditorController?
    func mount(_ c: EditorController) {
        if let old = wanted, old !== c { old.hosts.remove(self) }
        wanted = c; c.hosts.add(self)
        let s = c.scroll; if s.superview === self { return }
        if let o = s.superview as? EditorSlot, o.wanted === c, o.window != nil, o.serial > serial { return }
        subviews.forEach { $0.removeFromSuperview() }; s.removeFromSuperview(); s.frame = bounds; addSubview(s); needsLayout = true
    }
    override func layout() { super.layout(); subviews.forEach { if $0.frame != bounds { $0.frame = bounds } } }
    override func viewDidMoveToWindow() { super.viewDidMoveToWindow(); if window != nil, let c = wanted { mount(c) } }
    func release() {
        guard let c = wanted else { subviews.forEach { $0.removeFromSuperview() }; return }
        wanted = nil; c.hosts.remove(self)
        let had = c.scroll.superview === self
        subviews.forEach { $0.removeFromSuperview() }
        if had, let next = c.hosts.allObjects.filter({ $0 !== self && $0.window != nil }).max(by: { $0.serial < $1.serial }) { next.mount(c) }
    }
}
struct EditorHost: NSViewRepresentable {
    let controller: EditorController
    func makeNSView(context: Context) -> EditorSlot { let v = EditorSlot(); v.mount(controller); return v }
    func updateNSView(_ v: EditorSlot, context: Context) { v.mount(controller) }
    static func dismantleNSView(_ v: EditorSlot, coordinator: ()) { v.release() }
}
