"""E09 lessons: testing and quality engineering."""
from authoring import lesson

lesson(
    id="E09-L01", title="Ask somebody who counts on their fingers", skill="independent-oracle", minutes=24,
    objective="Judge a fast function with a second answer that follows the definition, and find the smallest input on which the two disagree.",
    retrieve=("A test says `assert total([2, 3]) == total([2, 3])`. What does it prove?", "Almost nothing. Both sides come from the same function, so they agree even if it is wrong."),
    first="""
    A child adds 28 and 14 in the head and says 32. You could say "do it again". The child would use the same method and probably say 32 again. Instead you hand over a box of beans. The child counts 28 beans, then 14 more, then all of them. 42. Counting beans is slow and dull, and almost nothing can go wrong.

    The beans are an **oracle**: a second way to get the answer that you trust because it is plain. It must be **independent**. A friend who learned the same wrong trick would agree with the child.

    The picture stops working at one point. You would never count beans for every sum in a shop. An oracle is for testing. It may be a thousand times slower than the program, because it only has to handle small inputs.
    """,
    build="""
    **Task:** a lamp is on during several periods, for example from minute 2 to 5 and from minute 4 to 8. For how many minutes is it on? The answer is 6, because 4 to 5 counts once.

    **Fast program:** sort the periods and join those that overlap. **Oracle:** make a set of minutes, add each minute of each period, and count the set. That is the definition itself.

    | Periods | By the program | By the minutes |
    |---|---|---|
    | (2, 5) (4, 8) | 6 | {2,3,4,5,6,7} → 6 |
    | (0, 9) (1, 3) | 3 | {0,…,8} → 9 |

    The second row shows a fault. The short period lies inside the long one, and the program forgot the long end.

    1. Write the oracle from the *definition*, before you look at the program again.
    2. Make many small inputs. Small numbers produce overlaps, equal ends and empty cases.
    3. Compare. Keep the smallest input on which the answers differ.
    4. Decide by hand who is right. The oracle can be wrong too.

    **Rule for the expected value in any test:** it comes from the definition, from a calculation by hand, or from another method. It never comes from the program under test.
    """,
    reason="""
    **What agreement means.** If two methods with different ideas agree on 3,000 inputs, a fault would have to hit both in the same way. That is unlikely, not impossible. It is evidence and no proof.

    **What disagreement means.** At least one of them is wrong, or the task is unclear. For example: does the period (2, 5) include minute 5? A difference often uncovers a sentence that nobody had written down.

    **Cost.** The oracle needs time in proportion to the length of all periods. With minutes up to 8 that is nothing. With times in milliseconds over a year it would be hopeless. So keep the inputs small, and test large ones only for speed and for not crashing.

    **Counterexample.** You write the oracle by copying the program and renaming the variables. It agrees on every input, including the wrong ones.

    **Other independent sources.** A table worked out by hand. An older version that is slow and trusted. The reverse operation: unpack what you packed. A rule that every answer must obey, even if you do not know the answer.

    **Edge cases to include:** no periods, one period, equal periods, one inside another, two that only touch.

    **Languages.** The oracle may use another language than the program. A Python oracle for a C++ function also avoids that both overflow in the same place.
    """,
    code='''
    import random

    def lit_fast(periods):
        """Sort, then join periods that overlap."""
        total = 0
        start = end = None
        for a, b in sorted(periods):
            if end is None or a > end:
                total += (end - start) if end is not None else 0
                start, end = a, b
            else:
                end = b
        return total + (end - start if end is not None else 0)

    def lit_slow(periods):
        """The definition: collect every single minute."""
        minutes = set()
        for a, b in periods:
            minutes.update(range(a, b))
        return len(minutes)

    def smallest_difference(fast, rounds=3000):
        rng = random.Random(1)
        found = None
        for _ in range(rounds):
            periods = []
            for _ in range(rng.randint(0, 3)):
                a = rng.randint(0, 7)
                periods.append((a, rng.randint(a + 1, 8)))
            if fast(periods) != lit_slow(periods):
                size = (len(periods), sum(b - a for a, b in periods))
                if found is None or size < found[0]:
                    found = (size, periods)
        return found and found[1]

    bad = smallest_difference(lit_fast)
    print("smallest difference:", bad)
    print("program:", lit_fast(bad), " by the minutes:", lit_slow(bad))
    ''',
    lines={
        12: "This is the fault. A period that ends earlier than the present one must not pull the end back. `max(end, b)` would be right.",
        19: "`range(a, b)` leaves out b, as the task says. A set counts a minute once, even if two periods contain it.",
        23: "A fixed start value. The same inputs come on each run, so a failure can be repeated.",
        27: "At most three periods and minutes up to 8. Small inputs make overlaps likely and failures easy to read.",
        30: "The only question is whether two methods agree. Nobody had to calculate 3,000 answers by hand.",
        32: "Keep the smallest case. Two periods are easier to understand than twenty.",
    },
    predict=("The periods are (0, 9) and (1, 3). What does `lit_fast` return, and what is right?", "It returns 3, because the end moves back from 9 to 3. Right is 9."),
    blanks=[(19, "range(a, b)", "Which minutes belong to one period?"), (30, "!=", "When is an input interesting?")],
    mistake=('''
    import random

    def lit_fast(periods):
        total, start, end = 0, None, None
        for a, b in sorted(periods):
            if end is None or a > end:
                total += (end - start) if end is not None else 0
                start, end = a, b
            else:
                end = b
        return total + (end - start if end is not None else 0)

    def expected(periods):                  # "a second version", written by looking at the first
        total, first, last = 0, None, None
        for p, q in sorted(periods):
            if last is None or p > last:
                total += (last - first) if last is not None else 0
                first, last = p, q
            else:
                last = q
        return total + (last - first if last is not None else 0)

    rng = random.Random(1)
    bad = 0
    for _ in range(3000):
        starts = [rng.randint(0, 7) for _ in range(rng.randint(0, 3))]
        periods = [(a, rng.randint(a, 8)) for a in starts]
        bad += lit_fast(periods) != expected(periods)
    print("differences in 3000 inputs:", bad)
    ''', "It reports 0 differences, and the program is still wrong.",
             "Write the second answer from the definition, with another idea. If both have the same shape, they have the same fault."),
    checks=[
        ("Which source is a good oracle for a function that sorts names?", ["The same function called twice", "Check that each name is not smaller than the one before, and that the same names are there", "A copy of the function with other variable names"], 1, "The check follows the definition of *sorted*. The other two repeat the program."),
        ("The oracle and the program disagree. What do you know?", ["The program is wrong", "The oracle is wrong", "At least one is wrong, or the task is unclear"], 2, "Work out the small case by hand, then decide."),
        ("The oracle takes one second for an input of size 30. What do you do?", ["Throw it away", "Use it for small inputs", "Wait for size 1000"], 1, "Most mistakes show up on small inputs. The oracle needs to be right, not fast."),
    ],
    exit="E09-X02", transfer="E09-X06",
    card=("What makes a second answer a useful oracle?", "It follows the definition by another idea, so that it does not share the program's mistakes. It may be slow."),
    prereqs=("B01-L07",),
    glossary={"oracle": "a trusted second way to get the right answer", "independent": "made with another idea, so it does not repeat the same mistake"},
)

lesson(
    id="E09-L02", title="From three examples to a rule", skill="property-tests", minutes=26,
    objective="Replace a few examples by rules that hold for every input, generate inputs from a fixed start value, and shrink a failure to its core.",
    retrieve=("You cannot calculate the right answer for 3,000 inputs. What else could you compare the result with?", "A slow oracle, or a rule that every right answer obeys."),
    first="""
    You buy a new kettle. You could test it with one cup of water, and it works. Or you could say what must *always* be true: the water never runs out of the lid, the kettle switches off when it boils, and it never starts without water. Then you try it full, nearly empty, tilted and cold.

    The three sentences are **properties**. They hold for every cup, so you do not need to know the right result for each one. The different ways to fill the kettle are **generated inputs**.

    The picture stops working at one point: you get tired after ten cups. A program tries a thousand in a second. But it only tries what you let it invent. If your generator never makes an empty kettle, no property will ever meet one.
    """,
    build="""
    **Before the change.** `shorten(text, width)` makes a title fit on a small display. Three tests exist: "Jazz" in 10 places, "Morning Show" in 8, and an empty text. All pass.

    **The change, step by step:**

    1. Write what is always true:
       - the result has at most `width` characters,
       - a text that fits is not changed,
       - a text that was cut ends with `…`, and the part before it is the beginning of the text,
       - a text that was cut uses the full width, so nothing is lost without need.
    2. Write a generator that makes small and strange inputs: length 0 to 6, width 1 to 6.
    3. Check all rules for each input. Put the input into the message.
    4. **Shrink** a failure. Try a slightly smaller input again and again while it still fails.

    | Input | Result | Broken rule |
    |---|---|---|
    | "abcdef", 4 | "abc…" | none |
    | "abcd", 4 | "abc…" | a text that fits is not changed |

    **Other kinds of tests.** A *contract test* checks the promises between two components. A *snapshot test* compares with a text that a person has approved. An *end-to-end test* goes through the whole program. Properties are strongest for one function with a clear rule.
    """,
    reason="""
    **Are the rules enough?** Ask which wrong function would pass. "The result has at most `width` characters" alone accepts a function that always returns an empty text. Add rules until you cannot think of a wrong function that survives. Here the four rules leave only one possible result for each input.

    **Why a fixed start value?** The same inputs come each time. A red test stays red until something is repaired. You can add a second run with changing start values at night, as long as it prints the value.

    **Shrinking ends**, because the text gets shorter in each step. It finds an input from which you can remove nothing more, which is not always the smallest of all.

    **Cost.** 2,000 inputs of 6 characters take milliseconds. With large inputs the same number may take minutes. Prefer many small ones.

    **Counterexample.** A generator with texts of 50 to 100 letters and widths of 10 finds nothing here. The fault needs a text that fits exactly, and such a text never comes. The generator is part of the test.

    **Keep some examples.** An example shows a reader what the function is for. A property shows what it may never do. Good suites have both, and every fault that was found becomes one more example.

    **When there is no simple rule,** as for "a pleasant colour", properties do not help. Then a person has to look.
    """,
    code='''
    import random

    def shorten(text, width):
        if len(text) < width:
            return text
        return text[:width - 1] + "…"

    def broken_rule(text, width):
        """The first broken rule, or None."""
        result = shorten(text, width)
        if len(result) > width:
            return "too long"
        if len(text) <= width:
            return None if result == text else "a text that fits was changed"
        if len(result) < width:
            return "shorter than necessary"
        if not (result.endswith("…") and text.startswith(result[:-1])):
            return "not the beginning of the text"
        return None

    def shrink(text, width):
        """Make the failing input smaller while it still fails."""
        smaller = True
        while smaller:
            smaller = False
            for next_text, next_width in ((text[1:], width - 1), (text[1:], width), (text, width - 1)):
                if text and next_width >= 1 and broken_rule(next_text, next_width):
                    text, width, smaller = next_text, next_width, True
                    break
        return text, width

    for text, width in (("Jazz", 10), ("Morning Show", 8), ("", 5)):
        print("example", repr(text), width, "->", broken_rule(text, width) or "ok")
    rng = random.Random(7)
    for number in range(2000):
        text = "".join(rng.choice("abc") for _ in range(rng.randint(0, 6)))
        width = rng.randint(1, 6)
        if broken_rule(text, width):
            print(f"input {number}: {text!r}, width {width}: {broken_rule(text, width)}")
            print("smallest version:", shrink(text, width))
            break
    ''',
    lines={
        4: "The fault: a text with exactly `width` characters also fits. The comparison should be `<=`.",
        11: "The first rule alone would accept a function that returns nothing at all.",
        14: "For a text that fits, only one result is right. This rule finds the fault.",
        17: "The part before the sign must be the real beginning. Otherwise a function could show any letters.",
        26: "A step is allowed only if the input gets smaller and still fails. So the loop ends, and the result still shows the fault.",
        33: "The three old examples pass. None of them has a text that fits exactly.",
        36: "Short texts and small widths. In about one of seven cases the length equals the width.",
    },
    predict=("The text is \"ab\" and the width is 2. What does `shorten` return, and which rule is broken?", "It returns a… and breaks the rule that a text that fits is not changed."),
    blanks=[(13, "len(text) <= width", "When does a text fit?"), (17, "text.startswith(result[:-1])", "What must be true for the letters before the sign?")],
    mistake=('''
    import random

    def shorten(text, width):
        return ""                           # nobody would notice

    rng = random.Random(7)
    for _ in range(2000):
        text = "".join(rng.choice("ab ") for _ in range(rng.randint(0, 6)))
        width = rng.randint(1, 6)
        assert len(shorten(text, width)) <= width
    print("2000 inputs passed")
    ''', "2,000 inputs pass, and the function never shows a single letter.",
             "Ask which useless function would pass, and add the rule that stops it. Here: a text that fits is not changed."),
    checks=[
        ("Which property is the strongest for a function that reverses a list?", ["The result has the same length", "Item i of the result is item n − 1 − i of the input", "The result is a list"], 1, "It leaves one possible answer. The other two accept many wrong functions."),
        ("A property test with a new start value each time fails once a week. What helps most?", ["Run it again", "Print the start value, so that the failure can be repeated", "Use fewer inputs"], 1, "A failure that can be repeated can be repaired."),
        ("The generator makes numbers from 1 to 1,000,000. Which fault will it hardly ever show?", ["One for the input 0", "One for even numbers", "One for large numbers"], 0, "0 is not in the range at all. The generator decides what the test can see."),
    ],
    exit="E09-X04", transfer="E09-X06",
    card=("How do you know that your properties are strong enough?", "Try to write a wrong or useless function that satisfies all of them. If you can, a rule is missing."),
    prereqs=("E09-L01",),
    glossary={"property": "a rule that every right result obeys", "generator": "code that invents inputs", "shrinking": "making a failing input smaller while it still fails"},
)

lesson(
    id="E09-L03", title="Green, green, red, green", skill="flaky-tests", minutes=25,
    objective="Find the hidden input of a test that fails sometimes, replay the failure on demand, and remove its cause without weakening the test.",
    retrieve=("The same program gets the same input and gives another result. What must be different?", "Something that was not counted as input: time, chance, order, or data left over from before."),
    first="""
    Your bicycle lamp goes out now and then. You shake it, it works, you ride on. Two weeks later you stand in the dark. The lamp was not moody. A cable is loose, and it loses contact when you ride over a kerb. As soon as you know "kerb", you can make it fail ten times in a row, and then you can repair it.

    A test that is sometimes green and sometimes red, although nobody changed anything, is called **flaky**. It has a kerb too: some input that you did not notice. Common ones are the clock, random numbers, the order of the tests, and leftovers from an earlier test.

    The picture stops working at one point. With a lamp you repair the cable. With a test you must first find out *whose* cable is loose, the one of the test or the one of the program. Both happen.
    """,
    build="""
    Three tests share a settings dictionary. The test runner mixes their order to find hidden links. On some mornings one test is red.

    **Investigate:**

    1. **Collect.** Note what was different in the red runs. The runner prints its start value: 5 is red, 4 is green.
    2. **Replay.** Run start value 5 ten times. It is red ten times. The hidden input is therefore the *order*.
    3. **Narrow down.** Which test must run first? Try each other test alone before the red one.

    | Order | Result of `test_greeting` |
    |---|---|
    | greeting | green |
    | rounding, greeting | green |
    | german, greeting | **red** |

    4. **Explain.** `test_german` sets the language to German and never sets it back.
    5. **Repair the cause.** Each test gets its own settings.
    6. **Prove.** Try all orders. Three tests have only 6.

    **Other hidden inputs and their cure:**

    | Hidden input | Cure |
    |---|---|
    | time | pass in a clock |
    | chance | pass in a source with a start value |
    | order of a set | sort, or compare as sets |
    | order of threads | a schedule that you decide |
    """,
    reason="""
    **Why not run it again?** If a real fault appears in 1 run of 6, then three tries hide it in 215 of 216 cases. The test still costs time and no longer warns.

    **Why not relax the test?** "Accept English or German" makes it green and removes the promise. First find the cause. Then decide whether the promise was wrong.

    **Is the program innocent?** Here the leftover belongs to the tests. But the program also keeps settings in one global place. Two users of a server would disturb each other in the same way. A flaky test often points to a real weakness.

    **Finished when?** A repair is proved if the old failure can be replayed before it and is gone after it, with the *same* start value. "It has been green since Tuesday" proves little.

    **How many green runs are enough?** If a fault appears in 1 of 6 runs, 25 green runs in a row happen by luck in about 1 of 100 cases. For a fault in 1 of 1,000 you would need thousands. So trying all orders, or controlling the input, beats counting.

    **Limits.** You cannot always replay. The network or a busy computer may be involved. Then record more: the start value, times, the last requests. And keep such a test apart, visible and with a date by which it must be repaired.

    **Counterexample.** A longer pause makes a timing test green on your computer. On a slower one it is red again.
    """,
    code='''
    import itertools
    import random

    settings = {"language": "en"}

    def greet():
        return {"en": "Hello", "de": "Hallo"}[settings["language"]]

    def test_greeting():
        assert greet() == "Hello"

    def test_german():
        settings["language"] = "de"
        assert greet() == "Hallo"

    def test_rounding():
        assert round(2.4) == 2

    def reset():
        settings.clear()
        settings["language"] = "en"

    def run(order, clean_before_each):
        reset()
        red = []
        for test in order:
            if clean_before_each:
                reset()
            try:
                test()
            except AssertionError:
                red.append(test.__name__)
        return red

    tests = [test_greeting, test_german, test_rounding]
    for seed in range(4, 8):
        order = random.Random(seed).sample(tests, 3)
        print("start value", seed, [t.__name__[5:] for t in order], "red:", run(order, False))
    for first in (test_rounding, test_german):
        print(first.__name__, "before the greeting, red:", run([first, test_greeting], False))
    red_orders = [o for o in itertools.permutations(tests) if run(o, True)]
    print("with fresh settings,", len(red_orders), "of 6 orders are red")
    ''',
    lines={
        13: "The test changes something that outlives it. This is the loose cable.",
        24: "Each complete run starts clean. So the tests can only disturb each other, not the next run.",
        27: "The repair: every test begins with the same settings, whoever ran before.",
        37: "The start value decides the order. If you print it, everybody can replay the red run.",
        40: "Narrowing down: one test before the red one. Two short runs name the cause.",
        41: "All orders instead of many lucky ones. For three tests that is only six.",
    },
    predict=("The order is german, rounding, greeting, without a reset between them. Which tests are red?", "Only the greeting. It gets Hallo, because the language is still de."),
    blanks=[(27, "clean_before_each", "When does a test get fresh settings?"), (41, "itertools.permutations(tests)", "How do you get every possible order?")],
    mistake=('''
    import random

    settings = {"language": "en"}

    def greet():
        return {"en": "Hello", "de": "Hallo"}[settings["language"]]

    def test_german():
        settings["language"] = "de"
        assert greet() == "Hallo"

    def test_greeting():
        for attempt in range(3):            # "it is only flaky, try again"
            if greet() == "Hello":
                return
            settings["language"] = "en"
        raise AssertionError

    for seed in range(4, 8):
        settings["language"] = "en"
        for test in random.Random(seed).sample([test_german, test_greeting], 2):
            test()
        print("start value", seed, "green")
    ''', "Every run is green. The test repairs the settings by itself, and nobody will hear about the shared state again.",
             "Remove the repetition. Give each test fresh settings, and prove it by trying every order."),
    checks=[
        ("A test is red for start value 5, ten times out of ten. What have you achieved?", ["The test is broken", "The hidden input is under control, so the failure can be studied", "Bad luck"], 1, "A failure on demand is the most valuable step of the investigation."),
        ("A test compares `list(some_set)` with a fixed list and is flaky. What is the right repair?", ["Compare the sorted values, if the order has no meaning", "Run it three times", "Delete it"], 0, "A set has no promised order. The test demanded something that nobody promised."),
        ("After the repair, which evidence is the best?", ["Five green runs", "The start value that was red before is green now, and so are all other orders", "A colleague agrees"], 1, "It shows that the known cause is gone, not only that luck was good."),
    ],
    exit="E09-X03", transfer="E09-X06",
    card=("A test fails sometimes. What are the first three steps?", "Collect what differed, replay the failure on demand with the same start value or order, and narrow it down to one cause."),
    prereqs=("E09-L01",),
    glossary={"flaky test": "a test whose result changes although nobody changed the code", "start value": "the number that decides all later random numbers, also called seed"},
)

lesson(
    id="E09-L04", title="The stand-in who says yes to everything", skill="test-boundaries", minutes=25,
    objective="Explain what a test with a stand-in cannot show, and keep the stand-in honest by running one contract check on it and on the real component.",
    retrieve=("A test replaces the calculation by a fixed answer. What does it still test?", "Only the code around it, for example the sentence into which the answer is written."),
    first="""
    An actor learns a love scene with a coat stand, because the partner is ill. The coat stand never moves, never forgets a line and never coughs. All rehearsals go well. On the evening of the performance the partner steps forward at the wrong moment, and nobody knows what to do.

    Tests use coat stands too. Instead of a real mail service or a real database you put in a **test double**, a simple object with the same methods. It is fast and always there. That is useful, and it is a danger, because it is usually *friendlier* than the real thing.

    The picture stops working at one point. You can teach the coat stand. If you write down what the real partner does, you can check whether the stand-in does the same. That list is a **contract test**.
    """,
    build="""
    A shop sends text messages through a service. The service refuses texts of more than 160 characters and numbers without a `+`. The stand-in accepts everything and writes it into a list.

    | | Real service | Stand-in |
    |---|---|---|
    | 40 characters, `+49…` | sent | noted |
    | 200 characters | **refused** | noted |
    | number `0176…` | **refused** | noted |

    All tests of the shop are green. On the first day every long message is lost.

    **Keep the stand-in honest:**

    1. Write the promises of the real service as checks. Each check gets *any* gateway as its argument.
    2. Run them against the real service, perhaps once a night. Now you know that you understood it.
    3. Run the same checks against the stand-in on every change.
    4. When the real service changes, step 2 turns red. Change the checks, then the stand-in, then your program.

    **Choose the right size of test:**

    | Test | Finds | Misses |
    |---|---|---|
    | one function | wrong logic, very fast | wrong use of others |
    | with a stand-in | wrong reaction to known answers | unknown behaviour of the real thing |
    | with the real thing | wrong assumptions | rare failures that you cannot cause |
    | whole program | broken connections | where exactly the fault is |
    """,
    reason="""
    **Why the contract check works:** the stand-in and the service pass the same list. Your program may then rely on everything in the list, whichever of the two it gets.

    **What it does not promise.** Only listed promises are checked. If nobody wrote down that the service is slow on Mondays, both pass and the shop still fails on Monday. A stand-in is never better than your knowledge of the original.

    **Coverage.** A tool can tell you that a line was *run*. It cannot tell you that anything was *checked*. A test that calls each function and compares nothing reaches 100 percent. A better question: if I put a fault into this line, does a test turn red? Trying that on purpose is called **mutation testing**.

    **Counterexample.** "We mock everything, so the tests are fast." Such a test often repeats the code line by line: it expects that `send` is called with these words. Each harmless rewrite turns it red, and a wrong assumption stays green. Prefer to check results over checking calls.

    **What a stand-in does best:** cause failures. You can hardly ask the real service to break the connection after the third message. The stand-in does it on demand.

    **Cost.** Contract checks against the real service need access, time and perhaps money. Run few, and run them regularly.

    **Limit of all tests.** They show that chosen cases work. They cannot show that a rule nobody thought of is kept. That is why reading, reviewing and watching the running system stay necessary.
    """,
    code='''
    class RealService:
        """Behaves as the provider's manual says."""
        def send(self, number, text):
            if not number.startswith("+"):
                return "refused: number"
            if len(text) > 160:
                return "refused: too long"
            return "sent"

    class FriendlyStandIn:
        def send(self, number, text):
            return "sent"

    class HonestStandIn:
        def __init__(self):
            self.sent = []

        def send(self, number, text):
            if number[:1] != "+":
                return "refused: number"
            if len(text) >= 161:
                return "refused: too long"
            self.sent.append((number, text))
            return "sent"

    def broken_promises(service):
        """The contract. It knows nothing about who is behind `service`."""
        cases = [("+4917", "x" * 160, "sent"), ("+4917", "x" * 161, "refused: too long"), ("0176", "hi", "refused: number")]
        return [f"{number}, {len(text)} characters" for number, text, want in cases if service.send(number, text) != want]

    def remind(service, number, name):
        text = f"Dear {name}, your order has arrived. " + "Please bring the letter. " * 6
        return service.send(number, text) == "sent"

    for kind in (RealService, FriendlyStandIn, HonestStandIn):
        works = remind(kind(), "+4917", "Kim")
        print(f"{kind.__name__:15} reminder sent: {works!s:5}  broken promises: {broken_promises(kind())}")
    ''',
    lines={
        12: "The coat stand. Every test with it is green, whatever the program sends.",
        19: "The honest stand-in is written in its own way. Only the behaviour has to be the same.",
        23: "It also remembers what was sent. That is a real advantage over the original in a test.",
        28: "The cases stand at the border: 160 is allowed, 161 is not. The expected answers come from the manual.",
        29: "The same check runs on all three. It must be empty for the real service, or you have misread the manual.",
        32: "The program's fault: this text has more than 160 characters. Only a strict partner shows it.",
    },
    predict=("With which of the three partners does the test of `remind` stay green?", "Only with the friendly stand-in. The other two refuse the long text."),
    blanks=[(29, "!= want", "When is a promise broken?"), (28, "161", "Which length is the first one that must be refused?")],
    mistake=('''
    from unittest.mock import Mock

    def remind(service, number, name):
        text = f"Dear {name}, your order has arrived. " + "Please bring the letter. " * 6
        return service.send(number, text) == "sent"

    service = Mock()
    service.send.return_value = "sent"
    assert remind(service, "+4917", "Kim") is True
    service.send.assert_called_once()
    print("test passed, coverage of remind: 100 percent")
    ''', "The test passes and each line was run. The real service would refuse this message.",
             "Give the test a stand-in that keeps the provider's rules, and check those rules against the real service from time to time."),
    checks=[
        ("The contract check is green for the stand-in and red for the real service. What is most likely?", ["The stand-in is wrong", "Your idea of the service is wrong, or the service has changed", "The program is wrong"], 1, "The check describes what you believe. The real service is the authority."),
        ("What does 100 percent coverage promise?", ["No faults", "Every line was run at least once", "Every line was checked"], 1, "Running is not checking. A test without a comparison also counts."),
        ("For which task is a stand-in better than the real service?", ["Learning how the service treats long texts", "Showing what your program does when the third call fails", "Measuring the speed of the service"], 1, "It can fail on command. The other two need the original."),
    ],
    exit="E09-X05", transfer="E09-X06",
    card=("How do you stop a stand-in from hiding faults?", "Run the same contract checks on the stand-in and on the real component. Whatever the program relies on must be in these checks."),
    prereqs=("E09-L02",),
    glossary={"test double": "a simple object that takes the place of a real component in a test", "contract test": "checks of the promises between two components, usable for each implementation", "coverage": "the part of the code that was run by tests"},
)
