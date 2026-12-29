from authoring import exercise


def gen_e01(rng, i):
    n = rng.randint(1, 8) if i < 11 else 150
    q = rng.randint(6, 22) if i < 11 else 500
    rows, on_plan = [], 0
    for _ in range(q):
        kind = rng.random()
        if kind < 0.45 or (kind < 0.62 and on_plan == 0):
            rows.append(f"J {rng.randint(1, n)} {rng.randint(1, n)}\n")
            on_plan += 1
        elif kind < 0.62:
            k = rng.randint(1, min(on_plan, 3 if i % 3 else on_plan))
            rows.append(f"U {k}\n")
            on_plan -= k
        else:
            rows.append(f"S {rng.randint(1, n)}\n")
    return f"{n} {len(rows)}\n" + "".join(rows)


exercise(
    id="B10-E01", slot="guided", title="A cable plan with an undo key", family="b10-undo-last-joins", skill="rollback-dsu", level=2410, minutes=40,
    statement="""
    A technician plans the wiring of `n` devices on a screen. At the beginning no cable is drawn. Three keys work:

    - `J a b` draws a cable between devices `a` and `b`. It may repeat an existing cable or start and end at the same device.
    - `U k` takes back the `k` cables that were drawn last and are still on the plan.
    - `S v` asks how many devices are connected to `v` by drawn cables, directly or through others. Device `v` itself counts.

    Answer every question.
    """,
    input="First line `n` and `q`. Then `q` lines, each in one of the three forms.",
    output="One number per line that starts with `S`.",
    constraints="1 ≤ n, q ≤ 2·10^5, 1 ≤ a, b, v ≤ n. In `U k`, k is at least 1 and at most the number of cables on the plan.",
    samples=["5 11\nJ 1 2\nJ 3 4\nJ 2 3\nS 4\nJ 1 4\nU 1\nS 4\nU 1\nS 4\nU 2\nS 1\n"],
    tests=["1 3\nJ 1 1\nS 1\nU 1\n", "2 2\nS 1\nS 2\n", "5 7\nJ 1 2\nJ 3 4\nJ 1 5\nJ 1 3\nS 4\nU 1\nS 4\n",
           "3 8\nJ 1 2\nJ 1 2\nJ 1 2\nU 2\nS 1\nU 1\nS 1\nS 3\n", "4 9\nJ 1 2\nJ 3 4\nJ 2 4\nU 3\nJ 1 4\nS 4\nS 2\nJ 4 2\nS 1\n",
           "6 8\nJ 1 2\nJ 2 3\nJ 3 4\nJ 4 5\nJ 5 6\nS 1\nU 4\nS 1\n"],
    gen=gen_e01, n=13,
    solution="""
    import sys

    def main():
        data = sys.stdin.buffer.read().split()
        n, q = int(data[0]), int(data[1])
        parent = list(range(n + 1))
        size = [1] * (n + 1)
        log = []
        out = []
        p = 2
        for _ in range(q):
            key = data[p]
            if key == b"J":
                a, b = int(data[p + 1]), int(data[p + 2])
                p += 3
                while parent[a] != a:
                    a = parent[a]
                while parent[b] != b:
                    b = parent[b]
                if a == b:
                    log.append(0)
                    continue
                if size[a] < size[b]:
                    a, b = b, a
                parent[b] = a
                size[a] += size[b]
                log.append(b)
            elif key == b"U":
                for _ in range(int(data[p + 1])):
                    b = log.pop()
                    if b:
                        size[parent[b]] -= size[b]
                        parent[b] = b
                p += 2
            else:
                v = int(data[p + 1])
                p += 2
                while parent[v] != v:
                    v = parent[v]
                out.append(size[v])
        print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    n, q = map(int, input().split())
    plan = []
    for _ in range(q):
        row = input().split()
        if row[0] == "J":
            plan.append((int(row[1]), int(row[2])))
        elif row[0] == "U":
            plan = plan[:len(plan) - int(row[1])]
        else:
            seen = {int(row[1])}
            grows = True
            while grows:
                grows = False
                for a, b in plan:
                    if (a in seen) != (b in seen):
                        seen |= {a, b}
                        grows = True
            print(len(seen))
    """,
    wrong=[("does not log a cable that joins nothing new", """
    n, q = map(int, input().split())
    parent, size, log = list(range(n + 1)), [1] * (n + 1), []
    def find(v):
        while parent[v] != v:
            v = parent[v]
        return v
    for _ in range(q):
        row = input().split()
        if row[0] == "J":
            a, b = find(int(row[1])), find(int(row[2]))
            if a != b:
                if size[a] < size[b]:
                    a, b = b, a
                parent[b] = a
                size[a] += size[b]
                log.append(b)
        elif row[0] == "U":
            for _ in range(int(row[1])):
                if log:
                    b = log.pop()
                    size[parent[b]] -= size[b]
                    parent[b] = b
        else:
            print(size[find(int(row[1]))])
    """), ("shortens paths while searching", """
    n, q = map(int, input().split())
    parent, size, log = list(range(n + 1)), [1] * (n + 1), []
    def find(v):
        root = v
        while parent[root] != root:
            root = parent[root]
        while parent[v] != root:
            parent[v], v = root, parent[v]
        return root
    for _ in range(q):
        row = input().split()
        if row[0] == "J":
            a, b = find(int(row[1])), find(int(row[2]))
            if a == b:
                log.append((0, 0))
            else:
                if size[a] < size[b]:
                    a, b = b, a
                parent[b] = a
                size[a] += size[b]
                log.append((a, b))
        elif row[0] == "U":
            for _ in range(int(row[1])):
                a, b = log.pop()
                if b:
                    size[a] -= size[b]
                    parent[b] = b
        else:
            print(size[find(int(row[1]))])
    """)],
    hints=[
        "What exactly does `U 2` take back if the last cable joined two devices that were already connected?",
        "Draw 1–2, 3–4, 2–3, 1–4. Take back one cable. Is anything different now? Take back another one. What changed this time?",
        "One join changes at most one parent and one size. If you know which root was hung below another, you can restore both.",
        "Use a union-find by size without path compression, plus a list with one entry per drawn cable.",
        "J: find both roots; if equal, log 0; otherwise hang the smaller root b below a, add the sizes, log b. U: k times, take the last entry b; if it is not 0, subtract size[b] from size[parent[b]] and set parent[b] = b. S: print the size at the root.",
        "The undo for one entry is `if b: size[parent[b]] -= size[b]; parent[b] = b`. The order of these two assignments matters.",
    ],
    proof="Claim: when the log has length L, the arrays are the ones that result from drawing the L cables on the plan, in order. Drawing a cable adds one entry and performs the join, so the claim stays true. For an undo, look at the last entry. If it is 0, the join changed nothing. If it is b, that join wrote parent[b] and one size. Everything after it has been undone, so b still hangs directly below the same root and size[b] is unchanged. Subtracting it and freeing b restores the state for L − 1. For a question, the root's size is the number of nodes in its tree, which are exactly the devices connected by the cables on the plan.",
    complexity="O(log n) per join and question, because union by size keeps every tree at depth ≤ log₂ n. A cable is taken back at most once, so all undos together cost O(q). Total O(n + q log n), memory O(n + q).",
    failure="Logging only the joins that merged two groups. One undo then takes back an older cable that is still on the plan.",
    transfer_q="Add a key `R` that draws again the cables taken back last, as long as nothing new was drawn. Which information must the log keep now?",
)


def gen_e02(rng, i):
    big = i >= 12
    n = 120 if big else rng.randint(1, 6)
    q = 500 if big else rng.randint(1, 18)
    ids = list(range(1, q + 1))
    rng.shuffle(ids)
    rows, active = [], []
    side = [rng.randint(0, 1) for _ in range(n + 1)]
    p_remove = [0.0, 0.2, 0.35][i % 3]
    for _ in range(q):
        x = rng.random()
        if x < 0.4:
            rows.append("?\n")
        elif x < 0.4 + p_remove and active:
            j = -1 if rng.random() < 0.4 else rng.randrange(len(active))
            rows.append(f"- {active.pop(j)}\n")
        else:
            a, b = rng.randint(1, n), rng.randint(1, n)
            if rng.random() < (0.97 if big else 0.6):
                for _ in range(20):
                    if side[a] != side[b]:
                        break
                    a, b = rng.randint(1, n), rng.randint(1, n)
            name = ids.pop()
            active.append(name)
            rows.append(f"+ {name} {a} {b}\n")
    return f"{n} {q}\n" + "".join(rows)


exercise(
    id="B10-E02", slot="guided", title="Do the teams still work?", family="b10-two-team-history", skill="offline-dynamic-connectivity", level=2480, minutes=75,
    statement="""
    A games club wants to split `n` players into a red and a blue team. At first any split is fine. Then rules arrive and disappear. A rule names two players and demands that they are in *different* teams.

    You receive the complete diary of the evening. A line `+ id a b` puts up a rule for the players `a` and `b` under a number that is never used again. A line `- id` takes down a rule that is up at that moment. A line `?` asks: is there a split that obeys all rules that are up right now?

    Two rules may name the same pair. A rule may even name the same player twice.
    """,
    input="First line `n` and `q`. Then `q` diary lines.",
    output="For every `?` one line, `YES` or `NO`.",
    constraints="1 ≤ n ≤ 200,000, 0 ≤ q ≤ 200,000, 1 ≤ a, b ≤ n, 1 ≤ id ≤ q. The diary is known completely before the first answer is due.",
    samples=["3 11\n?\n+ 1 1 2\n+ 2 2 3\n?\n+ 3 3 1\n?\n+ 4 1 1\n- 3\n?\n- 4\n?\n"],
    tests=["4 0\n", "1 1\n?\n", "1 5\n+ 1 1 1\n?\n- 1\n?\n?\n", "5 4\n?\n?\n?\n?\n", "2 6\n+ 1 1 2\n+ 2 2 1\n?\n- 1\n?\n+ 3 1 2\n",
           "4 7\n+ 1 1 2\n+ 2 2 3\n+ 3 3 4\n+ 4 4 1\n?\n+ 5 1 3\n?\n",
           "7 13\n+ 1 1 2\n+ 2 2 3\n+ 3 3 1\n+ 4 5 6\n+ 5 6 7\n+ 6 7 5\n?\n- 6\n?\n- 1\n?\n- 2\n?\n",
           "3 8\n+ 5 1 1\n+ 6 2 2\n?\n- 6\n?\n- 5\n?\n+ 7 3 3\n",
           "6 12\n+ 1 1 2\n+ 2 3 4\n+ 3 5 6\n+ 4 2 3\n+ 5 4 5\n+ 6 6 1\n?\n+ 7 1 3\n?\n- 4\n- 7\n?\n"],
    gen=gen_e02, n=14,
    solution="""
    import sys

    def main():
        data = sys.stdin.buffer.read().split()
        n, q = int(data[0]), int(data[1])
        size = 1
        while size < q:
            size *= 2
        active = [[] for _ in range(2 * size)]
        end_a = [0] * (q + 1)
        end_b = [0] * (q + 1)
        born = [-1] * (q + 1)
        ask = [False] * size

        def cover(lo, hi, rule):
            lo += size
            hi += size
            while lo < hi:
                if lo & 1:
                    active[lo].append(rule)
                    lo += 1
                if hi & 1:
                    hi -= 1
                    active[hi].append(rule)
                lo //= 2
                hi //= 2

        p = 2
        for t in range(q):
            kind = data[p]
            if kind == b"+":
                rule = int(data[p + 1])
                end_a[rule], end_b[rule] = int(data[p + 2]), int(data[p + 3])
                born[rule] = t
                p += 4
            elif kind == b"-":
                rule = int(data[p + 1])
                cover(born[rule], t, rule)
                born[rule] = -1
                p += 2
            else:
                ask[t] = True
                p += 1
        for rule in range(1, q + 1):
            if born[rule] >= 0:
                cover(born[rule], q, rule)

        parent = list(range(n + 1))
        weight = [1] * (n + 1)
        parity = [0] * (n + 1)
        log = []
        conflicts = 0
        out = []
        marks = []
        stack = [1]
        while stack:
            v = stack.pop()
            if v == 0:
                keep = marks.pop()
                while len(log) > keep:
                    b = log.pop()
                    if b == 0:
                        conflicts -= 1
                    else:
                        weight[parent[b]] -= weight[b]
                        parent[b] = b
                        parity[b] = 0
                continue
            marks.append(len(log))
            stack.append(0)
            for rule in active[v]:
                a, side_a = end_a[rule], 0
                while parent[a] != a:
                    side_a ^= parity[a]
                    a = parent[a]
                b, side_b = end_b[rule], 0
                while parent[b] != b:
                    side_b ^= parity[b]
                    b = parent[b]
                if a == b:
                    if side_a == side_b:
                        conflicts += 1
                        log.append(0)
                    continue
                if weight[a] < weight[b]:
                    a, b = b, a
                parent[b] = a
                parity[b] = side_a ^ side_b ^ 1
                weight[a] += weight[b]
                log.append(b)
            if v < size:
                stack.append(2 * v + 1)
                stack.append(2 * v)
            elif ask[v - size]:
                out.append("NO" if conflicts else "YES")
        if out:
            print("\\n".join(out))

    main()
    """,
    oracle="""
    from collections import deque
    n, q = map(int, input().split())
    up = {}
    for _ in range(q):
        row = input().split()
        if row[0] == "+":
            up[row[1]] = (int(row[2]), int(row[3]))
        elif row[0] == "-":
            del up[row[1]]
        else:
            near = [[] for _ in range(n + 1)]
            for a, b in up.values():
                near[a].append(b)
                near[b].append(a)
            team = [None] * (n + 1)
            fine = True
            for s in range(1, n + 1):
                if team[s] is None:
                    team[s] = 0
                    queue = deque([s])
                    while queue:
                        v = queue.popleft()
                        for w in near[v]:
                            if team[w] is None:
                                team[w] = 1 - team[v]
                                queue.append(w)
                            elif team[w] == team[v]:
                                fine = False
            print("YES" if fine else "NO")
    """,
    wrong=[("once impossible, always impossible", """
    n, q = map(int, input().split())
    up, broken = {}, False
    def works(rules):
        team = {}
        near = {}
        for a, b in rules:
            near.setdefault(a, []).append(b)
            near.setdefault(b, []).append(a)
        for s in near:
            if s in team:
                continue
            team[s] = 0
            todo = [s]
            while todo:
                v = todo.pop()
                for w in near[v]:
                    if w not in team:
                        team[w] = 1 - team[v]
                        todo.append(w)
                    elif team[w] == team[v]:
                        return False
        return True
    for _ in range(q):
        row = input().split()
        if row[0] == "+":
            up[row[1]] = (int(row[2]), int(row[3]))
            broken = broken or not works(up.values())
        elif row[0] == "-":
            del up[row[1]]
        else:
            print("NO" if broken else "YES")
    """), ("clears the alarm when one faulty rule leaves, although a second one is still up", """
    n, q = map(int, input().split())
    parent, parity = list(range(n + 1)), [0] * (n + 1)
    order, alarm = [], False
    def find(v):
        side = 0
        while parent[v] != v:
            side ^= parity[v]
            v = parent[v]
        return v, side
    def add(name, a, b):
        global alarm
        (ra, sa), (rb, sb) = find(a), find(b)
        faulty = ra == rb and sa == sb
        if ra != rb:
            parent[rb], parity[rb] = ra, sa ^ sb ^ 1
        order.append((name, a, b, faulty))
        alarm = alarm or faulty
    for _ in range(q):
        row = input().split()
        if row[0] == "+":
            add(row[1], int(row[2]), int(row[3]))
        elif row[0] == "-":
            old = order[:]
            gone = [r for r in old if r[0] == row[1]][0]
            order.clear()
            parent[:] = range(n + 1)
            parity[:] = [0] * (n + 1)
            keep = alarm
            for name, a, b, faulty in old:
                if name != row[1]:
                    add(name, a, b)
            alarm = keep and not gone[3]
        else:
            print("NO" if alarm else "YES")
    """), ("forgets the rules that nobody takes down", """
    n, q = map(int, input().split())
    rows = [input().split() for _ in range(q)]
    removed = {r[1] for r in rows if r[0] == "-"}
    up = {}
    for r in rows:
        if r[0] == "+" and r[1] in removed:
            up[r[1]] = (int(r[2]), int(r[3]))
        elif r[0] == "-":
            del up[r[1]]
        elif r[0] == "?":
            team, ok = {}, True
            near = {}
            for a, b in up.values():
                near.setdefault(a, []).append(b)
                near.setdefault(b, []).append(a)
            for s in near:
                if s not in team:
                    team[s] = 0
                    todo = [s]
                    while todo:
                        v = todo.pop()
                        for w in near[v]:
                            if w not in team:
                                team[w] = 1 - team[v]
                                todo.append(w)
                            elif team[w] == team[v]:
                                ok = False
            print("YES" if ok else "NO")
    """), ("treats a rule for one player as harmless", """
    n, q = map(int, input().split())
    up = {}
    for _ in range(q):
        row = input().split()
        if row[0] == "+":
            if row[2] != row[3]:
                up[row[1]] = (int(row[2]), int(row[3]))
        elif row[0] == "-":
            up.pop(row[1], None)
        else:
            parent = list(range(2 * n + 2))
            def find(v):
                while parent[v] != v:
                    v = parent[v]
                return v
            for a, b in up.values():
                parent[find(2 * a)] = find(2 * b + 1)
                parent[find(2 * a + 1)] = find(2 * b)
            print("YES" if all(find(2 * v) != find(2 * v + 1) for v in range(1, n + 1)) else "NO")
    """)],
    hints=[
        "First write the slow program: at each `?`, colour the players group by group and look for a clash. Keep it, you will test against it. Then ask: if rules only arrived and never left, how would you do it faster?",
        "Three players with rules 1–2, 2–3, 3–1: impossible. Take down 3–1: possible again. So a remembered \"impossible\" is not final. Now add the rule 1–1 as well. How many causes are there, and what happens if only one of them leaves?",
        "Every rule is up during one block of diary lines, from its `+` line up to, but not including, its `-` line, or to the end. Line t sees exactly the rules whose block contains t.",
        "Cut each block into canonical nodes of a segment tree over the diary lines. Walk the tree with a union-find that can undo. Next to each parent pointer store one bit: same team as the parent, or the other one.",
        "find(v): walk up and XOR the bits; return root and result. Rule (a, b): get (ra, sa) and (rb, sb). Different roots: hang the smaller one with bit sa ⊕ sb ⊕ 1 and log it. Same root and sa = sb: conflicts += 1 and log that too. Leaf with `?`: YES if conflicts is 0. When leaving a node, undo down to the old log length.",
        "Use 0 as the log entry for a conflict: on undo, `if b == 0: conflicts -= 1`, otherwise subtract the weight, free b and set its bit to 0. Rules that agree with the present state need no entry, because undo works by log length here.",
    ],
    proof="Interval part: the canonical nodes of a rule's block are disjoint and cover it exactly, so the path from the root to leaf t meets the rule once if it is up at line t and never otherwise. Every node that was left has been undone completely. So at leaf t the structure has received exactly the rules that are up. Merging part, by induction on the received rules: within every tree, the XOR of bits along the path to the root gives the side of a player relative to the root, all accepted rules hold for these sides, and any split that obeys the accepted rules equals these sides up to swapping whole trees. A rule between two trees can be met by choosing the relative side sa ⊕ sb ⊕ 1. A rule inside one tree is met by every such split or by none. It is met when sa ≠ sb, and this is why parallel rules can agree. A rule for one player has sa = sb and is never met. So a valid split exists exactly when no received rule was in conflict. Conflicts are counted, not flagged, and each count is undone with its rule, so two independent conflicts do not hide each other.",
    complexity="Each of the at most q rules is stored in O(log(q + 1)) nodes, and each copy costs two finds at depth ≤ log₂ n. Total time O(n + q log(q + 1) log(n + 1)), with the rule numbers used as array indices. Memory O(n + q log(q + 1)) for the stored copies. The actual peak depends on how they are stored: one growing list per node is convenient, one shared array sorted by node takes far less.",
    failure="Remembering one yes/no flag for \"impossible\". It survives the removal of the rule that caused it, or it is cleared while another cause is still up.",
    transfer_q="Which single assumption makes the whole transformation possible? Suppose the diary is read out line by line and every `?` must be answered before the next line. Name the first step that fails.",
    cpp="""
    #include <iostream>
    #include <numeric>
    #include <string>
    #include <utility>
    #include <vector>

    struct Rule { int a, b; };

    class Teams {
    public:
        explicit Teams(int n) : parent(n + 1), weight(n + 1, 1), parity(n + 1, 0) {
            std::iota(parent.begin(), parent.end(), 0);
        }
        void add(Rule r) {
            auto [a, sa] = find(r.a);
            auto [b, sb] = find(r.b);
            if (a == b) {
                if (sa == sb) { ++conflicts; log.push_back(0); }
                return;
            }
            if (weight[a] < weight[b]) std::swap(a, b);
            parent[b] = a;
            parity[b] = static_cast<char>(sa ^ sb ^ 1);
            weight[a] += weight[b];
            log.push_back(b);
        }
        std::size_t mark() const { return log.size(); }
        void undo_to(std::size_t keep) {
            while (log.size() > keep) {
                int b = log.back();
                log.pop_back();
                if (b == 0) { --conflicts; continue; }
                weight[parent[b]] -= weight[b];
                parent[b] = b;
                parity[b] = 0;
            }
        }
        bool possible() const { return conflicts == 0; }

    private:
        std::pair<int, int> find(int v) const {
            int side = 0;
            while (parent[v] != v) { side ^= parity[v]; v = parent[v]; }
            return {v, side};
        }
        std::vector<int> parent, weight;
        std::vector<char> parity;
        std::vector<int> log;
        int conflicts = 0;
    };

    int main() {
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        int n, q;
        if (!(std::cin >> n >> q)) return 1;
        int size = 1;
        while (size < q) size *= 2;
        std::vector<std::vector<Rule>> active(2 * static_cast<std::size_t>(size));
        auto cover = [&](int lo, int hi, Rule r) {
            for (lo += size, hi += size; lo < hi; lo /= 2, hi /= 2) {
                if (lo & 1) active[lo++].push_back(r);
                if (hi & 1) active[--hi].push_back(r);
            }
        };
        std::vector<int> born(q + 1, -1);
        std::vector<Rule> rule(q + 1);
        std::vector<char> ask(size, 0);
        for (int t = 0; t < q; ++t) {
            char kind;
            int id;
            std::cin >> kind;
            if (kind == '?') { ask[t] = 1; continue; }
            std::cin >> id;
            if (kind == '+') {
                std::cin >> rule[id].a >> rule[id].b;
                born[id] = t;
            } else {
                cover(born[id], t, rule[id]);
                born[id] = -1;
            }
        }
        for (int id = 1; id <= q; ++id)
            if (born[id] >= 0) cover(born[id], q, rule[id]);

        Teams teams(n);
        std::string out;
        auto visit = [&](auto&& self, int v) -> void {  // depth is at most 19
            const std::size_t keep = teams.mark();
            for (Rule r : active[v]) teams.add(r);
            if (v < size) {
                self(self, 2 * v);
                self(self, 2 * v + 1);
            } else if (ask[v - size]) {
                out += teams.possible() ? "YES\\n" : "NO\\n";
            }
            teams.undo_to(keep);
        };
        visit(visit, 1);
        std::cout << out;
    }
    """,
    rust="""
    use std::io::{self, Read, Write};

    struct Teams {
        parent: Vec<usize>,
        weight: Vec<u32>,
        parity: Vec<u8>,
        log: Vec<usize>,
        conflicts: u32,
    }

    impl Teams {
        fn new(n: usize) -> Self {
            Teams { parent: (0..=n).collect(), weight: vec![1; n + 1], parity: vec![0; n + 1], log: Vec::new(), conflicts: 0 }
        }

        fn find(&self, mut v: usize) -> (usize, u8) {
            let mut side = 0;
            while self.parent[v] != v {
                side ^= self.parity[v];
                v = self.parent[v];
            }
            (v, side)
        }

        fn add(&mut self, a: usize, b: usize) {
            let (mut a, side_a) = self.find(a);
            let (mut b, side_b) = self.find(b);
            if a == b {
                if side_a == side_b {
                    self.conflicts += 1;
                    self.log.push(0);
                }
                return;
            }
            if self.weight[a] < self.weight[b] {
                std::mem::swap(&mut a, &mut b);
            }
            self.parent[b] = a;
            self.parity[b] = side_a ^ side_b ^ 1;
            self.weight[a] += self.weight[b];
            self.log.push(b);
        }

        fn undo_to(&mut self, keep: usize) {
            while self.log.len() > keep {
                let b = self.log.pop().expect("log is longer than keep");
                if b == 0 {
                    self.conflicts -= 1;
                    continue;
                }
                let a = self.parent[b];
                self.weight[a] -= self.weight[b];
                self.parent[b] = b;
                self.parity[b] = 0;
            }
        }
    }

    fn cover(active: &mut [Vec<(usize, usize)>], size: usize, from: usize, to: usize, rule: (usize, usize)) {
        let (mut lo, mut hi) = (from + size, to + size);
        while lo < hi {
            if lo & 1 == 1 {
                active[lo].push(rule);
                lo += 1;
            }
            if hi & 1 == 1 {
                hi -= 1;
                active[hi].push(rule);
            }
            lo /= 2;
            hi /= 2;
        }
    }

    fn visit(v: usize, size: usize, active: &[Vec<(usize, usize)>], ask: &[bool], teams: &mut Teams, out: &mut String) {
        let keep = teams.log.len();
        for &(a, b) in &active[v] {
            teams.add(a, b);
        }
        if v < size {
            visit(2 * v, size, active, ask, teams, out);
            visit(2 * v + 1, size, active, ask, teams, out);
        } else if ask[v - size] {
            out.push_str(if teams.conflicts == 0 { "YES\\n" } else { "NO\\n" });
        }
        teams.undo_to(keep);
    }

    fn main() {
        let mut text = String::new();
        io::stdin().read_to_string(&mut text).expect("input");
        let mut words = text.split_ascii_whitespace();
        let number = |w: Option<&str>| -> usize { w.expect("word").parse().expect("integer") };
        let n = number(words.next());
        let q = number(words.next());
        let size = q.max(1).next_power_of_two();
        let mut active: Vec<Vec<(usize, usize)>> = vec![Vec::new(); 2 * size];
        let mut open: Vec<Option<(usize, (usize, usize))>> = vec![None; q + 1];
        let mut ask = vec![false; size];
        for t in 0..q {
            match words.next().expect("kind") {
                "+" => {
                    let id = number(words.next());
                    let a = number(words.next());
                    let b = number(words.next());
                    open[id] = Some((t, (a, b)));
                }
                "-" => {
                    let id = number(words.next());
                    let (start, rule) = open[id].take().expect("rule is up");
                    cover(&mut active, size, start, t, rule);
                }
                _ => ask[t] = true,
            }
        }
        for (start, rule) in open.into_iter().flatten() {
            cover(&mut active, size, start, q, rule);
        }
        let mut teams = Teams::new(n);
        let mut out = String::new();
        visit(1, size, &active, &ask, &mut teams, &mut out); // depth is at most 19
        io::stdout().write_all(out.as_bytes()).expect("output");
    }
    """,
)


def gen_e03(rng, i):
    top = [4, 9, 15][i % 3] if i < 11 else 900
    n = rng.randint(1, top + 1) if i < 11 else 500
    m = rng.randint(1, top + 1) if i < 11 else 450
    a = rng.sample(range(top + 1), n)
    b = rng.sample(range(top + 1), m)
    q = min(2 * top + 3, 25) if i < 11 else 300
    shifts = [rng.randint(-top - 1, top + 1) for _ in range(q)]
    return f"{n} {m} {q}\n{' '.join(map(str, a))}\n{' '.join(map(str, b))}\n{' '.join(map(str, shifts))}\n"


exercise(
    id="B10-E03", slot="guided", title="Light through two strips", family="b10-shift-overlaps", skill="convolution", level=2430, minutes=50,
    statement="""
    Two long paper strips lie on a lamp, one on top of the other. The lower strip has holes at the positions `a_1 … a_n`, the upper strip has holes at `b_1 … b_m`. Within one strip all positions are different.

    The lower strip can be pushed to the right by `d` places, or to the left if `d` is negative. A hole at `a_i` is then at `a_i + d`. Light shines through wherever a hole of the lower strip lies exactly under a hole of the upper one.

    For each of `q` given values of `d`, find the number of light points.
    """,
    input="First line `n`, `m` and `q`. Second line the positions `a_i`. Third line the positions `b_j`. Fourth line `q` values of `d`.",
    output="`q` numbers, one per line.",
    constraints="1 ≤ n, m ≤ 10^5, 1 ≤ q ≤ 2·10^5, 0 ≤ a_i, b_j ≤ 10^5, −2·10^5 ≤ d ≤ 2·10^5",
    samples=["3 3 5\n0 2 5\n2 4 7\n2 0 -3 5 7\n"],
    tests=["1 1 3\n0\n0\n0 1 -1\n", "1 1 2\n5\n2\n-3 3\n", "4 4 7\n0 1 2 3\n0 1 2 3\n-3 -2 -1 0 1 2 3\n", "2 3 4\n0 7\n0 7 3\n7 -7 0 -4\n",
           "2 2 5\n0 8000\n0 7999\n0 7999 -1 -8000 -8001\n", "3 1 4\n4 0 2\n8\n4 8 6 200000\n"],
    gen=gen_e03, n=13,
    solution="""
    import sys

    MOD = 998244353

    def transform(a, invert):
        n = len(a)
        j = 0
        for i in range(1, n):
            bit = n >> 1
            while j & bit:
                j ^= bit
                bit >>= 1
            j |= bit
            if i < j:
                a[i], a[j] = a[j], a[i]
        length = 2
        while length <= n:
            half = length // 2
            w = pow(3, (MOD - 1) // length, MOD)
            if invert:
                w = pow(w, MOD - 2, MOD)
            roots = [1] * half
            for k in range(1, half):
                roots[k] = roots[k - 1] * w % MOD
            for start in range(0, n, length):
                left = a[start:start + half]
                right = [x * r % MOD for x, r in zip(a[start + half:start + length], roots)]
                a[start:start + half] = [(x + y) % MOD for x, y in zip(left, right)]
                a[start + half:start + length] = [(x - y) % MOD for x, y in zip(left, right)]
            length *= 2
        if invert:
            shrink = pow(n, MOD - 2, MOD)
            for i in range(n):
                a[i] = a[i] * shrink % MOD

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, m, q = data[0], data[1], data[2]
        lower = data[3:3 + n]
        upper = data[3 + n:3 + n + m]
        shifts = data[3 + n + m:3 + n + m + q]
        top_a, top_b = max(lower), max(upper)
        need = top_a + top_b + 1
        size = 1
        while size < need:
            size *= 2
        fa, fb = [0] * size, [0] * size
        for x in lower:
            fa[top_a - x] = 1
        for x in upper:
            fb[x] = 1
        transform(fa, False)
        transform(fb, False)
        both = [x * y % MOD for x, y in zip(fa, fb)]
        transform(both, True)
        print("\\n".join(str(both[top_a + d]) if 0 <= top_a + d < need else "0" for d in shifts))

    main()
    """,
    oracle="""
    n, m, q = map(int, input().split())
    lower = list(map(int, input().split()))
    upper = set(map(int, input().split()))
    known = {}
    for d in map(int, input().split()):
        if d not in known:
            known[d] = len(upper & {x + d for x in lower})
        print(known[d])
    """,
    wrong=[("adds positions instead of comparing them", """
    n, m, q = map(int, input().split())
    lower = list(map(int, input().split()))
    upper = set(map(int, input().split()))
    for d in map(int, input().split()):
        print(sum(d - x in upper for x in lower))
    """), ("pushes the wrong strip", """
    n, m, q = map(int, input().split())
    lower = list(map(int, input().split()))
    upper = set(map(int, input().split()))
    for d in map(int, input().split()):
        print(sum(x - d in upper for x in lower))
    """), ("transform too short, so far shifts are added to others", """
    n, m, q = map(int, input().split())
    lower = list(map(int, input().split()))
    upper = list(map(int, input().split()))
    size = 1
    while size <= max(max(lower), max(upper)):
        size *= 2
    top = max(lower)
    count = [0] * size
    for x in lower[:2000]:
        for y in upper[:2000]:
            count[(top - x + y) % size] += 1
    for d in map(int, input().split()):
        print(count[(top + d) % size])
    """)],
    hints=[
        "One light point is a pair (i, j). Which equation connects a_i, b_j and d?",
        "Lower holes 0, 2, 5 and upper holes 2, 4, 7. Write down all nine differences b − a. The value 2 appears three times. That is the answer for d = 2.",
        "The answer for d is the number of pairs with b_j − a_i = d. A product of polynomials collects pairs with equal *sum*. How do you turn a difference into a sum?",
        "Mirror the lower strip: put hole a at position A − a, where A is the largest a. Then (A − a) + b = A + d. Multiply the two lists of zeros and ones with a fast transform.",
        "size = power of two ≥ A + B + 1. fa[A − a] = 1, fb[b] = 1. Transform both, multiply position by position, transform back. Answer for d: position A + d if it lies in 0 … A + B, else 0.",
        "Guard the lookup: `both[A + d] if 0 <= A + d <= A + B else 0`. In Python a negative position would silently read from the end.",
    ],
    proof="Light points for d correspond to pairs (i, j) with a_i + d = b_j, that is (A − a_i) + b_j = A + d. In the product of the two 0/1 lists, position s collects exactly one unit for each pair with (A − a_i) + b_j = s. So position A + d holds the answer. All sums lie between 0 and A + B, so with a transform size of at least A + B + 1 no position wraps around, and for any other d there is no pair. Positions within a strip are different, so for a fixed d every i has at most one partner. The count is at most 10^5, which is smaller than the modulus, so the remainder is the count itself.",
    complexity="O(P log P + n + m + q) with P ≤ 2^18, because A + B + 1 ≤ 200,001. The direct way needs up to n · q steps.",
    failure="Multiplying the lists without mirroring one of them. That counts pairs with a given sum.",
    transfer_q="Several holes may now share a position, up to 10^5 per strip in total. How large can one answer become, and what must change in the computation?",
)


def gen_e04(rng, i):
    n = rng.randint(1, 12) if i < 11 else 700
    letters = ["a", "ab", "abc"][i % 3]
    if i == 12:
        part = "".join(rng.choice("ab") for _ in range(9))
        s = (part * 90)[:n]
    else:
        s = "".join(rng.choice(letters) for _ in range(n))
    a = rng.randint(1, n)
    b = rng.randint(a, n)
    return f"{s}\n{a} {b}\n"


exercise(
    id="B10-E04", slot="guided", title="Cutting samples from a ribbon", family="b10-pieces-by-length", skill="suffix-structures", level=2440, minutes=50,
    statement="""
    A printed ribbon carries a text `s` of lowercase letters. A shop wants to show one sample of every pattern that can be cut from it. A sample is a piece of consecutive letters whose length is at least `A` and at most `B`. Pieces with the same letters look the same, wherever they were cut, so one of them is enough.

    How many samples does the shop need?
    """,
    input="First line the text `s`. Second line `A` and `B`.",
    output="The number of different pieces with a length from `A` to `B`.",
    constraints="1 ≤ |s| ≤ 2·10^5, 1 ≤ A ≤ B ≤ |s|",
    samples=["abaab\n1 5\n", "abaab\n2 3\n"],
    tests=["a\n1 1\n", "aaaaaa\n2 4\n", "abcdef\n6 6\n", "abababab\n3 3\n", "zzzzzzzzzz\n1 10\n", "abcabcab\n1 2\n", "mississippi\n2 5\n"],
    gen=gen_e04, n=13,
    solution="""
    import sys

    def main():
        s, a, b = sys.stdin.read().split()
        a, b = int(a), int(b)
        n = len(s)
        rank = [ord(c) - 96 for c in s]
        order = sorted(range(n), key=rank.__getitem__)
        k = 1
        while True:
            base = max(n, 27) + 1
            key = [rank[i] * base + (rank[i + k] + 1 if i + k < n else 0) for i in range(n)]
            order.sort(key=key.__getitem__)
            rank = [0] * n
            r = 0
            for x, y in zip(order, order[1:]):
                if key[x] != key[y]:
                    r += 1
                rank[y] = r
            if r == n - 1:
                break
            k *= 2
        total = 0
        h = 0
        for i in range(n):
            if rank[i] == 0:
                h = 0
            else:
                j = order[rank[i] - 1]
                while i + h < n and j + h < n and s[i + h] == s[j + h]:
                    h += 1
            first_new = max(h + 1, a)
            last = min(n - i, b)
            if first_new <= last:
                total += last - first_new + 1
            if h:
                h -= 1
        print(total)

    main()
    """,
    oracle="""
    s = input()
    a, b = map(int, input().split())
    print(sum(len({s[i:i + k] for i in range(len(s) - k + 1)}) for k in range(a, b + 1)))
    """,
    wrong=[("counts pieces by position", """
    s = input()
    a, b = map(int, input().split())
    print(sum(len(s) - k + 1 for k in range(a, b + 1)))
    """), ("lets a suffix with nothing new reduce the total", """
    s = input()
    a, b = map(int, input().split())
    ends = sorted(s[i:] for i in range(len(s)))
    total, before = 0, ""
    for t in ends:
        h = 0
        while h < min(len(t), len(before)) and t[h] == before[h]:
            h += 1
        total += min(len(t), b) - max(h, a - 1)
        before = t
    print(total)
    """), ("applies the length limits only to the longest piece", """
    s = input()
    a, b = map(int, input().split())
    ends = sorted(s[i:] for i in range(len(s)))
    total, before = 0, ""
    for t in ends:
        h = 0
        while h < min(len(t), len(before)) and t[h] == before[h]:
            h += 1
        if a <= len(t):
            total += max(0, min(len(t), b) - h)
        before = t
    print(total)
    """)],
    hints=[
        "Every piece is the beginning of some ending of the text. How can you give each different piece one ending that is responsible for it?",
        "Sort the endings of `abaab`: aab, ab, abaab, b, baab. The ending `abaab` begins with a, ab, aba, abaa, abaab. Which of these were already shown by `ab` above it?",
        "In sorted order, a beginning of the present ending is old exactly if the ending directly above has it too. So the old ones are the lengths 1 to lcp.",
        "Use a suffix array built by doubling, and the list of common prefix lengths of neighbours. Both together need O(n log² n).",
        "For the ending at i with common prefix h: the new lengths are h + 1 … n − i. Intersect this range with A … B. If the result is not empty, add its size.",
        "`low = max(h + 1, A)`, `high = min(n - i, B)`, and only then `if low <= high: total += high - low + 1`.",
    ],
    proof="Fix a piece w. The endings that begin with w stand next to each other in sorted order, because any text between two texts that begin with w also begins with w. Give w to the first of them. For an ending with common prefix h to its predecessor, a beginning of length L ≤ h also begins the predecessor, so it was given earlier. A beginning of length L > h does not begin the predecessor, and so no earlier ending either, since those that begin with it would be neighbours. So this ending owns exactly the lengths h + 1 to n − i. Counting those in A … B over all endings counts every different piece once.",
    complexity="O(n log² n) for sorting with doubling, O(n) for the common prefixes, because h falls by at most 1 per start and never exceeds n. Memory O(n).",
    failure="Subtracting lengths without checking for an empty range. For an ending shorter than A the difference is negative and eats up real samples.",
    transfer_q="The shop now wants only pieces that occur at least three times. Which neighbouring values do you need for each ending?",
)
