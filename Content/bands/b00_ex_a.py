from authoring import exercise

exercise(
    id="B00-E01", slot="guided", title="Greet the visitor", family="b00-print-around-a-line", skill="print-lines", level=0, minutes=4,
    statement="""
    A small screen stands at a front door. It must show three lines:

    1. the word `Hello`
    2. the name of the visitor
    3. the words `Come in`

    The line that shows the name is already in the editor: `print(input())`. Leave it as it is. The part `input()` fetches the name, and lesson 3 explains it. Your job is to add **two lines** of your own, one above it and one below it.
    """,
    input="One line with the visitor's name. The given line takes care of it.",
    output="Three lines: `Hello`, the name, `Come in`. Capital letters matter.",
    constraints="The name has 1 to 30 letters and may contain spaces.",
    samples=["Mira\n", "Uncle Tom\n"], tests=["A\n", "Hello\n", "Come in\n", "Jo\n", "Anna Maria\n"],
    gen=lambda rng, i: "".join(rng.choice("abdeiklmnorstu") for _ in range(rng.randint(2, 9))).capitalize() + "\n", n=8,
    starter="""
    print(input())
    """,
    solution="""
    print("Hello")
    print(input())
    print("Come in")
    """,
    oracle="""
    import sys
    name = sys.stdin.readline().rstrip("\\n")
    sys.stdout.write("\\n".join(["Hello", name, "Come in"]) + "\\n")
    """,
    wrong=[("both new lines stand below the name", """
    print(input())
    print("Hello")
    print("Come in")
    """), ("shows the word name instead of the visitor's name", """
    print("Hello")
    print("name")
    print("Come in")
    """)],
    hints=[
        "Count the lines you want on the screen: three. One of them is already done. Which two are missing?",
        "For Mira the screen must show `Hello`, then `Mira`, then `Come in`. Say out loud which of these comes before the name.",
        "Lines run from top to bottom. What stands above the given line is shown above the name.",
        "You need nothing but `print` with text in quotes, twice.",
        "First show Hello. Then comes the given line. Then show Come in.",
        "Your first line is `print(\"Hello\")`. The last line looks the same, with other words between the quotes.",
    ],
    proof="The program runs its three lines in order, and each print makes exactly one line of output. So Hello comes first, the name second and Come in third, whatever the name is.",
    complexity="Three instructions, however many visitors have come before. Showing the name takes time in proportion to its length.",
    failure="Writing both new lines below the given one. Then the name appears first, because the order on the screen is the order in the program.",
    transfer_q="The owner wants an empty line between the name and Come in. What do you add, and where?",
)

exercise(
    id="B00-E02", slot="guided", title="Side by side, then together", family="b00-join-and-add", skill="text-vs-number", level=0, minutes=6,
    statement="""
    Two number plates hang next to each other. Show two things: what you read when you look at them side by side, and what you get when you add them.

    For the plates `2` and `3` that is `23` and then `5`.

    The first four lines are given. They fetch both plates and store each one twice: once as text (`a_text`, `b_text`) and once as a number (`a_number`, `b_number`). Add two lines that use these names. Write names without quotes.
    """,
    input="Two lines. Each holds one whole number, possibly with zeros in front.",
    output="First line: both plates read side by side, with every zero kept. Second line: their sum.",
    constraints="Each plate has 1 to 6 digits.",
    samples=["2\n3\n", "07\n5\n"], tests=["0\n0\n", "000\n1\n", "999999\n1\n", "10\n01\n", "5\n5\n"],
    gen=lambda rng, i: "\n".join("".join(rng.choice("00123456789") for _ in range(rng.randint(1, 4))) for _ in range(2)) + "\n", n=9,
    starter="""
    a_text = input()
    b_text = input()
    a_number = int(a_text)
    b_number = int(b_text)
    """,
    solution="""
    a_text = input()
    b_text = input()
    a_number = int(a_text)
    b_number = int(b_text)
    print(a_text + b_text)
    print(a_number + b_number)
    """,
    oracle="""
    import sys
    a, b = sys.stdin.read().split()
    value = lambda s: sum((ord(ch) - 48) * 10 ** i for i, ch in enumerate(reversed(s)))
    print("".join([a, b]))
    print(value(a) + value(b))
    """,
    wrong=[("adds twice", """
    a_number = int(input())
    b_number = int(input())
    print(a_number + b_number)
    print(a_number + b_number)
    """), ("joins the numbers and loses the zeros in front", """
    a_number = int(input())
    b_number = int(input())
    print(str(a_number) + str(b_number))
    print(a_number + b_number)
    """)],
    hints=[
        "You need two results from the same two plates. One is a reading, the other is a calculation.",
        "Take the plates `07` and `5`. Side by side they read `075`. Together they make 12.",
        "With two texts, `+` joins. With two numbers, `+` adds. The sign is the same, the values decide.",
        "Everything you need is already stored under four names. Two of them hold text, two hold numbers.",
        "Show the text of a joined with the text of b. Then show the number a plus the number b.",
        "The first new line begins with `print(a_text +`. The second one uses the two other names.",
    ],
    proof="Joining the two original texts keeps every character in order, including zeros in front. The two converted values are numbers, so + gives their arithmetic sum. Each print shows one of the two results in the required order.",
    complexity="A constant number of steps for plates of at most six digits.",
    failure="Turning the numbers back into text before joining. The plate 07 became the number 7, and the zero cannot come back.",
    transfer_q="Someone wants the plates in the other order: b first, then a. Which of your two output lines changes, and which one cannot change?",
)

exercise(
    id="B00-E03", slot="guided", title="Two rooms, one booking", family="b00-sum-two-lines", skill="read-convert", level=0, minutes=8,
    statement="""
    A party changes size at the last moment. The first line says how many guests were booked. The second line says how many are added. If people cancel, the second number is negative.

    Read both whole numbers and print how many guests come now.
    """,
    input="Two lines with one whole number each: `booked`, then `change`.",
    output="One whole number, the new number of guests.",
    constraints="0 ≤ booked ≤ 1,000,000,000 and −booked ≤ change ≤ 1,000,000,000. The result is never negative.",
    samples=["3\n4\n", "10\n-2\n"], tests=["0\n0\n", "5\n-5\n", "1000000000\n1000000000\n", "1\n9\n", "99\n1\n"],
    gen=lambda rng, i: (lambda b: f"{b}\n{rng.randint(-b, 40)}\n")(rng.randint(0, 40)), n=9,
    solution="""
    booked = int(input())
    change = int(input())
    print(booked + change)
    """,
    oracle="""
    import sys
    from fractions import Fraction
    lines = sys.stdin.read().split("\\n")
    average = Fraction(lines[0]) / 2 + Fraction(lines[1]) / 2
    print(average * 2)
    """,
    wrong=[("joins the two texts", """
    booked = input()
    change = input()
    print(booked + change)
    """), ("reads only one line and uses it twice", """
    booked = int(input())
    print(booked + booked)
    """)],
    hints=[
        "Two numbers go in, one number comes out. What should the answer be for 10 booked and a change of −2?",
        "For the lines 3 and 4 the answer is 7. If your program shows 34, it joined two texts.",
        "`input()` always gives text, and each call takes the next line.",
        "Two names are enough, one for each number. Convert each line with `int` before you add.",
        "Read and convert the first line. Read and convert the second line. Print the sum.",
        "The first line can be `booked = int(input())`. The second one has the same shape and another name.",
    ],
    proof="The first call of input takes the first line and the second call takes the second line. Converting with int gives the two whole numbers, including a minus sign, so + adds them and the printed value is the new number of guests.",
    complexity="A constant number of steps and two stored numbers.",
    failure="Forgetting `int`. No error appears: the program quietly joins 3 and 4 to 34.",
    transfer_q="A third line now says how many of the guests are children, and you must print the number of adults. Which value do you have to keep for the second calculation?",
    cpp=r"""
    #include <iostream>
    int main() {
        long long booked = 0, change = 0;
        if (!(std::cin >> booked >> change)) return 1;
        std::cout << booked + change << '\n';
    }
    """,
    rust=r"""
    use std::io;

    fn read_number() -> i64 {
        let mut line = String::new();
        io::stdin().read_line(&mut line).expect("a line of input");
        line.trim().parse().expect("a whole number")
    }

    fn main() {
        let booked = read_number();
        let change = read_number();
        println!("{}", booked + change);
    }
    """,
)

exercise(
    id="B00-E04", slot="guided", title="Wrong coats, wrong hooks", family="b00-swap-two", skill="assign-swap", level=0, minutes=8,
    statement="""
    Two coats hang on the wrong hooks. The name `left` holds the coat on the left hook, and `right` holds the coat on the right hook. Exchange them, so that each name holds the other coat.

    Reading and printing are given in the editor. Write your lines between them. Do not change the two print lines at the end: they show whether the names really hold the exchanged values.
    """,
    input="Two lines: the coat on the left hook, then the coat on the right hook.",
    output="Two lines: `left: ` with the new left coat, then `right: ` with the new right coat.",
    constraints="Each coat is described by 1 to 20 letters or spaces.",
    samples=["red coat\nblue coat\n"], tests=["a\nb\n", "same\nsame\n", "green\nold green\n", "x\nleft\n", "right\nleft\n", "wool\nrain\n"],
    gen=lambda rng, i: "\n".join(rng.choice(["red", "blue", "grey", "wool", "long", "thin"]) + rng.choice(["", " coat", " cape"]) for _ in range(2)) + "\n", n=8,
    starter="""
    left = input()
    right = input()



    print("left: " + left)
    print("right: " + right)
    """,
    solution="""
    left = input()
    right = input()
    spare = left
    left = right
    right = spare
    print("left: " + left)
    print("right: " + right)
    """,
    oracle="""
    import sys
    coats = sys.stdin.read().splitlines()[:2]
    for side, coat in zip(("left", "right"), reversed(coats)):
        print(f"{side}: {coat}")
    """,
    wrong=[("overwrites the left coat before saving it", """
    left = input()
    right = input()
    left = right
    right = left
    print("left: " + left)
    print("right: " + right)
    """), ("saves the value too late", """
    left = input()
    right = input()
    left = right
    spare = left
    right = spare
    print("left: " + left)
    print("right: " + right)
    """)],
    hints=[
        "At the end `left` must hold what `right` held at the start, and the other way round. Which value is in danger first?",
        "Use red and blue. Make a table with the columns left, right and spare, and fill in one row per line of your program.",
        "Both starting values must be stored somewhere at every moment. If one is stored nowhere, it is gone.",
        "One extra name is enough. It plays the part of the table on which you put the tea.",
        "Save the left coat. Give left the right coat. Give right the saved coat.",
        "Your first new line is `spare = left`. Two more assignments follow, and the last one uses `spare`.",
    ],
    proof="After the first assignment the old left value is stored in spare. The second overwrites left with the old right value. The third gives right the saved old left value. So each name holds what the other one held at the start.",
    complexity="Three assignments and one extra name, independent of the values.",
    failure="Writing `left = right` first. From then on the old left coat is stored nowhere.",
    transfer_q="Your program must work in a language where you may not create a third name, but both values are whole numbers. Could adding and subtracting help?",
)

exercise(
    id="B00-E05", slot="guided", title="The water mark", family="b00-below-at-above", skill="branch-boundary", level=0, minutes=8,
    statement="""
    A river gauge has a painted mark. A sensor reports the water level. Say whether the water is below the mark, exactly at the mark, or above it.

    Levels can be negative, because the scale has its zero at normal water.
    """,
    input="Two lines with one whole number each: the water level, then the mark.",
    output="One word: `below`, `at` or `above`.",
    constraints="Both numbers are between −10,000 and 10,000.",
    samples=["7\n10\n", "10\n10\n"], tests=["11\n10\n", "9\n10\n", "0\n0\n", "-5\n-4\n", "-3\n-4\n", "100\n99\n", "9\n100\n"],
    gen=lambda rng, i: (lambda m: f"{m + rng.choice([-1, 0, 1, 0, -7, 12])}\n{m}\n")(rng.randint(-20, 20)), n=10,
    solution="""
    level = int(input())
    mark = int(input())
    if level < mark:
        print("below")
    elif level == mark:
        print("at")
    else:
        print("above")
    """,
    oracle="""
    level = int(input())
    mark = int(input())
    d = level - mark
    sign = 0 if d == 0 else d // abs(d)
    print({-1: "below", 0: "at", 1: "above"}[sign])
    """,
    wrong=[("treats the mark itself as below", """
    level = int(input())
    mark = int(input())
    if level <= mark:
        print("below")
    elif level == mark:
        print("at")
    else:
        print("above")
    """), ("compares the lines as text", """
    level = input()
    mark = input()
    if level < mark:
        print("below")
    elif level == mark:
        print("at")
    else:
        print("above")
    """)],
    hints=[
        "There are three possible answers. For each one, say in words how the level compares with the mark.",
        "Test a mark of 10 with the levels 9, 10 and 11. These three need three different answers.",
        "Exactly one of these is true: level < mark, level == mark, level > mark.",
        "Two numbers and one decision with three paths. Convert both lines with `int`, otherwise you compare texts.",
        "If the level is less than the mark, show below. Otherwise, if they are equal, show at. In every other case show above.",
        "Begin with `if level < mark:` and use `elif level == mark:` for the middle path.",
    ],
    proof="Two whole numbers are either less, equal or greater, and exactly one of these holds. The first condition takes the smaller levels, the second the equal one, and only greater levels are left for else. So each input gets the one correct word.",
    complexity="At most two comparisons and two stored numbers.",
    failure="Using `<=` in the first condition. It swallows the equal case, and the word `at` can never appear.",
    transfer_q="The sensor is only accurate to 2 units, so everything from mark − 2 to mark + 2 should count as `at`. Which conditions change?",
)

exercise(
    id="B00-E06", slot="guided", title="Doors closing", family="b00-countdown", skill="loop-countdown", level=0, minutes=8,
    statement="""
    A lift shows the seconds left until its doors close. It starts at a given number and shows every whole number down to and including 0. After that it shows the word `closed`.

    Write the program for the display.
    """,
    input="One whole number `n`, the start of the countdown.",
    output="The numbers `n`, `n − 1`, … , `0`, one per line. Then a line with `closed`.",
    constraints="0 ≤ n ≤ 200",
    samples=["3\n", "0\n"], tests=["1\n", "2\n", "5\n", "10\n", "200\n"],
    gen=lambda rng, i: f"{rng.randint(4, 60)}\n", n=8,
    solution="""
    n = int(input())
    while n >= 0:
        print(n)
        n = n - 1
    print("closed")
    """,
    oracle="""
    n = int(input())
    upwards = [str(k) for k in range(n + 1)]
    print("\\n".join(upwards[::-1] + ["closed"]))
    """,
    wrong=[("stops before showing 0", """
    n = int(input())
    while n > 0:
        print(n)
        n = n - 1
    print("closed")
    """), ("subtracts before showing", """
    n = int(input())
    while n > 0:
        n = n - 1
        print(n)
    print("closed")
    """), ("shows closed on every turn", """
    n = int(input())
    while n >= 0:
        print(n)
        n = n - 1
        print("closed")
    """)],
    hints=[
        "Write down the exact output for 3. How many lines is that, with the word at the end?",
        "What should the display show when the start is 0? There are two lines.",
        "Whenever the condition is checked, all larger numbers have been shown and the current one has not.",
        "One number is enough. It is both the countdown and the thing you check.",
        "While the number is 0 or more: show it, then make it one smaller. After the loop, show closed.",
        "The first line of the loop is `while n >= 0:`. The word closed is not indented.",
    ],
    proof="At each check the numbers from the start down to n + 1 have been shown. A turn shows n and moves on, which keeps that true. The loop ends when n is −1, so all numbers down to 0 have been shown, and closed follows once.",
    complexity="n + 1 turns and one stored number.",
    failure="Using `n > 0`. The loop then ends as soon as n is 0, before that 0 has been shown.",
    transfer_q="The display should skip the odd numbers and still end with 0. For which start values does subtracting 2 each time go wrong?",
)

exercise(
    id="B00-E07", slot="guided", title="Good days and lost points", family="b00-count-and-sum", skill="counter-accumulator", level=0, minutes=10,
    statement="""
    A player writes down one number for each game: the points won or lost. Winning gives a positive number, losing a negative one, and a draw gives 0.

    Report two separate facts: **how many** games were won, and the **sum** of all the lost points. The sum is 0 or negative. A draw plays no part in either of them.
    """,
    input="First line `n`, the number of games. Then `n` lines with one whole number each.",
    output="Two lines: the number of positive values, then the sum of the negative values.",
    constraints="0 ≤ n ≤ 1000. Each value is between −1,000,000,000 and 1,000,000,000.",
    samples=["5\n4\n-3\n0\n10\n-2\n", "0\n"],
    tests=["1\n0\n", "1\n7\n", "1\n-7\n", "3\n-1\n-1\n-1\n", "3\n1000000000\n1000000000\n5\n", "4\n-1000000000\n-1000000000\n-1000000000\n0\n"],
    gen=lambda rng, i: (lambda n: f"{n}\n" + "".join(f"{rng.randint(-4, 4)}\n" for _ in range(n)))(rng.randint(1, 9)), n=9,
    solution="""
    n = int(input())
    wins = 0
    lost = 0
    for turn in range(n):
        points = int(input())
        if points > 0:
            wins = wins + 1
        elif points < 0:
            lost = lost + points
    print(wins)
    print(lost)
    """,
    oracle="""
    import sys
    values = sorted(map(int, sys.stdin.read().split()[1:]))
    low = 0
    while low < len(values) and values[low] < 0:
        low += 1
    high = low
    while high < len(values) and values[high] == 0:
        high += 1
    print(len(values) - high)
    print(sum(values[:low]))
    """,
    wrong=[("counts a draw as a win", """
    n = int(input())
    wins = 0
    lost = 0
    for turn in range(n):
        points = int(input())
        if points >= 0:
            wins = wins + 1
        else:
            lost = lost + points
    print(wins)
    print(lost)
    """), ("adds up the points won instead of counting the games", """
    n = int(input())
    wins = 0
    lost = 0
    for turn in range(n):
        points = int(input())
        if points > 0:
            wins = wins + points
        elif points < 0:
            lost = lost + points
    print(wins)
    print(lost)
    """), ("counts the lost games instead of adding their points", """
    n = int(input())
    wins = 0
    lost = 0
    for turn in range(n):
        points = int(input())
        if points > 0:
            wins = wins + 1
        elif points < 0:
            lost = lost - 1
    print(wins)
    print(lost)
    """)],
    hints=[
        "There are two answers with two different rules. Which one asks *how many*, and which one asks *how much*?",
        "Take the values 4, −3, 0. One game was won, and the lost points are −3. The 0 changes nothing.",
        "After every turn, one number must be right for the wins so far, and the other for the lost points so far.",
        "Two numbers are enough, both starting at 0. You do not need to keep the values.",
        "Repeat n times: read a value. If it is positive, add 1 to the wins. If it is negative, add the value to the lost points.",
        "Inside the loop: `if points > 0:` and then `elif points < 0:`. A draw reaches neither path.",
    ],
    proof="Before the loop nothing has been read, and 0 is right for both answers. A positive value raises only the count by 1, a negative value is added only to the sum, and 0 changes neither. So after n turns both numbers describe all n games.",
    complexity="O(n) time for n games and O(1) stored numbers. The sum can reach −10^12, which needs a 64-bit integer in C++ and Rust.",
    failure="Letting the case 0 fall into one of the two groups by using `>=` or a plain `else`.",
    transfer_q="The player also wants the average loss per lost game. Which third number do you need, and what do you do when no game was lost?",
    cpp=r"""
    #include <iostream>
    int main() {
        int n = 0;
        if (!(std::cin >> n)) return 1;
        int wins = 0;
        long long lost = 0;
        for (int turn = 0; turn < n; ++turn) {
            long long points = 0;
            std::cin >> points;
            if (points > 0) {
                ++wins;
            } else if (points < 0) {
                lost += points;
            }
        }
        std::cout << wins << '\n' << lost << '\n';
    }
    """,
    rust=r"""
    use std::io::{self, Read};

    fn main() {
        let mut text = String::new();
        io::stdin().read_to_string(&mut text).expect("input");
        let mut numbers = text.split_whitespace().map(|w| w.parse::<i64>().expect("a whole number"));
        let n = numbers.next().expect("the number of games");
        let mut wins = 0;
        let mut lost: i64 = 0;
        for _ in 0..n {
            let points = numbers.next().expect("a value for each game");
            if points > 0 {
                wins += 1;
            } else if points < 0 {
                lost += points;
            }
        }
        println!("{wins}\n{lost}");
    }
    """,
)

exercise(
    id="B00-E08", slot="guided", title="Who came last?", family="b00-last-or-message", skill="sequence-positions", level=0, minutes=8,
    statement="""
    A race computer writes the runners' names on one line, in the order in which they finished. Show the name of the runner who finished last.

    Sometimes nobody finishes. Then the line is empty, and the program must say `nobody finished` instead of crashing.
    """,
    input="One line with names separated by spaces. The line may be empty.",
    output="The last name, or `nobody finished` if there is no name.",
    constraints="0 to 200 names, each with 1 to 15 letters.",
    samples=["Ada Bo Cy\n", "\n"], tests=["Ada\n", "Bo Ada\n", "Cy Cy Cy\n", "Ada Bo Cy Di Ed Flo\n"],
    gen=lambda rng, i: " ".join(rng.choice(["Ada", "Bo", "Cy", "Di", "Ed", "Flo", "Gus"]) for _ in range(rng.randint(1, 8))) + "\n", n=9,
    solution="""
    names = input().split()
    size = len(names)
    if size == 0:
        print("nobody finished")
    else:
        print(names[size - 1])
    """,
    oracle="""
    import sys
    answer = "nobody finished"
    for name in sys.stdin.read().split():
        answer = name
    print(answer)
    """,
    wrong=[("forgets the empty line", """
    names = input().split()
    print(names[len(names) - 1])
    """), ("uses the size as a position", """
    names = input().split()
    size = len(names)
    if size == 0:
        print("nobody finished")
    else:
        print(names[size])
    """), ("always takes position 2", """
    names = input().split()
    if len(names) == 0:
        print("nobody finished")
    else:
        print(names[2])
    """)],
    hints=[
        "There are two situations: at least one name, or none. What must appear in each of them?",
        "With the three names Ada, Bo and Cy the positions are 0, 1 and 2. Which position is the last? And with only one name?",
        "In a list with `size` items, the last position is `size - 1`. That works only if size is at least 1.",
        "Split the line into a list. Its length answers both questions: is there a name, and where is the last one?",
        "Read and split the line. If the length is 0, show the message. Otherwise show the item at position length minus 1.",
        "Start with `names = input().split()` and `size = len(names)`. Then ask `if size == 0:`.",
    ],
    proof="If the list is empty, the first path shows the message and no position is used. Otherwise the positions run from 0 to size − 1, so size − 1 exists and belongs to the last name on the line.",
    complexity="O(L) time to split a line of L characters. Reaching the last name is one step.",
    failure="Checking only lines with names. The empty line is a legal input, and `names[-1]` crashes there just like `names[size - 1]`.",
    transfer_q="Now show the name of the runner who finished second to last. How many different situations must your program handle?",
)

exercise(
    id="B00-E25", slot="guided", title="Two walks along the river", family="b00-function-two-calls", skill="return-vs-print", level=0, minutes=10,
    statement="""
    Stones along a river path carry the distance from the spring in metres. A walker goes from one stone to another, upstream or downstream, so the first number may be larger or smaller than the second. The length of a walk is never negative.

    Write a function `gap(a, b)` that **returns** the distance between two stones. Call it for the morning walk and again for the evening walk. Then print the two lengths and their sum.
    """,
    input="Four lines with one whole number each: start and end of the morning walk, then start and end of the evening walk.",
    output="Three lines: the length of the morning walk, the length of the evening walk, and both together.",
    constraints="Each number is between 0 and 1,000,000.",
    samples=["10\n25\n40\n5\n"], tests=["0\n0\n0\n0\n", "5\n5\n1\n9\n", "9\n1\n1\n9\n", "1000000\n0\n0\n1000000\n", "3\n4\n4\n3\n", "7\n2\n6\n6\n"],
    gen=lambda rng, i: "".join(f"{rng.randint(0, 30)}\n" for _ in range(4)), n=9,
    solution="""
    def gap(a, b):
        if a > b:
            return a - b
        return b - a

    a = int(input())
    b = int(input())
    c = int(input())
    d = int(input())
    morning = gap(a, b)
    evening = gap(c, d)
    print(morning)
    print(evening)
    print(morning + evening)
    """,
    oracle="""
    import sys
    a, b, c, d = map(int, sys.stdin.read().split())
    first = max(a, b) - min(a, b)
    second = max(c, d) - min(c, d)
    print(first, second, max(a, b) + max(c, d) - min(a, b) - min(c, d), sep="\\n")
    """,
    wrong=[("forgets that the start can be larger", """
    def gap(a, b):
        return b - a

    a = int(input())
    b = int(input())
    c = int(input())
    d = int(input())
    print(gap(a, b))
    print(gap(c, d))
    print(gap(a, b) + gap(c, d))
    """), ("prints inside the function and returns nothing", """
    def gap(a, b):
        if a > b:
            print(a - b)
        else:
            print(b - a)

    a = int(input())
    b = int(input())
    c = int(input())
    d = int(input())
    morning = gap(a, b)
    evening = gap(c, d)
    print(morning + evening)
    """), ("calls the function twice with the same stones", """
    def gap(a, b):
        if a > b:
            return a - b
        return b - a

    a = int(input())
    b = int(input())
    c = int(input())
    d = int(input())
    print(gap(a, b))
    print(gap(a, b))
    print(gap(a, b) + gap(a, b))
    """)],
    hints=[
        "One question is asked twice, with different numbers: how far apart are these two stones?",
        "From 10 to 25 is 15 metres. From 40 to 5 is 35 metres, not −35. What did you do differently in your head?",
        "The distance is the larger number minus the smaller one. It is the same in both directions.",
        "A function with two parameters and a decision inside. The two results are stored under two names.",
        "In gap: if a is larger, return a minus b, otherwise return b minus a. Outside: read four numbers, call gap twice, print three lines.",
        "The function begins with `def gap(a, b):`. The first call looks like `morning = gap(a, b)`.",
    ],
    proof="If a is larger, a − b is positive and is the distance. Otherwise b − a is zero or positive and is the distance. So every call returns the right length, and the sum of the two returned values is the total length.",
    complexity="Two calls with one comparison and one subtraction each, so O(1) time and space.",
    failure="Printing inside the function. Both lengths appear, but they were never handed back, so they cannot be added.",
    transfer_q="A third walk is added at noon. Which lines must change, and which part of the program stays as it is?",
)

exercise(
    id="B00-E26", slot="guided", title="The missing fence post", family="b00-fence-posts", skill="first-wrong-state", level=0, minutes=12,
    statement="""
    A fence has `n` sections, and each section is `d` metres long. A post stands at both ends of every section, and neighbouring sections share a post. The program in the editor should print the position of every post in metres, starting at 0.

    The workers say the program always forgets something. Work out the full output for a tiny fence by hand, compare it with what the program shows, and find the first line that differs. Then repair the program with as small a change as possible.
    """,
    input="Two lines with one whole number each: `n`, then `d`.",
    output="The positions of all posts from left to right, one per line.",
    constraints="0 ≤ n ≤ 100 and 1 ≤ d ≤ 1000. With n = 0 a single post stands at 0.",
    samples=["3\n5\n"], tests=["0\n4\n", "1\n1\n", "1\n10\n", "2\n7\n", "100\n1000\n"],
    gen=lambda rng, i: f"{rng.randint(1, 12)}\n{rng.randint(1, 9)}\n", n=9,
    starter="""
    n = int(input())
    d = int(input())
    position = 0
    for post in range(n):
        print(position)
        position = position + d
    """,
    solution="""
    n = int(input())
    d = int(input())
    position = 0
    for post in range(n + 1):
        print(position)
        position = position + d
    """,
    oracle="""
    n = int(input())
    d = int(input())
    end = n * d
    print("\\n".join(str(x) for x in range(end + 1) if x % d == 0))
    """,
    wrong=[("the program as given, one post short", """
    n = int(input())
    d = int(input())
    position = 0
    for post in range(n):
        print(position)
        position = position + d
    """), ("moves before printing and loses the first post", """
    n = int(input())
    d = int(input())
    position = 0
    for post in range(n):
        position = position + d
        print(position)
    """), ("prints one post too many", """
    n = int(input())
    d = int(input())
    position = 0
    for post in range(n + 2):
        print(position)
        position = position + d
    """)],
    hints=[
        "How many posts does a fence with 1 section have? Draw it.",
        "For n = 1 and d = 10 the posts stand at 0 and 10. What does the program show?",
        "At the start of each turn, `position` is where the next post belongs. Is that right on every turn? Then the values are fine and the number of turns is the suspect.",
        "Nothing new has to be stored. Compare the number of posts with the number of times the loop runs.",
        "Keep the start at 0 and keep the order inside the loop. Change only how often the loop runs.",
        "Look at `range(n)`. It gives n turns. For n sections you need one more.",
    ],
    proof="The loop prints 0, d, 2d and so on, one value per turn. The last post stands at n·d, which is the value of turn number n + 1. So n + 1 turns print every post and nothing beyond the end of the fence, also for n = 0.",
    complexity="O(n) time for n sections and three stored numbers.",
    failure="Swapping the two lines inside the loop. The last post then appears, but the first one at 0 is lost, so the bug has only moved.",
    transfer_q="The fence now closes into a circle, so the last post is the first one again. How many posts are there for n sections?",
)
