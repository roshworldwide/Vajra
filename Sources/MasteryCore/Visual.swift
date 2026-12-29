import Foundation

/// One moment of a reference algorithm. Views draw it; the event list reads it aloud.
public struct VizFrame: Sendable, Identifiable {
    public enum Role: String, Sendable { case idle, active, compare, done, window, rejected, pivot, frontier }
    public struct Cell: Sendable { public var text: String, role: Role; public init(_ t: String, _ r: Role = .idle) { text = t; role = r } }
    public struct Node: Sendable { public var id: Int, label: String, note: String, x: Double, y: Double, role: Role }
    public struct Edge: Sendable { public var a: Int, b: Int, label: String, role: Role, directed: Bool }
    public struct Table: Sendable { public var rows: [String], columns: [String], cells: [[Cell]] }
    public var id = 0, caption: String, invariant = "", line = 0
    public var array: [Cell] = [], arrayLabel = "", second: [Cell] = [], secondLabel = "", pointers: [String: Int] = [:]
    public var nodes: [Node] = [], edges: [Edge] = [], table: Table?, lists: [(name: String, items: [String])] = [], result = ""
    init(_ c: String, line: Int = 0, invariant: String = "") { caption = c; self.line = line; self.invariant = invariant }
}
public struct VizInput: Sendable, Equatable {
    public var numbers: [Int] = [], target = 0
    public struct Edge: Sendable, Equatable, Hashable { public var a: Int, b: Int, w: Int; public init(_ a: Int, _ b: Int, _ w: Int = 1) { self.a = a; self.b = b; self.w = w } }
    public var n = 0, edges: [Edge] = [], start = 0, goal = 0
    public init(numbers: [Int] = [], target: Int = 0, n: Int = 0, edges: [Edge] = [], start: Int = 0, goal: Int = 0) { self.numbers = numbers; self.target = target; self.n = n; self.edges = edges; self.start = start; self.goal = goal }
    public func point(_ i: Int) -> (Double, Double) { let a = -Double.pi / 2 + 2 * .pi * Double(i) / Double(max(1, n)); return (0.5 + 0.4 * cos(a), 0.5 + 0.4 * sin(a)) }
}
public struct VizAlgorithm: Sendable, Identifiable {
    public enum Shape: Sendable { case numbers, numbersTarget, single, graph, weighted, dag }
    public var id: String, title: String, idea: String, shape: Shape, pseudocode: [String], targetLabel: String
    public var example: VizInput
    let limit: Int, sorted: Bool, positive: Bool
    let body: @Sendable (VizInput) -> [VizFrame]
    /// Separately written check of the final result.
    public let expected: @Sendable (VizInput) -> String

    public func problem(with i: VizInput) -> String? {
        switch shape {
        case .numbers, .numbersTarget:
            if i.numbers.isEmpty { return "Enter at least one number." }
            if i.numbers.count > limit { return "Up to \(limit) values stay readable here." }
            if i.numbers.contains(where: { abs($0) > 999 }) { return "Keep values between −999 and 999." }
            if sorted && i.numbers != i.numbers.sorted() { return "This only works on sorted values. Sort them first, or watch it fail in Learn." }
            if positive && i.numbers.contains(where: { $0 <= 0 }) { return id == "window" ? "This window only works when every value is positive. With a negative value, shrinking can throw away the answer." : "Every value must be positive here." }
            if shape == .numbersTarget && positive && i.target < 0 { return "The target must be 0 or more." }
        case .single: if i.target < 0 || i.target > limit { return "Choose a number from 0 to \(limit)." }
        case .graph, .weighted, .dag:
            if i.n < 1 || i.n > 10 { return "Use 1 to 10 nodes." }
            if i.edges.contains(where: { !(0..<i.n).contains($0.a) || !(0..<i.n).contains($0.b) }) { return "An edge names a node that does not exist." }
            if id == "dijkstra" && i.edges.contains(where: { $0.w < 0 }) { return "A negative edge breaks Dijkstra: a finished node could still improve. Use Bellman–Ford." }
        }
        return nil
    }
    public func run(_ i: VizInput) -> [VizFrame] { var f = body(i); for k in f.indices { f[k].id = k }; return f }
    public func random(seed: UInt64) -> VizInput {
        var g = SplitMix(seed)
        switch shape {
        case .numbers, .numbersTarget:
            let n = Int.random(in: 4...min(9, limit), using: &g)
            var a = (0..<n).map { _ in Int.random(in: positive ? 1...9 : -6...12, using: &g) }
            if sorted { a.sort() }
            var x = VizInput(numbers: a, target: Int.random(in: positive ? 4...16 : 0...12, using: &g))
            if sorted && Bool.random(using: &g) { x.target = id == "pairs" ? a[0] + a[n - 1] : a[Int.random(in: 0..<n, using: &g)] }
            return x
        case .single: return VizInput(target: Int.random(in: 2...min(limit, 8), using: &g))
        case .graph, .weighted, .dag:
            let n = Int.random(in: 5...8, using: &g); var s: Set<[Int]> = [], e: [VizInput.Edge] = []
            for v in 1..<n { let u = Int.random(in: 0..<v, using: &g); s.insert([u, v]); e.append(.init(u, v, Int.random(in: 1...9, using: &g))) }
            for _ in 0..<n / 2 { let a = Int.random(in: 0..<n, using: &g), b = Int.random(in: 0..<n, using: &g); if a < b, s.insert([a, b]).inserted { e.append(.init(a, b, Int.random(in: 1...9, using: &g))) } }
            return VizInput(n: n, edges: e, start: 0, goal: n - 1)
        }
    }
}

private typealias F = VizFrame
private typealias C = VizFrame.Cell
private func cells(_ a: [Int], _ r: (Int) -> F.Role = { _ in .idle }) -> [C] { a.enumerated().map { C("\($1)", r($0)) } }
private func adjacency(_ i: VizInput, directed: Bool) -> [[(Int, Int)]] { var g = Array(repeating: [(Int, Int)](), count: i.n); for e in i.edges { g[e.a].append((e.b, e.w)); if !directed { g[e.b].append((e.a, e.w)) } }; return g.map { $0.sorted { $0.0 < $1.0 } } }
private func graph(_ i: VizInput, directed: Bool = false, weights: Bool = false, note: (Int) -> String = { _ in "" }, role: (Int) -> F.Role, edge: (VizInput.Edge) -> F.Role = { _ in .idle }) -> ([F.Node], [F.Edge]) {
    ((0..<i.n).map { let p = i.point($0); return F.Node(id: $0, label: "\($0)", note: note($0), x: p.0, y: p.1, role: role($0)) }, i.edges.map { F.Edge(a: $0.a, b: $0.b, label: weights ? "\($0.w)" : "", role: edge($0), directed: directed) })
}
private func treeNodes(_ v: [String], role: (Int) -> F.Role) -> ([F.Node], [F.Edge]) {   // implicit binary tree, 0-based
    let depth = max(1, Int(log2(Double(max(1, v.count)))) + 1)
    let n = v.indices.filter { !v[$0].isEmpty }.map { i -> F.Node in let d = Int(log2(Double(i + 1))), k = i + 1 - (1 << d); return F.Node(id: i, label: v[i], note: "", x: (Double(k) + 0.5) / Double(1 << d), y: (Double(d) + 0.5) / Double(depth), role: role(i)) }
    return (n, n.filter { $0.id > 0 }.map { F.Edge(a: ($0.id - 1) / 2, b: $0.id, label: "", role: .idle, directed: false) })
}

public enum VisualLab {
    public static let all: [VizAlgorithm] = [
        make("sum", "Running sum", "One variable remembers everything so far.", .numbers, ["total = 0", "for each value", "  total = total + value", "print total"], [3, 1, 4, 1, 5]) { i in
            var f = [F("Nothing has been added, so the total is 0.", line: 0)]; f[0].array = cells(i.numbers); f[0].lists = [("total", ["0"])]; var t = 0
            for (k, x) in i.numbers.enumerated() { let b = t; t += x; var g = F("Before this turn the total was \(b). Add \(x), so it is \(t).", line: 2, invariant: "total = sum of the first \(k + 1) values"); g.array = cells(i.numbers) { $0 < k ? .done : $0 == k ? .active : .idle }; g.pointers = ["value": k]; g.lists = [("total", ["\(t)"])]; f.append(g) }
            f[f.count - 1].result = "\(t)"; return f
        } check: { "\($0.numbers.reduce(0, +))" },
        make("nested", "Nested loops", "The inner loop starts again for every turn of the outer one.", .single, ["for row in 1…n", "  for column in 1…row", "    count = count + 1", "print count"], [], target: 4, label: "Rows", limit: 9) { i in
            var f: [F] = [], c = 0; let n = i.target
            func t(_ r: Int, _ k: Int) -> F.Table { .init(rows: (0..<n).map { "\($0 + 1)" }, columns: (0..<n).map { "\($0 + 1)" }, cells: (0..<n).map { y in (0..<n).map { x in C(y < r || (y == r && x <= k) ? "●" : "", y == r && x == k ? .active : y < r || (y == r && x < k) ? .done : .idle) } }) }
            var s = F("No rows yet.", line: 0); s.table = t(-1, -1); s.result = "0"; f.append(s)
            for r in 0..<n { for k in 0...r { c += 1; var g = F("Row \(r + 1), column \(k + 1). That is step \(c).", line: 2, invariant: "Finished rows contributed 1 + 2 + … steps"); g.table = t(r, k); g.lists = [("count", ["\(c)"])]; g.result = "\(c)"; f.append(g) } }
            return f
        } check: { "\($0.target * ($0.target + 1) / 2)" },
        make("stackqueue", "Stack and queue", "A stack gives back the newest item. A queue gives back the oldest.", .numbers, ["add every value to both", "take from the stack: newest first", "take from the queue: oldest first"], [1, 2, 3, 4]) { i in
            var f: [F] = [], s: [Int] = [], q: [Int] = [], so: [Int] = [], qo: [Int] = []
            func add(_ c: String, _ l: Int) { var g = F(c, line: l, invariant: "Both hold the same items until something is taken"); g.array = cells(s) { $0 == s.count - 1 ? .active : .idle }; g.arrayLabel = "Stack (top at the right)"; g.second = cells(q) { $0 == 0 ? .active : .idle }; g.secondLabel = "Queue (front at the left)"; g.lists = [("from stack", so.map(String.init)), ("from queue", qo.map(String.init))]; f.append(g) }
            for x in i.numbers { s.append(x); q.append(x); add("Add \(x) to both.", 0) }
            while let x = s.popLast() { so.append(x); let y = q.removeFirst(); qo.append(y); add("The stack gives \(x), the newest. The queue gives \(y), the oldest.", 1) }
            f[f.count - 1].result = so.map(String.init).joined(separator: " ") + " | " + qo.map(String.init).joined(separator: " "); return f
        } check: { $0.numbers.reversed().map(String.init).joined(separator: " ") + " | " + $0.numbers.map(String.init).joined(separator: " ") },
        make("listreverse", "Reverse a linked list", "Turn one arrow at a time and keep hold of the rest.", .numbers, ["previous = nothing, current = head", "while current exists", "  next = current.next", "  current.next = previous", "  previous = current, current = next"], [1, 2, 3, 4], limit: 8) { i in
            let n = i.numbers.count; var next: [Int?] = (0..<n).map { $0 + 1 < n ? $0 + 1 : nil }, prev: Int?, cur: Int? = 0, f: [F] = []
            func add(_ c: String, _ l: Int) { var g = F(c, line: l, invariant: "Everything before “current” already points backward"); g.nodes = (0..<n).map { F.Node(id: $0, label: "\(i.numbers[$0])", note: $0 == cur ? "current" : $0 == prev ? "previous" : "", x: (Double($0) + 0.5) / Double(n), y: 0.5, role: $0 == cur ? .active : $0 == prev ? .done : .idle) }
                g.edges = (0..<n).compactMap { k in next[k].map { F.Edge(a: k, b: $0, label: "", role: $0 < k ? .done : .idle, directed: true) } }; f.append(g) }
            add("Start at the head. Nothing is reversed.", 0)
            while let c = cur { let nx = next[c]; next[c] = prev; prev = c; cur = nx; add("Point \(i.numbers[c]) back\(f.count == 1 ? " to nothing. It is the new tail" : ""), then move on.", 3) }
            var out: [Int] = [], k = prev; while let x = k { out.append(i.numbers[x]); k = next[x] }
            f[f.count - 1].result = out.map(String.init).joined(separator: " "); return f
        } check: { $0.numbers.reversed().map(String.init).joined(separator: " ") },
        make("binary", "Binary search", "Each question throws away half of what is left.", .numbersTarget, ["low = 0, high = n", "while low < high", "  middle = (low + high) / 2", "  if value[middle] < target: low = middle + 1", "  else: high = middle", "low is the first position not below the target"], [1, 3, 4, 7, 9, 12, 15], target: 9, label: "Target", sorted: true) { i in
            let a = i.numbers, t = i.target; var lo = 0, hi = a.count, f: [F] = []
            func add(_ c: String, _ l: Int, _ m: Int?) { var g = F(c, line: l, invariant: "Everything left of low is below \(t). Everything from high on is at least \(t)."); g.array = cells(a) { $0 == m ? .compare : $0 >= lo && $0 < hi ? .window : $0 < lo ? .rejected : .done }; g.pointers = ["low": lo, "high": hi]; if let m { g.pointers["middle"] = m }; f.append(g) }
            add("All \(a.count) positions are possible.", 0, nil)
            while lo < hi { let m = (lo + hi) / 2; if a[m] < t { add("\(a[m]) is below \(t), so the answer is to the right.", 3, m); lo = m + 1 } else { add("\(a[m]) is not below \(t), so the answer is here or to the left.", 4, m); hi = m } }
            add(lo < a.count && a[lo] == t ? "Found \(t) at position \(lo)." : "\(t) is not here. It would go at position \(lo).", 5, nil); f[f.count - 1].result = "\(lo)"; return f
        } check: { i in "\(i.numbers.firstIndex { $0 >= i.target } ?? i.numbers.count)" },
        make("pairs", "Two pointers", "Sorted order tells you which end to move.", .numbersTarget, ["left = first, right = last", "while left < right", "  if sum is too small: left moves right", "  if sum is too big: right moves left", "  else: found"], [1, 2, 4, 6, 8, 11], target: 10, label: "Pair sum", sorted: true) { i in
            let a = i.numbers; var l = 0, r = a.count - 1, f: [F] = [], res = "none"
            while l < r { let s = a[l] + a[r]; let c = s < i.target ? "\(a[l]) + \(a[r]) = \(s), too small. \(a[l]) cannot work with anything smaller, so drop it." : s > i.target ? "\(a[l]) + \(a[r]) = \(s), too big. \(a[r]) cannot work with anything bigger, so drop it." : "\(a[l]) + \(a[r]) = \(s). Found."
                var g = F(c, line: s < i.target ? 2 : s > i.target ? 3 : 4, invariant: "No dropped value is part of an answer that is still possible"); g.array = cells(a) { $0 == l || $0 == r ? .compare : $0 > l && $0 < r ? .window : .rejected }; g.pointers = ["left": l, "right": r]; f.append(g)
                if s < i.target { l += 1 } else if s > i.target { r -= 1 } else { res = "\(a[l]) \(a[r])"; break } }
            if res == "none" { var g = F("The pointers met. No pair adds up to \(i.target).", line: 1); g.array = cells(a) { _ in .rejected }; f.append(g) }
            f[f.count - 1].result = res; return f
        } check: { i in let a = i.numbers; for x in a.indices { for y in stride(from: a.count - 1, to: x, by: -1) where a[x] + a[y] == i.target { return "\(a[x]) \(a[y])" } }; return "none" },
        make("window", "Sliding window", "Grow on the right, shrink on the left, never start over.", .numbersTarget, ["left = 0, sum = 0", "for right in all positions", "  add value[right]", "  while sum > limit: remove value[left], left moves", "  best = max(best, window length)"], [2, 1, 3, 1, 1, 4, 1], target: 6, label: "Sum limit", positive: true) { i in
            let a = i.numbers; var l = 0, s = 0, best = 0, f: [F] = []
            func add(_ c: String, _ ln: Int, _ r: Int) { var g = F(c, line: ln, invariant: "The window is the longest one ending at “right” with a sum of at most \(i.target)"); g.array = cells(a) { $0 >= l && $0 <= r ? .window : .idle }; g.pointers = ["left": l, "right": r]; g.lists = [("sum", ["\(s)"]), ("best", ["\(best)"])]; f.append(g) }
            for r in a.indices { s += a[r]; add("Take in \(a[r]). The sum is \(s).", 2, r); while s > i.target { s -= a[l]; l += 1; add("Too much. Let go of \(a[l - 1]). The sum is \(s).", 3, r) }; best = max(best, r - l + 1); add("Length \(r - l + 1). Best so far \(best).", 4, r) }
            f[f.count - 1].result = "\(best)"; return f
        } check: { i in var b = 0; for x in i.numbers.indices { var s = 0; for y in x..<i.numbers.count { s += i.numbers[y]; if s <= i.target { b = max(b, y - x + 1) } } }; return "\(b)" },
        make("prefix", "Prefix sums", "Pay once, then answer any range with one subtraction.", .numbers, ["prefix[0] = 0", "prefix[i + 1] = prefix[i] + value[i]", "sum of a range = prefix[end] − prefix[start]"], [3, 1, 4, 1, 5, 9]) { i in
            let a = i.numbers; var p = [0], f: [F] = []
            func add(_ c: String, _ l: Int, _ k: Int) { var g = F(c, line: l, invariant: "prefix[i] is the sum of the first i values"); g.array = cells(a) { $0 == k ? .active : $0 < k ? .done : .idle }; g.arrayLabel = "values"; g.second = cells(p) { $0 == p.count - 1 ? .active : .done }; g.secondLabel = "prefix"; f.append(g) }
            add("Start with 0, the sum of nothing.", 0, -1)
            for (k, x) in a.enumerated() { p.append(p[k] + x); add("\(p[k]) + \(x) = \(p[k + 1]).", 1, k) }
            var g = F("Positions 1 to \(a.count - 1): \(p[a.count]) − \(p[min(1, a.count)]) = \(p[a.count] - p[min(1, a.count)]).", line: 2); g.array = cells(a) { $0 >= 1 ? .window : .idle }; g.second = cells(p) { $0 == min(1, a.count) || $0 == a.count ? .compare : .idle }; g.arrayLabel = "values"; g.secondLabel = "prefix"; g.result = "\(p[a.count] - p[min(1, a.count)])"; f.append(g); return f
        } check: { "\($0.numbers.dropFirst().reduce(0, +))" },
        sorter("insertion", "Insertion sort", "Slide each new card into the sorted hand.", ["for each value from the second", "  while the left neighbour is bigger", "    swap with it"]) { a, add in
            for k in 1..<max(1, a.count) { var j = k; add(a, "Pick up \(a[k]).", 0, [k: .active], 0..<k, "The first \(k) values are sorted"); while j > 0 && a[j - 1] > a[j] { a.swapAt(j, j - 1); j -= 1; add(a, "\(a[j]) is smaller than \(a[j + 1]), so it moves left.", 2, [j: .active, j + 1: .compare], 0..<k + 1, "Everything right of the moving value inside the hand is bigger than it") } } },
        sorter("merge", "Merge sort", "Two sorted halves combine in one pass.", ["split in half", "sort each half", "merge: take the smaller front value"]) { a, add in
            func go(_ l: Int, _ r: Int, _ a: inout [Int], _ add: Step) { guard r - l > 1 else { return }; let m = (l + r) / 2; go(l, m, &a, add); go(m, r, &a, add)
                var o: [Int] = [], x = l, y = m; while x < m || y < r { if y >= r || (x < m && a[x] <= a[y]) { o.append(a[x]); x += 1 } else { o.append(a[y]); y += 1 } }
                a.replaceSubrange(l..<r, with: o); add(a, "Merge positions \(l)–\(m - 1) with \(m)–\(r - 1).", 2, [:], l..<r, "Positions \(l) to \(r - 1) are sorted") }
            go(0, a.count, &a, add) },
        sorter("quick", "Quicksort", "One pivot lands in its final place each round.", ["choose the last value as pivot", "move smaller values to the left", "put the pivot between them", "repeat on both sides"]) { a, add in
            func go(_ l: Int, _ r: Int, _ a: inout [Int], _ add: Step) { guard l < r else { return }; let p = a[r]; var k = l; for j in l..<r { if a[j] < p { a.swapAt(k, j); k += 1; add(a, "\(p) is the pivot. \(a[k - 1]) is smaller and goes left.", 1, [r: .pivot, k - 1: .active], l..<r + 1, "Positions \(l) to \(k - 1) are below the pivot") } }
                a.swapAt(k, r); add(a, "The pivot \(p) is now in its final place.", 2, [k: .done], l..<r + 1, "Left is smaller, right is not"); go(l, k - 1, &a, add); go(k + 1, r, &a, add) }
            go(0, a.count - 1, &a, add) },
        make("heap", "Heap", "The smallest value always sits on top.", .numbers, ["add at the end", "while smaller than its parent: swap up", "take the top, move the last value there", "while bigger than a child: swap down"], [7, 3, 9, 1, 5, 2], limit: 12) { i in
            var h: [Int] = [], f: [F] = [], out: [Int] = []
            func add(_ c: String, _ l: Int, _ k: Int) { var g = F(c, line: l, invariant: "Every parent is at most as big as its children, except where we are repairing"); g.array = cells(h) { $0 == k ? .active : .idle }; (g.nodes, g.edges) = treeNodes(h.map(String.init)) { $0 == k ? .active : .idle }; g.lists = [("taken", out.map(String.init))]; f.append(g) }
            for x in i.numbers { h.append(x); var k = h.count - 1; add("Add \(x) at the end.", 0, k); while k > 0 && h[(k - 1) / 2] > h[k] { h.swapAt(k, (k - 1) / 2); k = (k - 1) / 2; add("\(x) is smaller than its parent. Swap up.", 1, k) } }
            while !h.isEmpty { out.append(h[0]); let l = h.removeLast(); if !h.isEmpty { h[0] = l }; add("Take \(out.last!) from the top.", 2, 0); var k = 0
                while true { let c = [2 * k + 1, 2 * k + 2].filter { $0 < h.count }.min { h[$0] < h[$1] }; guard let c, h[c] < h[k] else { break }; h.swapAt(c, k); k = c; add("Swap down past the smaller child.", 3, k) } }
            f[f.count - 1].result = out.map(String.init).joined(separator: " "); return f
        } check: { $0.numbers.sorted().map(String.init).joined(separator: " ") },
        make("recursion", "Recursive calls", "Each call waits for a smaller one to finish.", .single, ["f(n):", "  if n is 0: return 1", "  return n × f(n − 1)"], [], target: 4, label: "n", limit: 12) { i in
            var f: [F] = [], s: [String] = []; var v = 1
            func add(_ c: String, _ l: Int) { var g = F(c, line: l, invariant: "Waiting calls are stacked. The newest finishes first."); g.lists = [("call stack", s)]; f.append(g) }
            for k in stride(from: i.target, through: 0, by: -1) { s.append("f(\(k))"); add(k == 0 ? "f(0) is the base case." : "f(\(k)) needs f(\(k - 1)) first.", k == 0 ? 1 : 2) }
            for k in 0...i.target { if k > 0 { v *= k }; s.removeLast(); if !s.isEmpty { s[s.count - 1] = "f(\(k + 1)) = \(k + 1) × \(v)" }; add("f(\(k)) returns \(v).", 2) }
            f[f.count - 1].result = "\(v)"; return f
        } check: { "\((1...max(1, $0.target)).reduce(1, *))" },
        make("memo", "Memoization", "Write an answer down and never compute it twice.", .single, ["f(n): if n is in the table, return it", "  if n < 2: answer is n", "  else: f(n − 1) + f(n − 2)", "  write the answer in the table"], [], target: 7, label: "n", limit: 20) { i in
            var m = Array(repeating: -1, count: i.target + 1), f: [F] = [], calls = 0
            func add(_ c: String, _ l: Int, _ k: Int) { var g = F(c, line: l, invariant: "A filled cell never changes"); g.array = m.enumerated().map { C($1 < 0 ? "·" : "\($1)", $0 == k ? .active : $1 < 0 ? .idle : .done) }; g.pointers = ["n": k]; g.lists = [("calls", ["\(calls)"])]; f.append(g) }
            func go(_ n: Int) -> Int { calls += 1; if m[n] >= 0 { add("f(\(n)) is already \(m[n]). No work.", 0, n); return m[n] }; add("f(\(n)) is not known yet.", 1, n); let v = n < 2 ? n : go(n - 1) + go(n - 2); m[n] = v; add("Write f(\(n)) = \(v).", 3, n); return v }
            let v = go(i.target); f[f.count - 1].result = "\(v)"; return f
        } check: { i in var a = 0, b = 1; for _ in 0..<i.target { (a, b) = (b, a + b) }; return "\(a)" },
        make("traversal", "Tree traversal", "Same tree, three orders. Only the moment of “visit” changes.", .numbers, ["walk(node):", "  walk(left)", "  visit node", "  walk(right)"], [8, 3, 10, 1, 6, 9, 14], limit: 15) { i in
            let a = i.numbers; var o: [Int] = [], done: Set<Int> = [], f: [F] = [], st: [String] = []
            func add(_ c: String, _ l: Int, _ k: Int) { var g = F(c, line: l, invariant: "Everything in the left part is visited before the node"); (g.nodes, g.edges) = treeNodes(a.map(String.init)) { $0 == k ? .active : done.contains($0) ? .done : .idle }; g.lists = [("visited", o.map(String.init)), ("waiting", st)]; f.append(g) }
            func go(_ k: Int) { guard k < a.count else { return }; st.append("\(a[k])"); add("Go to \(a[k]). Its left side comes first.", 1, k); go(2 * k + 1); o.append(a[k]); done.insert(k); add("Visit \(a[k]).", 2, k); go(2 * k + 2); st.removeLast() }
            go(0); f[f.count - 1].result = o.map(String.init).joined(separator: " "); return f
        } check: { i in var s: [Int] = [], k = 0, o: [Int] = []; while !s.isEmpty || k < i.numbers.count { while k < i.numbers.count { s.append(k); k = 2 * k + 1 }; k = s.removeLast(); o.append(i.numbers[k]); k = 2 * k + 2 }; return o.map(String.init).joined(separator: " ") },
        make("bfs", "Breadth-first search", "Explore in rings, so the first arrival uses the fewest edges.", .graph, ["put the start in a queue, distance 0", "take the oldest node", "  each unseen neighbour: distance + 1, add to queue"], []) { i in
            let g = adjacency(i, directed: false); var d = Array(repeating: -1, count: i.n), q = [i.start], done: Set<Int> = [], f: [F] = []; d[i.start] = 0
            func add(_ c: String, _ l: Int, _ u: Int) { var x = F(c, line: l, invariant: "The queue holds at most two distances, smaller ones first"); (x.nodes, x.edges) = graph(i, note: { d[$0] < 0 ? "" : "d=\(d[$0])" }, role: { $0 == u ? .active : done.contains($0) ? .done : q.contains($0) ? .frontier : .idle }, edge: { e in d[e.a] >= 0 && d[e.b] >= 0 && abs(d[e.a] - d[e.b]) == 1 ? .done : .idle }); x.lists = [("queue", q.map(String.init))]; f.append(x) }
            add("Start at \(i.start).", 0, i.start)
            while !q.isEmpty { let u = q.removeFirst(); var new: [Int] = []; for (v, _) in g[u] where d[v] < 0 { d[v] = d[u] + 1; q.append(v); new.append(v) }; done.insert(u); add(new.isEmpty ? "Node \(u) has no unseen neighbours." : "From \(u), reach \(new.map(String.init).joined(separator: ", ")) at distance \(d[u] + 1).", 2, u) }
            f[f.count - 1].result = d.map(String.init).joined(separator: " "); return f
        } check: { i in var d = Array(repeating: 99, count: i.n); d[i.start] = 0; for _ in 0..<i.n { for e in i.edges { d[e.b] = min(d[e.b], d[e.a] + 1); d[e.a] = min(d[e.a], d[e.b] + 1) } }; return d.map { $0 > 90 ? "-1" : "\($0)" }.joined(separator: " ") },
        make("dfs", "Depth-first search", "Follow one path to its end, then back up.", .graph, ["visit(node): mark it", "  each unmarked neighbour: visit(neighbour)"], []) { i in
            let g = adjacency(i, directed: false); var seen: Set<Int> = [], o: [Int] = [], st: [Int] = [], f: [F] = [], used: Set<VizInput.Edge> = []
            func add(_ c: String, _ l: Int, _ u: Int) { var x = F(c, line: l, invariant: "The stack is the path from the start to here"); (x.nodes, x.edges) = graph(i, note: { o.firstIndex(of: $0).map { "#\($0 + 1)" } ?? "" }, role: { $0 == u ? .active : st.contains($0) ? .frontier : seen.contains($0) ? .done : .idle }, edge: { used.contains($0) ? .done : .idle }); x.lists = [("path", st.map(String.init))]; f.append(x) }
            func go(_ u: Int) { seen.insert(u); o.append(u); st.append(u); add("Visit \(u).", 0, u); for (v, _) in g[u] where !seen.contains(v) { if let e = i.edges.first(where: { ($0.a == u && $0.b == v) || ($0.a == v && $0.b == u) }) { used.insert(e) }; go(v) }; st.removeLast(); if let p = st.last { add("\(u) is finished. Back to \(p).", 1, p) } }
            go(i.start); f[f.count - 1].result = o.map(String.init).joined(separator: " "); return f
        } check: { i in let g = adjacency(i, directed: false); var s = [i.start], seen: Set<Int> = [], o: [Int] = []; while let u = s.popLast() { if !seen.insert(u).inserted { continue }; o.append(u); for (v, _) in g[u].reversed() where !seen.contains(v) { s.append(v) } }; return o.map(String.init).joined(separator: " ") },
        make("dijkstra", "Dijkstra", "Always finish the closest unfinished node.", .weighted, ["distance to start is 0, others unknown", "pick the closest unfinished node", "  try to improve each neighbour", "  mark the node finished"], []) { i in
            let g = adjacency(i, directed: false), inf = 1 << 30; var d = Array(repeating: inf, count: i.n), p = Array(repeating: -1, count: i.n), done: Set<Int> = [], f: [F] = []; d[i.start] = 0
            func add(_ c: String, _ l: Int, _ u: Int) { var x = F(c, line: l, invariant: "A finished distance can never improve, because no edge is negative"); (x.nodes, x.edges) = graph(i, weights: true, note: { d[$0] == inf ? "∞" : "\(d[$0])" }, role: { $0 == u ? .active : done.contains($0) ? .done : d[$0] < inf ? .frontier : .idle }, edge: { e in p[e.b] == e.a || p[e.a] == e.b ? .done : .idle }); x.lists = [("unfinished", (0..<i.n).filter { !done.contains($0) && d[$0] < inf }.sorted { d[$0] < d[$1] }.map { "\($0):\(d[$0])" })]; f.append(x) }
            add("Only the start is known.", 0, i.start)
            while let u = (0..<i.n).filter({ !done.contains($0) && d[$0] < inf }).min(by: { (d[$0], $0) < (d[$1], $1) }) { var b: [String] = []; for (v, w) in g[u] where d[u] + w < d[v] { d[v] = d[u] + w; p[v] = u; b.append("\(v) → \(d[v])") }; done.insert(u); add("Finish \(u) at distance \(d[u]). " + (b.isEmpty ? "Nothing improves." : "Improve \(b.joined(separator: ", "))."), 2, u) }
            f[f.count - 1].result = d.map { $0 == inf ? "-1" : "\($0)" }.joined(separator: " "); return f
        } check: { i in var d = Array(repeating: 1 << 20, count: i.n); d[i.start] = 0; for _ in 0..<i.n { for e in i.edges { d[e.b] = min(d[e.b], d[e.a] + e.w); d[e.a] = min(d[e.a], d[e.b] + e.w) } }; return d.map { $0 >= 1 << 19 ? "-1" : "\($0)" }.joined(separator: " ") },
        make("topo", "Topological order", "Take whatever waits for nothing.", .dag, ["count the arrows into each node", "take a node with none left", "  remove its arrows", "if nodes remain, there is a cycle"], []) { i in
            let g = adjacency(i, directed: true); var deg = Array(repeating: 0, count: i.n), o: [Int] = [], f: [F] = []; for e in i.edges { deg[e.b] += 1 }
            func add(_ c: String, _ l: Int, _ u: Int) { var x = F(c, line: l, invariant: "Every arrow out of a taken node points to a later one"); (x.nodes, x.edges) = graph(i, directed: true, note: { o.contains($0) ? "#\(o.firstIndex(of: $0)! + 1)" : "in \(deg[$0])" }, role: { $0 == u ? .active : o.contains($0) ? .done : deg[$0] == 0 ? .frontier : .idle }, edge: { o.contains($0.a) ? .done : .idle }); x.lists = [("order", o.map(String.init))]; f.append(x) }
            add("Count what each node waits for.", 0, -1)
            while let u = (0..<i.n).first(where: { deg[$0] == 0 && !o.contains($0) }) { o.append(u); for (v, _) in g[u] { deg[v] -= 1 }; add("\(u) waits for nothing. Take it.", 1, u) }
            if o.count < i.n { add("The rest wait for each other. That is a cycle, so no order exists.", 3, -1); f[f.count - 1].result = "cycle" } else { f[f.count - 1].result = o.map(String.init).joined(separator: " ") }
            return f
        } check: { i in var left = Set(0..<i.n), o: [Int] = []; while let u = left.sorted().first(where: { v in !i.edges.contains { $0.b == v && left.contains($0.a) } }) { left.remove(u); o.append(u) }; return left.isEmpty ? o.map(String.init).joined(separator: " ") : "cycle" },
        make("dsu", "Disjoint sets", "Every group has one leader. Joining groups joins leaders.", .graph, ["each node leads itself", "for each edge: find both leaders", "  same leader: already connected", "  else: the smaller group follows the larger"], []) { i in
            var p = Array(0..<i.n), s = Array(repeating: 1, count: i.n), f: [F] = [], used: Set<VizInput.Edge> = []
            func find(_ x: Int) -> Int { p[x] == x ? x : find(p[x]) }
            func add(_ c: String, _ l: Int, _ e: VizInput.Edge?) { var x = F(c, line: l, invariant: "Two nodes are connected exactly when their leaders match"); (x.nodes, x.edges) = graph(i, note: { "→\(find($0))" }, role: { $0 == e?.a || $0 == e?.b ? .active : find($0) == $0 ? .pivot : .idle }, edge: { $0 == e ? .active : used.contains($0) ? .done : .idle }); x.lists = [("groups", Dictionary(grouping: 0..<i.n, by: find).values.map { "{" + $0.map(String.init).joined(separator: ",") + "}" }.sorted())]; f.append(x) }
            add("Every node is its own group.", 0, nil)
            for e in i.edges { var a = find(e.a), b = find(e.b); if a == b { add("\(e.a) and \(e.b) already share leader \(a).", 2, e) } else { if s[a] < s[b] { swap(&a, &b) }; p[b] = a; s[a] += s[b]; used.insert(e); add("Join \(e.a) and \(e.b). Leader \(b) now follows \(a).", 3, e) } }
            f[f.count - 1].result = "\(Set((0..<i.n).map(find)).count)"; return f
        } check: { i in var c = Array(0..<i.n); for _ in 0..<i.n { for e in i.edges { let m = min(c[e.a], c[e.b]); c[e.a] = m; c[e.b] = m } }; return "\(Set(c).count)" },
        make("griddp", "Grid paths", "Each cell adds the two ways to arrive.", .single, ["first row and column: 1 way", "ways[r][c] = ways[r − 1][c] + ways[r][c − 1]"], [], target: 5, label: "Grid size", limit: 9) { i in
            let n = i.target; var t = Array(repeating: Array(repeating: 0, count: n), count: n), f: [F] = []
            guard n > 0 else { var g = F("An empty grid has no cells."); g.result = "0"; return [g] }
            for r in 0..<n { for c in 0..<n { t[r][c] = r == 0 || c == 0 ? 1 : t[r - 1][c] + t[r][c - 1]
                var g = F(r == 0 || c == 0 ? "Only one straight way to reach this cell." : "\(t[r - 1][c]) from above + \(t[r][c - 1]) from the left = \(t[r][c]).", line: r == 0 || c == 0 ? 0 : 1, invariant: "Every cell above and to the left is final")
                g.table = .init(rows: (0..<n).map(String.init), columns: (0..<n).map(String.init), cells: (0..<n).map { y in (0..<n).map { x in C(t[y][x] == 0 ? "" : "\(t[y][x])", y == r && x == c ? .active : (r > 0 && c > 0) && ((y == r - 1 && x == c) || (y == r && x == c - 1)) ? .compare : t[y][x] > 0 ? .done : .idle) } }); g.result = "\(t[r][c])"; f.append(g) } }
            return f
        } check: { i in let k = i.target - 1; guard k >= 0 else { return "0" }; var v = 1; for j in 0..<k { v = v * (2 * k - j) / (j + 1) }; return "\(v)" },
        make("knapsack", "Knapsack", "For each item: leave it, or make room for it.", .numbersTarget, ["best[0…capacity] = 0", "for each item (weight = value here)", "  best[c] = max(leave it, take it + best[c − weight])"], [3, 4, 5, 2], target: 9, label: "Capacity", positive: true) { i in
            let w = i.numbers, cap = min(20, i.target); var t = Array(repeating: Array(repeating: 0, count: cap + 1), count: w.count + 1), f: [F] = []
            func add(_ c: String, _ r: Int, _ k: Int) { var g = F(c, line: r == 0 ? 0 : 2, invariant: "Row \(r) is the best using only the first \(r) items"); g.table = .init(rows: ["none"] + w.map(String.init), columns: (0...cap).map(String.init), cells: (0...w.count).map { y in (0...cap).map { x in C(y <= r ? "\(t[y][x])" : "", y == r && x == k ? .active : r > 0 && y == r - 1 && (x == k || x == k - w[r - 1]) ? .compare : y <= r ? .done : .idle) } }); g.result = "\(t[r][cap])"; f.append(g) }
            add("With no items, every capacity holds 0.", 0, -1)
            for r in 1...w.count { for c in 0...cap { t[r][c] = max(t[r - 1][c], c >= w[r - 1] ? t[r - 1][c - w[r - 1]] + w[r - 1] : 0) }; for c in Set([w[r - 1], cap]).filter({ $0 <= cap }).sorted() { let take = c >= w[r - 1] ? t[r - 1][c - w[r - 1]] + w[r - 1] : 0; add("Item \(w[r - 1]), capacity \(c): leave it for \(t[r - 1][c]), or take it for \(take). Keep \(t[r][c]).", r, c) } }
            if f.count == 1 || w.last! > cap { add("The last item does not fit.", w.count, cap) }
            return f
        } check: { i in let cap = min(20, i.target); var b = 0; for m in 0..<(1 << i.numbers.count) { let s = i.numbers.indices.filter { m >> $0 & 1 == 1 }.map { i.numbers[$0] }.reduce(0, +); if s <= cap { b = max(b, s) } }; return "\(b)" },
        make("segtree", "Segment tree", "Keep sums of halves, so an update touches one path.", .numbers, ["leaf = value, parent = left + right", "update: change one leaf", "  fix every parent on the way up"], [5, 8, 6, 3, 2, 7, 1, 4], limit: 8) { i in
            var sz = 1; while sz < i.numbers.count { sz *= 2 }
            var t = Array(repeating: 0, count: 2 * sz - 1), f: [F] = []; for (k, x) in i.numbers.enumerated() { t[sz - 1 + k] = x }
            func add(_ c: String, _ l: Int, _ hot: Set<Int>) { var g = F(c, line: l, invariant: "Each parent is the sum of its two children"); (g.nodes, g.edges) = treeNodes(t.map(String.init)) { hot.contains($0) ? .active : .idle }; g.result = "\(t[0])"; f.append(g) }
            for k in stride(from: sz - 2, through: 0, by: -1) { t[k] = t[2 * k + 1] + t[2 * k + 2] }
            add("Build from the bottom. The top holds the total, \(t[0]).", 0, [0])
            var k = sz - 1 + i.numbers.count / 2; t[k] += 10; add("Add 10 at position \(i.numbers.count / 2).", 1, [k])
            while k > 0 { k = (k - 1) / 2; t[k] = t[2 * k + 1] + t[2 * k + 2]; add("Fix the parent: \(t[2 * k + 1]) + \(t[2 * k + 2]) = \(t[k]).", 2, [k]) }
            return f
        } check: { "\($0.numbers.reduce(0, +) + 10)" },
    ]

    fileprivate typealias Step = ([Int], String, Int, [Int: VizFrame.Role], Range<Int>, String) -> Void
    private static func make(_ id: String, _ t: String, _ idea: String, _ s: VizAlgorithm.Shape, _ code: [String], _ ex: [Int], target: Int = 0, label: String = "Target", limit: Int = 14, sorted: Bool = false, positive: Bool = false,
                             body: @escaping @Sendable (VizInput) -> [VizFrame], check: @escaping @Sendable (VizInput) -> String) -> VizAlgorithm {
        let g: [VizInput.Edge] = [.init(0, 1, 4), .init(0, 2, 1), .init(1, 3, 1), .init(2, 1, 2), .init(2, 4, 5), .init(3, 5, 3), .init(4, 5, 1)]
        let isGraph = { if case .numbers = s { false } else if case .numbersTarget = s { false } else if case .single = s { false } else { true } }()
        return VizAlgorithm(id: id, title: t, idea: idea, shape: s, pseudocode: code, targetLabel: label, example: isGraph ? VizInput(n: 6, edges: g, start: 0, goal: 5) : VizInput(numbers: ex, target: target), limit: limit, sorted: sorted, positive: positive, body: body, expected: check)
    }
    private static func sorter(_ id: String, _ t: String, _ idea: String, _ code: [String], _ algo: @escaping @Sendable (inout [Int], Step) -> Void) -> VizAlgorithm {
        make(id, t, idea, .numbers, code, [5, 2, 8, 1, 9, 3], body: { i in
            let box = FrameBox(); var a = i.numbers
            var s = F("Unsorted values.", line: 0); s.array = cells(a); box.frames.append(s)
            algo(&a) { now, c, l, roles, r, inv in
                var g = F(c, line: l, invariant: inv); g.array = cells(now) { roles[$0] ?? (r.contains($0) ? .window : .idle) }; box.frames.append(g)
            }
            var e = F("Sorted.", line: code.count - 1); e.array = cells(a) { _ in .done }; e.result = a.map(String.init).joined(separator: " "); box.frames.append(e)
            return box.frames
        }, check: { $0.numbers.sorted().map(String.init).joined(separator: " ") })
    }
    private final class FrameBox { var frames: [VizFrame] = [] }
}
