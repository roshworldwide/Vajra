from authoring import lesson

lesson(
    id="B00-L01", title="Make the computer say something", skill="print-lines", minutes=3,
    objective="Write a program that shows two or three messages in the order you choose, and change a word in it.",
    retrieve=("You send a friend three messages, one after another. In what order do they appear on the friend's screen?",
              "In the order you sent them. A program works the same way: the first line happens first."),
    first="""
    Think of a note for someone who does exactly what each line says, from top to bottom, and never guesses.

    A **program** is that note, written for a computer. Our first note has one kind of instruction: `print`, which means "show this on the screen".

    `print("Ready")` shows the word Ready. The marks `"` around it are **quotes**. They say: this is the exact text to show. The quotes themselves are not shown.

    A helpful person would fix a spelling slip in your note. The computer will not. It shows `Raedy` if you write `Raedy`.
    """,
    build="""
    To **run** a program is to let the computer carry it out. What appears on the screen is the **output**.

    | Line | What the computer does | Screen so far |
    |---|---|---|
    | 1 | shows Good morning | Good morning |
    | 2 | shows Ready | Good morning, Ready |
    | 3 | shows Good night | Good morning, Ready, Good night |

    Each `print` starts its own line on the screen.

    What stays true: after line 2 has run, exactly two messages are on the screen, in the order you wrote them.

    1. Press Run and read the three lines.
    2. Change `Ready` to another word. Keep both quotes.
    3. Run again and find your word in the output.
    4. Move line 3 to the top. Run once more. The screen follows the new order.

    That is the whole loop of programming: change, run, look.
    """,
    reason="""
    **Why the order is certain:** the computer finishes one line before it starts the next. Nothing runs early.

    **Why it stops:** there are three lines, each runs once, and then there is nothing left to do.

    **Cost:** one instruction per message. You will not notice the time.

    **An edge case:** `print("")` has nothing between the quotes, so it shows an empty line. It still takes up a line.

    **When something breaks:** forget a quote and the computer stops and shows an **error message**. That is information, not a verdict on you. It names the line where the computer got confused. Look there first.

    **Another way:** one `print` can hold a longer message. Separate prints are easier to reorder.

    **Other languages:** you will meet C++ and Rust later. They show text too, but they need a few more words around it. The idea is the same.
    """,
    code="""
    print("Good morning")
    print("Ready")
    print("Good night")
    """,
    lines={
        1: "This runs first, so it is the top line of the output. Move it down and the greeting comes late.",
        2: "The quotes mark where the text begins and ends. Change the word between them and only this output line changes.",
        3: "Runs last because it is written last. The computer does not know that night comes after morning. You decide the order.",
    },
    predict=("If you swap the first two lines and press Run, what is the top line of the output?",
             "Ready. The computer follows the order of the lines, not their meaning."),
    blanks=[(2, "print", "Which word tells the computer to show something?"),
            (3, '"Good night"', "Write the exact text to show, with a quote on each side.")],
    mistake=("""
    print("Good morning")
    print(Ready)
    print("Good night")
    """, "Good morning appears, then the program stops with `NameError: name 'Ready' is not defined`. Good night is never shown.",
             "Put quotes around the text: `print(\"Ready\")`. Without quotes the computer thinks Ready is the name of something it should already know."),
    checks=[
        ("What does `print(\"3 cats\")` show?", ["3 cats", "\"3 cats\"", "cats cats cats"], 0,
         "The quotes mark the edges of the text. They are not part of the output, and the 3 is just a character here."),
        ("A program has `print(\"B\")` on line 1 and `print(\"A\")` on line 2. What is the output?", ["A, then B", "B, then A", "BA on one line"], 1,
         "Lines run from top to bottom, and each print starts a new output line. Alphabetical order plays no part."),
    ],
    exit="B00-E01",
    card=("How do you make a Python program show the word Hello, and what do the quotes do?",
          "`print(\"Hello\")`. The quotes mark the exact text to show. They do not appear in the output."),
    glossary={
        "program": "a list of instructions that a computer carries out in order",
        "print": "the Python instruction that shows something on the screen",
        "quotes": "the \" marks that show where a piece of text begins and ends",
        "run": "to let the computer carry out a program",
        "output": "everything a program shows",
        "error message": "what the computer shows when it cannot continue; it names the line where it got stuck",
    },
)

lesson(
    id="B00-L02", title="The text \"2\" is not the number 2", skill="text-vs-number", minutes=8, prereqs=["B00-L01"],
    objective="Predict what `+` produces for two texts and for two numbers, and turn one kind into the other when you need to.",
    retrieve=("What do the quotes in `print(\"Ready\")` tell the computer?",
              "That the characters between them are exact text to show."),
    first="""
    Two house signs show the digit 2. Hold them side by side and you read 22. Now take two apples and two more apples. You have 4.

    The signs are **text**: shapes to be shown. The apples are a **number**: an amount to calculate with.

    A program keeps these two apart. `"2"` with quotes is text. `2` without quotes is a number. Each single thing like this is called a **value**.

    The picture has a limit. You can see whether something is a sign or an apple. On the screen `print("2")` and `print(2)` look the same, so you have to know which kind you have.
    """,
    build="""
    A **name** (programmers also say *variable*) is a label you put on a value so you can use it again. `number = 2` puts the label `number` on the value 2. You write names without quotes.

    The sign `+` does two different jobs:

    | You write | Kind | Result |
    |---|---|---|
    | `"2" + "2"` | text and text | `22`, joined |
    | `2 + 2` | number and number | `4`, added |
    | `"Room " + "2"` | text and text | `Room 2`, joined |
    | `"Room " + 2` | text and number | an error |

    To **convert** is to make a value of the other kind:

    - `str(2)` gives the text `"2"`. The word `str` is short for *string*, the usual name for text.
    - `int("2")` gives the number 2. The word `int` is short for *integer*, a whole number.

    What stays true: `+` never converts anything for you. Both sides must be the same kind.

    1. Ask what kind each side is.
    2. If you want a sum, make both sides numbers.
    3. If you want a longer text, make both sides text.
    """,
    reason="""
    **Why mixing is an error:** `"Room " + 2` could mean two things. Python refuses to guess and stops with a `TypeError`. An error at the right line is better than a wrong answer that looks fine.

    **Cost:** adding two small numbers is one step. Joining texts copies their characters, so very long texts take longer. You will not notice that here.

    **An edge case:** `int("07")` is the number 7. The zero in front is a character, and a number has no characters. So `str(int("07"))` is `"7"`, not `"07"`. Keep a phone number or a door code as text, or you lose its zeros.

    **Another edge case:** `int("two")` stops with an error. Only digits, with an optional minus sign in front, can become a whole number.

    **Another way:** `print("Room", 2)` with a comma shows both values with a space between them. It is handy for a quick look, but it gives you no joined text to keep.

    **Other languages:** in C++, `"2" + 2` can be accepted and mean something surprising. Rust refuses the mix before the program even runs.
    """,
    code="""
    text = "2"
    number = 2
    print(text + text)
    print(number + number)
    print("Room " + str(number))
    print(int(text) + 1)
    """,
    lines={
        1: "The quotes make this value text. Remove them and line 3 would print 4 instead of 22.",
        2: "No quotes, so this is an amount you can calculate with.",
        3: "Text and text: `+` joins them into 22. Nothing is added up.",
        5: "`str(number)` makes the text \"2\" so that both sides are text. Without it the program stops here.",
        6: "`int(text)` makes the number 2, and 2 + 1 is 3. The value called `text` itself is still text afterwards.",
    },
    predict=("Before you run it: what does the line `print(text + text)` show?",
             "22. Both sides are text, so `+` joins them."),
    blanks=[(5, "str", "You are joining, so the number must become text."),
            (6, "int", "You are adding, so the text must become a number.")],
    mistake=("""
    text = "2"
    number = 2
    print(text + text)
    print(number + number)
    print("Room " + number)
    print(int(text) + 1)
    """, "It shows 22 and 4, then stops with `TypeError: can only concatenate str (not \"int\") to str`. *Concatenate* is a long word for join.",
             "Make both sides text: `\"Room \" + str(number)`."),
    checks=[
        ("What does `print(\"10\" + \"5\")` show?", ["15", "105", "an error"], 1, "Both values are text, so they are joined: 10 followed by 5."),
        ("`age` is the number 9. Which line shows `Age 9`?", ["print(\"Age \" + age)", "print(\"Age \" + str(age))", "print(\"Age \" + int(age))"], 1,
         "The left side is text, so the right side must become text too. `int(age)` is still a number."),
        ("What is `int(\"08\") + 1`?", ["9", "081", "09"], 0, "The text 08 becomes the number 8, and then 1 is added."),
    ],
    exit="B00-E02",
    card=("What do `\"4\" + \"1\"` and `4 + 1` give, and why do they differ?",
          "`\"41\"` and `5`. With two texts, `+` joins. With two numbers, `+` adds."),
    glossary={
        "value": "one piece of information in a program, such as a text or a number",
        "text": "characters between quotes; also called a string, written str in Python",
        "number": "an amount you can calculate with; a whole number is called an integer, written int in Python",
        "name": "a label for a value, also called a variable; written without quotes",
        "join": "to put one text directly after another; also called concatenate",
        "convert": "to make a value of another kind, for example the number 2 from the text \"2\"",
        "TypeError": "the error Python shows when an operation gets the wrong kind of value, for example text + number",
    },
)

lesson(
    id="B00-L03", title="Read a line, then turn it into a number", skill="read-convert", minutes=8, prereqs=["B00-L02"],
    objective="Read text and whole numbers from separate input lines and calculate with the numbers.",
    retrieve=("What does `int(\"12\") + 1` give, and what does `\"12\" + \"1\"` give?",
              "13 and 121. The first adds numbers, the second joins texts."),
    first="""
    A post box gives you one letter at a time, in the order they arrived. You take the top one, and next time you get the one after it.

    `input()` works like that. Each time it runs, it takes the next line that was given to the program. Those lines are the **input**.

    What you get is always text, even when the line says 11. A letter with 11 written on it is still paper. To calculate with it, you convert it with `int`.

    The picture stops working when the box is empty. A real box lets you come back tomorrow. A program that calls `input()` with no line left stops with an error.
    """,
    build="""
    **Input:** a name on the first line, an age on the second. **Output:** the name, then the age one year from now.

    The input is these two lines: `Mira`, then `11`.

    | Program line | What happens | Values afterwards |
    |---|---|---|
    | 1 | takes the line `Mira` | name is `"Mira"` |
    | 2 | takes the line `11` | age_text is `"11"` |
    | 3 | converts it | age is 11 |
    | 4 | adds 1 | next_age is 12 |
    | 5 and 6 | shows both | |

    What stays true: after k calls of `input()`, exactly the first k lines have been taken.

    1. Read the lines in the order in which they are given.
    2. Convert each line that you will calculate with.
    3. Calculate.
    4. Print only what was asked for.

    Reading and converting are often written together: `age = int(input())`. The inner part runs first. It takes the line, and then `int` converts it.
    """,
    reason="""
    **Why it is correct:** `next_age` is built from the number 11, not from the text. Adding 1 to a number is the calculation we wanted.

    **Why it stops:** there are six lines and each runs once.

    **Cost:** one step per line, plus a tiny amount of time for reading. Two short texts and two numbers are stored.

    **Edge cases:** `int(" 11 ")` works, because spaces around the digits are ignored. `int("-3")` works too. `int("11.5")` and `int("eleven")` stop with a `ValueError`. That error means: this text does not look like a whole number.

    **Names stay text:** do not convert everything. `int("Mira")` is an error, and nothing needs calculating there.

    **No questions, please:** `input("Your age? ")` also shows that question on the screen. The tasks here compare your whole output, so an extra question counts as a wrong answer. Use plain `input()`.

    **Other languages:** C++ asks you to say in advance whether a value is a number, and then reads and converts in one step. Rust reads text and makes you decide what happens if the conversion fails.
    """,
    code="""
    name = input()
    age_text = input()
    age = int(age_text)
    next_age = age + 1
    print(name)
    print(next_age)
    """,
    stdin="Mira\n11\n",
    lines={
        1: "Takes the first line. The name stays text because we only show it.",
        2: "Takes the second line. Swap lines 1 and 2 and the program tries to convert Mira into a number.",
        3: "Turns the text \"11\" into the number 11. Leave this out and there is nothing to calculate with.",
        4: "Now `+` has a number on both sides, so it adds.",
        6: "`print` accepts a number on its own. You only need `str` when you join a number to a text.",
    },
    predict=("What would happen if line 4 were `next_age = age_text + \"1\"`?",
             "It would join the texts 11 and 1 and show 111."),
    blanks=[(2, "input()", "How do you take the next line?"), (3, "int", "Which word makes a whole number from text?")],
    mistake=("""
    name = input()
    age_text = input()
    next_age = age_text + "1"
    print(name)
    print(next_age)
    """, "It shows Mira and 111. No error appears, which makes this harder to notice than a crash.",
             "Convert first, then add: `age = int(age_text)` and `next_age = age + 1`."),
    checks=[
        ("The input line is `5`. What is stored by `x = input()`?", ["the number 5", "the text \"5\"", "nothing until you print it"], 1,
         "`input()` always gives text, whatever the line looks like."),
        ("The input has the lines 4 and 9. What does `print(int(input()) + int(input()))` show?", ["13", "49", "8"], 0,
         "Each `input()` takes a new line. The first gives 4, the second 9, and both are converted before `+`."),
        ("The input has one line, but the program calls `input()` twice. What happens?", ["The second call gives the same line again", "The second call gives 0", "The program stops with an error"], 2,
         "A line can be taken only once. With no line left, Python stops with an EOFError. EOF means *end of file*: no more input."),
    ],
    exit="B00-E03", transfer="B00-E21",
    card=("What kind of value does `input()` give, and how do you get a whole number from a line?",
          "Always text. `int(input())` takes the next line and converts it to a whole number."),
    glossary={
        "input": "the lines given to a program while it runs; `input()` takes the next one",
        "ValueError": "the error Python shows when a text cannot be converted, for example int(\"eleven\")",
        "EOFError": "the error Python shows when `input()` finds no line left",
    },
)

lesson(
    id="B00-L04", title="Swap two values without losing one", skill="assign-swap", minutes=9, prereqs=["B00-L03"],
    objective="Follow stored values line by line in a table and exchange the values of two names.",
    retrieve=("After `x = int(input())` with the input line 8, what does the name `x` stand for?",
              "The number 8. The name is a label on that value."),
    first="""
    You hold a cup of tea in your left hand and a cup of coffee in your right. You want them the other way round. You cannot do it with two full hands. You put the tea on the table, move the coffee across, then pick up the tea.

    The table is the third place that makes the swap possible.

    A program has the same problem. A name holds one value at a time. Giving it a new value removes the old one. This is called **assignment**.

    The picture differs in one way. When you pour coffee, the first cup is empty afterwards. When a program copies a value, the original name still has it.
    """,
    build="""
    `left = right` is not a claim that both are equal. It is an order: take the value of `right` and store it under `left`. The right side is worked out first. Then the name on the left is changed.

    A **trace table** shows every value after every line. It is the most useful tool you have, and it needs only paper.

    | After line | left | right | spare |
    |---|---|---|---|
    | 2 | tea | coffee | – |
    | 3: `spare = left` | tea | coffee | tea |
    | 4: `left = right` | coffee | coffee | tea |
    | 5: `right = spare` | coffee | tea | tea |

    Look at line 4. For a moment both names hold coffee. Tea survives only because `spare` kept it.

    What stays true from line 3 on: both original values are still stored somewhere.

    1. Save one value under a spare name.
    2. Overwrite that name with the other value.
    3. Give the other name the saved value.
    """,
    reason="""
    **Why it is correct:** line 3 saves tea. Line 4 may then overwrite `left` safely. Line 5 uses the saved copy. Each name ends with the value the other one started with.

    **Cost:** three assignments and one extra name, whatever the values are.

    **Edge case:** if both values are equal, the swap changes nothing, and a broken swap looks correct. So never test a swap with two equal values. Use tea and coffee, not tea and tea.

    **Another way:** Python also accepts `left, right = right, left`. It works out both values on the right side before it changes any name. It is shorter. The version with a spare name shows what has to happen, and it works in every language.

    **Copies, not links:** after `spare = left`, changing `left` does not change `spare`. The name `spare` keeps the value it was given.

    **Other languages:** C++ has a ready-made `std::swap`, and Rust has `std::mem::swap`. In both, a name keeps one kind of value for its whole life. In Python the same name may hold a text now and a number later. That is flexible, and it is easy to confuse yourself with it.
    """,
    code="""
    left = "tea"
    right = "coffee"
    spare = left
    left = right
    right = spare
    print("left: " + left)
    print("right: " + right)
    """,
    lines={
        3: "Saves tea before anything is overwritten. Remove this line and tea is lost at line 4.",
        4: "`left` now holds coffee. Its old value is gone from this name, and that is safe only because of line 3.",
        5: "Uses the saved value. Writing `right = left` here would store coffee again.",
        6: "Shows the state after the swap. When you are unsure, add a print like this between two lines and look.",
    },
    predict=("What does `left` hold right after line 4, and what does `right` hold at that moment?",
             "Both hold coffee. Only `spare` still has tea."),
    blanks=[(3, "left", "Which value is about to be overwritten?"), (5, "spare", "Where is the old value of `left` now?")],
    mistake=("""
    left = "tea"
    right = "coffee"
    left = right
    right = left
    print("left: " + left)
    print("right: " + right)
    """, "Both lines show coffee. Tea has disappeared, and there is no error message.",
             "Save one value first: `spare = left`, then `left = right`, then `right = spare`."),
    checks=[
        ("`a` is 1 and `b` is 5. After `a = b`, what are the values?", ["a is 5, b is 5", "a is 5, b is 1", "a is 1, b is 1"], 0,
         "The value of b is copied into a. The name b does not change."),
        ("`x` is 3. What is `x` after `x = x + 2`?", ["5", "3", "It is an error, because x cannot equal x + 2"], 0,
         "The right side is worked out first: 3 + 2 is 5. Then x gets that value. The sign = is an order, not a claim."),
        ("Which test would *not* notice a broken swap?", ["1 and 2", "7 and 7", "0 and 9"], 1,
         "With equal values, losing one of them makes no visible difference."),
    ],
    exit="B00-E04",
    card=("How do you swap the values of `a` and `b` using a spare name?",
          "`spare = a`, then `a = b`, then `b = spare`. Save a value before you overwrite it."),
    glossary={
        "assignment": "storing a value under a name with =; the old value of that name is replaced",
        "trace table": "a table that lists every value after every line of a program",
        "state": "all the values a program holds at one moment",
    },
)

lesson(
    id="B00-L05", title="Choose a path at a boundary", skill="branch-boundary", minutes=10, prereqs=["B00-L04"],
    objective="Write an `if`, `elif`, `else` decision and say exactly what happens on the boundary value itself.",
    retrieve=("In `x = x + 1`, which side is worked out first?",
              "The right side. Then the result is stored under the name on the left."),
    first="""
    A sign at a fairground ride says: *You must be at least 120 cm tall.* Someone who is 119 waits. Someone who is 121 rides. The interesting visitor is exactly 120. "At least 120" includes 120, so that visitor rides.

    The value where the answer changes is called a **boundary**. Most mistakes in decisions happen there, not far away from it.

    In a program, a question with the answer yes or no is called a **condition**. `height >= 120` asks: is the height 120 or more?

    A person at the gate may be generous with 119.9. A program is not. It does exactly what the condition says.
    """,
    build="""
    The rule: under 100, wait. From 100 to 119, ride with an adult. From 120 up, ride alone.

    | Sign | Meaning |
    |---|---|
    | `<` | less than |
    | `<=` | less than or equal |
    | `>` | greater than |
    | `>=` | greater than or equal |
    | `==` | equal (two signs, because one `=` stores a value) |

    Python checks the conditions from top to bottom and takes the first one that is true. `elif` means "otherwise, if". `else` means "in every other case".

    | height | `height < 100` | `height < 120` | Output |
    |---|---|---|---|
    | 99 | yes | not asked | wait a year |
    | 100 | no | yes | ride with an adult |
    | 119 | no | yes | ride with an adult |
    | 120 | no | no | ride alone |

    What stays true: when the second condition is asked, the height is already known to be 100 or more.

    1. Write down each boundary and which side it belongs to.
    2. Check the conditions in order, smallest group first.
    3. Let `else` take everything that is left.

    The spaces at the start of a line are its **indentation**. They show which lines belong to the condition above.

    You can also ask two questions at once. `height >= 100 and height < 120` is true only when both parts are true. With `or` it is enough that one part is true.
    """,
    reason="""
    **Why it is correct:** every height falls into exactly one group. If the first condition fails, the height is at least 100. If the second fails too, it is at least 120. So the `else` part gets precisely the heights from 120 up.

    **Cost:** at most two questions, however large the number is.

    **What to test:** for a boundary at 120, try 119, 120 and perhaps 121. Trying 50 and 200 tells you almost nothing, because nearly every wrong version gets those right.

    **Counterexample:** with `height <= 120` in the second condition, 119 and 121 are still right. Only 120 goes wrong.

    **Another way:** three separate `if` lines, each with a complete condition. That works, but you must then keep all the ranges free of gaps and overlaps yourself. With `elif` the order does that for you.

    **Other languages:** C++ and Rust put the lines that belong together inside `{ }`. Python uses the indentation itself. A line moved left by mistake changes what the program does.
    """,
    code="""
    height = int(input())
    if height < 100:
        print("wait a year")
    elif height < 120:
        print("ride with an adult")
    else:
        print("ride alone")
    print("next visitor")
    """,
    stdin="120\n",
    lines={
        1: "Without `int` the height would be text, and comparing text with a number stops the program.",
        2: "The colon and the indentation below say: only do line 3 when this condition is true.",
        4: "Asked only when line 2 said no. So the height is already 100 or more here. Use `<=` and the visitor of exactly 120 gets the wrong answer.",
        6: "Has no condition. It takes everything that is left: 120 and up.",
        8: "Not indented, so it belongs to no condition. It runs for every visitor.",
    },
    predict=("The input is 120. Which of the three messages appears?",
             "ride alone. 120 is not less than 100 and not less than 120, so `else` takes it."),
    blanks=[(4, "<", "Is 120 itself still in this group?"), (6, "else", "Which word takes every remaining case?")],
    mistake=("""
    height = int(input())
    if height < 100:
        print("wait a year")
    elif height <= 120:
        print("ride with an adult")
    else:
        print("ride alone")
    print("next visitor")
    """, "A visitor of exactly 120 is told to ride with an adult. The answers for 119 and 121 are right, so the mistake is easy to miss.",
             "The rule says 120 rides alone, so 120 must not belong to the middle group. Use `height < 120`."),
    checks=[
        ("Which condition means \"18 or older\"?", ["age > 18", "age >= 18", "age == 18"], 1, "`>` leaves out 18 itself. `>=` includes it."),
        ("In the program above, the height is 80. How many conditions are asked?", ["1", "2", "3"], 0,
         "The first condition is true, so the rest of the decision is skipped."),
        ("What is the difference between `x = 5` and `x == 5`?", ["None", "The first stores 5, the second asks whether x is 5", "The first asks, the second stores"], 1,
         "One sign is an order, two signs are a question."),
    ],
    exit="B00-E05", transfer="B00-E21",
    card=("Your rule has a boundary at 120. Which values do you test, and why?",
          "119, 120 and 121. A wrong comparison sign usually changes only the answer at the boundary itself."),
    glossary={
        "condition": "a question that is either true or false, such as height < 120",
        "if, elif, else": "the words for a decision: if asks first, elif asks when everything before it was false, else takes the rest",
        "boundary": "the value where the answer of a rule changes",
        "indentation": "the spaces at the start of a line; in Python they show which lines belong together",
        "branch": "one of the paths a program can take after a condition",
        "and, or": "words that combine two conditions: and needs both to be true, or needs at least one",
    },
)
