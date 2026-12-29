from authoring import lesson, exercise

lesson(
    id="B01-L08", title="Find the first total that reaches a goal", skill="accumulate-until", minutes=14,
    objective="Given a goal, write a loop that stops at the earliest day whose running total reaches or passes it, and explain why it cannot stop earlier.",
    retrieve=("A loop runs while `total < goal`. What is true about `total` the moment the loop ends?",
              "The condition is false, so `total >= goal`. That is the only thing the loop itself promises."),
    first="""
    Imagine a jar. On day 1 you drop in one marble, on day 2 two marbles, on day 3 three. Today's **handful** is the day number. The **jar** is everything so far.

    With a goal of 8 the jar goes 1, 3, 6, 10. It never holds exactly 8. Day 3 leaves it at 6, which is still short. Day 4 adds 4 and jumps over the goal. So the answer is day 4, the first day the jar holds *at least* 8.

    Two different numbers are changing here. Mixing up the handful and the jar is the most common mistake. The picture stops working in one place: a real jar has a size limit, while a number in a program keeps growing until its type runs out of room.
    """,
    build="""
    **Input:** one integer goal from 0 to 1,000,000. **Output:** the earliest day whose total reaches or passes the goal. Day 0 has total 0.

    | Day | Points added | Total | Still below 8? |
    |---|---|---|---|
    | 0 | 0 | 0 | yes |
    | 1 | 1 | 1 | yes |
    | 2 | 2 | 3 | yes |
    | 3 | 3 | 6 | yes |
    | 4 | 4 | 10 | no |

    **Invariant:** before each check, `total` equals 1 + 2 + … + `day`.

    1. Read the goal.
    2. Start day and total at zero.
    3. While the total is below the goal, move to the next day, then add that day's points.
    4. Print the day.

    The order inside step 3 matters. Moving to the next day first means the number we add is the new day's handful. Adding first would add yesterday's handful again and break the invariant on the very first turn.
    """,
    reason="""
    **Correct:** the loop ends only when `total >= goal`, so the printed day reaches the goal. The day before it did not, because the loop would have stopped there. That makes it the earliest. For goal 0 the loop never runs and the answer is 0.

    **Terminates:** each turn adds at least 1 to the total, and the goal is fixed.

    **Cost:** after d days the total is d(d+1)/2, so the loop runs about √(2·goal) times. That is O(√goal) steps and a constant number of variables. For goal 1,000,000 it is 1414 turns.

    **Alternatives:** the total only grows, so a much larger goal could use binary search on the day. That adds risk for no visible gain at this size.

    **Languages:** Python integers grow as needed. In C++ and Rust the total can exceed the goal by up to one day's points, so pick a type with room for goal + day. `long long` and `i64` are comfortable here.
    """,
    code="""
    goal = int(input())
    day = 0
    total = 0
    while total < goal:
        day += 1
        total += day
    print(day)
    """,
    stdin="8\n",
    cpp="""
    #include <iostream>
    int main() {
        long long goal;
        if (!(std::cin >> goal)) return 1;
        long long day = 0, total = 0;
        while (total < goal) {
            ++day;
            total += day;
        }
        std::cout << day << '\\n';
    }
    """,
    rust="""
    fn main() {
        let mut line = String::new();
        std::io::stdin().read_line(&mut line).expect("input");
        let goal: i64 = line.trim().parse().expect("integer");
        let (mut day, mut total) = (0_i64, 0_i64);
        while total < goal {
            day += 1;
            total += day;
        }
        println!("{day}");
    }
    """,
    lines={
        2: "`day` counts turns. It starts at 0 because goal 0 needs no days. Start it at 1 and goal 0 prints the wrong answer.",
        4: "Keep going only while we are short. With `<=` the loop would take one extra day when the total lands exactly on the goal. Try goal 6.",
        5: "Move to the new day before adding. Swap this with the next line and the first turn adds 0 instead of 1.",
        6: "The jar grows by today's handful. This restores the invariant: total = 1 + 2 + … + day.",
        7: "Print the day, not the total. For goal 8 the total is 10, which answers a different question.",
    },
    predict=("If the goal is 8 and the total jumps from 6 to 10, is the answer 3, 4 or never?",
             "4. Day 3 leaves the total at 6, still short. Day 4 passes the goal, and passing counts."),
    blanks=[(4, "total < goal", "When should the loop keep going?"), (6, "day", "What is today's handful?")],
    mistake=("""
    goal = int(input())
    day = 0
    total = 0
    while total != goal and day < 100:
        day += 1
        total += day
    print(day)
    """, "For goal 8 it runs until the safety limit and prints 100, because the total jumps from 6 to 10 and never equals 8.",
             "Ask whether we are still short (`total < goal`), not whether we landed exactly on the goal."),
    checks=[
        ("The goal is 6. How many times does the loop body run?", ["2", "3", "4"], 1, "Totals go 1, 3, 6. After the third turn `6 < 6` is false."),
        ("Which statement holds every time the condition is checked?", ["total = day × day", "total = 1 + 2 + … + day", "total is less than goal"], 1,
         "The third option fails at the final check. The second is true before every check, including the last."),
    ],
    exit="B01-E01", transfer="B01-E19",
    card=("You need the *first* step where a growing total reaches a goal. What condition keeps the loop going, and why not `!=`?",
          "Continue while `total < goal`. The total can jump over the goal, so testing for equality may never succeed."),
    glossary={"accumulator": "a variable that collects a running result", "invariant": "a statement that is true every time the loop checks its condition"},
)

exercise(
    id="B01-E01", slot="guided", title="The marble jar", family="triangular-goal", skill="accumulate-until", level=800, minutes=10,
    statement="""
    A learner earns one point on day 1, two points on day 2, three on day 3 and so on. Day 0 starts with zero points.

    Given a goal, find the earliest day on which the running total reaches or passes it.
    """,
    input="One integer `goal`.", output="The earliest day, as one integer.", constraints="0 ≤ goal ≤ 1,000,000",
    samples=["8\n", "0\n"], tests=["1\n", "2\n", "3\n", "6\n", "7\n", "10\n", "11\n", "1000000\n"],
    gen=lambda rng, i: f"{rng.randint(0, 10 ** (i % 6 + 1))}\n", n=8,
    solution="""
    goal = int(input())
    day = 0
    total = 0
    while total < goal:
        day += 1
        total += day
    print(day)
    """,
    oracle="""
    from math import isqrt
    g = int(input())
    d = (isqrt(8 * g + 1) - 1) // 2
    print(d if d * (d + 1) // 2 >= g else d + 1)
    """,
    wrong=[("keeps going when the total equals the goal", """
    goal = int(input())
    day = total = 0
    while total <= goal:
        day += 1
        total += day
    print(day)
    """), ("prints the total instead of the day", """
    goal = int(input())
    day = total = 0
    while total < goal:
        day += 1
        total += day
    print(total)
    """)],
    hints=[
        "You are looking for a day number, not a total. What should happen if a day skips over the exact goal?",
        "Try goal 8 by hand. Totals after each day are 1, 3, 6, 10. Which day is the first with a total of at least 8?",
        "Before every check, the total should equal 1 + 2 + … + day. Write that down and keep it true.",
        "Two integers are enough: the current day and the running total. No list is needed.",
        "Start both at zero. While the total is below the goal: go to the next day, then add that day's points. Print the day.",
        "The loop header is `while total < goal:`. Its body has two lines, and the day changes first.",
    ],
    proof="The total always equals 1 + … + day. The loop stops at the first day whose total is not below the goal, and every earlier day was tested and found short, so the printed day is minimal. Goal 0 stops at once with day 0.",
    complexity="O(√goal) loop turns and O(1) variables, assuming the total fits one machine word.",
    failure="Testing for equality. The total jumps from 6 to 10, so a goal of 8 is never hit exactly.",
    transfer_q="The learner now starts with three points and earns only odd amounts: 1, 3, 5, … Which parts of the invariant change?",
    cpp="""
    #include <iostream>
    int main() {
        long long goal;
        if (!(std::cin >> goal)) return 1;
        long long day = 0, total = 0;
        while (total < goal) {
            ++day;
            total += day;
        }
        std::cout << day << '\\n';
    }
    """,
    rust="""
    fn main() {
        let mut line = String::new();
        std::io::stdin().read_line(&mut line).expect("input");
        let goal: i64 = line.trim().parse().expect("integer");
        let (mut day, mut total) = (0_i64, 0_i64);
        while total < goal {
            day += 1;
            total += day;
        }
        println!("{day}");
    }
    """,
)

exercise(
    id="B01-E09", slot="debug", title="The bus that leaves someone behind", family="ceil-division", skill="integer-division", level=800, minutes=10,
    statement="""
    A school books buses that hold `c` people each. The program below should print the smallest number of buses that seats all `n` people. Parents report that some trips are one bus short.

    Find the smallest input that shows the problem, then repair the program.
    """,
    input="Two integers `n` and `c` on one line.", output="The number of buses.", constraints="0 ≤ n ≤ 10^9, 1 ≤ c ≤ 10^9",
    samples=["10 4\n"], tests=["0 5\n", "1 5\n", "5 5\n", "6 5\n", "1000000000 1\n", "999999999 1000000000\n"],
    gen=lambda rng, i: f"{rng.randint(0, 60)} {rng.randint(1, 12)}\n", n=10,
    starter="""
    n, c = map(int, input().split())
    buses = n // c
    if n < c:
        buses = 1
    print(buses)
    """,
    solution="""
    n, c = map(int, input().split())
    print((n + c - 1) // c)
    """,
    oracle="""
    n, c = map(int, input().split())
    buses = n // c
    if buses * c < n:
        buses += 1
    print(buses)
    """,
    wrong=[("always adds one bus", """
    n, c = map(int, input().split())
    print(n // c + 1)
    """)],
    hints=[
        "What should the program print when nobody travels? What does it print now?",
        "Compare 5 people and 6 people with buses of 5. Only one of those answers should change.",
        "The number of buses times the capacity must be at least n, and one bus fewer must not be enough.",
        "Floor division forgets the leftover people. Decide when there are any.",
        "Divide, then add one bus only when the remainder is not zero.",
        "`n % c` tells you how many people are left over. The special case for `n < c` can go.",
    ],
    proof="Adding c − 1 before floor division rounds up: if n = q·c + r with 0 < r < c the result is q + 1, and if r = 0 it is q. So q buses are used exactly when they are enough.",
    complexity="O(1) time and space.",
    failure="Patching only the `n < c` case. It hides the bug for small trips and gives a bus to a trip with zero people.",
    transfer_q="A pack holds c items and you must fill only complete packs. Which rounding do you need now, and why?",
)

exercise(
    id="B01-E10", slot="contrast", title="Break the maximum finder", family="max-initial-value", skill="running-extreme", level=800, minutes=10,
    statement="""
    The flawed program below claims to print the largest of `n` numbers. It passes the tests its author wrote. Do not fix it yet. Supply one legal input where its answer is wrong, then write a correct version.
    """,
    input="First line `n`. Second line `n` integers.", output="The largest value.", constraints="1 ≤ n ≤ 1000, −10^9 ≤ value ≤ 10^9",
    samples=["3\n4 9 2\n"], tests=["1\n-5\n", "3\n-4 -9 -2\n", "2\n0 -1\n", "4\n7 7 7 7\n"],
    gen=lambda rng, i: (lambda n: f"{n}\n{' '.join(str(rng.randint(-20, 5 - i)) for _ in range(n))}\n")(rng.randint(1, 8)), n=10,
    flawed="""
    n = int(input())
    best = 0
    for x in map(int, input().split()):
        if x > best:
            best = x
    print(best)
    """,
    valid="""
    n = int(input())
    a = list(map(int, input().split()))
    ok = 1 <= n <= 1000 and len(a) == n and all(-10**9 <= x <= 10**9 for x in a)
    print("valid" if ok else "invalid: need n numbers within the limits")
    """,
    solution="""
    n = int(input())
    a = list(map(int, input().split()))
    best = a[0]
    for x in a[1:]:
        if x > best:
            best = x
    print(best)
    """,
    oracle="""
    n = int(input())
    print(sorted(map(int, input().split()))[-1])
    """,
    wrong=[("starts from zero", """
    n = int(input())
    best = 0
    for x in map(int, input().split()):
        best = max(best, x)
    print(best)
    """)],
    hints=[
        "Read the first assignment to `best`. Is that value always one of the numbers?",
        "Which inputs would never replace the starting value?",
        "`best` should always equal the largest number *seen so far*. Is that true before the loop?",
        "One variable is enough, but it must start as a real element.",
        "Take the first number as the best, then compare each later number.",
        "Replace the start value with `a[0]`. An input with only negative numbers shows the fault.",
    ],
    proof="Starting with the first element makes the claim “best is the largest seen so far” true before the loop. Each comparison keeps it true, so after the last element best is the maximum of the whole list.",
    complexity="O(n) time, O(1) extra space beyond the input.",
    failure="Starting at 0. It works until every value is negative, which the author never tested.",
    transfer_q="You want the smallest value instead. Would starting at a very large number be safe? What would you have to know?",
)
