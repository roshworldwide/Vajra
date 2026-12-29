from authoring import exercise

exercise(
    id="B00-E09", slot="debug", title="The scoreboard that thinks 9 beats 10", family="b00-larger-as-text", skill="read-convert", level=0, minutes=10,
    statement="""
    Two teams finish a game. The program in the editor reads both scores and should print the higher one. For 7 and 5 it is right, and for 12 and 15 it is right too. Yesterday a game ended 9 to 10, and the board showed 9.

    Find the smallest pair of scores for which the answer is wrong. Then repair the program.
    """,
    input="Two lines with one whole number each, the scores of team A and team B.",
    output="The higher score as a whole number.",
    constraints="0 ≤ score ≤ 1,000,000, written without zeros in front.",
    samples=["9\n10\n", "7\n5\n"], tests=["10\n2\n", "0\n0\n", "100\n99\n", "12\n15\n", "3\n20\n", "1000000\n999999\n"],
    gen=lambda rng, i: f"{rng.randint(0, 12)}\n{rng.randint(5, 120)}\n", n=9,
    starter="""
    a = input()
    b = input()
    if a > b:
        print(a)
    else:
        print(b)
    """,
    solution="""
    a = int(input())
    b = int(input())
    if a > b:
        print(a)
    else:
        print(b)
    """,
    oracle="""
    import sys
    scores = sys.stdin.read().split()
    scores.sort(key=lambda s: (len(s), s))
    print(scores[-1])
    """,
    wrong=[("converts only when printing", """
    a = input()
    b = input()
    if a > b:
        print(int(a))
    else:
        print(int(b))
    """), ("prints the lower score instead", """
    a = int(input())
    b = int(input())
    if a < b:
        print(a)
    else:
        print(b)
    """)],
    hints=[
        "The program should compare two amounts. What kind of values does it really compare?",
        "Try 2 and 10. Then try 2 and 3. Only one of the two answers is wrong.",
        "Texts are compared like words in a dictionary: the first characters decide, whatever comes later. That is why \"9\" comes after \"10\".",
        "The values must be numbers *before* they are compared. Which lines give you text?",
        "Convert both lines while reading them. The decision itself can stay as it is.",
        "Change the first line to `a = int(input())` and the second one in the same way.",
    ],
    proof="After the repair both names hold numbers, so a > b compares amounts. If a is larger, a is printed. Otherwise b is at least as large as a and is printed. In both cases the printed value is the higher score.",
    complexity="A constant number of steps and two stored numbers.",
    failure="Trying only scores with the same number of digits. For those, the dictionary order and the order of the amounts agree, so the bug stays hidden.",
    transfer_q="For file names such as photo2 and photo10, dictionary order puts photo10 first. What would you have to compare instead?",
)

exercise(
    id="B00-E10", slot="debug", title="The piggy bank that forgets", family="b00-reset-inside-loop", skill="counter-accumulator", level=0, minutes=10,
    statement="""
    A child puts coins into a piggy bank, one after another. The program in the editor should print how much is in the bank at the end. For a single coin it is always right. As soon as there are more coins, the answer is too small.

    Write down the values of `total` after each turn for a small input. Find the first turn where the value is not what you expect, and repair the program.
    """,
    input="First line `n`, the number of coins. Then `n` lines with the value of one coin each.",
    output="The sum of all coins.",
    constraints="1 ≤ n ≤ 1000 and 1 ≤ value ≤ 200.",
    samples=["3\n5\n10\n2\n"], tests=["1\n50\n", "2\n1\n1\n", "2\n200\n1\n", "4\n5\n5\n5\n5\n", "3\n1\n2\n100\n"],
    gen=lambda rng, i: (lambda n: f"{n}\n" + "".join(f"{rng.choice([1, 2, 5, 10, 20, 50, 100, 200])}\n" for _ in range(n)))(rng.randint(2, 9)), n=9,
    starter="""
    n = int(input())
    for turn in range(n):
        total = 0
        coin = int(input())
        total = total + coin
    print(total)
    """,
    solution="""
    n = int(input())
    total = 0
    for turn in range(n):
        coin = int(input())
        total = total + coin
    print(total)
    """,
    oracle="""
    import sys
    coins = list(map(int, sys.stdin.read().split()))[1:]
    print(sum(value * coins.count(value) for value in set(coins)))
    """,
    wrong=[("prints the number of coins", """
    n = int(input())
    total = 0
    for turn in range(n):
        coin = int(input())
        total = total + 1
    print(total)
    """), ("starts the bank with the number of coins", """
    n = int(input())
    total = n
    for turn in range(n):
        coin = int(input())
        total = total + coin
    print(total)
    """)],
    hints=[
        "What should be in the bank after the first coin, and after the second? Write both down before you look at the program.",
        "Use two coins, 5 and 10. The bank should hold 5 and then 15. What does `total` hold after the second turn?",
        "After every turn, `total` must be the sum of all coins so far. Which line destroys what was collected before?",
        "All the parts you need are there. One of them stands in the wrong place.",
        "Set the total to 0 once, before the loop. Inside the loop, only read a coin and add it.",
        "One of the three indented lines must run only once. It belongs above `for turn in range(n):`, without indentation.",
    ],
    proof="With the total set to 0 before the loop, it is the correct sum of no coins. Each turn adds one new coin and keeps everything collected before. So after n turns the total is the sum of all n coins.",
    complexity="O(n) time for n coins and a constant number of stored values.",
    failure="Noticing that one coin works and concluding that the loop is fine. With one coin, resetting the total does no harm.",
    transfer_q="Suppose the bank is emptied each time the total reaches exactly 100. In that program a reset inside the loop is right. Where does it belong?",
)

exercise(
    id="B00-E11", slot="contrast", title="The member who pays too much", family="b00-check-order", skill="branch-boundary", level=0, minutes=10,
    statement="""
    A shop has three delivery rules. Orders of 50 or more are delivered free of charge. For smaller orders, members pay 2 and everyone else pays 5. So a member with a large order pays nothing.

    The flawed program passed all the tests its author tried. Do not repair it yet. First give one legal input for which its answer is wrong. Then write a correct program.
    """,
    input="First line: the value of the order, a whole number. Second line: `yes` if the customer is a member, otherwise `no`.",
    output="The delivery fee: 0, 2 or 5.",
    constraints="0 ≤ order ≤ 1000",
    samples=["30\nyes\n", "80\nno\n"], tests=["50\nyes\n", "49\nyes\n", "50\nno\n", "49\nno\n", "0\nyes\n", "0\nno\n", "1000\nyes\n"],
    gen=lambda rng, i: f"{rng.choice([10, 48, 49, 50, 51, 70, 200])}\n{rng.choice(['yes', 'no'])}\n", n=10,
    flawed="""
    order = int(input())
    member = input()
    if member == "yes":
        print(2)
    elif order >= 50:
        print(0)
    else:
        print(5)
    """,
    valid="""
    try:
        order = int(input())
        member = input().strip()
        ok = 0 <= order <= 1000 and member in ("yes", "no")
    except (ValueError, EOFError):
        ok = False
    print("valid" if ok else "invalid: give an order from 0 to 1000, then yes or no")
    """,
    solution="""
    order = int(input())
    member = input()
    if order >= 50:
        print(0)
    elif member == "yes":
        print(2)
    else:
        print(5)
    """,
    oracle="""
    order = int(input())
    member = input()
    fees = [5]
    if member == "yes":
        fees.append(2)
    if order >= 50:
        fees.append(0)
    print(min(fees))
    """,
    wrong=[("asks about membership first", """
    order = int(input())
    member = input()
    if member == "yes":
        print(2)
    elif order >= 50:
        print(0)
    else:
        print(5)
    """), ("does not count 50 as a large order", """
    order = int(input())
    member = input()
    if order > 50:
        print(0)
    elif member == "yes":
        print(2)
    else:
        print(5)
    """)],
    hints=[
        "There are four kinds of customer: member or not, large order or small. For which of them do two rules apply at once?",
        "Go through the flawed program with a member who orders for 80. Which line is reached, and which line is never asked?",
        "Only the first true condition counts. So the rule that beats the others must be asked first.",
        "No new values are needed. The two answers in the input are enough, only the order of the questions matters.",
        "Is the order 50 or more? Then the fee is 0. Otherwise, is the customer a member? Then it is 2. Otherwise it is 5.",
        "Your decision starts with `if order >= 50:`. The question about membership moves to `elif`.",
    ],
    proof="A large order costs nothing for everyone, and that rule is asked first, so it always wins. If it does not apply, the order is below 50, and membership alone decides between 2 and 5. All four kinds of customer get the fee stated in the rules.",
    complexity="At most two conditions, so O(1) time and space.",
    failure="Testing a member with a small order and a stranger with a large order, but never both properties together.",
    transfer_q="A new rule says that orders over 500 always cost 20, because they need a van. Where must this question stand?",
)

exercise(
    id="B00-E12", slot="contrast", title="Counting words by counting gaps", family="b00-spaces-plus-one", skill="sequence-positions", level=0, minutes=10,
    statement="""
    Someone wants to know how many words a line contains. Their idea: between two words there is a space, so the number of words is the number of spaces plus one. In the flawed program, `line.count(" ")` gives the number of spaces in the line.

    The idea works for `one two three`. Do not repair the program yet. First give one legal line for which its answer is wrong. Then write a correct program.
    """,
    input="One line of lowercase letters and spaces. It may be empty, and it may contain several spaces in a row or spaces at either end.",
    output="The number of words.",
    constraints="0 to 200 characters.",
    samples=["one two three\n"], tests=["\n", "word\n", "a  b\n", "a b c d e\n", "two   gaps   here\n"],
    gen=lambda rng, i: ["  start\n", "end  \n", "   \n", " both \n"][i] if i < 4 else "".join(rng.choice("ab  c") for _ in range(rng.randint(1, 14))) + "\n", n=12,
    flawed="""
    line = input()
    print(line.count(" ") + 1)
    """,
    valid="""
    import sys
    text = sys.stdin.read()
    if text.endswith("\\n"):
        text = text[:-1]
    ok = len(text) <= 200 and all(ch == " " or "a" <= ch <= "z" for ch in text)
    print("valid" if ok else "invalid: use one line of lowercase letters and spaces, at most 200 characters")
    """,
    solution="""
    words = input().split()
    print(len(words))
    """,
    oracle="""
    line = input()
    words = 0
    before = " "
    for ch in line:
        if ch != " " and before == " ":
            words += 1
        before = ch
    print(words)
    """,
    wrong=[("treats only the empty line specially", """
    line = input()
    if line == "":
        print(0)
    else:
        print(line.count(" ") + 1)
    """), ("cuts at every single space and counts the empty pieces too", """
    print(len(input().split(" ")))
    """)],
    hints=[
        "The idea assumes something about the spaces in a line. What exactly?",
        "How many words does an empty line have? What does the flawed program say?",
        "\"Spaces plus one\" is right only if there is at least one word and exactly one space between neighbours.",
        "Do not count the gaps. Build the list of words and ask for its length.",
        "Read the line, split it at its spaces, and print the number of items.",
        "`input().split()` without anything in the last brackets ignores extra spaces.",
    ],
    proof="The call split() with empty brackets cuts at every group of spaces and never creates an empty item. So the list holds exactly the words of the line, and its length is their number. For a line without words the list is empty and the length is 0.",
    complexity="O(L) time and space for a line of L characters.",
    failure="Repairing only the empty line. Two spaces in a row and spaces at the ends still lead to wrong answers.",
    transfer_q="A line holds numbers separated by commas, and two commas in a row mean a missing number. Would you count the empty pieces this time?",
)

exercise(
    id="B00-E13", slot="checkpoint", title="Two more doors", family="b00-next-labels", skill="text-vs-number", level=0, minutes=8,
    statement="""
    Doors in an office carry a label made of a word and a number without a space between them, for example `room9`. New doors continue the numbering.

    You are given the word and the number of the last existing door. Print the labels for the next two doors.
    """,
    input="First line: a word. Second line: a whole number.",
    output="Two lines, one label on each. A label has no space inside.",
    constraints="The word has 1 to 20 letters. The number is between 0 and 1,000,000.",
    samples=["room\n9\n"], tests=["lab\n0\n", "x\n99\n", "desk\n98\n", "gate\n1000000\n", "a\n1\n"],
    gen=lambda rng, i: f"{rng.choice(['room', 'lab', 'hall', 'gate', 'desk', 'b'])}\n{rng.randint(0, 120)}\n", n=9,
    solution="""
    word = input()
    number = int(input())
    print(word + str(number + 1))
    print(word + str(number + 2))
    """,
    oracle="""
    import sys
    word, digits = sys.stdin.read().split()
    for _ in range(2):
        ds = list(digits)
        i = len(ds) - 1
        while i >= 0 and ds[i] == "9":
            ds[i] = "0"
            i -= 1
        if i >= 0:
            ds[i] = chr(ord(ds[i]) + 1)
        else:
            ds.insert(0, "1")
        digits = "".join(ds)
        sys.stdout.write(word + digits + "\\n")
    """,
    wrong=[("attaches the 1 to the text instead of adding it", """
    word = input()
    number = input()
    print(word + number + "1")
    print(word + number + "2")
    """), ("puts a space between word and number", """
    word = input()
    number = int(input())
    print(word, number + 1)
    print(word, number + 2)
    """), ("starts with the existing door", """
    word = input()
    number = int(input())
    print(word + str(number))
    print(word + str(number + 1))
    """)],
    hints=[
        "The last existing door is room9. Which two labels come next? Write them exactly.",
        "After room9 come room10 and room11. If you see room91, a text was joined where a number should have been added.",
        "The next number is a calculation. The label is a text. You need one step of each kind.",
        "Keep the word as text and the number as a number. Convert the result only when you build the label.",
        "Read the word. Read the number and convert it. For each new door: add, turn the result into text, join it to the word, print.",
        "The first label is the word plus `str(number + 1)`.",
    ],
    proof="The last door carries the given number, so the next two carry that number plus 1 and plus 2. Converting each result to text and joining it to the word gives exactly the label format, without a space.",
    complexity="A constant number of steps for labels of bounded length.",
    failure="Leaving the number as text. Then + joins, and door 9 is followed by 91.",
    transfer_q="The new owner wants all numbers to have three digits: room009, room010. What has to be added before the number, and how much of it?",
)

exercise(
    id="B00-E14", slot="checkpoint", title="Musical chairs for three", family="b00-three-seat-turn", skill="assign-swap", level=0, minutes=12,
    statement="""
    Three people sit on chairs 1, 2 and 3. Each time a bell rings, everyone moves one chair to the right. The person on chair 3 walks around and sits down on chair 1.

    Given the three names and the number of rings, print who sits on chairs 1, 2 and 3 at the end.
    """,
    input="Four lines: the names on chairs 1, 2 and 3, then the number of rings `k`.",
    output="Three lines: the names on chairs 1, 2 and 3 after `k` rings.",
    constraints="Each name has 1 to 15 letters. 0 ≤ k ≤ 1000.",
    samples=["Ada\nBo\nCy\n1\n", "Ada\nBo\nCy\n0\n"], tests=["Ada\nBo\nCy\n2\n", "Ada\nBo\nCy\n3\n", "Ada\nBo\nCy\n1000\n", "Ed\nEd\nFlo\n1\n", "x\ny\nz\n4\n"],
    gen=lambda rng, i: "\n".join(rng.sample(["Ada", "Bo", "Cy", "Di", "Ed", "Flo"], 3)) + f"\n{rng.randint(0, 9)}\n", n=9,
    solution="""
    first = input()
    second = input()
    third = input()
    k = int(input())
    for ring in range(k):
        walker = third
        third = second
        second = first
        first = walker
    print(first)
    print(second)
    print(third)
    """,
    oracle="""
    import sys
    data = sys.stdin.read().split()
    names, k = data[:3], int(data[3])
    print("\\n".join(names[(chair - k) % 3] for chair in range(3)))
    """,
    wrong=[("the first name spreads over all chairs", """
    first = input()
    second = input()
    third = input()
    k = int(input())
    for ring in range(k):
        second = first
        third = second
        first = third
    print(first)
    print(second)
    print(third)
    """), ("moves everyone to the left", """
    first = input()
    second = input()
    third = input()
    k = int(input())
    for ring in range(k):
        walker = first
        first = second
        second = third
        third = walker
    print(first)
    print(second)
    print(third)
    """), ("handles only one ring", """
    first = input()
    second = input()
    third = input()
    k = int(input())
    if k > 0:
        walker = third
        third = second
        second = first
        first = walker
    print(first)
    print(second)
    print(third)
    """)],
    hints=[
        "Describe one ring only. Who sits on chair 1 afterwards, who on chair 2, who on chair 3?",
        "Ada, Bo, Cy becomes Cy, Ada, Bo after one ring. Write a table with one column per chair and one row per line of your program.",
        "Before a name is overwritten, its person must already be stored somewhere else.",
        "Four names: one per chair and one for the person who is walking around. A loop repeats the ring.",
        "Repeat k times: remember the person on chair 3, move chair 2 to 3, move chair 1 to 2, put the remembered person on chair 1.",
        "The first two lines of the loop are `walker = third` and `third = second`.",
    ],
    proof="In one turn the person from chair 3 is saved first. Then chairs 3 and 2 are filled from the left neighbour before that neighbour is overwritten, and chair 1 gets the saved person. That is exactly one ring, and the loop does it k times.",
    complexity="O(k) time and four stored names. After every three rings the seating repeats, so very large k could be reduced first.",
    failure="Moving chair 1 to chair 2 first. The person on chair 2 is then overwritten before they could move.",
    transfer_q="Now there are ten chairs. Would you still use one name per chair, or something else you have learned?",
)

exercise(
    id="B00-E15", slot="checkpoint", title="How far from comfortable?", family="b00-distance-to-range", skill="branch-boundary", level=0, minutes=10,
    statement="""
    A plant feels well when the temperature is between two values, and both of these values are still fine. If it is colder or warmer, the gardener wants to know by how many degrees the temperature must change until the plant feels well again.

    Print that number of degrees. It is 0 when the plant already feels well.
    """,
    input="Three lines with one whole number each: the lowest good temperature, the highest good temperature, the current temperature.",
    output="One whole number, never negative.",
    constraints="All values are between −100 and 100, and the lowest good temperature is not above the highest.",
    samples=["15\n25\n12\n", "15\n25\n20\n"], tests=["15\n25\n15\n", "15\n25\n25\n", "15\n25\n26\n", "15\n25\n14\n", "-10\n-5\n-20\n", "-10\n-5\n3\n", "7\n7\n7\n"],
    gen=lambda rng, i: (lambda lo: f"{lo}\n{lo + rng.randint(0, 6)}\n{rng.randint(-12, 14)}\n")(rng.randint(-8, 6)), n=10,
    solution="""
    low = int(input())
    high = int(input())
    now = int(input())
    if now < low:
        print(low - now)
    elif now > high:
        print(now - high)
    else:
        print(0)
    """,
    oracle="""
    low = int(input())
    high = int(input())
    now = int(input())
    best = None
    for good in range(low, high + 1):
        d = abs(good - now)
        if best is None or d < best:
            best = d
    print(best)
    """,
    wrong=[("always measures from the lower value", """
    low = int(input())
    high = int(input())
    now = int(input())
    if now < low:
        print(low - now)
    elif now > high:
        print(now - low)
    else:
        print(0)
    """), ("gives a negative number when it is too cold", """
    low = int(input())
    high = int(input())
    now = int(input())
    if now < low:
        print(now - low)
    elif now > high:
        print(now - high)
    else:
        print(0)
    """)],
    hints=[
        "There are three situations. Name them in plain words before you write anything.",
        "Good is 15 to 25. For 12 the answer is 3, for 20 it is 0, for 26 it is 1. How did you get each of them?",
        "If it is too cold, the nearest good temperature is the lowest one. If it is too warm, it is the highest one.",
        "Three numbers and one decision with three paths.",
        "Too cold: lowest minus current. Too warm: current minus highest. Otherwise 0.",
        "The first condition is `if now < low:`, and in that case you subtract `now` from `low`.",
    ],
    proof="Below the range, the closest good temperature is the lowest one, so the needed change is low − now, which is positive. Above the range it is now − high. In every other case the temperature is good already and the change is 0.",
    complexity="At most two comparisons and one subtraction.",
    failure="Subtracting in the wrong order on one side. The number then comes out negative.",
    transfer_q="Two separate ranges are fine for the plant, and it dies in between them. How would you find the smallest change now?",
)

exercise(
    id="B00-E16", slot="checkpoint", title="Water for the goats", family="b00-tank-days", skill="loop-countdown", level=0, minutes=10,
    statement="""
    A farm has a water tank and no rain is expected. Every day the goats drink the same number of litres. On a day when the tank no longer holds enough for all of them, the farmer has to drive to the village instead, and nothing is taken from the tank.

    Print for how many full days the water is enough, and how many litres are left in the tank after that.
    """,
    input="Two lines with one whole number each: the litres in the tank, then the litres needed per day.",
    output="Two lines: the number of full days, then the litres left over.",
    constraints="0 ≤ tank ≤ 100,000 and 1 ≤ litres per day ≤ 1000.",
    samples=["10\n3\n", "9\n3\n"], tests=["0\n5\n", "4\n5\n", "5\n5\n", "100000\n1\n", "100000\n999\n", "6\n5\n"],
    gen=lambda rng, i: f"{rng.randint(0, 60)}\n{rng.randint(1, 12)}\n", n=9,
    solution="""
    tank = int(input())
    daily = int(input())
    days = 0
    while tank >= daily:
        tank = tank - daily
        days = days + 1
    print(days)
    print(tank)
    """,
    oracle="""
    tank = int(input())
    daily = int(input())
    days, rest = divmod(tank, daily)
    print(days)
    print(rest)
    """,
    wrong=[("goes on until the tank is empty and below", """
    tank = int(input())
    daily = int(input())
    days = 0
    while tank > 0:
        tank = tank - daily
        days = days + 1
    print(days)
    print(tank)
    """), ("does not use a last day that empties the tank exactly", """
    tank = int(input())
    daily = int(input())
    days = 0
    while tank > daily:
        tank = tank - daily
        days = days + 1
    print(days)
    print(tank)
    """)],
    hints=[
        "What must be true in the morning so that the day counts as a full day?",
        "With 10 litres and 3 per day the tank goes 10, 7, 4, 1. How many days was that, and why does it stop at 1?",
        "At every check, the water used so far plus the water in the tank equals the starting amount.",
        "Two changing numbers: the water in the tank and the number of days.",
        "While there is enough for one more day: take a day's water out and add 1 to the days. Then print both numbers.",
        "The loop condition compares the tank with the daily amount: `while tank >= daily:`.",
    ],
    proof="Each turn stands for one full day, and it happens only if the tank holds enough. The loop ends when less than one day's water is left, so no further full day is possible. The remaining value is what is still in the tank.",
    complexity="O(tank / daily) turns, at most 100,000 here, and three stored numbers.",
    failure="Asking whether the tank is above 0. On the last day there may be some water, but not enough, and the amount becomes negative.",
    transfer_q="One more goat is born every day, so the daily amount grows by 1 each day. Which single line do you add?",
)

exercise(
    id="B00-E17", slot="checkpoint", title="Better than yesterday", family="b00-rises-count", skill="counter-accumulator", level=0, minutes=12,
    statement="""
    Someone learning to juggle writes down every evening how many catches in a row they managed. They want to know on how many evenings the number was higher than on the evening before.

    The first evening has nothing to compare with, so it does not count.
    """,
    input="First line `n`, the number of evenings. Then `n` lines with one whole number each.",
    output="The number of evenings that were better than the evening before.",
    constraints="1 ≤ n ≤ 1000 and 0 ≤ catches ≤ 10,000.",
    samples=["5\n3\n5\n5\n2\n4\n", "1\n8\n"], tests=["2\n0\n1\n", "2\n1\n0\n", "4\n1\n2\n3\n4\n", "4\n4\n3\n2\n1\n", "3\n6\n6\n6\n", "5\n9\n1\n2\n1\n2\n"],
    gen=lambda rng, i: (lambda n: f"{n}\n" + "".join(f"{rng.randint(0, 5)}\n" for _ in range(n)))(rng.randint(2, 10)), n=9,
    solution="""
    n = int(input())
    yesterday = int(input())
    better = 0
    for evening in range(n - 1):
        today = int(input())
        if today > yesterday:
            better = better + 1
        yesterday = today
    print(better)
    """,
    oracle="""
    import sys
    a = list(map(int, sys.stdin.read().split()))[1:]
    print(sum(x < y for x, y in zip(a, a[1:])))
    """,
    wrong=[("compares every evening with the first one", """
    n = int(input())
    first = int(input())
    better = 0
    for evening in range(n - 1):
        today = int(input())
        if today > first:
            better = better + 1
    print(better)
    """), ("counts equal evenings as better", """
    n = int(input())
    yesterday = int(input())
    better = 0
    for evening in range(n - 1):
        today = int(input())
        if today >= yesterday:
            better = better + 1
        yesterday = today
    print(better)
    """), ("remembers only the best evening so far", """
    n = int(input())
    best = int(input())
    better = 0
    for evening in range(n - 1):
        today = int(input())
        if today > best:
            better = better + 1
            best = today
    print(better)
    """)],
    hints=[
        "Which two numbers do you compare on the third evening? And which two on the fourth?",
        "For 3, 5, 5, 2, 4 there are four comparisons. Two of them say \"better\": 3 to 5, and 2 to 4.",
        "When a new number is read, you must still know the one directly before it, and nothing older.",
        "Three numbers are enough: the value of the evening before, today's value and a count.",
        "Read the first evening. Repeat n − 1 times: read today, compare it with yesterday, count if it is higher, then today becomes yesterday.",
        "The last line inside the loop is `yesterday = today`, and it runs on every turn, not only on the better ones.",
    ],
    proof="Before each turn, yesterday holds the value of the evening directly before the next one. The turn compares exactly this pair, counts it if it rises, and moves on. So all n − 1 neighbouring pairs are looked at once each.",
    complexity="O(n) time and a constant number of stored values.",
    failure="Forgetting to update yesterday, or updating it only on better evenings. Later comparisons then use an old number.",
    transfer_q="Now count evenings that were better than *both* evenings before. What do you have to remember, and which evenings cannot count?",
)

exercise(
    id="B00-E18", slot="checkpoint", title="Where is my bag?", family="b00-first-place-in-row", skill="sequence-positions", level=0, minutes=12,
    statement="""
    Bags come out of a plane one after another. A camera writes down the colour of each bag in order. You are waiting for a bag of a certain colour and want to know which bag in the row is the first with that colour. The very first bag has number 1.

    If no bag has the colour, print `not here`. It can also happen that no bags came out at all.
    """,
    input="First line: the colour you are waiting for. Second line: the colours of the bags, separated by spaces. This line may be empty.",
    output="The number of the first bag with that colour, or `not here`.",
    constraints="0 to 200 bags. Each colour is a word of 1 to 15 lowercase letters.",
    samples=["red\nblue red green red\n", "pink\nblue red\n"], tests=["red\nred\n", "red\nredish red\n", "blue\nred red blue\n", "red\nblue\n"],
    gen=lambda rng, i: "red\n\n" if i == 0 else f"{rng.choice(['red', 'blue', 'grey'])}\n" + " ".join(rng.choice(["red", "blue", "grey", "black"]) for _ in range(rng.randint(1, 7))) + "\n", n=11,
    solution="""
    wanted = input()
    bags = input().split()
    size = len(bags)
    found = 0
    position = 0
    while position < size:
        if bags[position] == wanted and found == 0:
            found = position + 1
        position = position + 1
    if found == 0:
        print("not here")
    else:
        print(found)
    """,
    oracle="""
    import sys
    lines = sys.stdin.read().split("\\n")
    wanted, bags = lines[0].strip(), lines[1].split()
    print(bags.index(wanted) + 1 if wanted in bags else "not here")
    """,
    wrong=[("starts counting at 0", """
    wanted = input()
    bags = input().split()
    answer = "not here"
    for position in range(len(bags)):
        if bags[position] == wanted:
            answer = position
            break
    print(answer)
    """), ("reports the last bag of that colour", """
    wanted = input()
    bags = input().split()
    found = 0
    for position in range(len(bags)):
        if bags[position] == wanted:
            found = position + 1
    if found == 0:
        print("not here")
    else:
        print(found)
    """), ("does not handle a missing colour", """
    wanted = input()
    bags = input().split()
    position = 0
    while bags[position] != wanted:
        position = position + 1
    print(position + 1)
    """)],
    hints=[
        "There are two kinds of answer: a number or a message. When do you know for certain that the message is right?",
        "For blue, red, green, red and the colour red the answer is 2, not 1 and not 4.",
        "After looking at some bags, either one of them had the colour, and you know the earliest, or none of them did.",
        "A list of the colours, a position that moves along it, and one number for the result. A result of 0 can mean \"not found yet\".",
        "Go through the positions from the start. At the first bag with the right colour, store position plus 1. Later ones must not change it. Then decide what to print.",
        "Inside the loop, compare `bags[position]` with `wanted`, and store a result only while `found` is still 0.",
    ],
    proof="The positions are visited in increasing order, and the result is stored only once, at the earliest bag with the wanted colour. Adding 1 turns a position that starts at 0 into a bag number that starts at 1. If nothing was stored, every bag was checked and none fits.",
    complexity="O(s) comparisons for s bags, plus the time to split the line.",
    failure="Printing the message as soon as the first bag has another colour. You can say `not here` only after the last bag.",
    transfer_q="Two travellers wait for two different colours. Can you answer both questions while going through the bags once?",
)

exercise(
    id="B00-E19", slot="transfer", title="The till that went below zero", family="b00-first-below-zero", skill="first-wrong-state", level=0, minutes=14,
    statement="""
    A shop's till starts the day with some money. A list records every change: sales are positive, payments and refunds are negative. In real life a till can never hold less than nothing. If the list says so, an entry is missing or wrong, and the search begins where it happened first.

    Print the number of the first entry after which the amount is below zero. Entries are numbered from 1. If that never happens, print `ok`.
    """,
    input="First line: the starting amount. Second line: `n`, the number of entries. Then `n` lines with one change each.",
    output="The number of an entry, or `ok`.",
    constraints="0 ≤ start ≤ 1,000,000 and 0 ≤ n ≤ 1000. Each change is between −1,000,000 and 1,000,000.",
    samples=["10\n4\n5\n-20\n30\n-40\n", "10\n2\n-10\n3\n"],
    tests=["0\n0\n", "0\n1\n-1\n", "5\n1\n-5\n", "0\n3\n1\n-1\n-1\n", "3\n3\n-1\n-1\n-1\n", "1\n3\n-2\n10\n-1\n"],
    gen=lambda rng, i: (lambda n: f"{rng.randint(0, 6)}\n{n}\n" + "".join(f"{rng.randint(-4, 3)}\n" for _ in range(n)))(rng.randint(1, 9)), n=10,
    solution="""
    amount = int(input())
    n = int(input())
    answer = 0
    for entry in range(n):
        change = int(input())
        amount = amount + change
        if amount < 0 and answer == 0:
            answer = entry + 1
    if answer == 0:
        print("ok")
    else:
        print(answer)
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    start, n, changes = data[0], data[1], data[2:]
    bad = [k for k in range(1, n + 1) if start + sum(changes[:k]) < 0]
    print(min(bad) if bad else "ok")
    """,
    wrong=[("looks only at the amount at the end", """
    amount = int(input())
    n = int(input())
    for entry in range(n):
        amount = amount + int(input())
    if amount < 0:
        print(n)
    else:
        print("ok")
    """), ("reports the last time it is below zero", """
    amount = int(input())
    n = int(input())
    answer = 0
    for entry in range(n):
        amount = amount + int(input())
        if amount < 0:
            answer = entry + 1
    if answer == 0:
        print("ok")
    else:
        print(answer)
    """), ("treats exactly zero as below zero", """
    amount = int(input())
    n = int(input())
    answer = 0
    for entry in range(n):
        amount = amount + int(input())
        if amount <= 0 and answer == 0:
            answer = entry + 1
    if answer == 0:
        print("ok")
    else:
        print(answer)
    """)],
    hints=[
        "You are not asked how much money is there at the end. Which moment are you asked about?",
        "Start with 10 and the changes 5, −20, 30, −40. The amounts are 15, −5, 25, −15. Which entry is the answer?",
        "After each entry, the amount must be the start plus all changes so far. Check it at this very moment.",
        "One number for the money and one for the answer. An answer of 0 can mean \"nothing found yet\".",
        "For each entry: read it, change the amount, and if the amount is negative and nothing was found before, store the entry's number. At the end print it, or ok.",
        "The condition needs two parts: `amount < 0 and answer == 0`. The word `and` means that both must be true.",
    ],
    proof="After each turn the amount equals the start plus all changes so far. The answer is stored at the first turn where this is negative and never changed again. If nothing was stored, no state was negative, and ok is right.",
    complexity="O(n) time and a constant number of stored values.",
    failure="Looking only at the final amount. A later sale can lift the till above zero again and hide the bad moment.",
    transfer_q="The till may also not hold more than 500 in cash. How do you find the first entry that breaks either of the two rules?",
)

exercise(
    id="B00-E20", slot="transfer", title="Beads from both ends", family="b00-mirror-row", skill="sequence-positions", level=0, minutes=14,
    statement="""
    A necklace lies on the table as a straight row of coloured beads. It is well made if it looks the same from the left and from the right: the first bead equals the last, the second equals the second to last, and so on.

    Print `well made` if that is true. Otherwise print the number of the first bead from the left whose partner on the other side has a different colour. The leftmost bead has number 1.
    """,
    input="One line with the colours of the beads, separated by spaces. The line may be empty. An empty row counts as well made.",
    output="`well made` or one whole number.",
    constraints="0 to 200 beads. Each colour is a word of 1 to 10 lowercase letters.",
    samples=["red blue green blue red\n", "red blue green red\n"], tests=["\n", "red\n", "red red\n", "red blue\n", "a b c c x a\n", "a b c d b a\n", "a b c x c b a\n"],
    gen=lambda rng, i: (lambda half: " ".join(half + [rng.choice("abc")] * (i % 2) + [c if rng.random() < 0.8 else rng.choice("abc") for c in reversed(half)]) + "\n")([rng.choice("abc") for _ in range(rng.randint(1, 5))]), n=11,
    solution="""
    beads = input().split()
    size = len(beads)
    answer = 0
    for left in range(size):
        right = size - 1 - left
        if beads[left] != beads[right] and answer == 0:
            answer = left + 1
    if answer == 0:
        print("well made")
    else:
        print(answer)
    """,
    oracle="""
    import sys
    beads = sys.stdin.read().split()
    turned = beads[::-1]
    k = 0
    while k < len(beads) and beads[:k + 1] == turned[:k + 1]:
        k += 1
    print("well made" if beads == turned else k + 1)
    """,
    wrong=[("compares only the two outer beads", """
    beads = input().split()
    size = len(beads)
    if size == 0 or beads[0] == beads[size - 1]:
        print("well made")
    else:
        print(1)
    """), ("the partner is one place off", """
    beads = input().split()
    size = len(beads)
    answer = 0
    for left in range(1, size):
        right = size - left
        if beads[left] != beads[right] and answer == 0:
            answer = left + 1
    if answer == 0:
        print("well made")
    else:
        print(answer)
    """), ("reports the bead on the right side", """
    beads = input().split()
    size = len(beads)
    answer = 0
    for left in range(size):
        right = size - 1 - left
        if beads[left] != beads[right]:
            answer = left + 1
    if answer == 0:
        print("well made")
    else:
        print(answer)
    """)],
    hints=[
        "Which bead is the partner of bead 1? Of bead 2? Of the bead in the middle?",
        "In a row of 4 the positions are 0, 1, 2, 3. The partners are 0 and 3, and 1 and 2. What do both positions of a pair add up to?",
        "The two positions of a pair always add up to `size - 1`.",
        "The list of colours, and from each left position you can calculate the right one. No second list is needed.",
        "For each position from the left: calculate the partner. If the colours differ and nothing was found before, store position plus 1. Then print the message or the number.",
        "The partner is `right = size - 1 - left`.",
    ],
    proof="The bead at position left has exactly left beads before it, so its partner has exactly left beads after it and stands at size − 1 − left. All positions are compared from left to right, and only the first difference is stored. If there is none, every pair is equal and the row is well made.",
    complexity="O(s) time for s beads. Half of the comparisons would be enough, because each pair is looked at twice.",
    failure="Using `size - left` for the partner. For the first bead this position does not exist.",
    transfer_q="You may replace the colour of single beads. How many replacements make the row well made?",
)

exercise(
    id="B00-E21", slot="transfer", title="Three offers for the same thing", family="b00-three-offers", skill="return-vs-print", level=0, minutes=15,
    statement="""
    You want to buy a number of identical notebooks and you have offers from three shops. Each shop has its own price per notebook and its own delivery fee. All three waive the fee when the notebooks alone cost at least a certain amount, which is the same for every shop.

    Print what you would pay in each shop, and then the lowest of the three amounts.
    """,
    input="Eight lines with one whole number each: how many notebooks you need, the amount from which delivery is free, then price and fee of shop 1, price and fee of shop 2, price and fee of shop 3.",
    output="Four lines: the amounts for shops 1, 2 and 3, then the lowest amount.",
    constraints="1 ≤ notebooks ≤ 100. All other numbers are between 0 and 10,000.",
    samples=["10\n30\n3\n5\n2\n9\n4\n1\n"], tests=["1\n0\n5\n5\n5\n5\n5\n5\n", "1\n10\n9\n1\n10\n1\n11\n0\n", "5\n10000\n1\n1\n2\n2\n3\n3\n", "2\n8\n4\n100\n3\n1\n5\n0\n", "3\n9\n2\n4\n3\n4\n2\n2\n", "100\n10000\n100\n7\n99\n200\n101\n1\n"],
    gen=lambda rng, i: f"{rng.randint(1, 6)}\n{rng.randint(5, 25)}\n" + "".join(f"{rng.randint(1, 6)}\n{rng.randint(0, 9)}\n" for _ in range(3)), n=9,
    solution="""
    def cost(count, free_from, price, fee):
        goods = count * price
        if goods >= free_from:
            return goods
        return goods + fee

    count = int(input())
    free_from = int(input())
    lowest = 0
    for shop in range(3):
        price = int(input())
        fee = int(input())
        amount = cost(count, free_from, price, fee)
        print(amount)
        if shop == 0 or amount < lowest:
            lowest = amount
    print(lowest)
    """,
    oracle="""
    import sys
    c, limit, *rest = map(int, sys.stdin.read().split())
    totals = []
    for p, f in zip(rest[::2], rest[1::2]):
        paid = f
        for _ in range(c):
            paid += p
        if paid - f >= limit:
            paid -= f
        totals.append(paid)
    totals.append(sorted(totals)[0])
    print(*totals, sep="\\n")
    """,
    wrong=[("includes the fee when checking the limit", """
    def cost(count, free_from, price, fee):
        total = count * price + fee
        if total >= free_from:
            return total - fee
        return total

    count = int(input())
    free_from = int(input())
    a = cost(count, free_from, int(input()), int(input()))
    b = cost(count, free_from, int(input()), int(input()))
    c = cost(count, free_from, int(input()), int(input()))
    print(a)
    print(b)
    print(c)
    print(min(a, b, c))
    """), ("starts the search for the lowest amount at 0", """
    def cost(count, free_from, price, fee):
        goods = count * price
        if goods >= free_from:
            return goods
        return goods + fee

    count = int(input())
    free_from = int(input())
    lowest = 0
    for shop in range(3):
        price = int(input())
        fee = int(input())
        amount = cost(count, free_from, price, fee)
        print(amount)
        if amount < lowest:
            lowest = amount
    print(lowest)
    """), ("charges the fee when the limit is reached exactly", """
    def cost(count, free_from, price, fee):
        goods = count * price
        if goods > free_from:
            return goods
        return goods + fee

    count = int(input())
    free_from = int(input())
    amounts = []
    for shop in range(3):
        price = int(input())
        fee = int(input())
        amounts.append(cost(count, free_from, price, fee))
    for amount in amounts:
        print(amount)
    print(min(amounts))
    """)],
    hints=[
        "The same question is asked for each shop. What do you need to know to answer it for one shop?",
        "Ten notebooks at 3 cost 30. If delivery is free from 30, the fee is not charged. At 2 each they cost 20, and the fee is added.",
        "The limit is compared with the cost of the notebooks alone, before any fee.",
        "The rule is needed three times, so give it a name. It must hand back a number, because you still have to compare the results.",
        "Work out the goods. If they reach the limit, that is the result, otherwise add the fee. Do this for each shop, show it, and keep the lowest.",
        "One line of the rule is `goods = count * price`. For the lowest amount, the first shop's result is a safe start.",
    ],
    proof="The function follows the rule literally: the goods are compared with the limit, and the fee is added only below it. It gets each shop's own price and fee, so all three amounts are right. The lowest starts with a real amount and is replaced only by smaller ones.",
    complexity="A constant number of steps for three shops, O(k) for k shops.",
    failure="Starting the search for the lowest amount at 0. No offer is lower than 0, so the answer is always 0.",
    transfer_q="One shop now gives away every tenth notebook for free. Which values does the function need in addition?",
)

exercise(
    id="B00-E22", slot="reserve", title="The growing line", family="b00-growing-line", skill="text-vs-number", level=0, minutes=12,
    statement="""
    A pattern is painted on a wall. The first line is `1`. Every following line is a copy of the line above it with the next whole number written directly behind it, without a space. So the third line is `123`.

    Print the first `n` lines of the pattern.
    """,
    input="One whole number `n`.", output="`n` lines.", constraints="1 ≤ n ≤ 40",
    samples=["3\n"], tests=["1\n", "2\n", "9\n", "10\n", "12\n", "40\n"],
    gen=lambda rng, i: f"{rng.randint(4, 30)}\n", n=8,
    solution="""
    n = int(input())
    line = ""
    for k in range(n):
        line = line + str(k + 1)
        print(line)
    """,
    oracle="""
    n = int(input())
    for row in range(1, n + 1):
        print(*range(1, row + 1), sep="")
    """,
    wrong=[("adds the numbers instead of writing them down", """
    n = int(input())
    line = 0
    for k in range(n):
        line = line + k + 1
        print(line)
    """), ("shifts the number by one decimal place each time", """
    n = int(input())
    line = 0
    for k in range(n):
        line = line * 10 + k + 1
        print(line)
    """), ("prints only the last line", """
    n = int(input())
    line = ""
    for k in range(n):
        line = line + str(k + 1)
    print(line)
    """)],
    hints=[
        "How does line 4 come from line 3? Describe the step in one sentence.",
        "Lines 1 to 3 are 1, 12 and 123. Later, line 10 ends with 910, because 10 has two digits.",
        "After turn k, the line consists of all numbers from 1 to k, written one after another.",
        "Keep the current line as text. An empty text `\"\"` is a good start.",
        "Start with an empty text. Repeat n times: turn the next number into text, attach it, show the line.",
        "`range(n)` starts at 0, so the next number is `k + 1`. It has to become text before you attach it.",
    ],
    proof="At the start the line is empty. Each turn attaches the next number as text, so after turn k the line holds 1 to k in order. It is shown in every turn, so exactly the first n lines of the pattern appear.",
    complexity="O(n²) characters are written in total, because line k has about k numbers.",
    failure="Keeping the line as a number. Multiplying by 10 works up to 9 and breaks at 10, which needs two places.",
    transfer_q="The pattern should shrink again afterwards, down to `1`. Do you have to cut the text, or can you build each line anew?",
)

exercise(
    id="B00-E23", slot="reserve", title="Two boxes of marbles", family="b00-two-box-orders", skill="assign-swap", level=0, minutes=14,
    statement="""
    Two boxes, left and right, contain marbles. A robot follows a list of orders:

    - `trade`: the boxes exchange their contents.
    - `pour`: everything in the left box goes into the right box. The left box is empty afterwards.
    - `fill`: marbles from a large bag are added to the left box until it holds as many as the right box. If it already holds as many or more, nothing happens.

    Print how many marbles are in the left and in the right box at the end.
    """,
    input="First line: marbles in the left box. Second line: marbles in the right box. Third line: `m`, the number of orders. Then `m` lines with one order each.",
    output="Two lines: the left box, then the right box.",
    constraints="0 ≤ marbles ≤ 1000 and 0 ≤ m ≤ 50.",
    samples=["2\n5\n3\ntrade\npour\nfill\n", "4\n4\n0\n"], tests=["1\n2\n1\ntrade\n", "3\n0\n1\npour\n", "3\n8\n1\nfill\n", "8\n3\n1\nfill\n", "1\n2\n2\ntrade\ntrade\n", "5\n1\n4\npour\npour\ntrade\nfill\n"],
    gen=lambda rng, i: (lambda m: f"{rng.randint(0, 9)}\n{rng.randint(0, 9)}\n{m}\n" + "".join(rng.choice(["trade", "pour", "fill"]) + "\n" for _ in range(m)))(rng.randint(1, 8)), n=10,
    solution="""
    left = int(input())
    right = int(input())
    m = int(input())
    for step in range(m):
        order = input()
        if order == "trade":
            spare = left
            left = right
            right = spare
        elif order == "pour":
            right = right + left
            left = 0
        elif left < right:
            left = right
    print(left)
    print(right)
    """,
    oracle="""
    import sys
    data = sys.stdin.read().split()
    boxes = [["o"] * int(data[0]), ["o"] * int(data[1])]
    for order in data[3:]:
        if order == "trade":
            boxes.reverse()
        elif order == "pour":
            while boxes[0]:
                boxes[1].append(boxes[0].pop())
        else:
            while len(boxes[0]) < len(boxes[1]):
                boxes[0].append("o")
    print(len(boxes[0]))
    print(len(boxes[1]))
    """,
    wrong=[("trade loses the left box", """
    left = int(input())
    right = int(input())
    m = int(input())
    for step in range(m):
        order = input()
        if order == "trade":
            left = right
            right = left
        elif order == "pour":
            right = right + left
            left = 0
        elif left < right:
            left = right
    print(left)
    print(right)
    """), ("empties the left box before pouring", """
    left = int(input())
    right = int(input())
    m = int(input())
    for step in range(m):
        order = input()
        if order == "trade":
            spare = left
            left = right
            right = spare
        elif order == "pour":
            left = 0
            right = right + left
        elif left < right:
            left = right
    print(left)
    print(right)
    """), ("fill can also take marbles away", """
    left = int(input())
    right = int(input())
    m = int(input())
    for step in range(m):
        order = input()
        if order == "trade":
            spare = left
            left = right
            right = spare
        elif order == "pour":
            right = right + left
            left = 0
        else:
            left = right
    print(left)
    print(right)
    """)],
    hints=[
        "Describe each of the three orders with numbers: what are left and right afterwards?",
        "Start with 2 and 5. After trade: 5 and 2. After pour: 0 and 7. After fill: 7 and 7.",
        "While one order is being carried out, no value may be overwritten before it has been used.",
        "Two numbers for the boxes, one text for the current order, and a spare name for one of the orders.",
        "Repeat m times: read the order. Depending on the word, exchange, or add and set to 0, or raise the left number if it is smaller.",
        "For pour, the first line is `right = right + left`. Only then is the left box set to 0.",
    ],
    proof="Each order is translated into assignments that use the old values before replacing them. So after every turn, left and right are the true contents of the boxes. After m turns all orders have been carried out and both numbers are printed.",
    complexity="O(m) time for m orders and a constant number of stored values.",
    failure="Two assignments in the wrong order. After `left = 0`, there is nothing left to pour.",
    transfer_q="A fourth order, `undo`, should cancel the order before it. Which old values would you have to keep?",
)

exercise(
    id="B00-E24", slot="reserve", title="Before and after the pause", family="b00-split-at-zero", skill="counter-accumulator", level=0, minutes=12,
    statement="""
    A counter at a museum door writes down how many people come in each minute. The first minute with the value 0 is the pause. Later minutes may also have the value 0, but they are not the pause.

    Print two numbers: how many **minutes** were recorded before the pause, and how many **people** came in after it. If there was no pause, all minutes count as before it, and the second number is 0.
    """,
    input="First line `n`, the number of minutes. Then `n` lines with one whole number each.",
    output="Two lines: minutes before the pause, people after the pause.",
    constraints="1 ≤ n ≤ 1000 and 0 ≤ people per minute ≤ 500.",
    samples=["6\n4\n2\n0\n3\n0\n5\n", "3\n1\n1\n9\n"], tests=["1\n0\n", "1\n7\n", "3\n0\n5\n6\n", "4\n5\n6\n7\n0\n", "4\n0\n0\n0\n2\n", "5\n1\n0\n1\n0\n1\n"],
    gen=lambda rng, i: (lambda n: f"{n}\n" + "".join(f"{rng.choice([0, 1, 2, 3, 5])}\n" for _ in range(n)))(rng.randint(2, 10)), n=9,
    solution="""
    n = int(input())
    paused = "no"
    minutes = 0
    people = 0
    for turn in range(n):
        value = int(input())
        if paused == "yes":
            people = people + value
        elif value == 0:
            paused = "yes"
        else:
            minutes = minutes + 1
    print(minutes)
    print(people)
    """,
    oracle="""
    import sys
    a = list(map(int, sys.stdin.read().split()))[1:]
    cut = a.index(0) if 0 in a else len(a)
    print(cut)
    print(sum(a) - sum(a[:cut]))
    """,
    wrong=[("adds up the people before the pause", """
    n = int(input())
    paused = "no"
    before = 0
    people = 0
    for turn in range(n):
        value = int(input())
        if paused == "yes":
            people = people + value
        elif value == 0:
            paused = "yes"
        else:
            before = before + value
    print(before)
    print(people)
    """), ("counts every minute with people, also after the pause", """
    n = int(input())
    paused = "no"
    minutes = 0
    people = 0
    for turn in range(n):
        value = int(input())
        if value == 0:
            paused = "yes"
        else:
            minutes = minutes + 1
        if paused == "yes":
            people = people + value
    print(minutes)
    print(people)
    """), ("starts again at every 0", """
    n = int(input())
    minutes = 0
    people = 0
    seen = "no"
    for turn in range(n):
        value = int(input())
        if value == 0:
            seen = "yes"
            people = 0
        elif seen == "yes":
            people = people + value
        else:
            minutes = minutes + 1
    print(minutes)
    print(people)
    """)],
    hints=[
        "The two answers follow different rules: one counts minutes, the other adds up people. When do you change from one rule to the other?",
        "For 4, 2, 0, 3, 0, 5 there are 2 minutes before the pause. After it come 3 + 0 + 5 = 8 people.",
        "At every moment you must know whether the pause has already happened. The value of the current minute alone does not tell you.",
        "Two numbers for the answers and a third value that remembers: before the pause or after it.",
        "For each minute: after the pause, add the value to the people. Otherwise, if the value is 0, note that the pause has come. Otherwise, count the minute.",
        "A name such as `paused` can hold `\"no\"` at the start. Ask about it before you ask whether the value is 0.",
    ],
    proof="Until the first 0, each minute raises only the minute count. The first 0 switches the memory to yes, and that never changes back. From then on every value, including further zeros, is added to the people. So both numbers follow the definitions exactly.",
    complexity="O(n) time and a constant number of stored values.",
    failure="Treating every 0 as the pause. Only the first one is, and later zeros belong to the time after it.",
    transfer_q="Now the pause ends as soon as someone comes in, and the next 0 starts a new one. What would you count, and what would you have to remember?",
)
