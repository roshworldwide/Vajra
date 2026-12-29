from authoring import lesson

lesson(
    id="E02-L01", title="Follow the words on the screen back to their source", skill="trace-behaviour", minutes=22,
    objective="Start from something visible in a program you did not write, and walk back through its files to the line that decides it.",
    retrieve=("A program prints 7 and you expected 6. What is the most useful question to ask first?",
              "Where is the first value that is already wrong? Everything after it only passes the mistake on."),
    first="""
    Water drips from a kitchen ceiling. You do not take the house apart from the roof down. You start at the wet spot, look at the pipe above it, and follow that pipe until it is dry.

    A program you have never seen is the same kind of house. Reading it from the first file to the last is slow, and most of it has nothing to do with your question. Start at the wet spot: the words a person can see, such as “3 new messages”.

    Search for those words. The line that contains them builds the text from a value. Ask where that value comes from and search again. Each step is one **hop**: from a use to the place that produced it.

    The comparison stops working when several pipes feed one spot. A value may be built from two sources, and both can be wrong. Then you check each source on its own.
    """,
    build="""
    **Input:** a visible symptom and a folder of code. **Output:** a short chain of file and line numbers that ends at the line making the decision.

    The badge says “3 new messages”, but one of them is spam.

    | Hop | Search for | Found in | What it tells you |
    |---|---|---|---|
    | 1 | `new messages` | `screen.py:3` | the text uses `n` |
    | 2 | `unread(` | `inbox.py:1` | it adds up messages from `visible` |
    | 3 | `visible(` | `filters.py:1` | here spam should be left out |

    **Invariant:** at each hop you hold one value, and you know which line produced it. Everything you have not visited is still unknown, and that is fine.

    1. Copy the visible text. Remove the parts that change, such as numbers and names.
    2. Search the whole folder for the rest.
    3. In the line you find, pick the value that looks wrong.
    4. Search for the function or variable that produced it. Prefer the definition (`def unread`) over other uses.
    5. Repeat until the line makes a choice: a comparison, a filter, a constant or a file it reads.
    6. Write the chain down. Three lines are enough: file, line, meaning.

    You now know where the behaviour is decided. That is not yet where you will change it.
    """,
    reason="""
    **Why it ends:** each hop moves one step closer to the origin of the value, and a program has a finite number of lines. If you come back to a line you have already seen, you are in a loop through stored data. Then ask who *wrote* the value, not who reads it.

    **Cost:** a chain of 5 hops touches 5 small places. Reading 40 files of 200 lines means 8,000 lines. The gain grows with the size of the project.

    **Where it fails:** the text may be put together from parts, translated, or come from a file or a server. Then search for a shorter piece, for the translation key, or watch the running program: print the value at the border between two modules and see on which side it is already wrong.

    **Alternative:** a debugger with a breakpoint shows the call chain without any searching. It is better for code that calls through variables or callbacks. Search is better when you cannot run the program or do not know which input triggers it.

    **Languages:** in C++ and Rust an editor can jump to the definition reliably, because types say which `size()` is meant. In Python, `item.size()` may call one of several classes. There, search gives you candidates and one printed type name decides.
    """,
    code="""
    code = {
        "screen.py": ["def badge(user):", "    n = unread(user)", "    return f'{n} new messages'"],
        "inbox.py": ["def unread(user):", "    return sum(not m.seen for m in visible(user))"],
        "filters.py": ["def visible(user):", "    return [m for m in user.mail if not m.archived]"],
        "backup.py": ["def save(user, out):", "    out.write(visible(user))"],
    }

    def find(text):
        for name, lines in code.items():
            for number, line in enumerate(lines, 1):
                if text in line:
                    yield f"{name}:{number}: {line.strip()}"

    hops = [("the words on the screen", "new messages"),
            ("where the number comes from", "unread("),
            ("which messages are counted", "visible(")]
    for question, text in hops:
        print(question)
        for hit in find(text):
            print("   ", hit)
    """,
    lines={
        2: "A tiny copy of a real folder: file names and their lines. The method is the same for 4 files or 400.",
        4: "The end of the chain. The filter removes archived messages and says nothing about spam. This line makes the decision.",
        10: "Report file and line, not just “found”. The chain is only useful if you can go back to each place.",
        14: "The number 3 is left out of the search. It is computed while the program runs and appears nowhere in the code.",
        16: "This hop also finds `backup.py`. That file has nothing to do with the badge, but it will matter as soon as you change `visible`.",
    },
    predict=("The last search is for `visible(`. In how many different files will it be found?",
             "Three: inbox.py uses it, filters.py defines it, and backup.py uses it too."),
    blanks=[(11, "text in line", "When is a line worth reporting?"), (14, '"new messages"', "Which part of the visible text is fixed in the code?")],
    mistake=("""
    code = {
        "screen.py": ["def badge(user):", "    n = unread(user)", "    return f'{n} new messages'"],
        "inbox.py": ["def unread(user):", "    return sum(not m.seen for m in visible(user))"],
        "filters.py": ["def visible(user):", "    return [m for m in user.mail if not m.archived]"],
        "backup.py": ["def save(user, out):", "    out.write(visible(user))"],
    }

    def find(text):
        for name, lines in code.items():
            for number, line in enumerate(lines, 1):
                if text in line:
                    yield f"{name}:{number}: {line.strip()}"

    hits = list(find("3 new messages"))
    print("the words on the screen")
    for hit in hits:
        print("   ", hit)
    if not hits:
        print("    not in this program")
    """, "It reports that the text is not in this program. The search included the 3, which exists only while the program runs.",
             "Search for the part that is written in the code: `new messages`. Leave out numbers, names and dates."),
    checks=[
        ("The screen shows “Welcome back, Kim. 2 tasks due”. What do you search for first?", ["Kim", "tasks due", "2 tasks"], 1,
         "The name and the number are filled in while the program runs. “tasks due” is written in the code."),
        ("You found the line `return f'{n} new messages'`. What is the next hop?", ["Every other line that prints something", "The place that produced `n`", "The first file of the project"], 1,
         "You follow one value backwards. The wrong part is `n`, so you look for its producer."),
        ("When have you reached the end of the chain?", ["At a line that makes a choice, such as a filter or a constant", "At the file `main.py`", "After five hops"], 0,
         "The behaviour is decided where a condition, a filter or a fixed value sits. The number of hops does not matter."),
    ],
    exit="E02-X01", transfer="E02-X06",
    card=("You have a wrong value on the screen of an unknown program. What are your first two moves?",
          "Search for the fixed part of the visible text. Then take the value in that line and search for the place that produced it."),
    glossary={"hop": "one step from the use of a value to the place that produced it"},
)

lesson(
    id="E02-L02", title="Predict what a change will touch", skill="impact-prediction", minutes=24,
    objective="Before editing a function, list every function whose result could change because of it, and say which files must be edited and which only retested.",
    prereqs=["E02-L01"],
    retrieve=("Following a symptom, you went from a use to its producer. Which direction do you need when you want to change the producer?",
              "The other one: from the producer to everybody who uses it."),
    first="""
    You move a bus stop by fifty metres. The bus line stays the same. But the people who walk there, the café that put up a sign, and the printed map are all affected. None of them were asked, and only some of them will notice quickly.

    Changing a function is moving a bus stop. Its **callers** are the functions that use it. Their callers are affected too, if the changed result passes through them. The full list is called the **impact** of the change.

    Say you change `money(5)` from “5.0” to “5.00”. The invoice uses it. The e-mail contains the invoice. A script that reads the e-mail and splits at the dot is affected as well, although it never calls `money`.

    That last case shows where the picture gets thin. A map lists every street. Code has hidden paths: files, databases and text formats that no search for a function name will find.
    """,
    build="""
    **Input:** a table that says which function uses which, and the function you want to change. **Output:** every function whose result may change.

    | Function | Uses |
    |---|---|
    | `money` | – |
    | `invoice` | `money`, `tax` |
    | `email` | `invoice` |
    | `tax` | – |
    | `stock` | – |

    Change `money`. Round 1: who uses `money`? `invoice`. Round 2: who uses `invoice`? `email`. Round 3: who uses `email`? Nobody, so stop. The impact is `invoice` and `email`.

    **Invariant:** `waiting` holds functions whose users we have not looked up yet. Everything that ever entered `waiting` is in the result, except the start.

    1. Put the changed function into `waiting`.
    2. Take one out. Find every function that uses it.
    3. Each one that is new goes into the result and into `waiting`.
    4. Stop when `waiting` is empty.

    Then sort the result into two groups. If you change the *name, the parameters or the kind of result*, direct callers must be **edited**. If only the value changes, they must be **retested**. If neither changes and only the inside does, nothing else is affected, and your test should show exactly that.
    """,
    reason="""
    **Complete for direct calls:** if a function's result depends on the changed one, there is a chain of uses between them. The search follows every link of every chain, so it finds the function. Each function enters `waiting` once, so the search ends even when functions use each other in a circle.

    **Cost:** with n functions and m uses, looking through the table for each function costs O(n · m) here. A reversed table, from each function to its users, makes it O(n + m).

    **What it misses:** text that somebody parses, a column in a database, a file another program reads, a name put together while running (`getattr(obj, "on_" + event)`). Search for the *format* as well as the name: the word in the header, the column name, the file extension.

    **What it exaggerates:** a caller may ignore the part that changed. The impact is a list of candidates to check. It is not a list of bugs.

    **Tradeoff:** a wide impact is a reason to add a new function and move callers one at a time. That costs a period with two versions. A narrow impact is a reason to change it directly.

    **Languages:** if you change a return type in C++ or Rust, the compiler lists most of the direct callers for you. If you change only the *meaning*, from metres to feet, it stays silent in all three languages.
    """,
    code="""
    uses = {
        "money": [],
        "tax": [],
        "invoice": ["money", "tax"],
        "email": ["invoice"],
        "yearly_report": ["invoice", "stock"],
        "stock": [],
    }

    def impact(changed):
        found = []
        waiting = [changed]
        while waiting:
            current = waiting.pop()
            for name, used in uses.items():
                if current in used and name not in found:
                    found.append(name)
                    waiting.append(name)
        return sorted(found)

    for name in ("money", "stock", "email"):
        print(f"change {name}: check {', '.join(impact(name)) or 'nothing else'}")
    """,
    lines={
        4: "The table lists what each function uses. We need the opposite direction, so the search below reads it from right to left.",
        12: "The work list starts with the function you want to change. It is not part of its own impact.",
        15: "Look through all functions, because any of them could be a user. Nothing in `money` itself says who calls it.",
        16: "`name not in found` stops the search from running in circles when two functions use each other.",
        18: "A user is itself changed, so its own users must be looked up. Leave this line out and you only find direct callers.",
    },
    predict=("You change `money`. Will `yearly_report` be in the list, although it never mentions `money`?",
             "Yes. It uses `invoice`, and `invoice` uses `money`."),
    blanks=[(16, "current in used", "Which functions use the one we are looking at?"), (18, "waiting.append(name)", "Its users must be looked up as well.")],
    mistake=("""
    uses = {
        "money": [],
        "tax": [],
        "invoice": ["money", "tax"],
        "email": ["invoice"],
        "yearly_report": ["invoice", "stock"],
        "stock": [],
    }

    def impact(changed):
        found = []
        waiting = [changed]
        while waiting:
            current = waiting.pop()
            for name in uses[current]:
                if name not in found:
                    found.append(name)
                    waiting.append(name)
        return sorted(found)

    for name in ("money", "stock", "email"):
        print(f"change {name}: check {', '.join(impact(name)) or 'nothing else'}")
    """, "It says that changing `money` affects nothing, and that changing `email` affects invoice, money and tax. That is what `email` depends on, not what depends on `email`.",
             "Follow the arrows backwards: collect the functions that *use* the current one, not the ones it uses."),
    checks=[
        ("You rename a parameter that some callers pass by name. Who must be edited?", ["Only the function itself", "Every direct caller that uses the name", "Every function in the impact list"], 1,
         "Direct callers that write the name break. Functions further up only see the same results as before."),
        ("You make `invoice` faster without changing its result. What do you expect in the impact list?", ["The same candidates, and none of their results should change", "An empty list, so no test is needed", "Only `money`"], 0,
         "The candidates are the same, because they depend on it. Tests on them should show no difference. That is your evidence."),
        ("Which user of `money` will a search for the name `money` miss?", ["`invoice`, which calls it", "A script that reads the finished e-mail and splits the amount at the dot", "A test that calls it"], 1,
         "The script depends on the format and never mentions the function."),
    ],
    exit="E02-X02", transfer="E02-X06",
    card=("How do you find everything a change to a function may affect?",
          "Go from the function to its callers, then to their callers, until nothing new appears. Then look for users of its output format, which no call shows."),
    glossary={"caller": "a function that uses another function", "impact": "everything whose behaviour may change because of an edit"},
)

lesson(
    id="E02-L03", title="Find the revision that broke it", skill="bisect-history", minutes=24,
    objective="Given one good and one bad revision, find the first bad one with about log₂ n tests, and state what must be true for the answer to be trusted.",
    prereqs=["E02-L01"],
    retrieve=("You search a sorted list of 1000 names and look at the middle each time. About how many looks do you need?",
              "About 10, because each look halves what is left and 2¹⁰ = 1024."),
    first="""
    You come home from a two-week holiday and the milk in the fridge is off. A camera took one picture of the carton every day. You could go through all 14 pictures. Or you look at day 7. If the milk is fine there, the trouble came later. If it is already off, it came on day 7 or before. After 4 pictures you know the day.

    A project history is that row of pictures. Each saved state is a **revision**. A program worked in revision 1 and is broken in revision 12. The **first bad revision** is the change after which the fault is there. Its difference to the previous revision is often only a few lines, and one of them is the cause or uncovers it.

    Halving the history like this is called **bisecting**, and `git bisect` does the bookkeeping for you.

    The milk teaches one more thing. Milk does not turn fresh again. Software can: a fault may appear, vanish and return. Then the middle picture tells you less than you think.
    """,
    build="""
    **Input:** revisions 1 to n, a known good one, a later known bad one, and a test that says good or bad. **Output:** the first bad revision.

    Revisions 1 to 12, where 1 is good, 12 is bad and the fault arrived in 9:

    | good | bad | middle | test says |
    |---|---|---|---|
    | 1 | 12 | 6 | good |
    | 6 | 12 | 9 | bad |
    | 6 | 9 | 7 | good |
    | 7 | 9 | 8 | good |
    | 8 | 9 | – | stop, the answer is 9 |

    **Invariant:** `good` was tested good, `bad` was tested bad, and good is older than bad. So the change from good to bad lies between them.

    1. Test both ends first. If the old one is already bad, you need an older one.
    2. While `bad` − `good` > 1, test the middle revision.
    3. Good: move `good` there. Bad: move `bad` there.
    4. When they are neighbours, `bad` is the first bad revision.
    5. Read the difference between those two and explain how it causes the symptom.

    Write the test before you start and do not change it on the way. The test must check the symptom from the report, not something close to it.
    """,
    reason="""
    **Correct:** at the end `good` and `bad` are neighbours, one tested good and the other bad. So this change turns the test from good to bad, whatever happened elsewhere. If the fault never went away once it was there, it is also the *first* such change.

    **If the fault came and went:** you still get a real good-to-bad change, but perhaps not the first one. A test that sometimes fails is worse. One wrong answer sends the search into the wrong half and it never comes back. Repeat a doubtful test before you believe it.

    **Cost:** each test halves the gap, so ⌈log₂(n − 1)⌉ tests are enough. For 1,000 revisions that is 10 tests, not 1,000.

    **Edge case:** some revisions do not even start. You cannot call them good or bad. Skip one and test its neighbour. If all revisions around the change are unusable, the honest answer is a small group of suspects.

    **What the answer is not:** the first bad revision is where the symptom begins. The cause may be older. A correct new feature can be the first to use an old, wrong function.

    **Tradeoff:** if you can already see the wrong line, fix it. Bisecting pays off when the code is unfamiliar and the test is quick.
    """,
    code="""
    history = [None, 0, 0, 1, 1, 2, 2, 2, 2, 7, 7, 8, 8]

    def is_bad(revision):
        print(f"  testing revision {revision}")
        return history[revision] >= 7

    def first_bad(good, bad):
        while bad - good > 1:
            middle = (good + bad) // 2
            if is_bad(middle):
                bad = middle
            else:
                good = middle
        return bad

    answer = first_bad(1, 12)
    print("first bad revision:", answer)
    print("last good revision:", answer - 1)
    """,
    lines={
        1: "One measured value per revision, for example seconds to start. Position 0 is unused, so that positions match revision numbers.",
        5: "The test, fixed before the search starts. “7 or more” is the reported symptom written as a yes or no question.",
        8: "Stop when the two are neighbours. Until then there is at least one untested revision between them.",
        11: "The middle is bad, so the first bad one is here or earlier. It must stay inside the range, so `bad` moves exactly to `middle`.",
        13: "The middle is good, so the first bad one is later. `good` always points at a revision that was really tested good.",
        14: "`bad` was tested bad and its neighbour was tested good. That pair is the evidence.",
    },
    predict=("The search starts with good = 1 and bad = 12. How many revisions will it test?",
             "Four: 6, 9, 7 and 8. The gap goes 11, 6, 3, 2, 1."),
    blanks=[(8, "bad - good > 1", "Go on while something lies between them."), (11, "bad = middle", "The middle itself may be the first bad one.")],
    mistake=("""
    history = [None, 0, 0, 1, 1, 2, 2, 2, 2, 7, 7, 8, 8]

    def is_bad(revision):
        print(f"  testing revision {revision}")
        return history[revision] >= 7

    def first_bad(good, bad):
        while bad - good > 1:
            middle = (good + bad) // 2
            if is_bad(middle):
                bad = middle - 1
            else:
                good = middle
        return bad

    answer = first_bad(1, 12)
    print("first bad revision:", answer)
    print("last good revision:", answer - 1)
    """, "It reports revision 8, which is good and was never tested. Revision 9 tested bad, and `bad = middle - 1` moved the marker past it.",
             "Move `bad` exactly to the revision that was tested bad. It may be the first bad one itself."),
    checks=[
        ("There are 500 revisions between the known good and the known bad one. Roughly how many tests do you need?", ["9", "50", "250"], 0,
         "2⁹ = 512, and each test halves what is left."),
        ("The middle revision does not start because of an unrelated error. What do you record?", ["Bad, because it does not work", "Good, because the reported fault is not visible", "Neither. Test a neighbour instead"], 2,
         "The test asks about one symptom. A revision where you cannot see the symptom gives no answer, and a guess may send the search the wrong way."),
        ("The first bad revision only adds a new caller of an old function. What is a fair conclusion?",
         ["The new caller must be removed", "The old function may have been wrong all along, and this revision made it visible", "The search made a mistake"], 1,
         "Bisecting finds where the symptom starts. The cause can be older."),
    ],
    exit="E02-X03", transfer="E02-X06",
    card=("What do you know for certain when a bisect ends, and what do you not know?",
          "You know that one neighbouring pair goes from tested good to tested bad. You do not know that this change is the cause, or that the fault never appeared earlier."),
    glossary={"revision": "one saved state of a project", "bisect": "find the first bad revision by testing the middle of what is left"},
)

lesson(
    id="E02-L04", title="A test that remembers one fault", skill="focused-regression-test", minutes=22,
    objective="Write a test that fails on the broken revision for the right reason, passes after the fix, and keeps passing when unrelated things change.",
    prereqs=["E02-L03"],
    retrieve=("You have the first bad revision. Name the two versions of the program on which you can now try a test.",
              "The bad revision and the one just before it. A good test fails on the first and passes on the second."),
    first="""
    After a fire, a house gets a smoke detector in the room where it started. You test it once with real smoke. If it stays silent, it is a white plastic box on the ceiling.

    A **regression** is a fault in something that used to work. A **regression test** is the smoke detector for one such fault. “With smoke” means that you run it against the broken program and see it fail. A test that you have only ever seen pass has not been tested.

    Say a list of 6 items, shown 3 per page, produced 3 pages with an empty one at the end. A test with 7 items passes on the broken program too. It is a detector with no battery. The test needs 6 items.

    The picture stops here: a smoke detector covers a whole room. A regression test covers one point. It says nothing about the next fault two lines further down.
    """,
    build="""
    **Input:** a broken version, a repair, and the smallest input that shows the fault. **Output:** one test with a clear name.

    | Items | Per page | Broken version | Correct | Does it expose the fault? |
    |---|---|---|---|---|
    | 7 | 3 | 3 | 3 | no |
    | 5 | 3 | 2 | 2 | no |
    | 6 | 3 | **3** | 2 | yes |
    | 0 | 3 | **1** | 0 | yes |

    **Invariant of a regression test:** red before the repair, green after it, and the only reason for the difference is this fault.

    1. Shrink the reported case. Remove items, fields and steps while the fault remains.
    2. Write down the correct result from the rules. Do not copy it from the repaired program.
    3. Run the test on the broken version. It must fail, and the message must describe the symptom.
    4. Repair the program and run it again.
    5. Look at each value in the test. If changing it would not matter, remove it or give it a dull value.
    6. Name the test after the behaviour: `test_full_last_page_adds_no_empty_page`.

    A test that also checks the page title, the date and the sort order will fail one day for reasons that have nothing to do with this fault. The person who sees it then will learn to ignore it.
    """,
    reason="""
    **Why red first:** a test can be green because the behaviour is right, because the input avoids the fault, or because the test never ran. Seeing it fail on the broken version rules out the last two.

    **Why small:** if the test has one action and one comparison, a failure points at one behaviour. With 12 comparisons you must bisect the test as well.

    **What it does not prove:** it covers one input. A repair such as `if items == 6: return 2` turns it green. Add the general cases to the ordinary tests of the function, or compare many values with a slow and obvious method, as the program below does.

    **Counterexample to “more is safer”:** a test that compares the full page text fails when somebody corrects a spelling mistake. After the third false alarm it is deleted, and the fault comes back.

    **Tradeoff:** a test at the level of the whole program catches the fault even if the code is reorganised, but it is slower and says less about the place. A test on one function is quick and exact, but it disappears with the function. Choose the lowest level at which the *symptom* is still visible.

    **Languages:** the same formula differs in the details. In Python `-(-6 // 3)` rounds up. In C++ and Rust integer division cuts towards zero, so use `(items + per_page - 1) / per_page` and check that the addition cannot overflow.
    """,
    code="""
    def pages_broken(items, per_page):
        return items // per_page + 1

    def pages_fixed(items, per_page):
        return (items + per_page - 1) // per_page

    def test_full_last_page_adds_no_empty_page(pages):
        got = pages(6, 3)
        assert got == 2, f"6 items, 3 per page: got {got} pages, expected 2"

    def outcome(test, version):
        try:
            test(version)
            return "passes"
        except AssertionError as e:
            return f"fails: {e}"

    print("before the repair:", outcome(test_full_last_page_adds_no_empty_page, pages_broken))
    print("after the repair: ", outcome(test_full_last_page_adds_no_empty_page, pages_fixed))

    slow = lambda items, size: len(range(0, items, size))
    wrong = [(i, s) for i in range(30) for s in range(1, 8) if pages_fixed(i, s) != slow(i, s)]
    print("other sizes that disagree with a slow count:", len(wrong))
    """,
    lines={
        2: "The fault: it always adds a page. For 7 items that is right by luck, so most lists look fine.",
        8: "The smallest interesting input: the last page is exactly full. 7 items would pass on both versions.",
        9: "The message holds input, result and expectation. Whoever sees it in a year needs nothing else.",
        18: "The detector is tested with smoke. If this line said “passes”, the test would be worthless.",
        21: "A slow method that is easy to believe: count the starting positions. It is a second opinion on the repair.",
        22: "The regression test guards one point. This line checks that the repair is not a special case for 6 and 3.",
    },
    predict=("The test uses 6 items with 3 per page. If it used 7 items, what would it say about the broken version?",
             "It would pass, because 7 // 3 + 1 = 3 is correct. The fault would stay hidden."),
    blanks=[(8, "6, 3", "Which input makes the last page exactly full?"), (18, "pages_broken", "On which version must a regression test fail?")],
    mistake=("""
    def pages_broken(items, per_page):
        return items // per_page + 1

    def pages_fixed(items, per_page):
        return (items + per_page - 1) // per_page

    def test_pages(pages):
        got = pages(7, 3)
        assert got == 3, f"7 items, 3 per page: got {got} pages, expected 3"

    def outcome(test, version):
        try:
            test(version)
            return "passes"
        except AssertionError as e:
            return f"fails: {e}"

    print("before the repair:", outcome(test_pages, pages_broken))
    print("after the repair: ", outcome(test_pages, pages_fixed))
    """, "The test passes before *and* after the repair. It would also pass if the fault came back tomorrow.",
             "Use an input on which the broken version is wrong, here 6 items with 3 per page, and watch the test fail once."),
    checks=[
        ("Your new test is green after the repair. What is still missing?", ["Nothing", "You have to see it fail on the broken version", "A longer name"], 1,
         "A green test may avoid the fault. Only a failure on the broken version shows that it can detect it."),
        ("Which test survives a new greeting on the page?", ["One that compares the whole page text", "One that compares only the number of pages", "One that compares the page with a saved screenshot"], 1,
         "It checks the behaviour that was broken and nothing else."),
        ("Somebody repairs the fault with `if items == 6: return 2`. What reveals that?", ["The regression test", "Comparing many sizes with a slow, obvious count", "Running the regression test twice"], 1,
         "The regression test covers exactly the point that was patched. You need other inputs."),
    ],
    exit="E02-X04", transfer="E02-X06",
    card=("What are the three demands on a regression test?",
          "It fails on the broken version because of the reported fault, it passes after the repair, and it ignores everything else."),
    glossary={"regression": "a fault in something that used to work", "regression test": "a test that would have caught one particular regression"},
)
