from authoring import lesson

lesson(
    id="B00-L06", title="Count down to zero without skipping it", skill="loop-countdown", minutes=10, prereqs=["B00-L05"],
    objective="Write a `while` loop that shows every number from a start value down to and including zero, and explain why it stops.",
    retrieve=("Which condition includes the value 0: `n > 0` or `n >= 0`?",
              "`n >= 0`. The sign `>=` means greater than or equal."),
    first="""
    You walk down the stairs from step 3 and call out each step you stand on: 3, 2, 1, 0. Step 0 is the floor. You call it out too, because you do stand on it.

    You did the same two things again and again: call out the number, go one step down. Doing the same lines again is called a **loop**.

    `while` is the word for it in Python: *while this condition is true, do these lines again.*

    The picture has a limit. On real stairs the floor stops you. A number does not stop at 0. After 0 comes −1, and then −2, unless your condition ends the loop.
    """,
    build="""
    **Input to the idea:** a start number, here 3. **Output:** 3, 2, 1, 0, each on its own line.

    | Check: `seconds >= 0` | Shown | seconds afterwards |
    |---|---|---|
    | 3: yes | 3 | 2 |
    | 2: yes | 2 | 1 |
    | 1: yes | 1 | 0 |
    | 0: yes | 0 | −1 |
    | −1: no | – | −1 |

    The condition is checked at the top, before each turn. It is not watched during a turn.

    What stays true at every check: all numbers larger than `seconds`, up to the start, have been shown. The number `seconds` itself has not been shown yet.

    1. Store the start number.
    2. While the number is still 0 or more: show it, then make it one smaller.
    3. After the loop, go on with the rest of the program.

    The order inside the loop matters. Show first, then subtract. The other way round, you never show the start number.
    """,
    reason="""
    **Why it is correct:** each turn shows the current number and moves to the next smaller one. The last number for which the condition is true is 0. So 0 is shown and −1 is not.

    **Why it stops:** the number gets smaller by 1 on every turn. Sooner or later it is below 0.

    **When it does not stop:** forget the line that subtracts, and the condition stays true for ever. This is an *endless loop*. The Stop button ends it. Every programmer has pressed that button.

    **Cost:** starting from n, the loop makes n + 1 turns, not n. From 3 down to 0 there are four numbers.

    **Edge case:** starting at 0, the loop runs once and shows 0. Starting at −1, it does not run at all.

    **Another way:** Python can produce the numbers itself with `for i in range(n, -1, -1)`. You will meet `for` in the next lesson. `while` is the better choice when you do not know the number of turns in advance.

    **Other languages:** C++ and Rust also have number types that cannot go below 0. With such a type in C++, "while the number is at least 0" is always true, and this very loop never ends. Rust normally stops with an error at the step below 0 while you are testing.
    """,
    code="""
    seconds = 3
    while seconds >= 0:
        print(seconds)
        seconds = seconds - 1
    print("after the loop: " + str(seconds))
    """,
    lines={
        1: "The start value. The loop needs something to check before its first turn.",
        2: "`>=` keeps the loop going for 0 as well. With `>` the number 0 would never be shown.",
        3: "Show the number before changing it. Swap lines 3 and 4 and the output is 2, 1, 0, -1.",
        4: "One step down. Without this line the program shows 3 for ever.",
        5: "Not indented, so it runs once, after the loop. It shows -1: the first number for which the condition was false.",
    },
    predict=("How many lines does the loop itself show when it starts at 3?",
             "Four: 3, 2, 1 and 0."),
    blanks=[(2, ">=", "Should the loop still run when the number is 0?"),
            (4, "seconds - 1", "What must change so that the loop ends?")],
    mistake=("""
    seconds = 3
    while seconds > 0:
        print(seconds)
        seconds = seconds - 1
    print("after the loop: " + str(seconds))
    """, "It shows 3, 2, 1 and then `after the loop: 0`. The number 0 was reached but never shown by the loop.",
             "Keep going while the number is 0 *or more*: `while seconds >= 0`."),
    checks=[
        ("A loop starts at 5 and shows every number down to 0. How many numbers appear?", ["4", "5", "6"], 2,
         "5, 4, 3, 2, 1, 0 are six numbers. The two ends both count."),
        ("What does the loop do if you delete `seconds = seconds - 1`?", ["It shows 3 once", "It shows 3 again and again without end", "It shows nothing"], 1,
         "The value never changes, so the condition never becomes false."),
        ("When is the condition of a `while` loop checked?", ["Before every turn", "Only before the first turn", "All the time, even in the middle of a turn"], 0,
         "The check happens at the top. A turn that has begun is finished first."),
    ],
    exit="B00-E06", transfer="B00-E19",
    card=("A `while` loop must show n, n − 1, …, 1, 0. What is the condition, and in which order do the two lines inside stand?",
          "`while n >= 0:` then print n, then n = n - 1. It makes n + 1 turns."),
    glossary={
        "loop": "lines that are carried out again and again",
        "while": "the Python word that repeats lines as long as a condition is true",
        "endless loop": "a loop whose condition never becomes false",
        "turn": "one pass through the lines of a loop; also called an iteration",
    },
)

lesson(
    id="B00-L07", title="Count some, add up others", skill="counter-accumulator", minutes=11, prereqs=["B00-L06"],
    objective="Go through n numbers once while keeping a count and a total that change by different rules.",
    retrieve=("Why does a counting-down loop need the line `n = n - 1`?",
              "It moves the number towards the point where the condition is false. Without it the loop never ends."),
    first="""
    You sort receipts at the kitchen table with two scraps of paper. On the first you make a tick for every receipt over 10. On the second you keep adding the amounts, so it always shows the money spent so far.

    A tick adds 1. An amount adds its own size. Same receipts, two different rules.

    The number that goes up by 1 is a **counter**. The number that collects the values is an **accumulator**, or a running total.

    Paper forgives you if you start on a used sheet and notice. A program does not. Both numbers must be set to 0 before the first receipt.
    """,
    build="""
    **Input:** first n, then n amounts, one per line. **Output:** how many amounts are over 10, then the total of all amounts.

    Here the number of turns is known before the loop starts. For that, Python has a second kind of loop: `for turn in range(n):` does the indented lines n times. The name `turn` takes the values 0, 1, 2 and so on, up to n − 1.

    The input is 4, then 12, 5, 20, 10.

    | value | over 10? | count | total |
    |---|---|---|---|
    | start | – | 0 | 0 |
    | 12 | yes | 1 | 12 |
    | 5 | no | 1 | 17 |
    | 20 | yes | 2 | 37 |
    | 10 | no | 2 | 47 |

    What stays true after every turn: `count` is the number of amounts over 10 *so far*, and `total` is the sum of all amounts *so far*.

    1. Read n. Set count and total to 0.
    2. Repeat n times: read one amount. If it is over 10, add 1 to count. In every case, add the amount to total.
    3. After the loop, print both.
    """,
    reason="""
    **Why it is correct:** before the loop nothing has been read, and 0 is the right count and the right total for nothing. Each turn reads one amount and updates both numbers by their own rule. So after n turns they describe all n amounts.

    **Why it stops:** `range(n)` allows exactly n turns.

    **Cost:** n turns with a few steps each. For twice as many amounts it takes twice as long. Only four values are stored, because each amount can be forgotten once it has been used.

    **Edge cases:** for n = 0 the loop does not run, and both answers are 0. The amount 10 is not over 10, so it is not counted, but it still goes into the total.

    **Counterexample to a tempting shortcut:** you cannot work out the count from the total. The amounts 12 and 5 give the total 17. So does the single amount 17.

    **Another way:** go through the amounts twice, once for each answer. That needs all amounts to be stored. One pass with two numbers is enough.

    **Other languages:** a Python number grows as large as needed. In C++ and Rust you choose a size, and a total can outgrow it even when every single amount fits.
    """,
    code="""
    n = int(input())
    count = 0
    total = 0
    for turn in range(n):
        value = int(input())
        if value > 10:
            count = count + 1
        total = total + value
    print(count)
    print(total)
    """,
    stdin="4\n12\n5\n20\n10\n",
    lines={
        2: "Must stand before the loop. Inside the loop it would go back to 0 on every turn.",
        4: "Repeats the indented lines n times. The name `turn` is not used here, but `for` always needs a name.",
        5: "Takes a new amount on every turn. Before the loop it would read one amount only and use it n times.",
        7: "A counter grows by 1, whatever the amount is.",
        8: "Not inside the `if`, so every amount is added. Move it four spaces to the right and small amounts are lost.",
    },
    predict=("After the amounts 12, 5 and 20, what are count and total?",
             "count is 2 and total is 37."),
    blanks=[(3, "0", "What is the total before you have read anything?"),
            (7, "count + 1", "By how much does a counter grow?"),
            (8, "total + value", "What does the running total gain on this turn?")],
    mistake=("""
    n = int(input())
    count = 0
    total = 0
    for turn in range(n):
        value = int(input())
        if value > 10:
            count = count + value
        total = total + value
    print(count)
    print(total)
    """, "It shows 32 and 47. There are only four amounts, so a count of 32 cannot be right.",
             "A counter goes up by 1 for each hit: `count = count + 1`."),
    checks=[
        ("Why are `count` and `total` set to 0 before the loop?", ["Python requires every number to start at 0", "Before anything is read, the correct count and total are 0", "It makes the loop faster"], 1,
         "The claim \"right for everything read so far\" has to be true at the start as well."),
        ("What values does `turn` take in `for turn in range(3)`?", ["1, 2, 3", "0, 1, 2", "0, 1, 2, 3"], 1,
         "`range(3)` gives three values and starts at 0. The number 3 itself is not included."),
        ("The amounts are −4 and 6. What is the total?", ["2", "10", "6"], 0,
         "Adding a negative amount makes the total smaller: 0 − 4 + 6 is 2."),
    ],
    exit="B00-E07", transfer="B00-E19",
    card=("What is the difference between a counter and an accumulator, and what do both need?",
          "A counter grows by 1 per hit. An accumulator grows by the value itself. Both must be set before the loop, usually to 0."),
    glossary={
        "counter": "a number that goes up by 1 each time something happens",
        "accumulator": "a number that collects values one after another; also called a running total",
        "for": "the Python word that repeats lines a known number of times",
        "range": "range(n) gives the n whole numbers from 0 to n − 1",
    },
)

lesson(
    id="B00-L08", title="Positions in a list, and the list with nothing in it", skill="sequence-positions", minutes=11, prereqs=["B00-L07"],
    objective="Split a line into words, reach any word by its position, and handle a line without words.",
    retrieve=("Which values does `range(4)` give?", "0, 1, 2 and 3. It starts at 0 and leaves out 4."),
    first="""
    Picture a row of lockers. To reach one, you say how far it is from the start of the row. The first locker is 0 steps away. The next one is 1 step away. In a row of three, the last locker is 2 steps away.

    A **list** is such a row of values. The number of steps from the start is the **position**, also called the *index*. So the first position is 0, not 1.

    An empty row is possible too. It has no first locker and no last one.

    With real lockers you would see that and stop. A program that asks for a locker that is not there ends with an error.
    """,
    build="""
    `input()` gives a whole line as one text. `.split()` cuts it at the spaces and gives a list of words. `len(words)` tells how many there are.

    The line is `red green blue`:

    | position | 0 | 1 | 2 |
    |---|---|---|---|
    | word | red | green | blue |

    There are 3 words, and the last position is 2. In general the last position is `size - 1`.

    `words[1]` means: the word at position 1. That is green.

    | position | `position < size` | Shown |
    |---|---|---|
    | 0 | yes | 0 red |
    | 1 | yes | 1 green |
    | 2 | yes | 2 blue |
    | 3 | no | loop ends |

    What stays true: inside the loop, `position` is at least 0 and at most `size - 1`. So `words[position]` always exists.

    1. Read the line and split it.
    2. If the size is 0, say so.
    3. Otherwise go through the positions 0, 1, … up to `size - 1`.
    """,
    reason="""
    **Why it is correct:** the loop begins at 0 and goes up by 1, so no position is skipped. It ends as soon as `position` equals `size`. That is the first position that does not exist.

    **Why it stops:** the position grows by 1 each turn and the size does not change.

    **Cost:** one turn per word. Reaching `words[position]` takes the same time for the first word and for the thousandth.

    **The empty case:** for an empty line, `.split()` gives a list with no words. Its size is 0. There is no `words[0]`, and asking for it stops the program with an `IndexError`. Check the size first. This one check prevents a whole family of crashes.

    **A Python speciality:** `words[-1]` means the last word. It is short and useful, but it needs a word too. On an empty list it is the same error. A wrong calculation that gives −1 will also not be noticed. It silently picks the last word.

    **Another way:** `for word in words:` goes through the words without positions. Use it when the position does not matter.

    **Other languages:** Rust stops with a clear message when a position does not exist. C++ with `words[3]` may read whatever is in memory there and carry on.
    """,
    code="""
    words = input().split()
    size = len(words)
    print("words: " + str(size))
    if size == 0:
        print("nothing to list")
    else:
        position = 0
        while position < size:
            print(str(position) + " " + words[position])
            position = position + 1
    """,
    stdin="red green blue\n",
    lines={
        1: "Takes the line and cuts it at the spaces. For an empty line the result is a list with no words.",
        2: "The number of words. The last position is one less than this.",
        4: "Handles the empty line before any position is used.",
        7: "The first position is 0. Start at 1 and red is missing.",
        8: "`<` and not `<=`: position 3 does not exist in a list of three words.",
        9: "Square brackets pick the word at that position. The position is a number, so it needs `str` before joining.",
    },
    predict=("The line is `red green blue`. What does `words[2]` give?", "blue. Positions start at 0, so position 2 is the third word."),
    blanks=[(2, "len", "Which word gives the number of items?"), (7, "0", "How many steps from the start is the first word?"),
            (8, "<", "Is there a word at position `size`?")],
    mistake=("""
    words = input().split()
    size = len(words)
    print("words: " + str(size))
    if size == 0:
        print("nothing to list")
    else:
        position = 0
        while position <= size:
            print(str(position) + " " + words[position])
            position = position + 1
    """, "All three words are shown, and then the program stops with `IndexError: list index out of range`. It asked for position 3.",
             "The last position is `size - 1`. Continue only while `position < size`."),
    checks=[
        ("A list has 5 words. What is the position of the last one?", ["4", "5", "6"], 0, "The positions are 0, 1, 2, 3 and 4."),
        ("What does `len(words)` give for an empty input line, after splitting?", ["0", "1", "an error"], 0,
         "There are no words, so the length is 0. Asking for the length is always safe. Asking for `words[0]` is not."),
        ("`words` is `red green blue`. What does `words[-1]` give in Python?", ["an error", "blue", "red"], 1,
         "Python counts −1 from the end. It is useful when you mean it and confusing when it comes from a wrong calculation."),
    ],
    exit="B00-E08", transfer="B00-E20",
    card=("A list has `size` items. What are the first and the last position, and what do you check first?",
          "0 and `size - 1`. Check that size is not 0, because an empty list has no positions at all."),
    glossary={
        "list": "a row of values kept in order",
        "position": "how many steps an item is from the start of a list; the first position is 0; also called index",
        "split": "to cut a text at its spaces into a list of words",
        "len": "gives the number of items in a list or characters in a text",
        "IndexError": "the error Python shows when a position does not exist",
    },
)

lesson(
    id="B00-L09", title="Give an answer back instead of showing it", skill="return-vs-print", minutes=11, prereqs=["B00-L08"],
    objective="Write a small function that returns a result, call it twice with different values, and calculate with both results.",
    retrieve=("In `size = len(words)`, what happens to the answer that `len` gives?",
              "It is stored under the name `size`, and you can use it again later."),
    first="""
    You ask two helpers how long a trip takes. The first shouts the answer across the room. The second hands you a slip of paper with the answer on it. Everyone heard the first one, but only the slip can be put into your next calculation.

    Shouting is `print`. Handing over the slip is `return`.

    A **function** is a small helper with a name. You give it values, it does its work, and it can give one result back. You have used functions already: `len`, `int` and `str`.

    One difference: a helper gets tired or remembers you. A function starts fresh on every call and knows only what you give it.
    """,
    build="""
    `def` introduces your own function. The names in the brackets are its **parameters**: empty seats for the values it will get. The values you put in when you **call** it are the **arguments**.

    The function here turns hours and minutes into minutes. The sign `*` multiplies.

    | Call | hours | minutes | returned value |
    |---|---|---|---|
    | `total_minutes(2, 10)` | 2 | 10 | 130 |
    | `total_minutes(0, 45)` | 0 | 45 | 45 |

    | After line | film | walk |
    |---|---|---|
    | 5 | 130 | – |
    | 6 | 130 | 45 |

    What stays true: the call `total_minutes(2, 10)` can be replaced by the value 130 wherever it stands.

    1. Name the job and the values it needs.
    2. Work out the result inside the function.
    3. `return` it.
    4. Call the function and store what comes back.
    5. Print outside the function.

    Writing the function does not run it. Its lines wait until the first call.
    """,
    reason="""
    **Why it is correct:** 1 hour is 60 minutes, so `hours * 60 + minutes` is the whole duration. That holds for any two values. So both calls are right for the same reason, and you check the formula only once.

    **Why it stops:** `return` ends the function at once and goes back to the place of the call. Lines after it are not reached.

    **Cost:** each call takes a multiplication and an addition. The parameters disappear when the call ends.

    **Edge case:** a function without `return` gives back the special value `None`, which means "nothing". `None + None` is an error, and `print(None)` shows the word None. When you see None in your output, look for a missing `return`.

    **Order matters:** `total_minutes(10, 2)` is a different question from `total_minutes(2, 10)`. The first argument goes to the first parameter.

    **Another way:** write the formula twice. For one line that is fine. Once the rule changes, you have to find and change every copy.

    **Other languages:** in C++ and Rust you state the kind of the result in advance. Forgetting to return a value is then mostly reported before the program runs.
    """,
    code="""
    def total_minutes(hours, minutes):
        result = hours * 60 + minutes
        return result

    film = total_minutes(2, 10)
    walk = total_minutes(0, 45)
    print(film)
    print(walk)
    print("together: " + str(film + walk))
    """,
    lines={
        1: "Gives the job a name and two seats for values. Nothing is calculated yet.",
        2: "Uses whatever values this call brought along. The function does not know about films or walks.",
        3: "Hands the result back to the place of the call. Without this line both names below would hold None.",
        5: "The call runs lines 2 and 3 with hours = 2 and minutes = 10. The name `film` gets the returned 130.",
        6: "The same function with other values. The first result is not affected.",
        9: "Possible only because both results came back as numbers.",
    },
    predict=("What does the last line show?", "together: 175, because 130 + 45 is 175."),
    blanks=[(3, "return", "Which word hands the result back?"), (6, "0, 45", "The walk takes no full hour and 45 minutes. Mind the order.")],
    mistake=("""
    def total_minutes(hours, minutes):
        result = hours * 60 + minutes
        print(result)

    film = total_minutes(2, 10)
    walk = total_minutes(0, 45)
    print(film)
    print(walk)
    print("together: " + str(film + walk))
    """, "It shows 130 and 45, then None twice, and then stops with a `TypeError`. The numbers were shown but never handed over.",
             "Replace `print(result)` inside the function with `return result`."),
    checks=[
        ("A function prints 7 but has no return. What is stored by `x = f()`?", ["7", "None", "the text \"7\""], 1,
         "Showing a value and giving it back are different things. Without return the call gives None."),
        ("When do the lines inside `def` run?", ["When Python reads the def", "Each time the function is called", "Once, at the end of the program"], 1,
         "`def` only stores the recipe. Every call carries it out with new values."),
        ("In `total_minutes(3, 5)`, which value does the parameter `minutes` get?", ["3", "5", "8"], 1,
         "Arguments go to parameters in order. The second argument goes to the second parameter."),
    ],
    exit="B00-E25", transfer="B00-E21",
    card=("What is the difference between `print(x)` and `return x` inside a function?",
          "`print` shows x on the screen. `return` ends the function and hands x to the caller, who can store it or calculate with it."),
    glossary={
        "function": "a named piece of program that takes values and can give one result back",
        "def": "the Python word that introduces your own function",
        "parameter": "a name in the def line that receives a value on each call",
        "argument": "the value you put in the brackets when you call a function",
        "call": "to run a function by writing its name with brackets",
        "return": "ends a function and hands a value back to the place of the call",
        "None": "Python's value for \"nothing\"; what a function gives back when it has no return",
    },
)

lesson(
    id="B00-L10", title="Find the first moment something is wrong", skill="first-wrong-state", minutes=12, prereqs=["B00-L09"],
    objective="Compare a program's values with values worked out by hand, turn by turn, and name the first turn where they differ.",
    retrieve=("What is the difference between `print` and `return`, and which of them lets you look inside a running loop?",
              "`print` shows a value, `return` hands it back. A print inside the loop shows the values on every turn."),
    first="""
    You follow a recipe and the cake is flat. Tasting the finished cake again does not help. You go back step by step and ask at each one: was it still right here? The first step where the answer is no is the place to look. Everything after it may only be a consequence.

    A mistake in a program is called a **bug**. Looking for it is **debugging**.

    The **state** is the set of all values at one moment. We search for the first wrong state, not for the first strange output.

    With a cake you cannot go back in time. With a program you can. Run it again and it does the same thing, as often as you like.
    """,
    build="""
    The program adds up the climbs 5, 3 and 8. First we work out *by hand* what the total should be after each turn: 5, 8, 16. Then we let the program check itself.

    | position | climb | expected total | total | |
    |---|---|---|---|---|
    | 0 | 5 | 5 | 5 | ok |
    | 1 | 3 | 8 | 8 | ok |
    | 2 | 8 | 16 | 16 | ok |

    New here: `[5, 3, 8]` writes a list directly into the program, with commas. `!=` means "is not equal to". `break` leaves the loop at once.

    What stays true: when turn k begins, all states before turn k were right. So a difference found now was made in *this* turn.

    1. Pick a small input for which you can work out everything on paper.
    2. Write down the expected value after each turn, before you look at the program's values.
    3. Compare turn by turn.
    4. Stop at the first difference.
    5. Read only the lines that ran in that turn.
    6. Change one thing and compare again from the start.
    """,
    reason="""
    **Why the first difference is the right place:** before that turn, every value was correct. After it, one is wrong. So the lines of that turn, working on correct values, produced the mistake. Later differences may have inherited it.

    **Why looking at the final answer is not enough:** suppose the program uses `climbs[position - 1]`. It then adds 8, 5 and 3. The final total is 16, exactly as expected. But the total after the first turn is 8 instead of 5. With other rules or another stopping point, this bug would show itself. The states told you today.

    **Cost:** one extra comparison per turn. For long inputs you cannot write down every state by hand. That is why the input should be small.

    **Edge case:** if all states are right and the output is still wrong, the mistake is before the loop or after it. Look at the start values and at the last print.

    **Another way:** read the program and think. That is quick when you are lucky. When you have read it twice without finding anything, compare states instead.

    **Other languages:** the method is the same everywhere. In this example C++ would read outside the list at position −1, and Rust would stop. Python silently takes the last item.
    """,
    code="""
    climbs = [5, 3, 8]
    expected = [5, 8, 16]
    total = 0
    for position in range(len(climbs)):
        total = total + climbs[position]
        if total != expected[position]:
            print("first wrong state at turn " + str(position) + ": " + str(total))
            break
        print("turn " + str(position) + " ok: " + str(total))
    print("final total: " + str(total))
    """,
    lines={
        2: "Worked out by hand, before running anything. Copy these values from the program and the check proves nothing.",
        5: "The line under suspicion. If a difference appears, this is the only line that changed the total in that turn.",
        6: "Compares the state after this turn with the state on paper.",
        8: "Stops at the first difference. Without it, the later turns would fill the screen with consequences of the same mistake.",
        9: "Shows how far everything was right. That tells you which lines you need not suspect.",
    },
    predict=("If line 5 used `climbs[position - 1]`, at which turn would the first difference appear?",
             "At turn 0. Position −1 is the last item, so the total becomes 8 instead of 5."),
    blanks=[(6, "!=", "You are looking for a difference. Which sign means \"is not equal to\"?"),
            (8, "break", "Which word leaves the loop at once?")],
    mistake=("""
    climbs = [5, 3, 8]
    expected = [5, 8, 16]
    total = 0
    for position in range(len(climbs)):
        total = total + climbs[position - 1]
        if total != expected[position]:
            print("first wrong state at turn " + str(position) + ": " + str(total))
            break
        print("turn " + str(position) + " ok: " + str(total))
    print("final total: " + str(total))
    """, "It reports `first wrong state at turn 0: 8`. Without the comparison, the final total would have been 16, and nobody would have noticed.",
             "The first turn must use position 0, so write `climbs[position]`. Then compare again from the start."),
    checks=[
        ("The values are right after turns 0, 1 and 2 and wrong after turn 3. Where do you look first?", ["At the last line of the program", "At the lines that ran in turn 3", "At turn 0, because everything starts there"], 1,
         "Turn 3 began with correct values and ended with a wrong one. So the mistake happened there."),
        ("The final answer is right. What does that prove about the states in between?", ["They were all right", "Nothing certain", "They were all wrong"], 1,
         "Mistakes can cancel each other. Adding the right items in the wrong order gives the same total."),
        ("Why write down the expected values before running the program?", ["It makes the program faster", "Otherwise you are tempted to believe whatever the program shows", "Python needs them"], 1,
         "A check is only worth something if it comes from a second source, here from your own calculation."),
    ],
    exit="B00-E26", transfer="B00-E19",
    card=("Your program gives a wrong answer. What do you look for, and why not start at the end?",
          "The first wrong state: the first turn whose values differ from those worked out by hand. Later errors may only be consequences."),
    glossary={
        "bug": "a mistake in a program",
        "debugging": "finding and repairing a bug",
        "break": "leaves the current loop at once",
        "off-by-one": "a bug that does one turn or one position too many or too few",
    },
)
