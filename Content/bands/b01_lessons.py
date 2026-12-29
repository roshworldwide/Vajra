from authoring import lesson

lesson(
    id="B01-L01", title="Read exactly what is given, print exactly what is asked", skill="io-contract", minutes=12, prereqs=["B00-L08"],
    objective="Turn an input description into reading code and produce output that matches the described format character by character.",
    retrieve=("What does `\"7 5 9\".split()` give, and what kind of values are in it?",
              "A list with three texts: 7, 5 and 9. They are not numbers until you convert them."),
    first="""
    You order a cake by form. The form has fixed boxes: size, flavour, date. The baker never sees your face and never asks back. If you write the date into the flavour box, you get a strange cake.

    A program task has the same kind of form. The input section says what stands on which line. The output section says what must come out. We call this the **contract**.

    Take the contract "print the new prices separated by single spaces". The output `7 12 5` keeps it. The output `[7, 12, 5]` breaks it, although every number is right.

    A friendly baker would understand you anyway. A checking program compares characters.
    """,
    build="""
    **Input:** the first line holds two integers, the number of prices n and a surcharge. The second line holds the n prices. **Output:** first n, then all new prices on one line, separated by single spaces.

    The input is `3 2`, then `5 10 3`.

    | Step | Code | Value |
    |---|---|---|
    | take line 1 | `input().split()` | `["3", "2"]` |
    | convert each piece | `map(int, …)` | 3 and 2 |
    | take line 2 | `list(map(int, input().split()))` | `[5, 10, 3]` |
    | build the answers | `raised.append(price + extra)` | `[7, 12, 5]` |
    | print them | `print(*raised)` | `7 12 5` |

    `map(int, pieces)` applies `int` to every piece. `append` adds one item to the end of a list. The star in `print(*raised)` hands over the items one by one, and `print` puts one space between them.

    **Invariant:** before each turn of the loop, `raised` holds the new prices of exactly the prices handled so far, in the same order.

    1. Read the lines in the described order.
    2. Convert what you calculate with.
    3. Calculate without printing.
    4. Print once, in the described form.
    """,
    reason="""
    **Correct:** every line of the contract has one line of code that serves it. The loop handles each price once and keeps the order.

    **Terminates:** the loop has one turn per price.

    **Cost:** O(n) time and O(n) memory, because all new prices are kept until the end. You could print each one at once and keep nothing. Building the line first is easier to check, and one large print is faster than thousands of small ones.

    **Edge cases:** with n = 0 the second line is empty or missing. Look in the contract to see whether that can happen. If the numbers may be spread over several lines, read everything at once with `sys.stdin.read().split()`.

    **Extra words are errors:** `input("How many? ")` prints the question to the output, and the comparison fails. The same goes for "The answer is".

    **Languages:** `std::cin >> x` in C++ skips spaces and line ends, so it does not care how the numbers are spread over lines. Python's `input()` does care. In Rust you usually read all text and cut it with `split_whitespace()`.
    """,
    code="""
    n, extra = map(int, input().split())
    prices = list(map(int, input().split()))
    raised = []
    for price in prices:
        raised.append(price + extra)
    print(n)
    print(*raised)
    """,
    stdin="3 2\n5 10 3\n",
    lines={
        1: "Two values on one line need one `input()` and one `split()`. Calling `int(input())` here stops with a ValueError, because `3 2` is not one number.",
        2: "`list(...)` keeps the numbers, so you can go through them more than once. A bare `map` is used up after one pass.",
        3: "An empty list. It is right for the zero prices handled so far.",
        5: "Adds the new price at the end, so the order of the input is kept.",
        7: "The star prints the items with single spaces between them. Without it Python prints the list itself, with brackets and commas.",
    },
    predict=("What exactly does `print(raised)` show without the star?", "[7, 12, 5], with brackets and commas."),
    blanks=[(1, "input().split()", "Two numbers stand on one line. Take the line and cut it."),
            (2, "map(int, input().split())", "Every piece of the line must become a number."),
            (7, "*raised", "The contract asks for items, not for a list.")],
    mistake=("""
    n, extra = map(int, input().split())
    prices = list(map(int, input().split()))
    raised = []
    for price in prices:
        raised.append(price + extra)
    print(n)
    print(raised)
    """, "The second line reads `[7, 12, 5]`. All values are right, and the answer is still rejected.",
             "Print the items instead of the list: `print(*raised)`."),
    checks=[
        ("A line holds `4 9`. Which code reads both numbers?", ["a = int(input()); b = int(input())", "a, b = map(int, input().split())", "a, b = input()"], 1,
         "There is only one line, so there may be only one `input()`. The pieces are cut and converted."),
        ("The contract says: print the numbers separated by spaces. What does `print(*[1, 2])` give?", ["1 2", "[1, 2]", "12"], 0,
         "The star hands over the items separately, and `print` puts a space between them."),
        ("Why is `input(\"n: \")` a problem in a checked task?", ["It is slower", "The text `n: ` becomes part of the output", "It reads the wrong line"], 1,
         "Everything you print is compared, including questions."),
    ],
    exit="B01-E02", transfer="B01-E21",
    card=("How do you read a line of integers into a list, and how do you print a list as `1 2 3`?",
          "`list(map(int, input().split()))` and `print(*values)`."),
    glossary={
        "contract": "the exact description of what a program receives and what it must produce",
        "map": "applies a function to every item, for example int to every piece of a line",
        "append": "adds one item to the end of a list",
        "whitespace": "characters that show as empty space: spaces, tabs and line ends",
    },
)

lesson(
    id="B01-L02", title="Whole groups and what is left over", skill="integer-division", minutes=14, prereqs=["B01-L01"],
    objective="Use quotient and remainder to split an amount into groups, and predict both for negative numbers in Python, C++ and Rust.",
    retrieve=("You take 3 litres out of 10 again and again while there is enough. How often can you do it, and what is left?",
              "Three times, and 1 litre is left. That is 10 = 3 · 3 + 1."),
    first="""
    You pack 17 eggs into boxes of 6. You fill 2 boxes, and 5 eggs are left over. Two answers come from one question.

    Python has a sign for each of them. `17 // 6` is 2, the **quotient**: the number of full boxes. `17 % 6` is 5, the **remainder**: the eggs left over.

    The two always fit together: 2 boxes of 6, plus 5, is 17 again.

    Eggs stop being helpful below zero. Nobody packs −7 eggs. But a clock moved back by 7 hours, or a temperature of −7, is quite normal. There you need a rule, and programming languages do not all choose the same one.
    """,
    build="""
    **Input:** a duration in seconds. **Output:** full minutes and remaining seconds, then a table for signed numbers.

    For 135 seconds, `135 // 60` is 2 and `135 % 60` is 15. So it is 2 minutes and 15 seconds.

    Now the negative numbers. The equation `q · b + r = a` holds everywhere. The question is how q is rounded.

    | a, b | a / b exactly | Python `//`, `%` | C++ and Rust `/`, `%` |
    |---|---|---|---|
    | 7, 3 | 2.33 | 2, 1 | 2, 1 |
    | −7, 3 | −2.33 | −3, 2 | −2, −1 |
    | 7, −3 | −2.33 | −3, −2 | −2, 1 |

    Python rounds the quotient *down*, towards minus infinity. This is called **floor**. C++ and Rust cut off the fraction, which moves towards zero.

    **Invariant to remember:** in Python, `a % b` has the sign of b. For b > 0 it is always between 0 and b − 1. That makes it right for clocks, weekdays and circles.

    1. Decide what one group is.
    2. The quotient counts the groups, the remainder is the place inside a group.
    3. If a can be negative, test −1. It should land in the group before zero, at the last place.
    """,
    reason="""
    **Correct:** for a positive b there is exactly one pair q, r with a = q·b + r and 0 ≤ r < b. Python's `//` and `%` give this pair. If there were two pairs, their remainders would differ by a multiple of b, and that does not fit between 0 and b − 1.

    **Cost:** O(1) for numbers of ordinary size. You could also subtract b again and again. For a = 1,000,000,000 and b = 1 that is a billion turns.

    **Edge cases:** dividing by 0 is an error in all three languages. If a is smaller than b and not negative, the quotient is 0 and the remainder is a.

    **A trap:** `int(a / b)` looks similar, but `/` produces a decimal number with about 16 reliable digits. For `10**17 + 1` divided by 1 it already gives a wrong last digit. It also cuts towards zero instead of down.

    **Languages:** for a remainder that is never negative, write `((a % b) + b) % b` in C++ when b > 0, and `a.rem_euclid(b)` in Rust, together with `a.div_euclid(b)`. Copying `%` from Python to C++ without a thought is a classic mistake with circular positions.
    """,
    code="""
    seconds = int(input())
    minutes = seconds // 60
    rest = seconds % 60
    print(minutes, "min", rest, "s")
    for a, b in [(7, 3), (-7, 3), (7, -3), (-1, 24)]:
        q = a // b
        r = a % b
        print(a, b, "->", q, r, q * b + r == a)
    """,
    stdin="135\n",
    cpp=r"""
    #include <iostream>
    int main() {
        long long seconds;
        if (!(std::cin >> seconds)) return 1;
        std::cout << seconds / 60 << " min " << seconds % 60 << " s\n";
        const long long pairs[][2] = {{7, 3}, {-7, 3}, {7, -3}, {-1, 24}};
        for (const auto& p : pairs) {
            const long long a = p[0], b = p[1];
            long long q = a / b, r = a % b;           // cut towards zero
            std::cout << a << ' ' << b << " cut " << q << ' ' << r;
            if (r != 0 && (r < 0) != (b < 0)) {       // move to the floor
                --q;
                r += b;
            }
            std::cout << " floor " << q << ' ' << r << '\n';
        }
    }
    """,
    rust=r"""
    fn main() {
        let mut line = String::new();
        std::io::stdin().read_line(&mut line).expect("input");
        let seconds: i64 = line.trim().parse().expect("integer");
        println!("{} min {} s", seconds / 60, seconds % 60);
        for (a, b) in [(7_i64, 3_i64), (-7, 3), (7, -3), (-1, 24)] {
            // `/` and `%` cut towards zero; the euclid pair keeps the remainder at 0 or above.
            println!("{a} {b} cut {} {} euclid {} {}", a / b, a % b, a.div_euclid(b), a.rem_euclid(b));
        }
    }
    """,
    lines={
        2: "Counts the full minutes. A single `/` would give 2.25, and nobody has asked for a quarter of a minute.",
        3: "The seconds that did not fill a minute. For any amount of 0 or more this lies between 0 and 59.",
        5: "Four pairs with different signs. The last one asks: which hour is one hour before midnight?",
        8: "Checks the equation q · b + r = a for each pair. It holds for every sign, and it is how you find a forgotten rule again.",
    },
    predict=("What do `-1 // 24` and `-1 % 24` give in Python?",
             "−1 and 23. One hour before midnight is hour 23 of the day before."),
    blanks=[(2, "//", "Which sign gives the number of full groups?"), (3, "%", "Which sign gives what is left over?"),
            (8, "q * b + r", "Put the groups and the rest back together.")],
    mistake=("""
    seconds = int(input())
    minutes = seconds // 60
    rest = seconds % 60
    print(minutes, "min", rest, "s")
    for a, b in [(7, 3), (-7, 3), (7, -3), (-1, 24)]:
        q = int(a / b)
        r = a % b
        print(a, b, "->", q, r, q * b + r == a)
    """, "The line for 7 and 3 is right. The lines with different signs end in False: for −7 and 3 the quotient is −2, but the remainder 2 belongs to the quotient −3.",
             "Take both values from the same rule: `a // b` together with `a % b`."),
    checks=[
        ("What is `-7 // 2` in Python?", ["-3", "-4", "-3.5"], 1, "The exact value is −3.5, and floor goes down to −4."),
        ("What does `-7 % 5` give in C++?", ["3", "-2", "2"], 1, "C++ cuts −1.4 to −1, so the remainder is −7 − (−5) = −2. In Python it would be 3."),
        ("Today is weekday 2 of 0 to 6. Which weekday was it 5 days ago?", ["(2 - 5) % 7, so 4", "(2 - 5) % 7, so -3", "2 - 5 // 7, so 2"], 0,
         "−3 % 7 is 4 in Python, because the remainder has the sign of 7."),
    ],
    exit="B01-E03", transfer="B01-E21",
    card=("What do `-7 // 3` and `-7 % 3` give in Python, and what do `-7 / 3` and `-7 % 3` give in C++ and Rust?",
          "Python: −3 and 2, rounded down. C++ and Rust: −2 and −1, cut towards zero. In both cases q · 3 + r = −7."),
    glossary={
        "quotient": "how many whole groups fit",
        "remainder": "what is left after taking out the whole groups",
        "floor": "rounding down to the next whole number, also for negative values: −2.33 becomes −3",
    },
)

lesson(
    id="B01-L03", title="Say a rule exactly with and, or, not", skill="boolean-logic", minutes=14, prereqs=["B01-L02"],
    objective="Translate a rule in words into one condition, place the brackets correctly, and form its exact opposite.",
    retrieve=("When is `a and b` true, and when is `a or b` true?",
              "`and` is true only if both parts are true. `or` is true if at least one part is."),
    first="""
    A museum says: *You need a ticket, and you must be 12 or older or come with an adult.* A 9-year-old with an adult but without a ticket stands at the door. May the child enter? No, because the ticket is always needed.

    You heard the pause after "ticket" and grouped the words correctly. A program hears no pauses. It needs brackets: ticket and (12 or older, or with an adult).

    A value that is either true or false is called a **boolean**. In Python the two are written `True` and `False`.

    Everyday language is loose in another place too. "Tea or coffee?" usually means only one of them. In a program, `or` is also true when both are true.
    """,
    build="""
    **Input:** three integers: age, ticket (1 or 0), with an adult (1 or 0). **Output:** `enter` or `stay out`, then a check of the opposite rule.

    | age | ticket | adult | 12 or older | inner bracket | may enter |
    |---|---|---|---|---|---|
    | 9 | 0 | 1 | no | yes | no |
    | 9 | 1 | 1 | no | yes | yes |
    | 9 | 1 | 0 | no | no | no |
    | 30 | 1 | 0 | yes | yes | yes |

    Python works out `not` first, then `and`, then `or`. So `a and b or c` means `(a and b) or c`.

    The **opposite** of a rule follows a pattern, known as De Morgan's laws:

    - not (a and b) is the same as (not a) or (not b)
    - not (a or b) is the same as (not a) and (not b)

    Each part flips, and the word between the parts flips too. The opposite of `age >= 12` is `age < 12`, not `age <= 12`.

    1. Give each basic question a name.
    2. Combine the names, with a bracket around everything that belongs together.
    3. Fill in the table for all combinations.
    4. If you need the opposite, flip the parts and the word.
    """,
    reason="""
    **Correct:** a rule built from three yes-or-no questions has only 8 combinations. If the condition gives the right answer for all of them, it is right, and nothing is left to doubt. That is a proof by checking all cases.

    **Cost:** O(1). Python also stops early: in `a and b` it does not look at b if a is false. This is called **short-circuit**, and it is useful as protection. `n > 0 and total / n > 5` never divides by zero. With the two parts exchanged, it does.

    **Counterexample for missing brackets:** 9 years old, no ticket, with an adult. `ticket and older or adult` lets this child in.

    **Trap:** `if x == 1 or 2:` is always true. Python reads it as `(x == 1) or (2)`, and any number other than 0 counts as true. Write `x == 1 or x == 2`, or `x in (1, 2)`.

    **Alternative:** several `if` lines with an early answer. That is often easier to read for long rules. One condition is easier to negate.

    **Languages:** C++ and Rust write `&&`, `||` and `!`. C++ accepts `x == 1 || 2` with at most a warning. Rust refuses it, because 2 is not a boolean. In C++, `0 < x < 10` compiles and is always true. In Python the same line means what you expect.
    """,
    code="""
    age, ticket, adult = map(int, input().split())
    has_ticket = ticket == 1
    old_enough = age >= 12
    with_adult = adult == 1
    may_enter = has_ticket and (old_enough or with_adult)
    refused = not has_ticket or (not old_enough and not with_adult)
    if may_enter:
        print("enter")
    else:
        print("stay out")
    print("opposite is exact:", refused == (not may_enter))
    """,
    stdin="9 0 1\n",
    lines={
        2: "`ticket == 1` is a question, and its answer True or False gets a name. The rule below then reads like the sentence on the sign.",
        3: "12 itself counts as old enough. With `>` a 12-year-old would be treated like a child.",
        5: "The brackets group the two ways of being allowed without help. Remove them and an adult alone opens the door.",
        6: "The opposite by De Morgan: each part is flipped, `and` becomes `or`, and `or` becomes `and`.",
        11: "Compares both rules for this input. For a full proof you would run all eight combinations.",
    },
    predict=("The input is `9 0 1`: 9 years old, no ticket, with an adult. What is printed on the first line?",
             "stay out. Without a ticket the first part of `and` is false, and nothing after it can change that."),
    blanks=[(5, "(old_enough or with_adult)", "Which two reasons replace each other? They belong in brackets."),
            (6, "and", "In the opposite of an `or`, which word stands between the parts?")],
    mistake=("""
    age, ticket, adult = map(int, input().split())
    has_ticket = ticket == 1
    old_enough = age >= 12
    with_adult = adult == 1
    may_enter = has_ticket and old_enough or with_adult
    refused = not has_ticket or (not old_enough and not with_adult)
    if may_enter:
        print("enter")
    else:
        print("stay out")
    print("opposite is exact:", refused == (not may_enter))
    """, "The child without a ticket may enter, and the last line reports False. Python grouped it as (ticket and old enough) or adult.",
             "Put brackets around what belongs together: `has_ticket and (old_enough or with_adult)`."),
    checks=[
        ("What is the opposite of `x > 3 and x < 8`?", ["x < 3 and x > 8", "x <= 3 or x >= 8", "x <= 3 and x >= 8"], 1,
         "Both parts flip, and `and` becomes `or`. No number is at most 3 and at least 8 at the same time."),
        ("When is `if day == 6 or 7:` true?", ["Only for 6 and 7", "Only for 6", "Always"], 2,
         "It is read as `(day == 6) or 7`, and 7 counts as true."),
        ("Which condition is safe for n = 0?", ["total / n > 5 and n > 0", "n > 0 and total / n > 5", "Both are safe"], 1,
         "`and` works from left to right and stops at the first false part. So the division is never reached."),
    ],
    exit="B01-E04", transfer="B01-E20",
    card=("How do you form the opposite of `a and b`, and how do you form the opposite of `a or b`?",
          "not a **or** not b, and not a **and** not b. Flip each part and flip the word between them."),
    glossary={
        "boolean": "a value that is either True or False",
        "precedence": "which operation is worked out first: not, then and, then or",
        "short-circuit": "and / or stop as soon as the answer is certain and skip the rest",
        "De Morgan's laws": "the two rules for the opposite of an and and of an or",
    },
)

lesson(
    id="B01-L04", title="Walk through a text, one character at a time", skill="string-walk", minutes=14, prereqs=["B01-L03"],
    objective="Go through a text once while remembering the previous character, and tell characters from bytes.",
    retrieve=("You count the evenings that were better than the evening before. What do you have to remember on each turn?",
              "The value of the evening before. At the end of the turn, today's value takes its place."),
    first="""
    Beads slide along a string past your thumb, one at a time. You want to know how often two equal beads follow each other. You do not have to remember the whole string. The bead you felt just before is enough.

    A text is such a string of **characters**: letters, digits, spaces and other signs. `for ch in text:` gives you one after another.

    The first bead has no bead before it. So your memory needs a start value that is equal to no bead at all.

    Beads are easy to tell apart. Text is trickier: `é` may be stored as one character, or as an `e` followed by a separate accent. Both look the same on the screen.
    """,
    build="""
    **Input:** one line of text. **Output:** the number of characters, the number of bytes in the usual UTF-8 storage form, and how many characters are equal to the one directly before them.

    A walk over `coffee`:

    | ch | previous | equal? | doubles |
    |---|---|---|---|
    | c | (empty) | no | 0 |
    | o | c | no | 0 |
    | f | o | no | 0 |
    | f | f | yes | 1 |
    | e | f | no | 1 |
    | e | e | yes | 2 |

    **Invariant:** at the start of each turn, `previous` is the character directly before `ch`, and `doubles` is right for everything before `ch`.

    1. Set `previous` to the empty text `""`. No character equals it.
    2. For each character: compare it with `previous`, count if they are equal.
    3. Then store the character as the new `previous`, in every turn.

    `doubles += 1` is short for `doubles = doubles + 1`.

    `ord("a")` gives the number of a character, here 97, and `chr(97)` gives the character back. The letters a to z have neighbouring numbers. So `ord(ch) - ord("a")` tells you the place of a letter in the alphabet, starting at 0.
    """,
    reason="""
    **Correct:** every character except the first is compared once with its direct neighbour on the left. The first one is compared with the empty text and never counts.

    **Terminates:** one turn per character.

    **Cost:** O(L) time for L characters, and O(1) memory besides the text itself. Building a new text with `result += ch` in a loop can copy it again and again. For long texts, collect the pieces in a list and call `"".join(pieces)` once.

    **Edge case:** the empty line. The loop does not run, and all three answers are 0. A program that starts with `previous = text[0]` crashes there.

    **Bytes are not characters:** `é` takes 2 bytes in UTF-8, and many emoji take 4. `len(text)` counts characters, more exactly *code points*. What a reader sees as one sign can even consist of several code points.

    **Alternative:** go through the positions and compare `text[i]` with `text[i - 1]`, starting at i = 1. Start at 0 and Python compares the first character with the last one, without any error.

    **Languages:** a C++ `std::string` and `s[i]` work in bytes. In Rust, `s.len()` counts bytes, `s.chars()` walks over characters, and `s[i]` does not even compile.
    """,
    code="""
    text = input()
    previous = ""
    doubles = 0
    for ch in text:
        if ch == previous:
            doubles += 1
        previous = ch
    print(len(text), "characters")
    print(len(text.encode("utf-8")), "bytes")
    print(doubles, "doubled")
    """,
    stdin="entrée coffee\n",
    lines={
        2: "The empty text equals no character, so the first one is never counted. `text[0]` as a start value would count it, and crash on an empty line.",
        4: "Hands out the characters from left to right. No positions are needed.",
        7: "Must run on every turn. Indent it into the `if` and it never changes, because the first comparison is always false.",
        9: "Translates the text into the bytes that would be stored in a file. The é needs two of them.",
    },
    predict=("The text is `entrée coffee`. How many bytes does it have if it has 13 characters?",
             "14, because é takes two bytes and every other character here takes one."),
    blanks=[(2, '""', "Which text is equal to no character at all?"), (5, "ch == previous", "Which two characters do you compare?"),
            (7, "previous = ch", "What must be remembered for the next turn?")],
    mistake=("""
    text = input()
    doubles = 0
    for i in range(len(text)):
        if text[i] == text[i - 1]:
            doubles += 1
    print(len(text), "characters")
    print(len(text.encode("utf-8")), "bytes")
    print(doubles, "doubled")
    """, "It reports 3 doubled characters instead of 2. For i = 0, `text[-1]` is the last character, and the text begins and ends with e.",
             "Start at the second character with `range(1, len(text))`, or remember the previous character."),
    checks=[
        ("What does `len(\"né\".encode(\"utf-8\"))` give if é is a single character?", ["2", "3", "4"], 1, "n takes one byte and é takes two."),
        ("The line `previous = ch` is indented into the `if`. What happens for `aabb`?", ["It counts 2", "It counts 0", "It crashes"], 1,
         "`previous` stays empty for ever, because the condition is never true, so nothing updates it."),
        ("What is `chr(ord(\"a\") + 2)`?", ["a2", "c", "99"], 1, "The numbers of the letters follow each other: 97 is a, 99 is c."),
    ],
    exit="B01-E05", transfer="B01-E21",
    card=("You compare each character with the one before it. What is a safe start value, and when do you update it?",
          "The empty text `\"\"`, because it equals no character. Update it at the end of every turn, not only after a hit."),
    glossary={
        "character": "one sign of a text; Python counts code points",
        "code point": "the number that Unicode gives to a character, for example 97 for a",
        "byte": "the unit in which memory and files are measured; it can hold 256 different values",
        "UTF-8": "the most common way to store text; a character takes 1 to 4 bytes",
    },
)

lesson(
    id="B01-L05", title="Keep the best value seen so far", skill="running-extreme", minutes=12, prereqs=["B01-L04"],
    objective="Find the largest value of a list and the first place where it appears, with a start value that is always legal.",
    retrieve=("Before a loop that adds up values, the total is 0. Why is that right?",
              "The sum of no values is 0. The start value must be true before anything has been read."),
    first="""
    You walk along a row of sunflowers and want to find the tallest. You tie a ribbon to the first one. At every taller flower you move the ribbon. At the end of the row the ribbon marks the answer, although you never saw all the flowers at once.

    The ribbon marks the best *so far*. Such a value is called a **running maximum**.

    If two flowers are equally tall, the ribbon stays where it is, because you move it only for a taller one. So you find the first of the tallest.

    The comparison stops at an empty garden. There is no flower for the ribbon, and there is no largest value of nothing.
    """,
    build="""
    **Input:** n, then n integers. **Output:** the largest value and the number of its first place, counted from 1.

    The values are −4, 2, 7, 1, 7, 3.

    | i | values[i] | larger than best? | best | where |
    |---|---|---|---|---|
    | 0 | −4 | start | −4 | 0 |
    | 1 | 2 | yes | 2 | 1 |
    | 2 | 7 | yes | 7 | 2 |
    | 3 | 1 | no | 7 | 2 |
    | 4 | 7 | no, equal | 7 | 2 |
    | 5 | 3 | no | 7 | 2 |

    **Invariant:** after handling position i, `best` is the largest of the values at positions 0 to i, and `where` is the first position with this value.

    1. Take the first value as `best` and set `where` to 0.
    2. Go through the other positions.
    3. If a value is larger, change `best` and `where` together.
    4. Print `best` and `where + 1`.

    `best` and `where` are a pair. Whoever changes one must change the other.
    """,
    reason="""
    **Correct:** with one value the invariant is true. If the next value is larger, it is the new maximum and stands there for the first time. If not, the old maximum still holds. After the last turn, "so far" means the whole list.

    **Cost:** O(n) time and O(1) memory. Less is not possible: skip one value, and it could have been the largest.

    **Counterexample:** starting with `best = 0` gives 0 for the list −5, −2. The number 0 does not even appear in it.

    **Ties:** `>` keeps the first place, `>=` moves on to the last. Neither is wrong in itself. The task decides.

    **Alternatives:** `max(values)` gives the value, and `values.index(best)` the first place. That is two passes and perfectly fine. Writing the loop yourself pays off when you need more in the same pass, for example the largest distance to an earlier maximum.

    **Languages:** instead of a real element you may start with a value smaller than all others: `float("-inf")` in Python, `LLONG_MIN` in C++, `i64::MIN` in Rust. Do not subtract from it, because it overflows. Rust's `iter().max()` gives an `Option`, so the compiler makes you think about the empty list.
    """,
    code="""
    n = int(input())
    values = list(map(int, input().split()))
    best = values[0]
    where = 0
    for i in range(1, n):
        if values[i] > best:
            best = values[i]
            where = i
    print(best, where + 1)
    """,
    stdin="6\n-4 2 7 1 7 3\n",
    lines={
        3: "A real element is always a legal start. With 0 as a start, a list of negative numbers gives a wrong answer.",
        5: "Starts at 1, because position 0 has already been used. Starting at 0 would do no harm, only one needless comparison.",
        6: "`>` leaves ties alone and keeps the first place. `>=` would report place 5.",
        8: "Moves together with `best`. Forget this line and the place always stays 1.",
        9: "Positions start at 0, people count from 1. The conversion belongs in the output and nowhere else.",
    },
    predict=("The value 7 appears at places 3 and 5. Which place is printed, and which sign decides that?",
             "3. The sign `>` moves the ribbon only for a larger value, so the second 7 changes nothing."),
    blanks=[(3, "values[0]", "Which start value is certain to be in the list?"), (6, ">", "Should an equal value replace the first one?"),
            (8, "where = i", "What has to change together with `best`?")],
    mistake=("""
    n = int(input())
    values = list(map(int, input().split()))
    best = values[0]
    where = 0
    for i in range(1, n):
        if values[i] >= best:
            best = values[i]
            where = i
    print(best, where + 1)
    """, "It prints `7 5` instead of `7 3`. The value is right, but the place belongs to the last 7.",
             "Move only for strictly larger values: `values[i] > best`."),
    checks=[
        ("All values are negative and `best` starts at 0. What is printed?", ["The largest value", "0", "The smallest value"], 1,
         "No negative number is larger than 0, so the start value is never replaced."),
        ("You want the *last* place of the largest value. What do you change?", ["`>` to `>=`", "`values[0]` to `values[1]`", "`range(1, n)` to `range(n)`"], 0,
         "With `>=` an equal value also moves the place."),
        ("What is true after half of the loop?", ["best is the largest value of the whole list", "best is the largest value of the part seen so far", "best is about half of the maximum"], 1,
         "The invariant speaks only about values that have been looked at."),
    ],
    exit="B01-E06", transfer="B01-E19",
    card=("With which value do you start a search for the maximum, and what do `>` and `>=` change?",
          "With the first element, because it is always legal. For ties, `>` keeps the first place and `>=` takes the last."),
    glossary={
        "running maximum": "the largest value among those seen so far",
        "tie": "two or more values that are equally good",
        "strictly larger": "larger and not equal",
    },
)

lesson(
    id="B01-L06", title="A loop inside a loop", skill="nested-loops", minutes=14, prereqs=["B01-L05"],
    objective="Use an outer and an inner loop to visit every cell of a grid, place each line in the right loop, and count the steps.",
    retrieve=("In a loop that adds up coins, what goes wrong if `total = 0` stands inside the loop?",
              "The total starts again on every turn, so only the last coin is left."),
    first="""
    A clock has two hands that work together. The minute hand goes all the way round, and only then does the hour hand move on by one. In 3 hours the minute hand makes 3 full rounds.

    A **nested loop** works like that. The inner loop runs completely for every single turn of the outer one.

    With 3 rows and 4 columns, the outer loop picks the row and the inner loop goes through the columns. That makes 3 · 4 = 12 visits.

    The clock misleads you in one point. Its minute hand always makes 60 steps. An inner loop may have a different length each time, for example one step more on every turn.
    """,
    build="""
    **Input:** rows and columns. **Output:** a board where dark squares are `#` and light squares are `.`, then the number of dark squares.

    A square is dark if row + column is even, with both counted from 0.

    | r | c = 0 | c = 1 | c = 2 | c = 3 | line |
    |---|---|---|---|---|---|
    | 0 | # | . | # | . | `#.#.` |
    | 1 | . | # | . | # | `.#.#` |
    | 2 | # | . | # | . | `#.#.` |

    Three places exist for a line of code, and the place decides how often it runs:

    - before both loops: once. Here `dark = 0`.
    - in the outer loop only: once per row. Here `line = ""` and `print(line)`.
    - in the inner loop: once per cell.

    **Invariant:** before the turn (r, c), all rows above r are complete, and `line` holds the first c signs of row r.

    1. For each row: start an empty line.
    2. For each column: choose the sign, attach it, count it if it is dark.
    3. After the inner loop: print the line.
    """,
    reason="""
    **Correct:** every pair (r, c) appears exactly once, because c runs through all columns for each fixed r. The line is started for every row and printed after its last column.

    **Cost:** O(rows · columns) steps. For 1000 by 1000 that is a million, which takes a fraction of a second in Python. For 10,000 by 10,000 it is a hundred million, and in Python that is too slow for most tasks.

    **Pairs:** the same pattern compares every item with every later one: `for i in range(n):` and inside it `for j in range(i + 1, n):`. Starting at i + 1 leaves out comparing an item with itself and seeing each pair twice. That makes n(n − 1)/2 pairs. For 5 items it is 10.

    **Edge case:** with 0 columns the inner loop never runs, and each row prints an empty line.

    **`break` leaves only one loop:** inside the inner loop it ends the row, not the whole search. To leave both, put the loops into a function and use `return`.

    **Languages:** Rust can name a loop and leave it from inside with `break 'outer`. In C++, the order of the two loops matters for speed in large grids, because neighbours in a row lie next to each other in memory. In Python this effect is much smaller.
    """,
    code="""
    rows, cols = map(int, input().split())
    dark = 0
    for r in range(rows):
        line = ""
        for c in range(cols):
            if (r + c) % 2 == 0:
                line += "#"
                dark += 1
            else:
                line += "."
        print(line)
    print(dark, "dark")
    """,
    stdin="3 4\n",
    lines={
        2: "Counts over the whole board, so it is set once, before both loops.",
        4: "A new line for each row. Move it above the outer loop and every row contains all the rows before it.",
        5: "Runs completely for each r. Here it makes 4 turns, 12 in total.",
        6: "The remainder after dividing by 2 tells even from odd. Neighbouring squares always differ.",
        11: "Belongs to the outer loop. One step to the right and a line is printed for every cell. One step to the left and only the last row appears.",
    },
    predict=("How often does line 6 run for 3 rows and 4 columns? And how often does line 11 run?", "12 times and 3 times."),
    blanks=[(4, 'line = ""', "What does each new row start with?"), (5, "range(cols)", "How many squares does one row have?"),
            (6, "(r + c) % 2", "How do you ask whether a sum is even?")],
    mistake=("""
    rows, cols = map(int, input().split())
    dark = 0
    line = ""
    for r in range(rows):
        for c in range(cols):
            if (r + c) % 2 == 0:
                line += "#"
                dark += 1
            else:
                line += "."
        print(line)
    print(dark, "dark")
    """, "The rows get longer: `#.#.`, then `#.#..#.#`, then twelve signs. The count is still right, because it belongs outside.",
             "Whatever belongs to a row must be started again for each row: put `line = \"\"` inside the outer loop."),
    checks=[
        ("How many pairs do `for i in range(6)` and `for j in range(i + 1, 6)` visit?", ["36", "30", "15"], 2, "6 · 5 / 2 = 15. Each pair appears once, and nobody is paired with themselves."),
        ("Where do you put `count = 0` if you want one count per row?", ["Before both loops", "In the outer loop, before the inner one", "In the inner loop"], 1,
         "It must be reset for every row, but not for every cell."),
        ("A `break` stands in the inner loop. What does it end?", ["Both loops", "Only the inner loop", "The program"], 1, "The outer loop goes on with its next turn."),
    ],
    exit="B01-E07", transfer="B01-E21",
    card=("In a nested loop over rows and columns, where does something go that happens once per row, and how do you visit each pair of items once?",
          "In the outer loop, before or after the inner one. For pairs: i from 0, and j from i + 1."),
    glossary={
        "nested loop": "a loop inside another loop; the inner one runs completely for each turn of the outer one",
        "grid": "values arranged in rows and columns",
        "cell": "one place in a grid, given by its row and column",
    },
)

lesson(
    id="B01-L07", title="Choose tests that can fail", skill="test-design", minutes=15, prereqs=["B01-L06", "B00-L09"],
    objective="Put a rule into a function, list the values at its boundaries with expected answers from the rule, and let a program compare them.",
    retrieve=("A rule has a boundary at 120. Which values do you test?",
              "119 and 120, the last value of one group and the first of the next. Often 121 as well."),
    first="""
    You buy a used bicycle. You could look at it for a long time in the sun. It tells you more to brake hard, ride up a hill and shift into the highest gear. You go where a weak part would show itself.

    A **test** is a question to your program for which you already know the answer. A good test is one that a broken program would fail.

    For a rule that changes at 6, the ages 40 and 41 are the sunny car park. The ages 5 and 6 are the hill.

    One thing is different: a bicycle that brakes once may fail tomorrow. A function without memory gives the same answer to the same question every time.
    """,
    build="""
    The rule from the sign: *Under 6 free. From 6 to 17 child ticket. From 18 adult ticket. Ages go from 0 to 120.*

    First find the places where the answer changes. At each of them take the last old value and the first new one. Add the two ends of the legal range.

    | Reason | Value | Expected, from the sign |
    |---|---|---|
    | lower end | 0 | free |
    | just before 6 | 5 | free |
    | at 6 | 6 | child |
    | just before 18 | 17 | child |
    | at 18 | 18 | adult |
    | upper end | 120 | adult |

    The expected answers come from the *sign*, never from the program. Otherwise you only test whether the program agrees with itself.

    **Invariant of the checking loop:** `failed` is the number of cases so far whose answer differs from the expected one.

    1. Put the rule into a function that returns its answer.
    2. Write the cases as pairs: value and expected answer.
    3. Go through the pairs, call the function, compare.
    4. Report every difference with value, expected and actual answer.
    """,
    reason="""
    **Why boundaries:** suppose someone writes `<=` instead of `<`, or 17 instead of 18. Then the answer changes only at the boundary or right next to it. For such a mistake, 5 and 6 or 17 and 18 are enough. A thousand random ages between 20 and 100 never find it.

    **What tests cannot do:** they show that a mistake exists. They do not prove that there is none. A program that contains just your six cases as a table passes them all. Only an argument, or all 121 ages, gives certainty. Here you really could try all 121.

    **Cost:** O(k) calls for k cases. A few well-chosen cases also remain readable. If one fails, you know at once where to look.

    **Alternative:** compare the program with a second, slower and simpler solution on many small random inputs. This also finds mistakes you did not think of. It does not replace the boundary cases, because chance rarely lands on them in a large range.

    **Pure functions:** `ticket` returns a value and prints nothing. That is why it can be tested. A function that prints its answer has to be observed from outside.

    **Languages:** C++ has `assert`, and Rust has `assert_eq!` with `#[test]` built in. The choice of values is the same everywhere, and no tool makes it for you.
    """,
    code="""
    def ticket(age):
        if age < 6:
            return "free"
        if age < 18:
            return "child"
        return "adult"

    cases = [(0, "free"), (5, "free"), (6, "child"),
             (17, "child"), (18, "adult"), (120, "adult")]
    failed = 0
    for age, expected in cases:
        actual = ticket(age)
        if actual != expected:
            failed += 1
            print("FAIL", age, "expected", expected, "got", actual)
    print(len(cases) - failed, "passed,", failed, "failed")
    """,
    lines={
        1: "The rule has a name and can be called with any age. Without the function you would have to restart the program for every test.",
        4: "This line is reached only for ages from 6 up, because the first `return` has already ended the call for the others.",
        8: "Each pair holds a question and the answer from the sign. Copy the answers from the program's output and the test can never fail.",
        13: "Compares what the rule demands with what the function does. No human eye has to look for differences.",
        15: "Reports the value and both answers. A bare \"wrong\" would force you to search all over again.",
    },
    predict=("Someone writes `age <= 18` in line 4. Which of the six cases fails?",
             "Only 18: expected is adult, but the function says child. All other cases still pass."),
    blanks=[(8, '(5, "free")', "Which age is the last free one? Write the pair."), (13, "!=", "When should a failure be reported?")],
    mistake=("""
    def ticket(age):
        if age < 6:
            return "free"
        if age <= 18:
            return "child"
        return "adult"

    cases = [(0, "free"), (5, "free"), (6, "child"),
             (17, "child"), (18, "adult"), (120, "adult")]
    failed = 0
    for age, expected in cases:
        actual = ticket(age)
        if actual != expected:
            failed += 1
            print("FAIL", age, "expected", expected, "got", actual)
    print(len(cases) - failed, "passed,", failed, "failed")
    """, "It reports `FAIL 18 expected adult got child`. Without the case 18, all tests would have passed.",
             "The sign says adult *from* 18, so the child group must end before it: `age < 18`."),
    checks=[
        ("Shipping is free from 50 euros up, in whole euros. Which two values test this boundary best?", ["10 and 90", "49 and 50", "50 and 51"], 1,
         "49 is the last value that still pays, 50 the first that does not. With 50 and 51 both answers are the same."),
        ("All six cases pass. What do you know?", ["The function is right for every age", "The function is right for these six ages", "The function has no bug at the boundaries of any rule"], 1,
         "Tests speak only about the values tried. Everything beyond that needs an argument."),
        ("Where should the expected answers come from?", ["From the first run of the program", "From the description of the rule", "From a test that passed before"], 1,
         "Only an independent source can contradict the program."),
    ],
    exit="B01-E08", transfer="B01-E20",
    card=("Which values belong in a small test list for a rule with several boundaries, and where do the expected answers come from?",
          "For each boundary the last value before it and the first value at it, plus both ends of the legal range. The answers come from the rule, not from the program."),
    glossary={
        "test": "an input together with the answer you expect",
        "expected value": "the answer according to the rule, worked out without the program",
        "test case": "one input with its expected answer; often shortened to case",
        "regression": "something that used to work and is broken after a change",
    },
)
