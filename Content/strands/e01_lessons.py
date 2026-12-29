from authoring import lesson

lesson(
    id="E01-L01", title="A request is a guess until it has examples", skill="request-to-examples", minutes=22,
    objective="Turn a one-sentence request into concrete examples, mark which ones the request really settles, and write a question that offers two outcomes for each one it does not.",
    retrieve=("A rule says “under 12 travels free”. Which three ages would you test first, and what does each one prove?",
              "11, 12 and 0. 11 is the last free age, 12 is the first paid one, and 0 is the smallest legal input."),
    first="""
    You tell a hairdresser “a bit shorter, please”. The hairdresser nods. You both agree, and you both have a different picture in mind. Then you show a photo. Now there is something to disagree about, and you find out before the scissors move.

    Software requests work the same way. “Remind people when a book is three days late” sounds complete. Does day 3 get a reminder, or is day 4 the first one? Both readings fit the sentence.

    An **acceptance example** is the photo: one exact input with the outcome the asker agrees to. “3 days late: reminder sent.” A **non-goal** is the opposite tool. It is something you both agree not to do now, such as “no phone calls”.

    The picture stops working in one place. A photo shows one haircut for one head. A program must act on every input, including those no example mentions. Examples pin down the points where readings differ. They do not cover the space between them.
    """,
    build="""
    **Input:** a request in someone's own words. **Output:** a short table of examples, a list of open questions, and a list of non-goals.

    Take the request “Send a reminder when a book is three days late.”

    | Days late | Reminder? | Who settled it? |
    |---|---|---|
    | 0 | no | the request |
    | 1 | no | the request |
    | 3 | yes or no | nobody yet, so ask |
    | 10 | yes | the request |

    **Invariant:** every row is either settled by words you can point at, or it is on the question list. You never fill in a row from your own taste and stay quiet about it.

    1. Copy the request word for word.
    2. Underline each number, each “when” and each noun that could mean two things.
    3. For each one, write an ordinary example and the examples right at its edge.
    4. Mark each row as settled or open.
    5. For each open row, ask a question that names the input and both outcomes: “A book is exactly 3 days late. Does the reminder go out that day, or the next day?”
    6. Write down what you will not do, and get a yes on that too.

    Step 5 matters most. “Could you clarify the timing?” gets “three days, as I said”. A question with two outcomes gets a decision.
    """,
    reason="""
    **Why this finds real gaps:** an ambiguity is not a feeling. It means that two programs both fit the sentence and still give different answers for some input. If you can name that input, you have found the gap. If you cannot, the wording may be ugly but it is not ambiguous.

    **When you are done:** every number and condition in the request has a row on each side of its edge. That is a small, finite list. A request with 3 conditions usually needs 6 to 12 rows.

    **Cost:** ten minutes of questions against a day of rework. The cost of an unasked question grows with every file you build on the wrong answer.

    **Edge case:** the asker does not know either. Then pick the outcome that is easier to undo, write it down as an assumption with a date, and make it one constant or one line in the code.

    **Alternative:** build a quick version and show it. That works well for screens, where people judge by looking. It works badly for money and dates, because the odd case may not show up for a month.

    **Languages:** the type you choose can hide the same question. A Rust `u32` for days late cannot hold −1, so somebody must decide what an early return means before the code compiles. Python and a C++ `int` accept −1 and leave the question for later.
    """,
    code="""
    def reading_a(days_late):
        return days_late >= 3

    def reading_b(days_late):
        return days_late > 3

    agreed = [(0, False), (1, False), (10, True)]

    for name, rule in [("a", reading_a), ("b", reading_b)]:
        fits = all(rule(days) == want for days, want in agreed)
        print(f"reading {name} fits every agreed example: {fits}")

    questions = [d for d in range(15) if reading_a(d) != reading_b(d)]
    for d in questions:
        print(f"ask: {d} days late, reminder or not?  a={reading_a(d)}  b={reading_b(d)}")
    print("open questions:", len(questions))
    """,
    lines={
        2: "One reading of “three days late”: day 3 already counts. It is a full program, not an opinion, so it can be compared.",
        5: "The other reading. Only the comparison sign differs, which is why nobody hears the difference in a meeting.",
        7: "These are the rows the request really settles. 3 is missing on purpose, because nobody has decided it yet.",
        10: "Both readings pass every agreed example. That is the proof that the examples so far do not choose between them.",
        13: "Search inputs on both sides of the edge and keep the ones where the readings disagree. Each one is a question for the asker.",
        15: "The question names the input and both outcomes. The asker can answer with one word.",
    },
    predict=("Both readings pass all three agreed examples. How many of the inputs 0 to 14 still separate them?",
             "One: day 3. Below 3 both say no, above 3 both say yes."),
    blanks=[(2, ">= 3", "This reading sends the reminder on day 3 itself."), (13, "reading_a(d) != reading_b(d)", "Which inputs are worth a question?")],
    mistake=("""
    def reading_a(days_late):
        return days_late >= 3

    def reading_b(days_late):
        return days_late > 3

    agreed = [(0, False), (1, False), (10, True)]

    for name, rule in [("a", reading_a), ("b", reading_b)]:
        fits = all(rule(days) == want for days, want in agreed)
        print(f"reading {name} fits every agreed example: {fits}")

    questions = [d for d, _ in agreed if reading_a(d) != reading_b(d)]
    for d in questions:
        print(f"ask: {d} days late, reminder or not?  a={reading_a(d)}  b={reading_b(d)}")
    print("open questions:", len(questions))
    """, "It reports 0 open questions. It compares the readings only at the inputs everyone already agreed on, so it can never find a disagreement.",
             "Look for differences outside the agreed list, right at each edge: here days 2, 3 and 4."),
    checks=[
        ("Which sentence is an acceptance example?", ["Reminders should feel friendly", "A book 10 days late gets a reminder", "Use a queue for the reminders"], 1,
         "It names one input and one outcome. The first is a wish without an outcome you can check, and the third is a design choice."),
        ("The request is “free for orders over 50”. Which question will get you a decision?",
         ["Can you say more about the free orders?", "Is the threshold configurable?", "An order is exactly 50.00. Free or not?"], 2,
         "It names the input where two readings differ and offers both outcomes."),
        ("Two programs pass all the agreed examples but give different answers for one input. What does that tell you?",
         ["One of them has a bug", "The examples do not settle that input yet", "The request is impossible"], 1,
         "Neither program contradicts what was agreed. The missing piece is a decision, not a fix."),
    ],
    exit="E01-X01", transfer="E01-X06",
    card=("How do you show that a request is ambiguous, rather than just feel it?",
          "Name one input where two programs that both fit the words give different outcomes. That input, with both outcomes, is your question."),
    glossary={"acceptance example": "one exact input with the outcome the asker agreed to", "non-goal": "something you and the asker agree not to do now"},
)

lesson(
    id="E01-L02", title="Ship the thinnest slice somebody can use", skill="smallest-useful-slice", minutes=22,
    objective="Pick the smallest behaviour that solves the asker's first real situation, build it end to end, and list what you left out without cutting correctness.",
    prereqs=["E01-L01"],
    retrieve=("What is the difference between a non-goal and a forgotten case?",
              "A non-goal was named and agreed. A forgotten case was never discussed, so nobody knows it is missing."),
    first="""
    A stream runs between your house and the shop. One plank across it is useful today: you can walk over and buy bread. Half of a stone bridge is beautiful and useless, because it ends in the middle of the water.

    Software is often built like the half bridge. First all the storage, then all the settings, then a screen. Nobody can use any of it until the last part lands. A **slice** is the plank. It goes the whole way, from what a person types to what a person sees, but it is narrow.

    “We need an app for volunteers with accounts, reminders, swaps and colours.” Ask what happens on Saturday at 8. Somebody needs to know who is coming to which shift. A list printed per shift is a plank.

    The comparison breaks here: a plank is thrown away when the bridge arrives. A slice stays, and the next slice is built on top of it. So it must be narrow, but not sloppy.
    """,
    build="""
    **Input:** a pile of wishes and one real situation. **Output:** one behaviour that works end to end, plus a list of what waits.

    | Wish | Needed on Saturday at 8? | Decision |
    |---|---|---|
    | See who comes to each shift | yes | build now |
    | The same person written down twice | yes, it happens on paper | handle now |
    | Names with a space, such as Bo Li | yes, real people | handle now |
    | Reminder emails | no | later |
    | Accounts and passwords | no | later |

    **Invariant:** at every step there is a working path from input to visible result. You widen it. You never have a stage where nothing runs.

    1. Name the person, the moment and the decision they must make.
    2. Write the output they would look at, by hand, with real names.
    3. Write the input that already exists, also by hand.
    4. Connect the two with the least code that is correct for that input.
    5. Show it. Then choose the next slice from what they say, not from the old list.

    Look at rows 2 and 3 again. Both are easy to cut by accident. They are not features. They are what the ordinary input looks like. **Cut scope, not correctness.**
    """,
    reason="""
    **Why a slice beats a layer:** a finished layer proves nothing about the layers it has not met yet. A slice tests your understanding of the request, the input format and the output at once. If one of them is wrong, you lose a day and not a month.

    **How to know the slice is too thin:** nobody can make a decision with it. A parser that reads the list and prints nothing is not a slice.

    **How to know it is too thick:** you can remove a part and the person still gets through Saturday. Then remove it.

    **Edge case:** some work cannot be sliced by feature. A change to stored data must be safe from the first day, even if only one screen uses it. There the thin part is the number of users or records, not the care.

    **Tradeoff:** slices cost some rework. You will reshape the roster code when swaps arrive. In return you find out early that nobody wanted swaps.

    **Languages:** Python lets you cross the stream in 12 lines. In Rust or C++ the first slice costs more, because types come first, but the later slices get more help from the compiler. That is a reason to slice by user, whatever the language.
    """,
    code="""
    import sys

    shifts = {}
    for line in sys.stdin:
        if not line.strip():
            continue
        name, shift = line.strip().rsplit(" ", 1)
        people = shifts.setdefault(shift, [])
        if name not in people:
            people.append(name)

    for shift in sorted(shifts):
        people = shifts[shift]
        print(f"{shift}: {', '.join(people)} ({len(people)})")
    print("later: reminders, accounts, swaps")
    """,
    stdin="Ana morning\nBo Li evening\nAna morning\nCy morning\n",
    lines={
        4: "The input already exists: a list somebody typed from the paper sheet. No form, no account, no database is needed to start.",
        7: "Split at the last space, so the shift is the final word and the name keeps its own spaces. Splitting at the first space breaks Bo Li.",
        9: "People write themselves down twice. Counting Ana twice would send the wrong number of volunteers, so this is part of the slice.",
        14: "This line is what the organiser reads at 8 o'clock. Everything above exists to make it true.",
        15: "The list of what you left out is visible. Nobody has to guess whether it was forgotten.",
    },
    predict=("Ana is on the paper twice for the morning. How many people does the morning line report?",
             "2: Ana and Cy. The repeated line is ignored."),
    blanks=[(7, 'rsplit(" ", 1)', "The shift is the last word. The name may contain spaces."), (9, "name not in people", "When should this person be added?")],
    mistake=("""
    import sys

    shifts = {}
    for line in sys.stdin:
        if not line.strip():
            continue
        name, shift = line.split()[:2]
        people = shifts.setdefault(shift, [])
        if name not in people:
            people.append(name)

    for shift in sorted(shifts):
        people = shifts[shift]
        print(f"{shift}: {', '.join(people)} ({len(people)})")
    print("later: reminders, accounts, swaps")
    """, "A shift called Li appears with one volunteer called Bo, and the evening shift is gone. Nothing crashes.",
             "The slice must be correct for the names that are really on the list. Take the last word as the shift and keep the rest as the name."),
    checks=[
        ("Which first version is a slice?", ["The full database design for volunteers", "One printed list per shift from the names you already have", "A settings screen with every option greyed out"], 1,
         "It goes from existing input to something the organiser can act on. The other two cannot be used by anyone yet."),
        ("Names with two words fail in your first version. What is that?", ["A feature for later", "A non-goal, because the request did not mention it", "A defect in the slice"], 2,
         "Real input contains such names on day one. You may leave out features, but the part you ship must be right for the input it will meet."),
        ("After the first slice the organiser says swaps are rare but late cancellations hurt. What do you do?",
         ["Build swaps, because it is next on the list", "Make cancellations the next slice", "Build both layers of storage first"], 1,
         "The point of an early slice is to let what you learn change the order."),
    ],
    exit="E01-X02", transfer="E01-X06",
    card=("What may you cut from a first version, and what may you not cut?",
          "Cut scope: whole features the first real situation does not need. Do not cut correctness for the inputs that situation already contains."),
    glossary={"slice": "a narrow behaviour that works all the way from input to visible result"},
)

lesson(
    id="E01-L03", title="Two rules, one input, two answers", skill="rule-conflicts", minutes=24,
    objective="Find the exact inputs where two agreed rules give different outcomes, find the inputs no rule covers, and record the decision that settles them.",
    prereqs=["E01-L01"],
    retrieve=("Why does “every agreed example passes” not prove that the request is clear?",
              "The examples may avoid the inputs where readings or rules differ. You have to search for those inputs."),
    first="""
    A road sign says 50. Two hundred metres later an orange sign says 30. Drivers do not panic, because somebody decided long ago that the temporary sign wins. Without that decision both signs are true and the driver has to choose.

    Requests collect signs from different people. A museum says “children under 12 enter free”. Another page says “groups of 10 or more pay 5 each”. Now a class of 20 nine-year-olds arrives. One rule says 0, the other says 5. Each rule is fine alone. A **rule conflict** is an input where two rules both apply and want different outcomes.

    There is a second kind of hole. A **gap** is an input where no rule applies at all.

    Where the comparison ends: road signs have a public priority list. Your rules do not, until somebody writes one. The order of the `if` statements in your code is not a decision. It is an accident that behaves like one.
    """,
    build="""
    **Input:** a list of rules, each with a condition and an outcome. **Output:** the inputs where rules disagree, the inputs where none applies, and a written decision for both.

    | Age | Group size | Child rule | Group rule | Adult rule | Verdict |
    |---|---|---|---|---|---|
    | 9 | 1 | 0 | – | – | clear |
    | 40 | 12 | – | 5 | – | clear |
    | 40 | 1 | – | – | 9 | clear |
    | 9 | 20 | 0 | 5 | – | **conflict** |

    **Invariant:** for every input, collect *all* rules that apply before you look at any outcome. Stopping at the first match destroys the evidence.

    1. Write each rule as a condition and an outcome, separately. Do not merge them yet.
    2. List the values on both sides of each edge: ages 11 and 12, groups 9 and 10.
    3. For each combination, collect the outcomes of every rule that applies.
    4. Two different outcomes: conflict. No outcome: gap.
    5. Take the smallest conflict to the person who owns the rules. Offer both outcomes and what each one costs.
    6. Record the date, the question, the decision and what it replaces.

    Two rules that both apply and agree are not a conflict. A child in a group where both rules say 5 needs no meeting.
    """,
    reason="""
    **Why checking edges is enough:** a rule such as `age < 12` changes only between 11 and 12. Between two neighbouring edges, every rule keeps the same answer. So one value from each stretch represents all of them. Two edges on age and two on group size give at most 3 · 3 = 9 combinations.

    **Why code order hides conflicts:** `if child: 0` followed by `elif group: 5` always gives one answer. The program never complains. The first sign of the conflict is a museum clerk who charged the class and a teacher who read the website.

    **Failure you will meet:** a later decision replaces an earlier one, but the code still follows the earlier one. Read decisions from newest to oldest, and check which ones are marked as replaced.

    **Tradeoff:** a priority number per rule settles every conflict at once and is easy to code. It also settles conflicts nobody has thought about, and it does that silently. Use it when the owner agrees that one source always wins. Otherwise report the conflict.

    **Languages:** a Rust `match` refuses to compile when a case is missing, so gaps in an enum are caught early. It says nothing about overlaps: the first matching arm wins, and you get a warning only when an arm can never be reached. Python and C++ `if` chains report neither.
    """,
    code="""
    rules = [
        ("child", lambda age, group: age < 12, 0),
        ("group", lambda age, group: group >= 10, 5),
        ("adult", lambda age, group: 12 <= age < 65 and group < 10, 9),
    ]

    conflicts, gaps = [], []
    for age in (0, 11, 12, 64, 65):
        for group in (1, 9, 10, 30):
            fired = [(name, price) for name, applies, price in rules if applies(age, group)]
            prices = {price for name, price in fired}
            if len(prices) > 1:
                conflicts.append((age, group, fired))
            elif not fired:
                gaps.append((age, group))

    print("conflicts:", len(conflicts))
    for age, group, fired in conflicts[:1]:
        print(f"  ask: age {age} in a group of {group}: {fired}")
    print("gaps:", len(gaps))
    for age, group in gaps[:1]:
        print(f"  ask: age {age} in a group of {group}: no rule applies")
    """,
    lines={
        1: "The rules stay separate, one row each, just as the owner said them. Merging them into one `if` chain would already pick a winner.",
        4: "Whoever wrote this rule forgot people of 65 and over. The search will find that without anyone noticing it by eye.",
        8: "Only values next to an edge are needed. 0 stands for every age up to 10, because no rule changes in between.",
        10: "Collect every rule that applies. This is the line that a first-match program does not have.",
        12: "Compare outcomes, not rules. Two rules that agree are harmless, so they must not be reported.",
        15: "An input that no rule covers. In an `if` chain it would fall into the last `else` and get a price nobody chose.",
    },
    predict=("A 9-year-old is in a group of 20. How many rules apply, and how many different prices do they give?",
             "Two rules apply, child and group, with two prices: 0 and 5. That is a conflict."),
    blanks=[(10, "if applies(age, group)", "Keep every rule whose condition holds."), (12, "len(prices) > 1", "When do the rules that applied disagree?")],
    mistake=("""
    rules = [
        ("child", lambda age, group: age < 12, 0),
        ("group", lambda age, group: group >= 10, 5),
        ("adult", lambda age, group: 12 <= age < 65 and group < 10, 9),
    ]

    conflicts, gaps = [], []
    for age in (0, 11, 12, 64, 65):
        for group in (1, 9, 10, 30):
            fired = []
            for name, applies, price in rules:
                if applies(age, group):
                    fired.append((name, price))
                    break
            if len({price for name, price in fired}) > 1:
                conflicts.append((age, group, fired))
            elif not fired:
                gaps.append((age, group))

    print("conflicts:", len(conflicts))
    print("gaps:", len(gaps))
    """, "It reports 0 conflicts, although a child in a group of 10 has two prices. The `break` stops at the first rule, so a second one is never seen.",
             "Collect all rules that apply, then compare their outcomes. Choose a winner only after the owner has decided."),
    checks=[
        ("Rule A gives 5 and rule B gives 5 for the same visitor. Is that a conflict?", ["Yes, two rules apply", "No, the outcomes agree", "Only if A comes first"], 1,
         "A conflict needs two different outcomes. Two rules that agree need no decision."),
        ("Your code checks the child rule before the group rule. What has been decided about a child in a group?",
         ["Nothing. The order in the code is not a decision", "Children enter free, because the code says so", "Groups win"], 0,
         "The program behaves as if somebody had decided. Nobody has, and the clerk may be doing the opposite."),
        ("The only edges are age 12 and group size 10. How many combinations are enough to find every conflict?", ["4", "120", "Every age times every size"], 0,
         "Each condition splits its value into two stretches. One value from each stretch gives 2 · 2 = 4 combinations."),
    ],
    exit="E01-X03", transfer="E01-X06",
    card=("Your rules live in an `if`/`elif` chain. Why will it never show you a rule conflict?",
          "It stops at the first rule that applies. To see a conflict, collect every rule that applies and compare the outcomes."),
    glossary={"rule conflict": "an input where two rules apply and give different outcomes", "gap": "an input where no rule applies"},
)

lesson(
    id="E01-L04", title="What passing examples cannot promise", skill="acceptance-tests", minutes=24,
    objective="Write checks in terms of what a person sees, add a property where examples run out, and say what a green result does not tell you.",
    prereqs=["E01-L01", "E01-L03"],
    retrieve=("You have rules with edges at 12 and at 10. Which inputs belong in your examples?",
              "The values on both sides of each edge, 11 and 12, 9 and 10, plus the combinations where both rules apply."),
    first="""
    You test a new door key three times: front door, once in the morning, once at noon, once at night. It works each time. Does it open the back door? You never asked. Three green results, all about the same lock.

    A backup tool shows “100% done” when a copy finishes. The team checks 0 of 4, 2 of 4 and 4 of 4. The screen says 0%, 50% and 100%. All good. Then someone copies 200 files, sees “100% done” after file 199, and pulls out the cable.

    An example checks one point. A **property** is a sentence about all inputs: “it never says 100% before the last file is done”. You can test a property on thousands of inputs without knowing the exact text for each one.

    Where the key comparison ends: a lock has a few doors, and you could try them all. Most programs have more inputs than you can ever try. So the question is not “did we test everything” but “which mistakes would still slip through”.
    """,
    build="""
    **Input:** a behaviour that somebody will look at. **Output:** a few examples, one or two properties, and a note on what they leave open.

    | Done | Total | Exact percent | Rounded | Cut off | Is 100% a lie? |
    |---|---|---|---|---|---|
    | 2 | 4 | 50 | 50 | 50 | no |
    | 4 | 4 | 100 | 100 | 100 | no |
    | 199 | 200 | 99.5 | **100** | 99 | rounded: yes |

    **Invariant of a good check:** it fails when the person would be misled, and it does not fail when they would not be.

    1. Say what the person sees and what they do next. Here they pull out the cable.
    2. Write examples as input and visible text. Do not mention functions, classes or tables.
    3. Ask what would hurt most if it were wrong. Turn that into a property.
    4. Run the property over a range that contains awkward sizes: 1, 3, 7, 199, 200.
    5. Break the program on purpose, once per rule. A check that stays green guards nothing.
    6. Write down what is not covered: speed, wording, very large copies.

    Step 5 is the part people skip. It is also the only step that tests your tests.
    """,
    reason="""
    **What green means:** the program gives the agreed outcome at the listed points, and the property held on the inputs you tried. It does not mean the examples were the right ones. If the asker misunderstood their own rule, a perfect program passes and is still wrong.

    **Too loose and too tight:** a check that only looks for the word “done” passes on every wrong percentage. A check that compares the whole screen fails when somebody changes the greeting. Test the part the person acts on.

    **Counterexample to “more examples fix it”:** you can add 50 totals below 200 and never see the fault. Rounded output first lies at 199 of 200. One property over totals up to 300 finds it at once.

    **Cost:** the property here tries about 45,000 pairs, well under a second. For slow programs, choose the pairs next to the edges.

    **Alternative:** have a person try the product. That finds confusing wording and wrong assumptions, which no automatic check can see. It does not repeat itself for free at every change. Use both.

    **Languages:** the arithmetic behind this rule differs. For positive numbers `100 * done // total` in Python and `/` on integers in C++ and Rust all cut off. Python's `round` goes to the even neighbour at .5, while C++ `std::round` goes away from zero, so a rounded display can even differ between two versions of the same product.
    """,
    code="""
    def rounded(done, total):
        return f"{round(100 * done / total)}% done"

    def cut_off(done, total):
        return f"{100 * done // total}% done"

    examples = [((0, 4), "0% done"), ((2, 4), "50% done"), ((4, 4), "100% done")]

    def examples_pass(screen):
        return all(screen(*given) == seen for given, seen in examples)

    def first_lie(screen):
        for total in range(1, 301):
            for done in range(total):
                if screen(done, total) == "100% done":
                    return f"{done} of {total}"
        return "none found up to 300 files"

    for screen in (rounded, cut_off):
        print(screen.__name__)
        print("  examples pass:", examples_pass(screen))
        print("  says 100% too early:", first_lie(screen))
    """,
    lines={
        2: "The version that looks right. Rounding is what people expect of a percentage, and it is exactly what creates the lie at the end.",
        7: "Input and visible text only. These examples would still be valid if the whole program were rewritten in another language.",
        10: "All three examples pass for both programs, so they cannot tell the good one from the bad one.",
        14: "`range(total)` stops before `total`, so every pair here is an unfinished copy. The finished copy may say 100%.",
        15: "The property: an unfinished copy never says 100%. No table of expected texts is needed.",
        17: "Say what was searched. “None found up to 300” is true. “No bug” would claim more than you know.",
    },
    predict=("Both versions pass the three examples. For which one will the search find an unfinished copy that says 100%, and at how many files?",
             "The rounded one, at 199 of 200. 99.5 rounds to 100. The version that cuts off says 99."),
    blanks=[(14, "range(total)", "Only unfinished copies."), (15, 'screen(done, total) == "100% done"', "What must an unfinished copy never say?")],
    mistake=("""
    def rounded(done, total):
        return f"{round(100 * done / total)}% done"

    def cut_off(done, total):
        return f"{100 * done // total}% done"

    examples = [((0, 4), "0% done"), ((2, 4), "50% done"), ((4, 4), "100% done")]

    def examples_pass(screen):
        return all(screen(*given) == seen for given, seen in examples)

    def first_lie(screen):
        for total in range(1, 301):
            for done in range(total + 1):
                if screen(done, total) == "100% done":
                    return f"{done} of {total}"
        return "none found up to 300 files"

    for screen in (rounded, cut_off):
        print(screen.__name__)
        print("  examples pass:", examples_pass(screen))
        print("  says 100% too early:", first_lie(screen))
    """, "Both versions are reported as lying at “1 of 1”. But 1 of 1 is finished, so 100% is the truth there.",
             "The property was wrong, not the program. State it for unfinished copies only: `done` runs from 0 to `total` − 1."),
    checks=[
        ("Which check is written in the user's terms?", ["`percent_cache` holds 99", "`render()` is called once", "After 199 of 200 files the screen does not say 100%"], 2,
         "It names what happened and what the person sees. The other two would break when the code is reorganised, even if nothing changes for the user."),
        ("You break the program on purpose and every check stays green. What did you learn?", ["The program is robust", "No check covers the behaviour you broke", "The break was too small to matter"], 1,
         "A check is only worth something if a real fault can turn it red. Add an example or a property for that behaviour."),
        ("All examples pass, but the asker says the result is wrong. What is the most likely cause?",
         ["An example records the wrong agreement or a missing one", "The test runner is broken", "The program has too few comments"], 0,
         "Examples hold what was agreed. If the agreement was wrong or incomplete, a passing program is wrong with it."),
    ],
    exit="E01-X04", transfer="E01-X06",
    card=("When do you add a property to your acceptance examples?",
          "When a mistake could sit between the examples. State what must hold for every input, such as “an unfinished copy never says 100%”, and search a range that includes awkward sizes."),
    glossary={"property": "a statement that must hold for every input, not just for listed ones"},
)
