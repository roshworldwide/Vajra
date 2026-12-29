from authoring import exercise


def _row(values):
    return " ".join(map(str, values))


def _links(rng, n, m):
    every = [(i, j) for i in range(1, n + 1) for j in range(i + 1, n + 1)]
    picked = rng.sample(every, min(m, len(every)))
    return [(a, b) if rng.random() < 0.5 else (b, a) for a, b in picked]


def _gen_news(rng, i):
    if i >= 10:
        n = 700
        links = [(j, rng.randint(max(1, j - 6), j - 1)) for j in range(2, n - 20)]
        links += [(rng.randint(1, 100), rng.randint(200, 400)) for _ in range(5)]
    else:
        n = rng.randint(1, 9)
        links = _links(rng, n, rng.randint(0, n + 3))
    return "\n".join([f"{n} {len(links)}", *(_row(e) for e in links)]) + "\n"


exercise(
    id="B05-E01", slot="guided", title="How news travels", family="spread-by-day", skill="bfs-fewest-edges", level=1400, minutes=20,
    statement="""
    There are `n` people, numbered 1 to `n`, and `m` friendships. On day 0 only person 1 knows a piece of news. Each day, everyone who already knows it tells all their friends.

    For day 0, day 1, day 2 and so on, print how many people hear the news **for the first time** on that day. Stop after the last day on which somebody new hears it. Then print how many people never hear it.
    """,
    input="First line: `n m`. Then `m` lines `a b`, a friendship between `a` and `b`.",
    output="First line: the number of new people per day, separated by spaces. Second line: the number of people who never hear the news.",
    constraints="1 ≤ n ≤ 200,000, 0 ≤ m ≤ 200,000, a ≠ b",
    samples=["6 5\n1 2\n1 3\n2 4\n3 4\n5 6\n", "1 0\n"],
    tests=["3 0\n", "4 3\n4 3\n3 2\n2 1\n", "5 4\n1 2\n1 3\n1 4\n1 5\n", "5 5\n1 2\n2 3\n3 4\n4 5\n5 1\n", "6 7\n1 2\n1 3\n2 3\n2 4\n3 5\n4 6\n5 6\n", "4 2\n2 3\n3 4\n", "3 3\n1 2\n2 1\n2 3\n"],
    gen=_gen_news, n=11,
    solution="""
    import sys
    from collections import deque

    data = list(map(int, sys.stdin.buffer.read().split()))
    n, m = data[:2]
    friends = [[] for _ in range(n + 1)]
    for i in range(2, 2 + 2 * m, 2):
        a, b = data[i], data[i + 1]
        friends[a].append(b)
        friends[b].append(a)
    day = [-1] * (n + 1)
    day[1] = 0
    queue = deque([1])
    new = [1]
    while queue:
        u = queue.popleft()
        for v in friends[u]:
            if day[v] == -1:
                day[v] = day[u] + 1
                if day[v] == len(new):
                    new.append(0)
                new[day[v]] += 1
                queue.append(v)
    print(*new)
    print(n - sum(new))
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    pairs = [(data[2 + 2 * i], data[3 + 2 * i]) for i in range(m)]
    far = {p: n + 5 for p in range(1, n + 1)}
    far[1] = 0
    changed = True
    while changed:
        changed = False
        for a, b in pairs:
            for x, y in ((a, b), (b, a)):
                if far[x] + 1 < far[y]:
                    far[y] = far[x] + 1
                    changed = True
    known = [d for d in far.values() if d <= n]
    print(*[known.count(d) for d in range(max(known) + 1)])
    print(n - len(known))
    """,
    wrong=[("explores deep first", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    f = [[] for _ in range(n + 1)]
    for i in range(m):
        a, b = data[2 + 2 * i], data[3 + 2 * i]
        f[a].append(b)
        f[b].append(a)
    day = {1: 0}
    todo = [1]
    while todo:
        u = todo.pop()
        for v in f[u]:
            if v not in day:
                day[v] = day[u] + 1
                todo.append(v)
    ds = list(day.values())
    print(*[ds.count(d) for d in range(max(ds) + 1)])
    print(n - len(ds))
    """), ("counts a person once for every friend who tells them", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    f = [[] for _ in range(n + 1)]
    for i in range(m):
        a, b = data[2 + 2 * i], data[3 + 2 * i]
        f[a].append(b)
        f[b].append(a)
    seen, level, out = {1}, [1], []
    while level:
        out.append(len(level))
        nxt = [v for u in level for v in f[u] if v not in seen]
        seen.update(nxt)
        level = nxt if len(out) < n + 2 else []
    print(*out)
    print(n - len(seen))
    """), ("friendships work in one direction only", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    f = [[] for _ in range(n + 1)]
    for i in range(m):
        f[data[2 + 2 * i]].append(data[3 + 2 * i])
    seen, level, out = {1}, {1}, []
    while level:
        out.append(len(level))
        level = {v for u in level for v in f[u]} - seen
        seen |= level
    print(*out)
    print(n - len(seen))
    """)],
    hints=[
        "On which day does a person hear the news? Express it as a distance from person 1.",
        "Friendships 1–2, 1–3, 2–4, 3–4. Person 4 is told by two friends on day 2, but counts once.",
        "People are found in order of their day. Someone found from a person of day d hears the news on day d + 1.",
        "Friend lists and a queue. The queue takes care of the order, and an array of days marks who already knows it.",
        "Start with person 1 on day 0. Take a person from the front, give every friend without a day the next day, and count that friend for that day.",
        "Count at the moment a person enters the queue: `day[v] = day[u] + 1`, then `new[day[v]] += 1`. Extend `new` when a new day begins.",
    ],
    proof="""
    A person hears the news on day d exactly when the shortest chain of friendships from person 1 has d links: news moves one link per day and takes every link. The queue releases people in nondecreasing order of day, so the first friend who reaches a person belongs to the day before, and the assigned day is minimal.

    Each person gets a day once and is counted once at that moment. People without a day are not connected to person 1 and never hear the news.
    """,
    complexity="O(n + m) time and memory. Each person enters the queue at most once and each friendship is looked at twice.",
    failure="Marking people only when they leave the queue. A person with two informed friends is then counted twice.",
    transfer_q="Several people know the news on day 0. What is the only thing that changes in the program?",
    cpp=r"""
    #include <iostream>
    #include <queue>
    #include <vector>

    int main() {
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        int n, m;
        if (!(std::cin >> n >> m)) return 1;
        std::vector<std::vector<int>> friends(n + 1);
        for (int i = 0; i < m; ++i) {
            int a, b;
            std::cin >> a >> b;
            friends[a].push_back(b);
            friends[b].push_back(a);
        }
        std::vector<int> day(n + 1, -1), fresh{1};
        std::queue<int> queue;
        day[1] = 0;
        queue.push(1);
        int known = 1;
        while (!queue.empty()) {
            int u = queue.front();
            queue.pop();
            for (int v : friends[u]) {
                if (day[v] != -1) continue;
                day[v] = day[u] + 1;
                if (day[v] == static_cast<int>(fresh.size())) fresh.push_back(0);
                ++fresh[day[v]];
                ++known;
                queue.push(v);
            }
        }
        for (std::size_t d = 0; d < fresh.size(); ++d) std::cout << (d ? " " : "") << fresh[d];
        std::cout << '\n' << n - known << '\n';
    }
    """,
    rust=r"""
    use std::collections::VecDeque;
    use std::io::{self, Read};

    fn main() {
        let mut text = String::new();
        io::stdin().read_to_string(&mut text).expect("input");
        let mut numbers = text.split_ascii_whitespace().map(|t| t.parse::<usize>().expect("integer"));
        let n = numbers.next().expect("n");
        let m = numbers.next().expect("m");
        let mut friends = vec![Vec::new(); n + 1];
        for _ in 0..m {
            let a = numbers.next().expect("a");
            let b = numbers.next().expect("b");
            friends[a].push(b);
            friends[b].push(a);
        }
        let mut day: Vec<Option<usize>> = vec![None; n + 1];
        day[1] = Some(0);
        let mut fresh = vec![1_usize];
        let mut queue = VecDeque::from([(1_usize, 0_usize)]);
        while let Some((u, today)) = queue.pop_front() {
            for &v in &friends[u] {
                if day[v].is_some() {
                    continue;
                }
                let next = today + 1;
                day[v] = Some(next);
                if next == fresh.len() {
                    fresh.push(0);
                }
                fresh[next] += 1;
                queue.push_back((v, next));
            }
        }
        let line: Vec<String> = fresh.iter().map(|x| x.to_string()).collect();
        println!("{}", line.join(" "));
        println!("{}", n - fresh.iter().sum::<usize>());
    }
    """,
)


def _gen_mentor(rng, i):
    if i >= 11:
        n = 900
        links = [(j, rng.randint(max(1, j - 9), j - 1)) for j in range(2, n + 1) if rng.random() < 0.8]
    else:
        n = rng.randint(1, 10)
        links = _links(rng, n, rng.randint(0, n))
    roles = "".join(rng.choice("MMLLL") for _ in range(n))
    return "\n".join([f"{n} {len(links)} {rng.randint(1, 2)}", roles, *(_row(e) for e in links)]) + "\n"


exercise(
    id="B05-E02", slot="guided", title="Enough mentors in every club", family="balanced-groups", skill="dfs-components", level=1430, minutes=20,
    statement="""
    A volunteer network has `n` members. Each one is a mentor (`M`) or a learner (`L`). Members who know each other, directly or through others, form one club. A member who knows nobody is a club of one.

    A club is **well staffed** if it has at most `c` learners per mentor. More exactly: the number of learners is at most `c` times the number of mentors. Count the clubs that are not well staffed, and print the number of members in the largest such club.
    """,
    input="First line: `n m c`. Second line: a string of `n` letters `M` or `L`, where letter `i` belongs to member `i`. Then `m` lines `a b`: members `a` and `b` know each other.",
    output="Two integers: the number of clubs that are not well staffed, and the size of the largest of them (0 if there is none).",
    constraints="1 ≤ n ≤ 200,000, 0 ≤ m ≤ 200,000, 1 ≤ c ≤ 10^9, a ≠ b",
    samples=["7 4 2\nMLLLMLL\n1 2\n2 3\n3 4\n5 6\n", "2 1 1\nML\n1 2\n"],
    tests=["1 0 5\nL\n", "1 0 5\nM\n", "4 0 1\nLLML\n", "5 4 3\nLLLLM\n1 2\n2 3\n3 4\n4 5\n", "6 6 1\nMLMLLL\n1 2\n2 3\n3 1\n4 5\n5 6\n6 4\n", "4 2 1000000000\nMLLL\n1 2\n3 4\n", "6 3 1\nMMLLLL\n1 3\n2 4\n4 5\n", "5 4 1\nMLMLL\n1 2\n2 3\n3 4\n4 5\n", "7 6 2\nMLLLMLL\n1 2\n1 3\n1 4\n4 5\n5 6\n5 7\n"],
    gen=_gen_mentor, n=12,
    solution="""
    import sys

    data = sys.stdin.read().split()
    n, m, c = map(int, data[:3])
    role = data[3]
    near = [[] for _ in range(n)]
    for i in range(4, 4 + 2 * m, 2):
        a, b = int(data[i]) - 1, int(data[i + 1]) - 1
        near[a].append(b)
        near[b].append(a)
    seen = [False] * n
    bad = largest = 0
    for start in range(n):
        if seen[start]:
            continue
        seen[start] = True
        to_visit = [start]
        mentors = size = 0
        while to_visit:
            u = to_visit.pop()
            size += 1
            mentors += role[u] == "M"
            for v in near[u]:
                if not seen[v]:
                    seen[v] = True
                    to_visit.append(v)
        if size - mentors > c * mentors:
            bad += 1
            largest = max(largest, size)
    print(bad, largest)
    """,
    oracle="""
    import sys
    data = sys.stdin.read().split()
    n, m, c = map(int, data[:3])
    role = data[3]
    boss = list(range(n))
    def find(x):
        while boss[x] != x:
            x = boss[x]
        return x
    for i in range(m):
        a, b = find(int(data[4 + 2 * i]) - 1), find(int(data[5 + 2 * i]) - 1)
        boss[max(a, b)] = min(a, b)
    clubs = {}
    for x in range(n):
        clubs.setdefault(find(x), []).append(role[x])
    bad = [len(v) for v in clubs.values() if v.count("L") > c * v.count("M")]
    print(len(bad), max(bad, default=0))
    """,
    wrong=[("ignores members who know nobody", """
    import sys
    data = sys.stdin.read().split()
    n, m, c = map(int, data[:3])
    role = data[3]
    near = {}
    for i in range(m):
        a, b = int(data[4 + 2 * i]) - 1, int(data[5 + 2 * i]) - 1
        near.setdefault(a, []).append(b)
        near.setdefault(b, []).append(a)
    seen, bad, big = set(), 0, 0
    for s in near:
        if s in seen:
            continue
        seen.add(s)
        todo, club = [s], []
        while todo:
            u = todo.pop()
            club.append(role[u])
            for v in near[u]:
                if v not in seen:
                    seen.add(v)
                    todo.append(v)
        if club.count("L") > c * club.count("M"):
            bad += 1
            big = max(big, len(club))
    print(bad, big)
    """), ("looks only at direct acquaintances", """
    import sys
    data = sys.stdin.read().split()
    n, m, c = map(int, data[:3])
    role = data[3]
    near = [{i} for i in range(n)]
    for i in range(m):
        a, b = int(data[4 + 2 * i]) - 1, int(data[5 + 2 * i]) - 1
        near[a].add(b)
        near[b].add(a)
    used, bad, big = set(), 0, 0
    for i in range(n):
        if i in used:
            continue
        used |= near[i]
        r = [role[j] for j in near[i]]
        if r.count("L") > c * r.count("M"):
            bad += 1
            big = max(big, len(r))
    print(bad, big)
    """), ("divides and loses the remainder", """
    import sys
    data = sys.stdin.read().split()
    n, m, c = map(int, data[:3])
    role = data[3]
    near = [[] for _ in range(n)]
    for i in range(m):
        a, b = int(data[4 + 2 * i]) - 1, int(data[5 + 2 * i]) - 1
        near[a].append(b)
        near[b].append(a)
    seen, bad, big = [False] * n, 0, 0
    for s in range(n):
        if seen[s]:
            continue
        seen[s] = True
        todo, club = [s], []
        while todo:
            u = todo.pop()
            club.append(role[u])
            for v in near[u]:
                if not seen[v]:
                    seen[v] = True
                    todo.append(v)
        k = club.count("M")
        if k == 0 or club.count("L") // k > c:
            bad += 1
            big = max(big, len(club))
    print(bad, big)
    """)],
    hints=[
        "What do you need to know about a club to judge it? List the numbers.",
        "Three learners in a row and one mentor at the end form one club of four, although most of them do not know the mentor.",
        "One walk from an unmarked member collects exactly one whole club. Count while you walk.",
        "Neighbour lists, one array of marks and a list used as a stack. Two counters per club are enough.",
        "For every unmarked member: walk through the club, count members and mentors. When the walk ends, compare learners with c times mentors.",
        "The test after the walk is `size - mentors > c * mentors`. It also handles a club without any mentor.",
    ],
    proof="""
    A walk from an unmarked member marks every member joined to them by a chain of acquaintances and nobody else, so it collects exactly one club. Marks are shared, so each club is collected once, and members without acquaintances form their own club because every member is tried as a start.

    The counters are complete when the stack is empty, so the comparison is made with the true numbers of the club. Multiplying instead of dividing keeps it exact.
    """,
    complexity="O(n + m) time and memory.",
    failure="Starting only from members who appear in some acquaintance. A learner who knows nobody is a badly staffed club of one.",
    transfer_q="You may introduce two members of different clubs to each other. How do you decide whether one introduction can repair all bad clubs?",
)


def _gen_bus(rng, i):
    if i >= 11:
        return f"1800 45\n{_row(rng.randint(0, 99) for _ in range(1800))}\n"
    n = rng.randint(1, 11)
    return f"{n} {rng.randint(0, 6)}\n{_row(rng.randint(0, 9) for _ in range(n))}\n"


exercise(
    id="B05-E03", slot="guided", title="Never two buses in a row", family="no-two-buses", skill="dp-linear", level=1450, minutes=22,
    statement="""
    A trek has `n` stages that must be done in order. You can walk stage `i`, which costs `w[i]` units of energy, or take the bus, which always costs `b` units. After a stage by bus you feel stiff, so the next stage must be walked.

    What is the smallest total energy for the whole trek?
    """,
    input="First line: `n b`. Second line: `w[1] … w[n]`.",
    output="The smallest total energy.",
    constraints="1 ≤ n ≤ 200,000, 0 ≤ b, w[i] ≤ 10^9",
    samples=["5 2\n6 9 8 1 5\n", "2 3\n10 10\n"],
    tests=["1 5\n3\n", "1 3\n5\n", "3 0\n4 5 4\n", "3 1\n5 9 5\n", "4 100\n1 2 3 4\n", "6 1\n4 9 9 4 9 9\n", "3 0\n1000000000 1000000000 1000000000\n", "4 2\n5 6 5 9\n"],
    gen=_gen_bus, n=12,
    solution="""
    import sys

    data = list(map(int, sys.stdin.read().split()))
    n, b = data[:2]
    walked, bused = 0, float("inf")
    for w in data[2:2 + n]:
        walked, bused = min(walked, bused) + w, walked + b
    print(min(walked, bused))
    """,
    oracle="""
    from itertools import product
    n, b = map(int, input().split())
    w = list(map(int, input().split()))
    if n <= 11:
        best = None
        for plan in product((0, 1), repeat=n):
            if any(x and y for x, y in zip(plan, plan[1:])):
                continue
            cost = sum(b if p else x for p, x in zip(plan, w))
            best = cost if best is None else min(best, cost)
        print(best)
    else:
        end = [0, w[0]]
        for i in range(2, n + 1):
            end.append(w[i - 1] + min(end[i - 1], end[i - 2] + b))
        if n >= 1:
            end[1] = w[0]
        print(min(end[n], end[n - 1] + b))
    """,
    wrong=[("takes the bus whenever it is allowed and cheaper", """
    n, b = map(int, input().split())
    total, last_bus = 0, False
    for w in map(int, input().split()):
        if b < w and not last_bus:
            total += b
            last_bus = True
        else:
            total += w
            last_bus = False
    print(total)
    """), ("forgets the rule about two buses", """
    n, b = map(int, input().split())
    print(sum(min(b, w) for w in map(int, input().split())))
    """), ("alternates strictly between walking and bus", """
    n, b = map(int, input().split())
    w = list(map(int, input().split()))
    one = sum(b if i % 2 else x for i, x in enumerate(w))
    two = sum(x if i % 2 else b for i, x in enumerate(w))
    print(min(one, two, sum(w)))
    """)],
    hints=[
        "What do you need to know about the past to decide what is allowed today?",
        "Stages 5 9 5 with a bus cost of 1. Taking the first bus blocks the bus on the expensive middle stage. Compare the two plans.",
        "After each stage, keep two numbers: the best total if this stage was walked, and the best total if it was done by bus.",
        "Two variables are enough, because the next stage only looks at the previous one.",
        "Walked today = the better of both numbers from yesterday + w. Bus today = yesterday's walked + b. The answer is the smaller of the two at the end.",
        "Update both at the same time: `walked, bused = min(walked, bused) + w, walked + b`. Before the first stage, use 0 and infinity.",
    ],
    proof="""
    After i stages let W be the least energy of a legal plan whose stage i was walked, and B the least energy of one whose stage i was done by bus. A plan ending with a walk can follow any legal plan for i − 1 stages, so W = min(W', B') + w[i]. A plan ending with a bus must follow a walk, so B = W' + b.

    Replacing the beginning of a plan by a cheaper one with the same last action keeps it legal, so the best beginnings are enough. The start values say that the first stage may be done in either way.
    """,
    complexity="O(n) time and O(1) memory beyond the input. Totals reach 2·10^14, so use 64-bit integers in C++ and Rust.",
    failure="Taking the bus as soon as it is cheaper today. It can block a much larger saving tomorrow.",
    transfer_q="After two bus stages in a row you need two walked stages. Which facts about the past must you keep now?",
    cpp=r"""
    #include <algorithm>
    #include <iostream>

    int main() {
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        int n;
        long long bus;
        if (!(std::cin >> n >> bus)) return 1;
        const long long unreachable = 4'000'000'000'000'000'000LL;
        long long walked = 0, bused = unreachable;
        for (int i = 0; i < n; ++i) {
            long long w;
            std::cin >> w;
            long long walkNow = std::min(walked, bused) + w;
            long long busNow = walked + bus;
            walked = walkNow;
            bused = busNow;
        }
        std::cout << std::min(walked, bused) << '\n';
    }
    """,
    rust=r"""
    use std::io::{self, Read};

    fn main() {
        let mut text = String::new();
        io::stdin().read_to_string(&mut text).expect("input");
        let mut numbers = text.split_ascii_whitespace().map(|t| t.parse::<u64>().expect("integer"));
        let n = numbers.next().expect("n") as usize;
        let bus = numbers.next().expect("b");
        let mut walked = 0_u64;
        let mut bused: Option<u64> = None;
        for w in numbers.take(n) {
            let before = bused.map_or(walked, |b| b.min(walked));
            let bus_now = walked + bus;
            walked = before + w;
            bused = Some(bus_now);
        }
        println!("{}", bused.map_or(walked, |b| b.min(walked)));
    }
    """,
)


def _gen_routes(rng, i):
    r, c = (rng.randint(1, 5), rng.randint(1, 5)) if i < 11 else (30, 30)
    top = 2 if i % 2 else 5
    grid = [[-1 if rng.random() < 0.15 else rng.randint(0, top) for _ in range(c)] for _ in range(r)]
    if rng.random() < 0.9:
        grid[0][0] = grid[-1][-1] = 1
    return "\n".join([f"{r} {c}", *(_row(x) for x in grid)]) + "\n"


exercise(
    id="B05-E04", slot="guided", title="How many cheapest routes?", family="count-cheapest-routes", skill="dp-grid", level=1490, minutes=24,
    statement="""
    A warehouse floor is a grid with `R` rows and `C` columns. A cart starts in the top left cell and must reach the bottom right cell. It moves only right or down. Entering a cell costs the number written on it, and the first cell counts as well. A cell with −1 is blocked.

    Print the smallest possible total, and the number of different routes that reach this total. The number can be huge, so print it modulo 1,000,000,007. If no route exists, print only `-1`.
    """,
    input="First line: `R C`. Then `R` lines with `C` integers each.",
    output="Two integers: the smallest total and the number of routes with that total modulo 1,000,000,007. Or `-1`.",
    constraints="1 ≤ R, C ≤ 500, −1 ≤ cell ≤ 10^6",
    samples=["3 3\n1 2 1\n1 9 1\n2 1 1\n", "2 2\n1 -1\n-1 1\n"],
    tests=["1 1\n0\n", "1 1\n-1\n", "1 4\n1 2 3 4\n", "3 1\n5\n-1\n5\n", "3 3\n1 1 1\n1 1 1\n1 1 1\n", "3 4\n0 0 0 0\n0 -1 0 0\n0 0 0 0\n", "2 3\n-1 1 1\n1 1 1\n", "2 3\n1 1 1\n1 1 -1\n", "3 3\n1 5 1\n1 -1 1\n9 1 1\n"],
    gen=_gen_routes, n=12,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        rows, cols = data[:2]
        mod = 1_000_000_007
        nothing = (float("inf"), 0)
        above = [nothing] * cols
        for r in range(rows):
            current = []
            left = nothing
            for c in range(cols):
                price = data[2 + r * cols + c]
                if price < 0:
                    here = nothing
                elif r == 0 and c == 0:
                    here = (price, 1)
                else:
                    up = above[c]
                    if up[0] < left[0]:
                        here = (up[0] + price, up[1])
                    elif left[0] < up[0]:
                        here = (left[0] + price, left[1])
                    else:
                        here = (up[0] + price, (up[1] + left[1]) % mod)
                current.append(here)
                left = here
            above = current
        total, ways = above[-1]
        print(-1 if total == float("inf") else f"{total} {ways}")

    main()
    """,
    oracle="""
    import sys
    from collections import Counter
    data = list(map(int, sys.stdin.read().split()))
    R, C = data[:2]
    g = [data[2 + r * C:2 + (r + 1) * C] for r in range(R)]
    sums = {(0, 0): Counter({g[0][0]: 1}) if g[0][0] >= 0 else Counter()}
    for s in range(1, R + C - 1):
        for r in range(max(0, s - C + 1), min(R, s + 1)):
            c = s - r
            box = Counter()
            if g[r][c] >= 0:
                for q in ((r - 1, c), (r, c - 1)):
                    for total, ways in sums.get(q, {}).items():
                        box[total + g[r][c]] += ways
            sums[r, c] = box
    end = sums[R - 1, C - 1]
    if end:
        low = min(end)
        print(low, end[low] % 1_000_000_007)
    else:
        print(-1)
    """,
    wrong=[("adds the routes from both sides even if one side is dearer", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    R, C = data[:2]
    INF = float("inf")
    best = {}
    for r in range(R):
        for c in range(C):
            p = data[2 + r * C + c]
            if p < 0:
                best[r, c] = (INF, 0)
            elif r == c == 0:
                best[r, c] = (p, 1)
            else:
                a, b = best.get((r - 1, c), (INF, 0)), best.get((r, c - 1), (INF, 0))
                best[r, c] = (min(a[0], b[0]) + p, (a[1] + b[1]) % 1000000007)
    t, w = best[R - 1, C - 1]
    print(-1 if t == INF else f"{t} {w}")
    """), ("ignores ties and keeps one route", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    R, C = data[:2]
    INF = float("inf")
    best = {}
    for r in range(R):
        for c in range(C):
            p = data[2 + r * C + c]
            if p < 0:
                best[r, c] = (INF, 0)
            elif r == c == 0:
                best[r, c] = (p, 1)
            else:
                a, b = best.get((r - 1, c), (INF, 0)), best.get((r, c - 1), (INF, 0))
                x = a if a[0] <= b[0] else b
                best[r, c] = (x[0] + p, x[1])
    t, w = best[R - 1, C - 1]
    print(-1 if t == INF else f"{t} {w}")
    """), ("forgets that the start can be blocked", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    R, C = data[:2]
    INF = float("inf")
    best = {(0, 0): (data[2], 1)}
    for r in range(R):
        for c in range(C):
            if (r, c) == (0, 0):
                continue
            p = data[2 + r * C + c]
            a, b = best.get((r - 1, c), (INF, 0)), best.get((r, c - 1), (INF, 0))
            low = min(a[0], b[0])
            if p < 0 or low == INF:
                best[r, c] = (INF, 0)
            else:
                best[r, c] = (low + p, (a[1] * (a[0] == low) + b[1] * (b[0] == low)) % 1000000007)
    t, w = best[R - 1, C - 1]
    print(-1 if t == INF else f"{t} {w}")
    """)],
    hints=[
        "Two facts are asked about the last cell. Which two facts would you like to know about every cell?",
        "A 2 × 2 floor with 1 everywhere has two routes of total 3. With a 5 in the top right cell, only one route has the smallest total.",
        "For each cell keep the smallest total and the number of routes that reach it. If the arrivals from above and from the left have equal totals, their numbers add up.",
        "One row of pairs (total, number) is enough. Use infinity and 0 for cells that cannot be reached.",
        "Go row by row. Blocked: (infinity, 0). Start: (price, 1). Otherwise compare the two sources and take the smaller one, or merge them on a tie. Then add the price.",
        "On a tie: `(up[0] + price, (up[1] + left[1]) % mod)`. If both sources are infinite, this gives (infinity, 0), which is what you want.",
    ],
    proof="""
    Every route to a cell arrives from above or from the left, and these two sets do not overlap. A cheapest route to the cell consists of a cheapest route to one of the sources plus the cell's price. If one source is cheaper, exactly its cheapest routes extend to cheapest routes. If both are equally cheap, all of them do, so the numbers add.

    Row by row order makes both sources final before they are used. Unreachable and blocked cells carry the number 0, so they never contribute. Reducing the sum modulo 1,000,000,007 at each step does not change the final remainder.
    """,
    complexity="O(R·C) time and O(C) memory beyond the input.",
    failure="Adding the numbers from both sides every time. That counts all routes, not the cheapest ones.",
    transfer_q="How many routes have a total of at most (smallest total + 1)? What would you store per cell?",
)


def _gen_games(rng, i):
    if i >= 11:
        n = 1200
        return f"{n} {rng.randint(-5, 5)}\n{''.join(rng.choice('WLD') for _ in range(n))}\n"
    n = rng.randint(1, 12)
    return f"{n} {rng.randint(-3, 3)}\n{''.join(rng.choice('WWLLD') for _ in range(n))}\n"


exercise(
    id="B05-E05", slot="guided", title="Streaks with a fixed lead", family="win-loss-gap", skill="prefix-frequency", level=1480, minutes=20,
    statement="""
    A chess club records the results of `n` games in order: `W` for a win, `L` for a loss, `D` for a draw. A journalist looks at periods of one or more games in a row and calls a period interesting if the number of wins minus the number of losses is exactly `d`.

    Count the interesting periods. The number `d` can be negative or zero.
    """,
    input="First line: `n d`. Second line: a string of `n` letters.",
    output="The number of interesting periods.",
    constraints="1 ≤ n ≤ 200,000, −n ≤ d ≤ n",
    samples=["6 1\nWLDWWL\n", "3 0\nDDD\n"],
    tests=["1 0\nW\n", "1 1\nW\n", "1 -1\nL\n", "4 0\nWLWL\n", "5 -2\nLLDLL\n", "5 5\nWWWWW\n", "5 -5\nWWWWW\n", "7 2\nWWLWWDW\n"],
    gen=_gen_games, n=12,
    solution="""
    n, d = map(int, input().split())
    games = input().strip()
    seen = {0: 1}
    lead = count = 0
    for g in games:
        if g == "W":
            lead += 1
        elif g == "L":
            lead -= 1
        count += seen.get(lead - d, 0)
        seen[lead] = seen.get(lead, 0) + 1
    print(count)
    """,
    oracle="""
    n, d = map(int, input().split())
    s = input().strip()
    hits = 0
    for i in range(n):
        wins = losses = 0
        for g in s[i:]:
            wins += g == "W"
            losses += g == "L"
            hits += wins - losses == d
    print(hits)
    """,
    wrong=[("misses periods that begin with the first game", """
    n, d = map(int, input().split())
    seen, lead, count = {}, 0, 0
    for g in input().strip():
        lead += (g == "W") - (g == "L")
        count += seen.get(lead - d, 0)
        seen[lead] = seen.get(lead, 0) + 1
    print(count)
    """), ("records the lead before looking back", """
    n, d = map(int, input().split())
    seen, lead, count = {0: 1}, 0, 0
    for g in input().strip():
        lead += (g == "W") - (g == "L")
        seen[lead] = seen.get(lead, 0) + 1
        count += seen.get(lead - d, 0)
    print(count)
    """), ("remembers only whether a lead occurred", """
    n, d = map(int, input().split())
    seen, lead, count = {0}, 0, 0
    for g in input().strip():
        lead += (g == "W") - (g == "L")
        count += (lead - d) in seen
        seen.add(lead)
    print(count)
    """), ("looks for a lead that is larger by d", """
    n, d = map(int, input().split())
    seen, lead, count = {0: 1}, 0, 0
    for g in input().strip():
        lead += (g == "W") - (g == "L")
        count += seen.get(lead + d, 0)
        seen[lead] = seen.get(lead, 0) + 1
    print(count)
    """)],
    hints=[
        "Replace each game by a number so that “wins minus losses” becomes an ordinary sum.",
        "Three draws and d = 0. All 6 periods are interesting. Which leads do you see after 0, 1, 2 and 3 games?",
        "The lead inside a period is the lead at its end minus the lead just before it begins.",
        "A dictionary from lead to the number of times it has occurred. A set is not enough, because equal leads give different periods.",
        "Start with lead 0 seen once. For each game: update the lead, add the number of earlier leads equal to lead − d, then record the lead.",
        "The two central lines are `count += seen.get(lead - d, 0)` and `seen[lead] = seen.get(lead, 0) + 1`, in this order.",
    ],
    proof="""
    Let P(j) be wins minus losses in the first j games, with P(0) = 0. The period from game i + 1 to game j has the difference P(j) − P(i), so it is interesting exactly when P(i) = P(j) − d.

    When game j is processed, `seen` contains the frequencies of P(0), …, P(j − 1), because recording happens after the lookup. So exactly the interesting periods that end at j are added, each once. Every period has one end, so the total is complete.
    """,
    complexity="O(n) expected time, O(n) memory in the worst case. The count can reach n(n + 1)/2, about 2·10^10.",
    failure="Starting with an empty dictionary. Every period that begins with the first game is then lost.",
    transfer_q="The journalist wants the *longest* interesting period. What do you store for each lead instead of its frequency?",
    cpp=r"""
    #include <iostream>
    #include <string>
    #include <vector>

    int main() {
        int n, d;
        std::string games;
        if (!(std::cin >> n >> d >> games)) return 1;
        // Leads lie in -n..n. Shifted by n they index a plain array.
        std::vector<long long> seen(2 * static_cast<std::size_t>(n) + 1, 0);
        seen[n] = 1;
        int lead = 0;
        long long count = 0;
        for (char g : games) {
            if (g == 'W') ++lead;
            if (g == 'L') --lead;
            int wanted = lead - d + n;
            if (wanted >= 0 && wanted <= 2 * n) count += seen[wanted];
            ++seen[lead + n];
        }
        std::cout << count << '\n';
    }
    """,
    rust=r"""
    use std::collections::HashMap;
    use std::io::{self, Read};

    fn main() {
        let mut text = String::new();
        io::stdin().read_to_string(&mut text).expect("input");
        let mut parts = text.split_ascii_whitespace();
        let _n: usize = parts.next().expect("n").parse().expect("integer");
        let d: i64 = parts.next().expect("d").parse().expect("integer");
        let games = parts.next().expect("games");
        let mut seen: HashMap<i64, u64> = HashMap::from([(0, 1)]);
        let (mut lead, mut count) = (0_i64, 0_u64);
        for g in games.bytes() {
            lead += match g {
                b'W' => 1,
                b'L' => -1,
                _ => 0,
            };
            count += seen.get(&(lead - d)).copied().unwrap_or(0);
            *seen.entry(lead).or_insert(0) += 1;
        }
        println!("{count}");
    }
    """,
)


def _gen_pump(rng, i):
    if i >= 11:
        k = 5000
        return f"1200 {k}\n{_row(rng.randint(0, k) for _ in range(1200))}\n"
    n, k = rng.randint(1, 9), rng.randint(1, 15)
    return f"{n} {k}\n{_row(rng.randint(0, k) for _ in range(n))}\n"


exercise(
    id="B05-E06", slot="guided", title="The smallest pump", family="b05-smallest-pump", skill="search-on-answer", level=1500, minutes=24,
    statement="""
    A mountain hut has a water tank that holds `K` litres. It is full at the beginning. Every hour two things happen in this order: a pump adds `r` litres, but whatever does not fit is lost. Then the guests use `d[i]` litres.

    The hut wants to buy the smallest pump that never leaves the guests short. Find the smallest whole number `r ≥ 0` such that the tank always holds at least `d[i]` litres when the guests need them.
    """,
    input="First line: `n K`. Second line: `d[1] … d[n]`, the demand of each hour.",
    output="The smallest suitable `r`.",
    constraints="1 ≤ n ≤ 100,000, 1 ≤ K ≤ 10^9, 0 ≤ d[i] ≤ K",
    samples=["4 10\n6 7 2 9\n", "3 20\n5 5 5\n"],
    tests=["1 5\n5\n", "2 5\n5 5\n", "3 10\n0 0 10\n", "5 10\n10 0 10 0 10\n", "4 8\n3 3 3 3\n", "6 9\n9 1 1 1 9 9\n", "3 1000000000\n1000000000 1000000000 1\n", "7 12\n4 4 4 4 4 4 12\n"],
    gen=_gen_pump, n=12,
    solution="""
    import sys

    data = list(map(int, sys.stdin.read().split()))
    n, tank = data[:2]
    demand = data[2:2 + n]

    def enough(r):
        level = tank
        for d in demand:
            level = min(tank, level + r) - d
            if level < 0:
                return False
        return True

    lo, hi = 0, max(demand)
    while lo < hi:
        mid = (lo + hi) // 2
        if enough(mid):
            hi = mid
        else:
            lo = mid + 1
    print(lo)
    """,
    oracle="""
    n, k = map(int, input().split())
    d = list(map(int, input().split()))
    need = 0
    for i in range(n):
        used = d[i]
        for j in range(i + 1, n):
            used += d[j]
            short = used - k
            if short > 0:
                need = max(need, (short + j - i - 1) // (j - i))
    print(need)
    """,
    wrong=[("lets the tank overflow without losing water", """
    n, k = map(int, input().split())
    d = list(map(int, input().split()))
    def ok(r):
        level = k
        for x in d:
            level += r - x
            if level < 0:
                return False
        return True
    lo, hi = 0, max(d)
    while lo < hi:
        mid = (lo + hi) // 2
        if ok(mid):
            hi = mid
        else:
            lo = mid + 1
    print(lo)
    """), ("looks only at the total demand", """
    n, k = map(int, input().split())
    d = list(map(int, input().split()))
    short = max(0, sum(d) - k)
    print((short + n - 1) // n)
    """), ("stops one value too early", """
    n, k = map(int, input().split())
    d = list(map(int, input().split()))
    def ok(r):
        level = k
        for x in d:
            level = min(k, level + r) - x
            if level < 0:
                return False
        return True
    lo, hi = 0, max(d)
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if ok(mid):
            hi = mid
        else:
            lo = mid
    print(hi)
    """)],
    hints=[
        "Suppose somebody hands you a pump of size r. How would you check it?",
        "K = 10, demands 10 0 10 0 10. With r = 5 the tank is full again after two hours. With r = 4 it holds only 8 when 10 are needed.",
        "A larger pump never makes any hour worse. So the checks answer no, no, …, yes, yes, with one switch.",
        "No structure beyond the list of demands. The check is a simulation with one variable, the water level.",
        "Write `enough(r)`. Search the first yes between 0 and the largest demand by halving.",
        "Inside the check: `level = min(tank, level + r) - d`, and answer no as soon as the level is negative.",
    ],
    proof="""
    Compare pumps r and r + 1. Both start with a full tank. If the larger pump has at least as much water before an hour, then after adding, capping at K and using d it still has at least as much. So by induction the larger pump is never worse, and `enough` switches once from no to yes.

    A pump as large as the greatest demand refills the tank completely every hour, because the tank was full before the previous use, so it is enough and is a safe upper border. Halving keeps every value below lo insufficient and hi sufficient, so it ends at the smallest sufficient value.
    """,
    complexity="O(n log K) time, about 30 simulations for K = 10^9. O(n) memory for the demands.",
    failure="Forgetting the cap. Water that overflows on a quiet day is not available later, and the pump comes out too small.",
    transfer_q="Pump size r is now fixed, and you choose the tank size K. Is that check monotone too? Show it before you search.",
)


def _gen_badges(rng, i):
    n, q = (rng.randint(1, 7), rng.randint(1, 5)) if i < 11 else (250, 120)
    letters = "abcde" if i < 11 else "abcdefghijklmnopqrstuvwxyz"

    def word(p):
        w = [c for c in letters if rng.random() < p]
        rng.shuffle(w)
        return "".join(w) or "-"
    rows = [word(0.5) for _ in range(n)]
    asks = [f"{word(0.25 if i < 11 else 0.06)} {word(0.2 if i < 11 else 0.06)}" for _ in range(q)]
    return "\n".join([f"{n} {q}", *rows, *asks]) + "\n"


exercise(
    id="B05-E07", slot="guided", title="Who may open this door?", family="permission-filter", skill="bit-operations", level=1420, minutes=20,
    statement="""
    A building uses 26 permissions, named `a` to `z`. Each of `n` badges stores a set of permissions, written as a word with different letters in any order. A dash `-` means the empty set.

    Each of `q` doors has two sets. A badge opens the door if it has **all** permissions in the first set and **none** in the second set. For each door, count the badges that open it. With 2000 badges and 2000 doors, comparing letter by letter is too slow.
    """,
    input="First line: `n q`. Then `n` lines with one badge each. Then `q` lines with two words each: required and forbidden permissions.",
    output="One count per door, each on its own line.",
    constraints="1 ≤ n, q ≤ 2000",
    samples=["4 3\ncab\nb\n-\nad\nb -\na d\n- a\n"],
    tests=["1 1\n-\n- -\n", "1 2\na\na a\na -\n", "2 1\nabc\nabcd\nabcd -\n", "3 2\nz\nzy\ny\nz y\nyz -\n", "2 2\nabcdefghijklmnopqrstuvwxyz\nzyxwvutsrqponmlkjihgfedcb\na -\n- a\n", "3 1\nab\nac\nbc\nab -\n"],
    gen=_gen_badges, n=12,
    solution="""
    import sys

    def to_mask(word):
        mask = 0
        if word != "-":
            for ch in word:
                mask |= 1 << (ord(ch) - ord("a"))
        return mask

    data = sys.stdin.read().split()
    n, q = int(data[0]), int(data[1])
    masks = [to_mask(w) for w in data[2:]]
    badges, doors = masks[:n], masks[n:n + 2 * q]
    for i in range(0, 2 * q, 2):
        need, ban = doors[i], doors[i + 1]
        both = need | ban
        print(sum(b & both == need for b in badges) if need & ban == 0 else 0)
    """,
    oracle="""
    n, q = map(int, input().split())
    badge = [set(input().strip()) - {"-"} for _ in range(n)]
    for _ in range(q):
        need, ban = (set(w) - {"-"} for w in input().split())
        print(len([b for b in badge if need <= b and b.isdisjoint(ban)]))
    """,
    wrong=[("one required permission is enough", """
    import sys
    def m(w):
        return sum(1 << (ord(c) - 97) for c in w if c != "-")
    d = sys.stdin.read().split()
    n, q = int(d[0]), int(d[1])
    v = [m(w) for w in d[2:]]
    for i in range(n, n + 2 * q, 2):
        need, ban = v[i], v[i + 1]
        print(sum((need == 0 or b & need != 0) and b & ban == 0 for b in v[:n]))
    """), ("forbids only badges that have every forbidden permission", """
    import sys
    def m(w):
        return sum(1 << (ord(c) - 97) for c in w if c != "-")
    d = sys.stdin.read().split()
    n, q = int(d[0]), int(d[1])
    v = [m(w) for w in d[2:]]
    for i in range(n, n + 2 * q, 2):
        need, ban = v[i], v[i + 1]
        print(sum(b & need == need and (ban == 0 or b & ban != ban) for b in v[:n]))
    """), ("the badge must match the required set exactly", """
    import sys
    def m(w):
        return sum(1 << (ord(c) - 97) for c in w if c != "-")
    d = sys.stdin.read().split()
    n, q = int(d[0]), int(d[1])
    v = [m(w) for w in d[2:]]
    for i in range(n, n + 2 * q, 2):
        need, ban = v[i], v[i + 1]
        print(sum(b == need and b & ban == 0 for b in v[:n]))
    """)],
    hints=[
        "There are only 26 possible permissions. How could one integer describe a whole badge?",
        "A badge with a, b and c is 111 in binary, which is 7. A door that requires b and forbids d has the masks 10 and 1000.",
        "All required: `b & need == need`. None forbidden: `b & ban == 0`. Each is one operation on whole sets.",
        "A list of integers for the badges. Convert each word once, before you answer any door.",
        "Convert words to masks by or-ing `1 << position`. For each door, count the badges that pass both tests.",
        "`mask |= 1 << (ord(ch) - ord(\"a\"))` adds one letter. Treat the dash as the mask 0.",
    ],
    proof="""
    Bit i of a badge mask is 1 exactly when the badge has permission i. `b & need` keeps the required permissions that the badge has, so it equals `need` exactly when none is missing. `b & ban` is 0 exactly when no forbidden permission is present.

    The solution joins both tests: when need and ban share no bit, `b & (need | ban) == need` says that the required bits are all 1 and the forbidden bits are all 0. If a permission is both required and forbidden, no badge can pass, and the answer is 0.
    """,
    complexity="O(total letters + n·q) time, 4 million simple operations at the limits. O(n + q) memory.",
    failure="Testing `b & need != 0`. That accepts a badge with only one of several required permissions.",
    transfer_q="A door now accepts a badge if at most one required permission is missing. How do you count the missing ones with a mask?",
)


def _gen_guests(rng, i):
    n = rng.randint(1, 6) if i < 10 else rng.randint(7, 8)
    pairs = _links(rng, n, rng.randint(0, n + 1))
    return "\n".join([f"{n} {len(pairs)}", *(_row(p) for p in pairs)]) + "\n"


exercise(
    id="B05-E08", slot="guided", title="Peace on the bench", family="no-enemy-neighbours", skill="backtracking", level=1470, minutes=22,
    statement="""
    `n` guests sit next to each other on one long bench. Some pairs of guests have had an argument and refuse to sit **directly** next to each other. How many different seating orders are acceptable?

    An order and its mirror image count as two different orders. The bench has two ends, so the first and the last guest are not neighbours.
    """,
    input="First line: `n m`. Then `m` lines `a b`: guests `a` and `b` refuse to be neighbours. No pair is listed twice.",
    output="The number of acceptable orders.",
    constraints="1 ≤ n ≤ 8, 0 ≤ m ≤ n(n − 1)/2, a ≠ b",
    samples=["3 1\n1 2\n", "4 3\n1 2\n2 3\n3 4\n"],
    tests=["1 0\n", "2 1\n2 1\n", "2 0\n", "5 0\n", "4 6\n1 2\n1 3\n1 4\n2 3\n2 4\n3 4\n", "5 4\n1 2\n1 3\n1 4\n1 5\n", "6 5\n1 2\n2 3\n3 4\n4 5\n5 6\n", "8 0\n"],
    gen=_gen_guests, n=12,
    solution="""
    import sys

    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    enemy = [[False] * (n + 1) for _ in range(n + 1)]
    for i in range(2, 2 + 2 * m, 2):
        a, b = data[i], data[i + 1]
        enemy[a][b] = enemy[b][a] = True
    seated = [False] * (n + 1)

    def fill(count, last):
        if count == n:
            return 1
        total = 0
        for guest in range(1, n + 1):
            if not seated[guest] and not enemy[last][guest]:
                seated[guest] = True
                total += fill(count + 1, guest)
                seated[guest] = False
        return total

    print(fill(0, 0))
    """,
    oracle="""
    import sys
    from itertools import permutations
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    bad = {frozenset(data[2 + 2 * i:4 + 2 * i]) for i in range(m)}
    good = 0
    for order in permutations(range(1, n + 1)):
        good += not any(frozenset(p) in bad for p in zip(order, order[1:]))
    print(good)
    """,
    wrong=[("never frees a seat again", """
    import sys
    d = list(map(int, sys.stdin.read().split()))
    n, m = d[:2]
    bad = {(d[2 + 2 * i], d[3 + 2 * i]) for i in range(m)}
    bad |= {(b, a) for a, b in bad}
    used = set()
    def fill(k, last):
        if k == n:
            return 1
        t = 0
        for g in range(1, n + 1):
            if g not in used and (last, g) not in bad:
                used.add(g)
                t += fill(k + 1, g)
        return t
    print(fill(0, 0))
    """), ("checks the argument in one direction only", """
    import sys
    from itertools import permutations
    d = list(map(int, sys.stdin.read().split()))
    n, m = d[:2]
    bad = {(d[2 + 2 * i], d[3 + 2 * i]) for i in range(m)}
    print(sum(not any(p in bad for p in zip(o, o[1:])) for o in permutations(range(1, n + 1))))
    """), ("treats the bench as a round table", """
    import sys
    from itertools import permutations
    d = list(map(int, sys.stdin.read().split()))
    n, m = d[:2]
    bad = {frozenset(d[2 + 2 * i:4 + 2 * i]) for i in range(m)}
    print(sum(not any(frozenset(p) in bad for p in zip(o, o[1:] + o[:1])) for o in permutations(range(1, n + 1))))
    """)],
    hints=[
        "Fill the bench from left to right. What decides whether a guest may take the next seat?",
        "Three guests, and 1 and 2 have argued. Only 1 3 2 and 2 3 1 work. Which partial orders can you give up early?",
        "A partial order is described by who is already seated and who sits last. The rest of the order does not matter for the next step.",
        "A table of arguments and a list of flags for seated guests. Recursion remembers the open choices.",
        "For every guest who is free and has no argument with the last one: seat them, count the ways to finish, make them stand up again.",
        "The body of the loop has three lines: `seated[guest] = True`, `total += fill(count + 1, guest)`, `seated[guest] = False`.",
    ],
    proof="""
    `fill(count, last)` is called when `count` guests are seated legally and `last` sits at the right end. It returns the number of legal ways to seat the rest. If nobody is left, there is exactly one way. Otherwise the next guest is one of the free guests without an argument with `last`. Different choices give different orders, and every legal order makes one of these choices, so the sum is right.

    The flag is reset after each call, so all choices at the same level start from the same situation. Guest 0 is an imaginary neighbour without arguments for the first seat.
    """,
    complexity="At most about e·n! calls, fewer with arguments. For n = 8 that is roughly 110,000 calls. Memory O(n²).",
    failure="Forgetting to let the guest stand up again. After the first complete order, everybody seems to be seated.",
    transfer_q="With n = 16 this is far too slow, although only the set of seated guests and the last guest matter. How many such situations are there?",
)


def _gen_lift(rng, i):
    r, c = (rng.randint(2, 6), rng.randint(3, 7)) if i < 11 else (25, 40)
    g = [[("#" if rng.random() < 0.12 else ".") for _ in range(c)] for _ in range(r)]
    a, b = rng.sample(range(r * c), 2)
    if i % 2 == 0 and i < 11:
        a = rng.randrange(c)
        b = a + c * rng.randint(1, r - 1)
    g[a // c][a % c], g[b // c][b % c] = "S", "T"
    return "\n".join([f"{r} {c}", *("".join(x) for x in g)]) + "\n"


exercise(
    id="B05-E09", slot="debug", title="The robot that takes the scenic route", family="stack-instead-of-queue-debug", skill="bfs-fewest-edges", level=1420, minutes=16,
    statement="""
    A cleaning robot moves between free cells of a floor plan, one step up, down, left or right at a time. The program below should print the smallest number of steps from `S` to `T`, or −1 if `T` cannot be reached.

    In narrow corridors its answers are right. In open rooms they are often too large, but never too small. Find a small floor plan that shows this, then repair the program.
    """,
    input="First line: `R C`. Then `R` lines with `C` characters: `.` is free, `#` is a wall, and `S` and `T` occur once each.",
    output="The smallest number of steps, or `-1`.",
    constraints="1 ≤ R, C ≤ 500, R·C ≥ 2",
    samples=["1 5\nS...T\n", "3 3\nS#.\n.#.\n..T\n"],
    tests=["1 2\nST\n", "1 3\nS#T\n", "2 2\nS.\n.T\n", "3 3\nS..\n...\n..T\n", "3 4\n....\n.ST.\n....\n", "4 4\n....\n.##.\n.#T.\nS#..\n", "3 5\nT....\n.###.\n....S\n", "3 2\nS.\n..\nT.\n", "2 3\nS.T\n...\n", "4 4\n.S..\n....\n....\n.T..\n", "4 5\n.....\n.S...\n.....\n...T.\n"],
    gen=_gen_lift, n=12,
    starter="""
    r, c = map(int, input().split())
    grid = [input() for _ in range(r)]
    for i in range(r):
        for j in range(c):
            if grid[i][j] == "S":
                start = (i, j)
            if grid[i][j] == "T":
                goal = (i, j)
    steps = {start: 0}
    waiting = [start]
    while waiting:
        i, j = waiting.pop()
        for y, x in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= y < r and 0 <= x < c and grid[y][x] != "#" and (y, x) not in steps:
                steps[y, x] = steps[i, j] + 1
                waiting.append((y, x))
    print(steps.get(goal, -1))
    """,
    solution="""
    from collections import deque

    r, c = map(int, input().split())
    grid = [input() for _ in range(r)]
    for i in range(r):
        for j in range(c):
            if grid[i][j] == "S":
                start = (i, j)
            if grid[i][j] == "T":
                goal = (i, j)
    steps = {start: 0}
    waiting = deque([start])
    while waiting:
        i, j = waiting.popleft()
        for y, x in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= y < r and 0 <= x < c and grid[y][x] != "#" and (y, x) not in steps:
                steps[y, x] = steps[i, j] + 1
                waiting.append((y, x))
    print(steps.get(goal, -1))
    """,
    oracle="""
    r, c = map(int, input().split())
    g = [input() for _ in range(r)]
    free = {(i, j) for i in range(r) for j in range(c) if g[i][j] != "#"}
    ring = {(i, j) for i, j in free if g[i][j] == "S"}
    goal = next(p for p in free if g[p[0]][p[1]] == "T")
    reached, t = set(ring), 0
    while ring and goal not in reached:
        t += 1
        ring = {(i + a, j + b) for i, j in ring for a, b in ((0, 1), (1, 0), (0, -1), (-1, 0))} & free - reached
        reached |= ring
    print(t if goal in reached else -1)
    """,
    wrong=[("reorders the directions and keeps the stack", """
    r, c = map(int, input().split())
    g = [input() for _ in range(r)]
    for i in range(r):
        for j in range(c):
            if g[i][j] == "S":
                s = (i, j)
            if g[i][j] == "T":
                t = (i, j)
    d = {s: 0}
    w = [s]
    while w:
        i, j = w.pop()
        for y, x in ((i, j - 1), (i - 1, j), (i, j + 1), (i + 1, j)):
            if 0 <= y < r and 0 <= x < c and g[y][x] != "#" and (y, x) not in d:
                d[y, x] = d[i, j] + 1
                w.append((y, x))
    print(d.get(t, -1))
    """), ("ignores the walls and measures the distance", """
    r, c = map(int, input().split())
    g = [input() for _ in range(r)]
    p = {g[i][j]: (i, j) for i in range(r) for j in range(c)}
    print(abs(p["S"][0] - p["T"][0]) + abs(p["S"][1] - p["T"][1]))
    """)],
    hints=[
        "In what order does the program visit cells? Print `(i, j)` in each turn for a 2 × 2 room.",
        "Take an empty room with 3 rows and 2 columns, S in the top left corner and T in the bottom left corner. The answer should be 2. In a corridor there is only one route, so the order cannot matter.",
        "A cell may be finished only when all cells with a smaller number of steps are finished.",
        "Which structure returns the item that has been waiting longest? The list with `pop()` returns the newest.",
        "Keep the program. Change the container and the way items are taken out.",
        "Import `deque`, create `deque([start])`, and use `popleft()`.",
    ],
    proof="""
    With a queue, cells leave in the order in which they entered. The start has 0 steps, and every cell adds neighbours with one step more at the back, so cells leave in nondecreasing order of steps. The first time a cell is reached, it is reached from a cell with the fewest possible steps, so its number is minimal.

    With a stack, the newest cell leaves first. The robot walks deep into the room and marks cells along a detour. Marked cells are never corrected. Each number still belongs to a real route, so it can be too large but not too small.
    """,
    complexity="O(R·C) time and memory.",
    failure="Changing the order of the four directions. It moves the error to other rooms instead of removing it.",
    transfer_q="How would you extend the repaired program to print one shortest route as a word of the letters U, D, L and R?",
)


def _gen_jumps(rng, i):
    if i >= 11:
        n = 250
        return f"{n} 15\n{_row(rng.randint(-20, 12) for _ in range(n))}\n"
    n = rng.randint(1, 12)
    return f"{n} {rng.randint(0, 3)}\n{_row(rng.randint(-9, 5) for _ in range(n))}\n"


exercise(
    id="B05-E10", slot="debug", title="The note with half a label", family="limited-jumps-memo-debug", skill="dp-linear", level=1500, minutes=20,
    statement="""
    A game piece starts on tile 1 and must finish on tile `n`. Each tile has a value, possibly negative, and landing on a tile adds its value to the score. Tiles 1 and `n` always count. In each move the piece goes to the next tile or jumps over exactly one tile. At most `k` jumps are allowed in the whole game.

    The program below stores results to save time. Without the storage it is right but slow. With it, some scores are impossibly high, as if the piece had made more jumps than allowed. Find a small example, then repair the storage.
    """,
    input="First line: `n k`. Second line: `n` tile values.",
    output="The largest possible score.",
    constraints="1 ≤ n ≤ 300, 0 ≤ k ≤ 20, −10^6 ≤ value ≤ 10^6",
    samples=["3 1\n1 -5 2\n", "4 0\n1 -2 -3 4\n"],
    tests=["1 0\n-7\n", "2 2\n3 4\n", "5 1\n0 -5 0 -9 0\n", "5 1\n0 -9 0 -5 0\n", "6 2\n1 -1 -1 -1 -1 1\n", "7 2\n0 -3 1 -4 1 -5 0\n", "5 3\n1 2 3 4 5\n", "4 1\n5 -1 -1 5\n"],
    gen=_gen_jumps, n=12,
    starter="""
    n, k = map(int, input().split())
    value = list(map(int, input().split()))
    stored = {}

    def best(i, jumps):
        if i == n - 1:
            return value[i]
        if i in stored:
            return stored[i]
        result = best(i + 1, jumps)
        if jumps > 0 and i + 2 < n:
            result = max(result, best(i + 2, jumps - 1))
        stored[i] = value[i] + result
        return stored[i]

    print(best(0, k))
    """,
    solution="""
    n, k = map(int, input().split())
    value = list(map(int, input().split()))
    stored = {}

    def best(i, jumps):
        if i == n - 1:
            return value[i]
        if (i, jumps) in stored:
            return stored[i, jumps]
        result = best(i + 1, jumps)
        if jumps > 0 and i + 2 < n:
            result = max(result, best(i + 2, jumps - 1))
        stored[i, jumps] = value[i] + result
        return stored[i, jumps]

    print(best(0, k))
    """,
    oracle="""
    from itertools import combinations
    n, k = map(int, input().split())
    v = list(map(int, input().split()))
    if n <= 12:
        inner = range(1, n - 1)
        top = None
        for size in range(0, k + 1):
            for skipped in combinations(inner, size):
                if any(b - a == 1 for a, b in zip(skipped, skipped[1:])):
                    continue
                s = sum(v) - sum(v[i] for i in skipped)
                top = s if top is None else max(top, s)
        print(top)
    else:
        low = float("-inf")
        layer = [low] * n
        layer[0] = v[0]
        for i in range(1, n):
            layer[i] = layer[i - 1] + v[i]
        top = layer[-1]
        for _ in range(k):
            nxt = [low] * n
            for i in range(1, n):
                nxt[i] = v[i] + max(nxt[i - 1], layer[i - 2] if i > 1 else low)
            layer = nxt
            top = max(top, layer[-1])
        print(top)
    """,
    wrong=[("the label knows only whether any jump is left", """
    n, k = map(int, input().split())
    v = list(map(int, input().split()))
    memo = {}
    def best(i, j):
        if i == n - 1:
            return v[i]
        if (i, j > 0) in memo:
            return memo[i, j > 0]
        r = best(i + 1, j)
        if j and i + 2 < n:
            r = max(r, best(i + 2, j - 1))
        memo[i, j > 0] = v[i] + r
        return v[i] + r
    print(best(0, k))
    """), ("jumps over the k worst tiles, even neighbours", """
    n, k = map(int, input().split())
    v = list(map(int, input().split()))
    inner = sorted(v[1:-1])[:k]
    print(sum(v) - sum(x for x in inner if x < 0))
    """), ("jumps as soon as the next tile is negative", """
    n, k = map(int, input().split())
    v = list(map(int, input().split()))
    i, s = 0, v[0]
    while i < n - 1:
        if k and i + 2 < n and v[i + 1] < 0:
            k -= 1
            i += 2
        else:
            i += 1
        s += v[i]
    print(s)
    """)],
    hints=[
        "Which arguments does `best` have, and which of them does the storage know?",
        "Take five tiles and k = 1. Tile 3 is reached with one jump left on one route and with none left on another.",
        "Two calls may share a stored result only if they must have the same answer.",
        "A dictionary is still right. Only its key is incomplete.",
        "Use the pair (tile, jumps left) as the key, both when looking up and when storing.",
        "The lookup becomes `if (i, jumps) in stored:`. Change the two other places in the same way.",
    ],
    proof="""
    The best score from tile i to the end depends on i and on the number of jumps left, and on nothing else: earlier tiles have already been counted. With the pair as the key, a stored value is reused only for the same question, so the stored version returns the same values as the plain recursion. That recursion tries both possible moves from each tile and is right by induction from tile n backwards.

    With the tile alone as the key, the first call for a tile fixes the result for every later call. Here the first call always comes from the route without jumps, so it still has all k jumps, and later calls with fewer jumps get a score they cannot reach.
    """,
    complexity="O(n·k) time and memory, because there are at most n·(k + 1) different pairs, each computed once.",
    failure="Clearing the dictionary now and then, or changing the order of the two calls. The key stays incomplete, and the fault only moves.",
    transfer_q="The piece may now jump over two tiles as well, but such a jump uses up two of the k jumps. Does the key change?",
)


def _gen_rows(rng, i):
    if i % 3 == 0:
        n = rng.choice([12, 14, 18, 20, 24, 30, 36, 60]) * rng.randint(1, 4)
    else:
        n = rng.randint(1, 60)
    if i == 12:
        n = 2 * 3 * 7 * 11 * 13 * 17
    return f"{n} {rng.randint(1, min(n, 1000))}\n"


exercise(
    id="B05-E11", slot="contrast", title="Rows with nobody left over", family="equal-rows-nonmonotone", skill="search-on-answer", level=1450, minutes=18,
    statement="""
    A choir of `n` singers stands in rows. All rows have the same number of singers, and nobody is left over. The stage has room for at most `m` rows. The conductor wants rows that are as short as possible. What is the smallest possible row length?

    The flawed program below halves the range of row lengths. It was tested on a few choirs and looked right. Supply one legal input where it prints the wrong length. Then write a correct version.
    """,
    input="Two integers `n m` on one line.",
    output="The smallest possible row length.",
    constraints="1 ≤ m ≤ n ≤ 10^9",
    samples=["12 5\n", "9 1\n"],
    tests=["1 1\n", "14 7\n", "13 5\n", "36 10\n", "100 30\n", "1000000000 1000\n", "999999937 5\n", "30 30\n", "64 63\n"],
    gen=_gen_rows, n=13,
    flawed="""
    n, m = map(int, input().split())
    lo, hi = 1, n
    while lo < hi:
        mid = (lo + hi) // 2
        if n % mid == 0 and n // mid <= m:
            hi = mid
        else:
            lo = mid + 1
    print(lo)
    """,
    valid="""
    data = input().split()
    ok = len(data) == 2 and all(x.isdigit() for x in data)
    if ok:
        n, m = map(int, data)
        ok = 1 <= m <= n <= 10**9
    print("valid" if ok else "invalid: need 1 <= m <= n <= 10^9")
    """,
    solution="""
    n, m = map(int, input().split())
    best = n
    d = 1
    while d * d <= n:
        if n % d == 0:
            for length in (d, n // d):
                if n // length <= m and length < best:
                    best = length
        d += 1
    print(best)
    """,
    oracle="""
    n, m = map(int, input().split())
    rows = m
    while n % rows:
        rows -= 1
    print(n // rows)
    """,
    wrong=[("rounds up and ignores the leftover singers", """
    n, m = map(int, input().split())
    print(-(-n // m))
    """), ("checks only divisors up to the square root", """
    n, m = map(int, input().split())
    best = n
    d = 1
    while d * d <= n:
        if n % d == 0 and n // d <= m:
            best = min(best, d)
        d += 1
    print(best)
    """)],
    hints=[
        "Write down, for a small choir, which row lengths are possible: Y or n for the lengths 1, 2, 3, …",
        "You need a choir where the first tested length fails although a shorter one works. With 14 singers, only the lengths 1, 2, 7 and 14 leave nobody over.",
        "“At most m rows” is monotone in the length. “Nobody left over” is not. Together they are not monotone.",
        "No structure is needed. The candidates are the divisors of n, and there are few of them.",
        "List all divisors in pairs d and n // d for d up to √n. Among those with at most m rows, take the smallest.",
        "Inside the loop: if `n % d == 0`, test both `d` and `n // d` with the condition `n // length <= m`.",
    ],
    proof="""
    A row length is allowed exactly when it divides n and gives at most m rows. Every divisor of n appears in a pair d · e = n with d ≤ √n, so the loop meets all divisors and keeps the smallest allowed one. The length n with one row is always allowed, so an answer exists.

    The flawed program discards all lengths up to mid when mid is not allowed. But a length can fail only because it does not divide n, which says nothing about shorter lengths. So it can throw away the true answer.
    """,
    complexity="O(√n) time, about 31,623 steps for n = 10^9, and O(1) memory.",
    failure="Believing the halving because it was right on 12 singers. Agreement on examples does not replace the argument that the check switches once.",
    transfer_q="Singers may now be left over, but at most m rows are allowed. Is halving allowed again? Is it needed?",
)


def _gen_fares(rng, i):
    n = rng.randint(2, 7) if i < 11 else 8
    links = _links(rng, n, rng.randint(n, 2 * n))
    rows = [f"{a} {b} {rng.choice([1, 2, 3, 9, 20, 40])}" for a, b in links]
    return "\n".join([f"{n} {len(links)}", *rows]) + "\n"


exercise(
    id="B05-E12", slot="contrast", title="Fewest stops, lowest fare", family="fewest-stops-not-cheapest", skill="bfs-fewest-edges", level=1480, minutes=22,
    statement="""
    An airline serves `n` cities. Each connection can be flown in both directions for a fixed fare. A customer wants the **lowest total fare** from city 1 to city `n`, no matter how often they have to change planes.

    The flawed program below finds a route with the fewest flights and prints its fare. Supply one legal network where that is not the lowest fare. Then write a version that is right for these small networks.
    """,
    input="First line: `n m`. Then `m` lines `a b f`: a connection between `a` and `b` with fare `f`. No pair of cities is listed twice.",
    output="The lowest total fare, or `-1` if city `n` cannot be reached.",
    constraints="2 ≤ n ≤ 8, 0 ≤ m ≤ n(n − 1)/2, a ≠ b, 1 ≤ f ≤ 1000",
    samples=["4 4\n1 2 5\n2 4 5\n1 3 9\n3 2 4\n", "3 1\n1 2 7\n"],
    tests=["2 0\n", "2 1\n2 1 1000\n", "3 3\n1 3 10\n1 2 3\n2 3 4\n", "5 5\n1 5 100\n1 2 1\n2 3 1\n3 4 1\n4 5 1\n", "4 5\n1 2 1\n1 3 4\n2 3 1\n2 4 9\n3 4 2\n", "4 4\n1 2 6\n1 3 1\n2 4 1\n3 4 1\n", "5 6\n1 2 9\n2 5 9\n1 3 2\n3 4 2\n4 5 2\n1 4 40\n", "6 6\n1 2 1\n2 3 1\n3 1 1\n4 5 1\n5 6 1\n6 4 1\n"],
    gen=_gen_fares, n=12,
    flawed="""
    import sys
    from collections import deque

    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    near = [[] for _ in range(n + 1)]
    for i in range(2, 2 + 3 * m, 3):
        a, b, f = data[i:i + 3]
        near[a].append((b, f))
        near[b].append((a, f))
    fare = {1: 0}
    queue = deque([1])
    while queue:
        u = queue.popleft()
        for v, f in near[u]:
            if v not in fare:
                fare[v] = fare[u] + f
                queue.append(v)
    print(fare.get(n, -1))
    """,
    valid="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    ok = len(data) >= 2
    if ok:
        n, m = data[:2]
        ok = 2 <= n <= 8 and 0 <= m <= n * (n - 1) // 2 and len(data) == 2 + 3 * m
    if ok:
        pairs = set()
        for i in range(2, 2 + 3 * m, 3):
            a, b, f = data[i:i + 3]
            ok = ok and 1 <= a <= n and 1 <= b <= n and a != b and 1 <= f <= 1000
            pairs.add(frozenset((a, b)))
        ok = ok and len(pairs) == m
    print("valid" if ok else "invalid: check the city numbers, the fares and repeated pairs")
    """,
    solution="""
    import sys

    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    near = [[] for _ in range(n + 1)]
    for i in range(2, 2 + 3 * m, 3):
        a, b, f = data[i:i + 3]
        near[a].append((b, f))
        near[b].append((a, f))
    best = float("inf")
    on_route = [False] * (n + 1)

    def fly(city, paid):
        global best
        if paid >= best:
            return
        if city == n:
            best = paid
            return
        on_route[city] = True
        for v, f in near[city]:
            if not on_route[v]:
                fly(v, paid + f)
        on_route[city] = False

    fly(1, 0)
    print(-1 if best == float("inf") else best)
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    INF = 10**9
    low = [INF] * (n + 1)
    low[1] = 0
    for _ in range(n):
        for i in range(m):
            a, b, f = data[2 + 3 * i:5 + 3 * i]
            low[b] = min(low[b], low[a] + f)
            low[a] = min(low[a], low[b] + f)
    print(low[n] if low[n] < INF else -1)
    """,
    wrong=[("always takes the cheapest next flight", """
    import sys
    d = list(map(int, sys.stdin.read().split()))
    n, m = d[:2]
    near = [[] for _ in range(n + 1)]
    for i in range(m):
        a, b, f = d[2 + 3 * i:5 + 3 * i]
        near[a].append((f, b))
        near[b].append((f, a))
    at, paid, seen = 1, 0, {1}
    while at != n:
        options = [(f, v) for f, v in near[at] if v not in seen]
        if not options:
            paid = -1
            break
        f, at = min(options)
        paid += f
        seen.add(at)
    print(paid)
    """), ("best fare among routes with the fewest flights", """
    import sys
    d = list(map(int, sys.stdin.read().split()))
    n, m = d[:2]
    e = [d[2 + 3 * i:5 + 3 * i] for i in range(m)]
    level, seen = {1: 0}, {1}
    while level and n not in level:
        nxt = {}
        for a, b, f in e:
            for x, y in ((a, b), (b, a)):
                if x in level and y not in seen:
                    nxt[y] = min(nxt.get(y, 10**9), level[x] + f)
        seen |= set(nxt)
        level = nxt
    print(level.get(n, -1))
    """)],
    hints=[
        "What does the queue in the flawed program compare: numbers of flights or fares?",
        "Three cities are enough: one direct, expensive flight, and one route with a change that is cheaper in total.",
        "The first time a city is reached, the number of flights is minimal. Nothing guarantees that its fare is.",
        "With at most 8 cities you can try every route that visits no city twice. A list of flags remembers the cities on the current route.",
        "Go deeper from city to city, carry the fare paid so far, keep the best total at city n, and release each city on the way back.",
        "`on_route[city] = True` before the loop over connections, `on_route[city] = False` after it. Stop early when `paid >= best`.",
    ],
    proof="""
    Fares are positive, so removing a round trip from a route makes it cheaper. A cheapest route therefore visits no city twice. The search tries all such routes. It gives up a partial route only when its fare is already at least the best complete one, and since fares are positive it could not become better. So the best total found is the lowest.

    The flawed program fixes the fare of a city when it is first reached. That route has the fewest flights, but a route with more flights may have a lower total.
    """,
    complexity="In the worst case about (n − 2)!·e routes, below 2,000 for n = 8. This does not scale. Larger networks need the method of lesson B06-L01.",
    failure="Repairing the queue version by taking the minimum among routes with equally few flights. The cheapest route may simply be longer.",
    transfer_q="Under which condition on the fares would the flawed program be right for every network?",
)
