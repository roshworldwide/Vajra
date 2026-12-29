from authoring import lesson

lesson(
    id="E03-L01", title="Make the wrong state impossible to write", skill="invalid-states", minutes=24,
    objective="Replace a group of flags by one value per real situation, so that combinations that make no sense cannot be created by accident.",
    retrieve=("A function returns −1 when it finds nothing. A caller uses the result as a list position. What happens in Python?",
              "`items[-1]` is the last item. The caller gets a wrong answer and no error."),
    first="""
    A traffic light has three lamps that could each be on or off. That makes 2 · 2 · 2 = 8 patterns. Only a few of them mean something. Red and green together would cause an accident, so the control box is built in a way that cannot show it.

    A download in a program often looks like three loose lamps: `running`, `done`, `failed`. What does `done = True` and `failed = True` mean? Nobody knows. But the program can get into that state, and then every screen guesses differently.

    A **state** is one real situation: running, done, failed. An **invalid state** is a combination that your data can hold but that means nothing. The repair is to stop storing lamps and to store the situation itself, together with exactly the facts that belong to it. A running download has a percentage. A finished one has a file. A failed one has a reason.

    The comparison ends where hardware ends. A lamp box is fixed at the factory. In a program, somebody will add a state next month, and every place that handles states has to be found again.
    """,
    build="""
    **Input:** the fields you store today. **Output:** one type per situation, holding only what is true in that situation.

    | `done` | `failed` | `path` | Meaning |
    |---|---|---|---|
    | no | no | none | running |
    | yes | no | map.pdf | done |
    | no | yes | none | failed |
    | yes | yes | none | nothing. Which one wins? |
    | yes | no | none | nothing. Done, but where is it? |

    **Invariant:** if a value exists, it is meaningful. There is no later check for “but can this combination happen”.

    1. List the situations a person would name. Ignore the current fields.
    2. For each one, list the facts that are always known in it. Here: a percentage, a path, a reason.
    3. Give each situation its own type with those facts as required fields.
    4. In every place that reads the state, handle each type once, and fail loudly for an unknown one.
    5. Make values unchangeable. To move from running to done, create a new value.

    Step 3 is where the wins come from. `Done` cannot be created without a path, so no screen has to ask whether the path is missing.
    """,
    reason="""
    **Why it works:** with three independent flags you have 8 combinations and must defend against 5 of them in every reader. With one value per situation there are 3 possibilities and nothing to defend against. The mistake moves from “somewhere, later, on some screen” to the line that tries to create the bad value.

    **Is it always worth it?** For one flag, no. `muted = True` has two meanings and both are valid. The method pays off as soon as two fields depend on each other.

    **Edge case:** data from outside, such as a file or a form, can still hold nonsense. Check it once at the border, create the proper type there, and let the inside of the program rely on it.

    **Tradeoff:** more types mean more names, and saving them to a file takes a small conversion. In return the readers get shorter.

    **Languages:** here they really differ. **Rust** has this built in: `enum Download { Running(u8), Done(PathBuf), Failed(String) }`, and a `match` that forgets one variant does not compile. **C++** has `std::variant` with `std::visit`. A visitor without a case for one of the types does not compile either, but the error text is long. **Python** checks nothing until the line runs, so the `raise TypeError` at the end of the function is your only alarm. A type checker can find the missing case earlier if you use one.
    """,
    code="""
    from dataclasses import dataclass
    from itertools import product

    @dataclass(frozen=True)
    class Running:
        percent: int

    @dataclass(frozen=True)
    class Done:
        path: str

    @dataclass(frozen=True)
    class Failed:
        reason: str

    def label(state):
        if isinstance(state, Running):
            return f"{state.percent}% loaded"
        if isinstance(state, Done):
            return f"open {state.path}"
        if isinstance(state, Failed):
            return f"try again: {state.reason}"
        raise TypeError(f"no label for {state!r}")

    for state in (Running(40), Done("map.pdf"), Failed("no network")):
        print(label(state))

    flags = list(product([False, True], repeat=3))
    print("three flags:", len(flags), "combinations for 3 situations")
    try:
        Done()
    except TypeError:
        print("a finished download without a file cannot be created")
    """,
    lines={
        4: "`frozen=True` makes the value unchangeable. A running download cannot turn into a half-finished mix while somebody is looking at it.",
        10: "The path is a required field of `Done` and exists nowhere else. No reader has to ask “done, but is there a path?”.",
        18: "One branch per situation. Each branch can use the facts of that situation without checking whether they are there.",
        23: "The alarm for the state somebody adds next month. Without it `label` returns None and the screen shows “None”.",
        28: "Eight combinations of three flags, for three situations. The other five are the bugs that the types above rule out.",
        31: "The mistake is caught in the line that makes it, not on a screen an hour later.",
    },
    predict=("What happens if somebody writes `Done()` and forgets the path?",
             "Python raises a TypeError at that line, because `path` is a required field. No download without a file can exist."),
    blanks=[(17, "isinstance(state, Running)", "Which situation is this branch for?"), (23, "raise TypeError", "What should happen for a state nobody has handled?")],
    mistake=("""
    from itertools import product

    def label(done, failed, percent, path, reason):
        if done:
            return f"open {path}"
        if failed:
            return f"try again: {reason}"
        return f"{percent}% loaded"

    print(label(False, False, 40, None, None))
    print(label(True, False, 100, "map.pdf", None))
    print(label(True, True, 80, None, "no network"))

    flags = list(product([False, True], repeat=3))
    print("three flags:", len(flags), "combinations for 3 situations")
    """, "The failed download shows “open None”. The code that ended the download set `done`, the error code set `failed`, and this function happened to ask for `done` first.",
             "Store one value per situation. Then done and failed cannot both be true, and `Done` cannot exist without a path."),
    checks=[
        ("A booking stores `cancelled` and `seat`. A cancelled booking must not have a seat. What is the best change?",
         ["A comment that says so", "Two types: one with a seat and one without", "A check in every function that reads bookings"], 1,
         "Then a cancelled booking with a seat cannot be created, and no reader has to check for it."),
        ("Which single field does *not* need this treatment?", ["`muted`, true or false", "`error` together with `result`", "`start` together with `end`, where end may not come first"], 0,
         "Both values of `muted` are meaningful, and it depends on no other field."),
        ("You add a state `Paused` to the Rust enum and forget one `match`. What happens?", ["The program prints nothing", "It does not compile", "It panics when a paused download appears"], 1,
         "A `match` must cover every variant. That is the main practical difference to a chain of `isinstance` in Python."),
    ],
    exit="E03-X04", transfer="E03-X06",
    card=("Two fields may not take certain values together. What do you change first?",
          "The data. Create one type per real situation with exactly its facts, so that the forbidden combination cannot be built."),
    glossary={"state": "one real situation a thing can be in", "invalid state": "a combination your data can hold but that has no meaning"},
)

lesson(
    id="E03-L02", title="Change an interface while old callers keep working", skill="compatible-api-change", minutes=24,
    objective="Introduce a clearer interface, let the old one delegate to it, and move callers over one at a time without a single broken day.",
    prereqs=["E03-L01"],
    retrieve=("You change what a function returns. Who has to be edited and who has to be retested?",
              "Direct callers are edited if name, parameters or type change. Everybody who depends on the value is retested."),
    first="""
    A city builds a new bridge next to the old one. Both are open for a year. Road signs are changed one after the other. When the last lorry uses the new bridge, the old one is taken down. On no day is the river without a bridge.

    An **interface** is what a function promises: its name, its parameters, its result and its errors. Suppose the old one is `remind("Kim", True)`. Nobody can tell what `True` means, and last week somebody guessed wrong. You want `send_reminder("Kim", sound=False)`.

    If you change the old function directly, all callers must change in the same minute. If you add the new one beside it, they can move when it suits them. The old function stays as a thin **adapter**: it translates the old call into a new one and contains no logic of its own.

    Where the picture breaks: two bridges carry traffic independently. Two copies of the same logic drift apart. So the old function must really go *through* the new one.
    """,
    build="""
    **Input:** an old function with callers you do not control. **Output:** a new function that does the work, and an old one that only translates.

    The old parameter was `silent`. The new one is `sound`. Look at the table before you write the adapter:

    | Old call | Meaning | New call |
    |---|---|---|
    | `remind("Kim")` | with sound | `send_reminder("Kim", sound=True)` |
    | `remind("Kim", False)` | with sound | `send_reminder("Kim", sound=True)` |
    | `remind("Kim", True)` | silent | `send_reminder("Kim", sound=False)` |

    **Invariant:** every old call gives the same result, the same errors and the same side effects as before, on every day of the change.

    1. Write tests for the old function as it behaves today, including its odd corners.
    2. Add the new function with the logic inside.
    3. Turn the old one into an adapter. The tests from step 1 must still pass.
    4. Make old calls visible: count them or warn, without changing their result.
    5. Move the callers one by one.
    6. When the count has stayed at zero long enough, remove the old one.

    The defaults deserve a second look. A changed default changes every call that does not mention it, and none of those callers will show up in a search for the parameter.
    """,
    reason="""
    **Why it is safe:** after step 3 there is one implementation. Old and new callers cannot get different behaviour, because both reach the same line. Each later step touches one caller and can be undone alone.

    **What “the same” includes:** the type of the result, the order of a list, the kind of error, and whether the arguments are changed. A caller may rely on any of them, whether or not it was documented.

    **Counterexample to “it is only a rename”:** `silent` became `sound`, so the meaning is reversed. An adapter that passes the value straight through compiles, runs, and reverses every notification.

    **Cost:** for a while you have two names. That is confusing if it never ends. Write down a date or a condition for step 6.

    **Alternative:** change everything at once. If all callers are in one folder and you have tests, that is quicker and cleaner. The bridge is for callers you cannot see or cannot change today.

    **Languages:** Python can force readable calls with `*`, which makes later parameters keyword-only. C++ has no named arguments. There, two small types or an `enum class Sound { on, off }` do the same job and are checked by the compiler. Rust has none either and uses enums or a small options struct. In C++ and Rust, `[[deprecated]]` and `#[deprecated]` make the compiler list the old calls for you.
    """,
    code="""
    old_calls = []

    def send_reminder(name, *, sound=True):
        return f"{name}: {'ding' if sound else 'quiet'}"

    def remind(name, silent=False):
        old_calls.append(name)
        return send_reminder(name, sound=not silent)

    before = {("Kim",): "Kim: ding", ("Kim", False): "Kim: ding", ("Kim", True): "Kim: quiet"}
    for arguments, expected in before.items():
        got = remind(*arguments)
        print("remind" + repr(arguments), "->", got, "| same as before:", got == expected)

    print(send_reminder("Lou", sound=False))
    try:
        send_reminder("Lou", False)
    except TypeError:
        print("a bare False is refused by the new function")
    print("calls that still use the old name:", len(old_calls))
    """,
    lines={
        3: "The `*` makes `sound` keyword-only. A call must say what it means, so nobody can write a mysterious `True` again.",
        6: "Same name, same parameters, same default as always. For an old caller nothing has happened.",
        7: "Step 4: old calls become visible. When this list stays empty for long enough, the old function can go.",
        8: "The adapter translates and does nothing else. `not` is needed because the new parameter has the opposite meaning.",
        10: "The behaviour of the old function, written down *before* the change. Without this table, “same as before” is only a hope.",
        17: "The new interface refuses the unclear call instead of guessing.",
    },
    predict=("An old caller writes `remind(\"Kim\", True)`. Does Kim's phone make a sound after the change?",
             "No. The old parameter means silent, and the adapter turns True into sound=False."),
    blanks=[(8, "sound=not silent", "The two parameters have opposite meanings."), (3, "*, ", "What makes the last parameter keyword-only?")],
    mistake=("""
    old_calls = []

    def send_reminder(name, *, sound=True):
        return f"{name}: {'ding' if sound else 'quiet'}"

    def remind(name, silent=False):
        old_calls.append(name)
        return send_reminder(name, sound=silent)

    before = {("Kim",): "Kim: ding", ("Kim", False): "Kim: ding", ("Kim", True): "Kim: quiet"}
    for arguments, expected in before.items():
        got = remind(*arguments)
        print("remind" + repr(arguments), "->", got, "| same as before:", got == expected)

    print(send_reminder("Lou", sound=False))
    print("calls that still use the old name:", len(old_calls))
    """, "Every old call does the opposite of what it did before. The program runs without an error, so only the comparison with the old behaviour shows it.",
             "Translate the meaning, not only the name: `sound=not silent`. Write the table of old calls first."),
    checks=[
        ("Why must the old function call the new one instead of keeping its own copy of the code?", ["It is faster", "So that a later repair reaches both kinds of callers", "Python requires it"], 1,
         "Two copies drift apart. With one implementation there is one place to repair."),
        ("The new function returns a generator, the old one returned a list. What should the adapter do?", ["Return the generator, since both can be looped over", "Return `list(...)` of it", "Raise a warning"], 1,
         "Old callers may take the length, index it or loop twice. The adapter has to keep the old promise."),
        ("When may the old function be removed?", ["As soon as the new one has tests", "After one week", "When you have evidence that nobody calls it any more"], 2,
         "The count of old calls, or a compiler that lists them, is evidence. A date alone is not."),
    ],
    exit="E03-X02", transfer="E03-X06",
    card=("What are the steps for replacing an interface without breaking old callers?",
          "Record the old behaviour in tests, put the logic into the new function, turn the old one into an adapter, make old calls visible, move callers one by one, then remove it."),
    glossary={"interface": "what a function promises: name, parameters, result and errors", "adapter": "a thin function that translates an old call into a new one"},
)

lesson(
    id="E03-L03", title="Who closes it, and what if something fails first?", skill="ownership-lifetimes", minutes=24,
    objective="Name exactly one owner for a resource, release it once on every path including errors, and compare how Python, C++ and Rust enforce that.",
    prereqs=["E03-L01"],
    retrieve=("A function has two `return` lines and can raise an error in between. In how many ways can it end?",
              "Three: either return or the error. Anything that must happen at the end has to happen in all three."),
    first="""
    You borrow the key of a meeting room. If you leave through the front door, you hand it in. One day the fire alarm rings, everybody leaves through the side door, and the key goes home with you. The room is locked for two days.

    A file, a network connection, a lock and a printer are such keys. They exist in small numbers and somebody must hand them back. This is called a **resource**. A **leak** is a resource that nobody handed back.

    The rule is short: each resource has one **owner**, and the owner gives it back on every way out. “Every way out” includes the side door: an error in the middle of the work.

    There is an opposite mistake. Two people both feel responsible and the key is handed in twice. By the second time, somebody else has already borrowed it, and now their room is open. The comparison is good up to this point. It ends because a program can make “hand it in when leaving” automatic, and people cannot.
    """,
    build="""
    **Input:** a piece of work that needs a resource. **Output:** the result or an error, and in both cases the resource is free again exactly once.

    One printer, three jobs with 2, 0 and 3 pages. A job with 0 pages raises an error.

    | Step | Reserved | Without a safe exit | With a safe exit |
    |---|---|---|---|
    | job 1 starts and ends | A3, then free | free | free |
    | job 2 fails | A3 | **still reserved** | free |
    | job 3 starts | – | refused | works |

    **Invariant:** between two jobs, nothing is reserved.

    1. Find the line that takes the resource. The function around it is the owner.
    2. Put the release where it runs on every way out: `with` or `finally` in Python, a destructor in C++, `Drop` in Rust.
    3. Take the resource *before* the protected block starts. If taking it fails, there is nothing to give back.
    4. Functions that receive the resource only borrow it. They use it and never release it.
    5. Test the way out through an error on purpose.

    When you investigate a leak, do not start at the line that reports “no printer free”. That is a victim. Count what is reserved after each job, and find the first job after which the count is not zero.
    """,
    reason="""
    **Why `finally` is enough:** it runs after a normal end, after `return` and after an error. So there is no way out of the block that skips it. And since only the owner has this block, the release happens once.

    **Edge case, taking fails:** `try: reserve()` … `finally: release()` looks right. If `reserve()` fails because somebody else holds the printer, the `finally` releases *their* reservation. Take first, then protect.

    **Edge case, handing over:** sometimes a function creates a resource and returns it. Then ownership moves to the caller. Say so in the name or the documentation, for example `open_log`. If you cannot say who owns it, nobody does.

    **Cost:** nothing at run time worth mentioning. The price is that the lifetime must fit a block. Resources that live longer than one function need an owning object with a clear `close`.

    **Languages:** **C++** ties the release to the object: when it goes out of scope its destructor runs, also during an exception. Copying such an object would release twice, so owners forbid copying and allow moving. **Rust** does the same with `Drop`, and the compiler refuses to use a value that was moved away, so the double release does not compile. **Python** frees memory by itself, but not at a promised moment, so files and locks need `with`. A forgotten `with` gives no error, only a leak that shows up on a busy day.
    """,
    code="""
    from contextlib import contextmanager

    reserved = set()

    @contextmanager
    def printer(name):
        if name in reserved:
            raise RuntimeError(f"{name} is reserved by somebody else")
        reserved.add(name)
        try:
            yield name
        finally:
            reserved.remove(name)

    def print_poster(pages):
        with printer("A3") as machine:
            if pages == 0:
                raise ValueError("nothing to print")
            return f"{machine} printed {pages} pages"

    for pages in (2, 0, 3):
        try:
            print(print_poster(pages))
        except (ValueError, RuntimeError) as e:
            print("failed:", e)
        print("   reserved now:", sorted(reserved) or "nothing")
    """,
    lines={
        3: "The scarce thing, made visible. In an investigation you print this after each job and look for the first job that leaves something behind.",
        8: "Taking the printer can fail. This happens before `try`, so the printer of somebody else is not released by mistake.",
        10: "From here on the printer is ours. Everything that can go wrong now is inside the protected block.",
        13: "The only release in the program. It runs after a return and after an error.",
        16: "`print_poster` is the owner for the length of this block. Functions called inside it may use the machine and must not release it.",
        18: "The side door. The job with 0 pages leaves here, and the printer is still handed back.",
    },
    predict=("The second job fails with an error. What is reserved right after it?",
             "Nothing. The error leaves through `finally`, which removes the reservation."),
    blanks=[(12, "finally", "Which word makes the next line run on every way out?"), (9, "reserved.add(name)", "What must happen before the protected block starts?")],
    mistake=("""
    reserved = set()

    def print_poster(pages):
        if "A3" in reserved:
            raise RuntimeError("A3 is reserved by somebody else")
        reserved.add("A3")
        if pages == 0:
            raise ValueError("nothing to print")
        text = f"A3 printed {pages} pages"
        reserved.remove("A3")
        return text

    for pages in (2, 0, 3):
        try:
            print(print_poster(pages))
        except (ValueError, RuntimeError) as e:
            print("failed:", e)
        print("   reserved now:", sorted(reserved) or "nothing")
    """, "The third job fails with “A3 is reserved by somebody else”, although nobody is printing. The second job left through the error and skipped the release.",
             "Release in `finally` or use a `with` block, so that the error path hands the printer back too."),
    checks=[
        ("`file = open(p)` is the first line inside a `try`, and `file.close()` stands in its `finally`. The file does not exist. What happens?",
         ["The error about the missing file is reported cleanly", "The `finally` fails too, because `file` was never assigned", "An empty file is closed"], 1,
         "Taking the resource failed inside the block, so there is nothing to close. Open it before `try`, or use `with`."),
        ("A function receives an open file as a parameter and closes it at the end. What is the risk?", ["None, closing is always good", "The caller, who owns it, still wants to use it", "The file is closed too slowly"], 1,
         "A borrower does not know what the owner plans to do next. Only the owner closes."),
        ("Which language stops you at compile time from using a lock guard after you gave it away?", ["Python", "C++", "Rust"], 2,
         "Rust tracks moves and rejects later use. C++ lets you use a moved-from object, and Python has no moves."),
    ],
    exit="E03-X03", transfer="E03-X06",
    card=("How do you make sure a resource is given back exactly once?",
          "One owner. Take it before the protected block, release it in `finally`, `with`, a destructor or `Drop`, and let everybody else only borrow it."),
    glossary={"resource": "something scarce that must be given back, such as a file or a lock", "owner": "the one place responsible for releasing a resource", "leak": "a resource that nobody released"},
)

lesson(
    id="E03-L04", title="The layer that earns nothing", skill="remove-abstraction", minutes=22,
    objective="Decide with evidence whether an abstraction pays for itself, and remove one that does not while proving that every result stays the same.",
    prereqs=["E03-L02"],
    retrieve=("Before you replace an implementation, what do you write down first?",
              "What it does today, including odd corners, as tests or as a table of inputs and results."),
    first="""
    A family of three buys a label printer, a label catalogue and a numbering system for the kitchen cupboard. There is one jar of flour. To find it you now look up the number, then the shelf plan, then the jar.

    An **abstraction** hides details behind a name so that you can ignore them. `sorted(names)` is a good one: you use it every day and never think about how it works. It earns its place because the hidden part is large and the way in is small.

    Some layers hide nothing. A `DiscountStrategyFactory` that can only create one strategy is the shelf plan for one jar. Every reader has to open four files to learn that the price is multiplied by 0.9.

    The comparison has a limit. A shelf plan never changes what is in the jar. A software layer often does: it rounds, it sorts, it swallows an error. When you remove the layer, that behaviour goes too, unless you notice it.
    """,
    build="""
    **Input:** a layer you suspect. **Output:** a decision with evidence, and if it goes, a simpler version with identical results.

    | Question | A reason to keep it | A reason to remove it |
    |---|---|---|
    | How many real implementations are there? | two or more, in use | one |
    | What does a caller no longer need to know? | a lot | nothing |
    | Which past change did it make easier? | you can name one | “it might some day” |
    | How many files do you open to follow one call? | one or two | four |

    **Invariant while removing:** for every input, the new version gives exactly the result of the old one. “Nearly the same” is a change of behaviour, and that needs its own decision.

    1. Answer the four questions from the code and its history.
    2. Read the layer for hidden behaviour: order, rounding, defaults, errors it swallows.
    3. Write the plain version next to it.
    4. Run both on many inputs, with values that provoke rounding and empty cases.
    5. Switch the callers, then delete the layer. A layer that is unused but still there keeps costing reading time.
    """,
    reason="""
    **Why comparing works here:** the old version is a perfect source of expected results. You do not need to know what is *right* in order to show that nothing *changed*. Those are two separate questions, and mixing them is how small “improvements” sneak in.

    **What comparing cannot show:** behaviour outside the inputs you try, and effects that are not in the result, such as logging or speed.

    **When to keep the layer:** at a real border. A thin wrapper around a payment provider with one implementation can be right, because it lets you test without paying and keeps the provider's names out of your code. The test for it is question 2, not question 1.

    **Tradeoff:** plain code repeats a little. Two similar functions of five lines are cheaper than one general function with three switches. Wait for the third case before you generalise, because only then can you see what the cases have in common.

    **Counterexample to “fewer layers are faster and better”:** removing a cache is also removing a layer. If it served 1,000 repeated requests, it earned its place. Measure before you call it useless.

    **Languages:** in C++ a virtual call per element can block optimisation in a hot loop. In Rust, generics are often resolved at compile time and cost nothing when running. In Python each extra call costs perhaps a twentieth of a microsecond. In most programs, though, the price of a needless layer is paid by the reader.
    """,
    code="""
    class Strategy:
        def apply(self, cents):
            raise NotImplementedError

    class PercentOff(Strategy):
        def __init__(self, percent):
            self.percent = percent

        def apply(self, cents):
            return cents - cents * self.percent // 100

    class StrategyFactory:
        kinds = {"percent": PercentOff}

        def create(self, kind, *args):
            return self.kinds[kind](*args)

    def price_with_layers(cents, percent):
        return StrategyFactory().create("percent", percent).apply(cents)

    def price(cents, percent):
        return cents - cents * percent // 100

    cases = [(cents, percent) for cents in range(0, 500) for percent in range(0, 101, 5)]
    different = [c for c in cases if price(*c) != price_with_layers(*c)]
    print("implementations in the factory:", len(StrategyFactory.kinds))
    print("cases compared:", len(cases))
    print("different results:", len(different), different[:3])
    """,
    lines={
        12: "A factory for one product. It would earn its place if a second kind existed or if somebody had to choose at run time.",
        10: "The only line that does any work. Note the order: the discount is cut to whole cents first, then subtracted.",
        22: "The plain version keeps that order. Writing the formula in another way can move a cent.",
        24: "Small amounts and all percentages in steps of 5. Rounding shows up in small numbers, so a few large round prices would prove little.",
        25: "The old version supplies the expected results. No opinion about the right price is needed.",
        26: "Evidence for the decision: one implementation. Put the number in the review, not only the word “overengineered”.",
    },
    predict=("The plain version uses the same formula. How many of the 10,500 cases will differ?",
             "None. And because the comparison ran, you can say so and not only hope so."),
    blanks=[(22, "cents - cents * percent // 100", "The same order of operations as in `apply`."), (25, "price(*c) != price_with_layers(*c)", "What counts as a difference?")],
    mistake=("""
    class Strategy:
        def apply(self, cents):
            raise NotImplementedError

    class PercentOff(Strategy):
        def __init__(self, percent):
            self.percent = percent

        def apply(self, cents):
            return cents - cents * self.percent // 100

    class StrategyFactory:
        kinds = {"percent": PercentOff}

        def create(self, kind, *args):
            return self.kinds[kind](*args)

    def price_with_layers(cents, percent):
        return StrategyFactory().create("percent", percent).apply(cents)

    def price(cents, percent):
        return cents * (100 - percent) // 100

    cases = [(cents, percent) for cents in range(0, 500) for percent in range(0, 101, 5)]
    different = [c for c in cases if price(*c) != price_with_layers(*c)]
    print("implementations in the factory:", len(StrategyFactory.kinds))
    print("cases compared:", len(cases))
    print("different results:", len(different), different[:3])
    """, "Thousands of cases differ by one cent, for example 1 cent with 5 percent off. The new formula rounds the price down, the old one rounded the discount down.",
             "Keep the old order of operations. If the other rounding is better, propose it as a separate change with its own decision."),
    checks=[
        ("Which finding is the best argument for removing a layer?", ["It has a long name", "It has one implementation, hides nothing, and no change in three years used its flexibility", "It was written by somebody who left"], 1,
         "This names what the layer was supposed to give and shows that it never did."),
        ("The layer turns out to swallow a KeyError. What do you do in the plain version?", ["Leave it out, swallowing errors is bad style", "Keep the visible effect for now, and raise the question separately", "Raise the error, callers will adapt"], 1,
         "Removing the layer and changing the behaviour are two decisions. Mixed together, neither can be reviewed."),
        ("A wrapper around the mail service has one implementation and is replaced by a fake in tests. Remove it?", ["Yes, one implementation means it is useless", "No, it hides an outside service and makes testing possible", "Only in C++"], 1,
         "The fake is a second, real use, and callers no longer need to know the service. It earns its place."),
    ],
    exit="E03-X05", transfer="E03-X06",
    card=("How do you remove an unnecessary layer safely?",
          "Look for hidden behaviour such as order, rounding and swallowed errors. Write the plain version, compare both on many awkward inputs, switch the callers, then delete the layer."),
    glossary={"abstraction": "a name that lets you use something without knowing its details"},
)
