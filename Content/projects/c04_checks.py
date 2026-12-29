"""C04 maintenance: one check per milestone, and one for the maintenance ticket. Registers nothing."""

CHECKS = {
    "m1": r'''
DOC = "docs/map.md"

def numbers(name):
    return sorted(set(map(int, re.findall(r"\d+", fact(DOC, name)))))

def modules(name):
    return {re.sub(r"^cafe[/.]|\.py$", "", x) for x in items(fact(DOC, name))}

@case("the module that writes the file")
def _():
    same("'Module that writes the data file'", {"storage"}, modules("Module that writes the data file"))

@case("the modules that use other people's code")
def _():
    same("'Modules that import tabular'", {"listing", "reports"}, modules("Modules that import tabular"))

@case("what an old release does with new data")
def _():
    got = fact(DOC, "A field that 2.3.0 does not know")
    if not re.search(r"refus|not open|cannot open|error|reject", got):
        return f"given a file with a field that 2.3.0 does not know, expected 'A field that 2.3.0 does not know' to say what happens to the file, received {got!r}"
    if not re.search(r"\bextra\b", fact(DOC, "Place for new data that 2.3.0 keeps")):
        return f"expected 'Place for new data that 2.3.0 keeps' to name a field from docs/format.md, received {fact(DOC, 'Place for new data that 2.3.0 keeps')!r}"

@case("the open issues, and the two that fight")
def _():
    same("the files in issues/, 'Open issues'", [33, 35, 36, 38, 40, 41], numbers("Open issues"))
    same("'Issues that contradict each other'", [33, 35], numbers("Issues that contradict each other"))

@case("who depends on the release before")
def _():
    got = fact(DOC, "Who opens our file with an older release")
    if "library" not in got and "pia" not in got:
        return f"expected 'Who opens our file with an older release' to name the reader from the issues, received {got!r}"

@case("the numbers of today")
def _():
    same("items in data/items.json, paused ones, lines on a label, tests", ([19], [3], [4], [6]),
         tuple(numbers(n) for n in ("Items in data/items.json", "Paused items in data/items.json", "Lines on a label", "Tests today")))

done()
''',
    "m2": r'''
DOC = "docs/fix-41.md"
LAMP = ADD.format("lamp", "lamp", "Ana Lindt")

def paused(until, day="2026-09-19"):
    d = Desk()
    d.do(f"--today {day} {LAMP}", f"--today {day} next Tomas", f"--today {day} pause R-001 --until {until}")
    return d

@case("the Saturday from issue 41")
def _():
    d = Desk(real(padded=False))
    got = d.do("next Tomas", "next Tomas", "next Tomas")
    same("data/items.json as it is, and next Tomas three times on 2026-10-03", ["R-009  reading lamp, Ana L.\n", "R-019  desk lamp, Greta H.\n", "nothing for Tomas right now\n"], got)

@case("the afternoon that was typed in on Sunday")
def _():
    d = Desk(real())
    d.do("next Tomas", "next Tomas")
    same("the same day typed as 2026-10-3, and next Tomas once more", ["nothing for Tomas right now\n"], d.do("--today 2026-10-3 next Tomas"))

@case("the part comes on the day that was meant")
def _():
    for until, today, here in (("2026-9-28", "2026-10-03", True), ("2026-10-9", "2026-10-10", True), ("2026-10-9", "2026-10-08", False),
                               ("2026-10-10", "2026-10-9", False), ("2026-11-1", "2026-10-31", False), ("2026-10-09", "2026-10-9", True)):
        got = paused(until).do(f"--today {today} next Tomas")[0]
        same(f"an item that waits until {until}, and next on {today}", "R-001  lamp, Ana L.\n" if here else "nothing for Tomas right now\n", got)

@case("the report counts what was finished")
def _():
    text = Desk(real(padded=False)).do("report 2026-09")[0]
    same("data/items.json as it is, the lines for toy and radio in the report for 2026-09", ["radio       2         0       1         1", "toy         2         2       0         0"],
         [line for line in text.split("\n") if line.startswith(("toy", "radio"))])

@case("whoever came first is first")
def _():
    d = Desk()
    d.do(f"--today 2026-10-9 {LAMP}", f"--today 2026-10-10 {ADD.format('radio', 'radio', 'Ben Okafor')}")
    same("a lamp from 2026-10-9 and a radio from 2026-10-10", "R-001  lamp, Ana L.\n", d.do("--today 2026-10-10 next Tomas")[0])

@case("a day that does not exist is still refused")
def _():
    d = paused("2026-10-10")
    d.do("--today 2026-10-10 next Tomas")
    same("pause until 2026-2-30, and a day called tomorrow", ["cannot: '2026-2-30' is not a date, please write it like 2026-10-31\n", "cannot: 'tomorrow' is not a date, please write it like 2026-10-31\n"],
         d.do("pause R-001 --until 2026-2-30", "--today tomorrow list"))

@case("everything else works as in 2.3.0")
def _():
    like_before()

@case("the change stays small")
def _():
    scope()
    later = digest("vendor/tabular.py") != START["vendor/tabular.py"] or "needed" in read("cafe/cli.py")
    touched = [p for p, h in START.items() if p.startswith(("cafe/", "vendor/")) and (not os.path.isfile(p) or digest(p) != h)]
    if not later and (len(touched) > 3 or set(touched) & {"cafe/config.py", "cafe/__init__.py", "cafe/listing.py", "vendor/tabular.py", "vendor/VENDORED.md"}):
        return f"given one fault, expected changes in at most three modules that deal with dates, received changes in {', '.join(touched)}"

@case("a test of yours fails without the repair")
def _():
    suite_passes(7)
    folder = copy_of_project()
    shutil.rmtree(os.path.join(folder, "cafe"))
    shutil.copytree(os.path.join(OLD, "cafe"), os.path.join(folder, "cafe"))
    ok, n, _last = suite(folder)
    if ok:
        return f"given a copy with the program from 2.3.0, expected at least one of your tests to fail, received {n} passing tests"

@case("the note names the cause")
def _():
    cause, also, tests = fact(DOC, "Cause"), fact(DOC, "Also wrong because of it"), fact(DOC, "Why the tests did not notice")
    if not re.search(r"zero|digit|pad|text|string|letter", cause):
        return f"expected 'Cause' to say what is wrong with the way dates are kept or compared, received {cause!r}"
    if not re.search(r"report|month|order|sort|arriv|first", also):
        return f"expected 'Also wrong because of it' to name another place with the same cause, received {also!r}"
    if len(tests.split()) < 6:
        return f"expected 'Why the tests did not notice' to explain it in at least six words, received {tests!r}"

done()
''',
    "m3": r'''
DOC = "docs/decision-needed-by.md"

def has(name, pattern, what, least=1):
    got = fact(DOC, name)
    if not re.search(pattern, got) or len(got.split()) < least:
        raise Wrong(f"expected '{name}' to {what}, received {got!r}")

@case("both sides are named")
def _():
    has("Asked for by", r"mara|33|front desk", "name the person or the issue")
    has("Objection by", r"tomas|35|repairer", "name the person or the issue")

@case("the default follows the rule of the house")
def _():
    has("Default order", r"first come|came first|arriv|as before|as today|unchanged|same", "say what next does without anything new, see rule 4 in CONTRIBUTING.md")
    has("Way to get the other order", r"option|flag|--", "say how somebody asks for it")

@case("the library is not locked out")
def _():
    has("Where the date is stored", r"\bextra\b", "name the place that docs/format.md has for this")
    has("Who would be locked out by a new field", r"library|pia|36", "name the reader from the issues")

@case("the label is left alone")
def _():
    has("On the label", r"nothing|not|no ", "say what changes on the label, and why, see issue 29", 4)

@case("somebody does not get everything")
def _():
    has("Not granted", r"\w", "say in at least five words which wish is not met", 5)
    has("Look at it again", r"\w", "say when the decision is looked at again", 2)

done()
''',
    "m4": r'''
FRAME = ADD.format("walking frame", "aid", "Ben Okafor")
BIKE = ADD.format("bike", "bike", "Ana Lindt")

def first(answer):
    return answer.split("  ")[0].strip()

def queue(*dates):
    """R-001 without a date, then one item for each date."""
    d = Desk()
    d.do(BIKE, *[FRAME + (f" --needed-by {x}" if x else "") for x in dates])
    return d

@case("without the option nobody overtakes")
def _():
    d = queue("2026-10-05", "2026-10-04")
    same("a bike without a date, then two items that are needed soon, and next Jonas three times", ["R-001", "R-002", "R-003"], [first(x) for x in d.do(*["next Jonas"] * 3)])

@case("with the option the earliest day comes first")
def _():
    d = queue("2026-10-09", "2026-10-05", "", "2026-10-9", "2026-10-02")
    got = [first(x) for x in d.do(*["next Jonas --needed-first"] * 7)]
    same("R-001 without a date, R-002 needed on the 9th, R-003 on the 5th, R-004 without, R-005 on the 9th, R-006 yesterday", ["R-006", "R-003", "R-002", "R-005", "R-001", "R-004", "nothing for Jonas right now"], got)

@case("only the next seven days count")
def _():
    same("today 2026-10-03, an older bike, and a frame that is needed on 2026-10-10", "R-002", first(queue("2026-10-10").do("next Jonas --needed-first")[0]))
    same("the same with 2026-10-11", "R-001", first(queue("2026-10-11").do("next Jonas --needed-first")[0]))
    d = queue("2026-11-04")
    same("the same on 2026-10-28 with 2026-11-04", "R-002", first(d.do("--today 2026-10-28 next Jonas --needed-first")[0]))

@case("skills and parts count as before")
def _():
    d = queue("2026-10-05")
    same("a frame that is needed, and next Mei --needed-first", "nothing for Mei right now\n", d.do("next Mei --needed-first")[0])
    d.do("next Jonas --needed-first", "pause R-002 --until 2026-10-04")
    same("the frame waits for a part until tomorrow", "R-001", first(d.do("next Jonas --needed-first")[0]))
    same("one day later", "R-002", first(d.do("--today 2026-10-04 next Jonas --needed-first")[0]))

@case("a date is checked like every other date")
def _():
    d = Desk()
    same("needed by 2026-10-32", ["cannot: '2026-10-32' is not a date, please write it like 2026-10-31\n"], d.do(FRAME + " --needed-by 2026-10-32"))
    same("the item afterwards", ["nothing found\n"], d.do("find frame"))

@case("list and show tell the date to those who ask")
def _():
    d = queue("2026-10-9")
    usual, asked, with_date, without = d.do("list", "list --needed", "show R-002", "show R-001")
    if "2026-10-09" in usual or "needed" in usual:
        return f"given list without the option, expected no trace of the new date, received {usual.splitlines()[-1]!r}"
    same("list --needed", ["id     arrived     state    what           with  note  needed by", "-----  ----------  -------  -------------  ----  ----  ----------",
                           "R-001  2026-10-03  waiting  bike", "R-002  2026-10-03  waiting  walking frame              2026-10-09"], asked.splitlines())
    if "needed by: 2026-10-09" not in with_date.splitlines() or "needed" in without:
        return f"expected the line 'needed by: 2026-10-09' in show R-002 and no such line in show R-001, received {with_date!r} and {without!r}"

@case("the library opens the file and loses nothing")
def _():
    d = Desk(real())
    d.do(FRAME + " --needed-by 2026-10-08")
    before = d.items()[-1]
    a, b, c = d.do("list", ADD.format("shelf lamp", "lamp", "Pia Kern"), "finish R-017 repaired", folder=OLD)
    if a.startswith("cannot") or b != "R-021 taken in\n":
        return f"given a file with a new date, expected 2.3.0 to open it and to take in R-021, received {a.splitlines()[0]!r} and {b!r}"
    same("the item with the date after two saves by 2.3.0", before, d.items()[19])
    same("the next frame for Jonas with the option", "R-020", first(d.do("next Jonas --needed-first")[0]))

@case("without the new options everything is as in 2.3.0")
def _():
    like_before()

@case("nothing else was touched, the label least of all")
def _():
    scope()
    d = queue("2026-10-05")
    same("the label of an item with a date", "R-002  2026-10-03\nwalking frame\nBen O.\naid\n", d.do("label R-002")[0])

@case("your tests guard both orders")
def _():
    suite_passes(9)
    ok, n, _last = suite(with_run('argv + ["--needed-first"] if "next" in argv else argv'))
    if ok:
        return f"given a copy in which next always calls needed items first, expected one of your tests to fail, received {n} passing tests. The tests have to go through cafe.cli.run"
    ok, n, _last = suite(with_run('[a for a in argv if a != "--needed-first"]'))
    if ok:
        return f"given a copy in which the option does nothing, expected one of your tests to fail, received {n} passing tests"

done()
''',
    "m5": r'''
@case("the vendored file is the new one, as a whole")
def _():
    same("vendor/tabular.py compared with incoming/tabular-2.0/tabular.py, equal", True, digest("vendor/tabular.py") == START["incoming/tabular-2.0/tabular.py"])

@case("the page about it is right")
def _():
    same("vendor/VENDORED.md, version", "2.0", fact("vendor/VENDORED.md", "version"))
    same("vendor/VENDORED.md, sha256", digest("vendor/tabular.py"), fact("vendor/VENDORED.md", "sha256"))

@case("the list has not changed by a character")
def _():
    like_before(["list", "--today 2026-12-01 list"])

@case("the report has not changed by a character")
def _():
    like_before(["report 2026-09", "report 2026-10"])

@case("a month and a list without anything")
def _():
    like_before(["report 2025-01"])
    like_before(["list", "report 2026-10"], items=[])

@case("odd texts in a cell")
def _():
    base = real()[0]
    odd = [{**base, "id": f"R-{n:03}", "note": note, "what": what} for n, (what, note) in enumerate((
        ("lamp | blue", "one\ntwo\n\nthree"), ("\n", "-"), ("a\r\nb", "\n"), ("Tüte", "ends with space "), ("tab\there", "")), 1)]
    like_before(["list"], items=odd)

@case("the list with dates still works")
def _():
    d = Desk()
    d.do(ADD.format("bike", "bike", "Ana Lindt"), ADD.format("frame", "aid", "Ben Okafor") + " --needed-by 2026-10-08")
    same("list --needed", ["id     arrived     state    what   with  note  needed by", "-----  ----------  -------  -----  ----  ----  ----------",
                           "R-001  2026-10-03  waiting  bike", "R-002  2026-10-03  waiting  frame              2026-10-08"], d.do("list --needed")[0].splitlines())

@case("only one module of ours knows tabular")
def _():
    found = []
    for name in sorted(os.listdir("cafe")):
        if name.endswith(".py"):
            tree = ast.parse(read(f"cafe/{name}"))
            names = [a.name for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names] + [n.module or "" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)]
            if any("tabular" in x for x in names):
                found.append(name)
    if len(found) != 1:
        return f"given the next change of tabular, expected exactly one module in cafe/ that imports it, received {found}"

@case("everything else works as before")
def _():
    like_before()
    scope()
    suite_passes(9)

done()
''',
    "m6": r'''
DOC = "docs/review-52.md"
TOOL = "review/reproduce_52.py"
FIXED = """
def find(items, text):
    wanted = text.lower()
    return [item for item in items if any(wanted in part.lower() for part in (item.what, item.note, item.visitor))]
"""
STALE = """
_index = {"size": -1, "lines": []}


def find(items, text):
    if _index["size"] != len(items):
        _index["size"] = len(items)
        _index["lines"] = [(item, (item.what.lower(), item.note.lower(), item.visitor.lower())) for item in items]
    return [item for item, parts in _index["lines"] if any(text.lower() in part for part in parts)]
"""
SIGNS = """
import re


def find(items, text):
    pattern = re.compile(text, re.IGNORECASE)
    return [item for item in items if any(pattern.search(part) for part in (item.what, item.note, item.visitor))]
"""

def judge(text):
    path = fresh("_search.py")
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    read(TOOL)
    r = python(HERE, TOOL, path)
    found = [line for line in r.stdout.splitlines() if line.startswith("DEFECT")]
    if r.returncode not in (0, 1) or (r.returncode == 1) != bool(found):
        raise Wrong(f"expected {TOOL} to end with 1 and lines that start with DEFECT, or with 0 and no such line, received {r.returncode} and {found[:1] or (r.stdout + r.stderr).strip().splitlines()[-1:]}")
    return found

@case("the script finds defects in the patch")
def _():
    r = python(HERE, TOOL) if read(TOOL) else None
    found = [line for line in r.stdout.splitlines() if line.startswith("DEFECT")]
    if r.returncode != 1 or len(found) < 2:
        return f"given {TOOL} without a path, expected it to look at review/patched/search.py, to print at least two lines with DEFECT and to end with 1, received {r.returncode} and {found}"

@case("it finds each defect without the other")
def _():
    for given, text in (("a version of the patch in which one of its two defects is repaired", STALE), ("a version in which only the other one is repaired", SIGNS)):
        if not judge(text):
            return f"given {given}, expected a line with DEFECT for the one that is left, received none. Two real defects are in the patch, and your script sees only one"

@case("it does not blame good code")
def _():
    for given, text in (("a version of the patch in which both defects are repaired", FIXED), ("cafe/search.py as it is today", read("cafe/search.py"))):
        same(f"{given}, the lines with DEFECT", [], judge(text))

@case("the verdict and the purpose are clear")
def _():
    got = fact(DOC, "Verdict")
    if not re.search(r"change|not yet|reject|no\b", got):
        return f"given two defects, expected 'Verdict' to ask for changes, received {got!r}"
    got = fact(DOC, "Purpose of the patch")
    if not re.search(r"38|capital|case", got):
        return f"expected 'Purpose of the patch' to say what issue 38 asks for, received {got!r}"

@case("both defects are explained")
def _():
    both = [fact(DOC, "Defect 1"), fact(DOC, "Defect 2")]
    for what, pattern in (("answers that are out of date", r"old|stale|cache|kept|keep|index|number of items|same length|chang|out of date|size"), ("signs that do not mean themselves", r"regular|regex|pattern|special|sign|\bre\b|bracket|parenthes|dot|\(")):
        if not any(re.search(pattern, x) for x in both):
            return f"expected 'Defect 1' or 'Defect 2' to explain {what}, received {both}"
    if min(len(x.split()) for x in both) < 10:
        return f"expected both to say when it happens and what somebody at the desk would see, in at least ten words each, received {min(both, key=len)!r}"

@case("what does not belong there is named")
def _():
    got = fact(DOC, "Outside the purpose")
    if not re.search(r"label|width|32|config|roll", got):
        return f"expected 'Outside the purpose' to name the change that issue 38 did not ask for, received {got!r}"

@case("the contributor learns what is good and what to do")
def _():
    for name in ("Good", "Next step"):
        if len(fact(DOC, name).split()) < 6:
            return f"expected '{name}' to say something concrete in at least six words, received {fact(DOC, name)!r}"

@case("the patch was reviewed and not merged")
def _():
    scope()
    same("find Lamp, as in 2.3.0 until the patch is ready", ["nothing found\n"], Desk(real()).do("find Lamp"))

done()
''',
    "m7": r'''
DOC = "docs/rollback.md"
TOOL = "tools/rehearse.py"

def rehearse(folder, *args):
    read(TOOL)
    r = python(folder, TOOL, *args, limit=9)
    values = dict(re.findall(r"^([^:\n]+): (.*)$", r.stdout, re.M))
    return r.returncode, values, (r.stdout + r.stderr).strip().splitlines()[-1:]

def snapshot():
    return {os.path.relpath(os.path.join(d, f), "."): digest(os.path.join(d, f)) for d, _s, fs in os.walk(".") for f in fs if ".git" not in d.split(os.sep) and "__pycache__" not in d}

def broken(*changes):
    """A copy of the project whose archive of 2.3.0 behaves differently."""
    folder = copy_of_project()
    path = os.path.join(folder, ARCHIVE)
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    for name, old, new in changes:
        text = "\n".join(data["files"][name])
        assert old in text
        data["files"][name] = text.replace(old, new).split("\n")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f)
    return folder

@case("the rehearsal passes with our own file")
def _():
    before = snapshot()
    code, got, last = rehearse(HERE)
    want = {"Items at the start": "19", "Old release opens the file": "yes", "Items at the end": "21", "Needed-by dates kept": "1 of 1", "Rehearsal": "passed"}
    same(f"python3 {TOOL}, the lines and the end code, last line {last}", (want, 0), ({k: got.get(k) for k in want}, code))
    changed = sorted(p for p in {**before, **snapshot()} if before.get(p) != snapshot().get(p))
    same("the files in the project that are different afterwards", [], changed)

@case("another file with dates in it")
def _():
    d = Desk(real())
    d.do(ADD.format("frame", "aid", "Ben Okafor") + " --needed-by 2026-10-08")
    def around():
        folder, name = os.path.split(d.path)
        return {f: digest(os.path.join(folder, f)) for f in os.listdir(folder) if f.startswith(name)}
    before = around()
    code, got, last = rehearse(HERE, d.path)
    same("a file with 20 items, one of them with a date", ("20", "22", "2 of 2", "passed", 0), (got.get("Items at the start"), got.get("Items at the end"), got.get("Needed-by dates kept"), got.get("Rehearsal"), code))
    same("the file itself and what lies next to it, unchanged", True, around() == before)

@case("it notices an old release that cannot open the file")
def _():
    code, got, last = rehearse(broken(("cafe/storage.py", "FORMAT = 3", "FORMAT = 2")))
    same("an archive that knows only format 2, last line and end code", ("failed", 1), (got.get("Rehearsal"), code))
    if got.get("Old release opens the file") == "yes":
        return "given an old release that refuses the file, expected another word than yes after 'Old release opens the file', received yes"

@case("it notices dates that get lost")
def _():
    code, got, last = rehearse(broken(("cafe/model.py", "    return Item(**data)", "    data['extra'] = {}\n    return Item(**data)")))
    same("an archive that empties extra", ("0 of 1", "failed", 1), (got.get("Needed-by dates kept"), got.get("Rehearsal"), code))

@case("it notices items that get lost")
def _():
    code, got, last = rehearse(broken(("cafe/storage.py", "for item in items]", "for item in items[1:]]")))
    same("an archive that drops the first item at each save", ("failed", 1), (got.get("Rehearsal"), code))

@case("a damaged file is a failed rehearsal")
def _():
    path = fresh(".json")
    with open(path, "w", encoding="utf-8") as f:
        f.write('{"format": 3, "items": [{"id": "R-0')
    code, got, last = rehearse(HERE, path)
    same("a file that ends in the middle, last line and end code", ("failed", 1), (got.get("Rehearsal"), code))

@case("somebody else can go the way back")
def _():
    for name, pattern, what in (("When", r"\w", "name a sign that everybody can recognise"), ("Who decides", r"\w", "name a role"), ("Step 1", r"stop|copy|back", "secure the data before anything else"),
                                ("Step 2", r"2\.3\.0", "install the right release"), ("Step 3", r"\w", "say how to see that it worked"), ("What stays", r"date|item|extra|all", "say which data are safe"),
                                ("What is missing then", r"41|zero|date|option|needed", "say what 2.3.0 cannot do")):
        got = fact(DOC, name)
        if not re.search(pattern, got) or len(got.split()) < (3 if name == "Who decides" else 5):
            return f"expected '{name}' to {what}, in a few words, received {got!r}"
    if not re.search(r"\b19\b", fact(DOC, "Rehearsed with")):
        return f"expected 'Rehearsed with' to give the number of items at the start of your rehearsal, received {fact(DOC, 'Rehearsed with')!r}"

@case("nothing else was touched")
def _():
    like_before()
    scope()

done()
''',
    "m8": r'''
DOC = "docs/release-2.4.0.md"
NEW = "releases/cafe-2.4.0.json"

def has(name, pattern, what, least=5):
    got = fact(DOC, name)
    if not re.search(pattern, got) or len(got.split()) < least:
        raise Wrong(f"expected '{name}' to {what}, received {got!r}")

@case("the program knows its version")
def _():
    same("the command version", ["2.4.0\n"], Desk().do("version"))

@case("the changelog has a new entry and keeps the old ones")
def _():
    text = read("CHANGELOG.md")
    at = text.find("## 2.3.0 (2026-09-12)")
    if at < 0 or hashlib.sha256(text[at:].rstrip().encode()).hexdigest() != "@CHANGELOG@":
        return "expected everything from '## 2.3.0 (2026-09-12)' on as it was, received another text"
    top = text[:at]
    if not re.search(r"^## 2\.4\.0", top, re.M):
        return "expected a section '## 2.4.0' above 2.3.0, received none"
    missing = [n for n in ("41", "33", "40") if n not in top]
    if missing:
        return f"expected the new section to name the issues 41, 33 and 40, received nothing about {missing}"

@case("the way to use it is in the README")
def _():
    missing = [x for x in ("--needed-by", "--needed-first", "list --needed") if x not in read("README.md")]
    same("README.md, new options without a word about them", [], missing)

@case("the note tells each reader what changes")
def _():
    has("Fixed", r"part|call|date|zero", "say what the desk will notice")
    has("Numbers that change", r"report|month|september", "warn the town that a report can show other numbers than before")
    has("New", r"needed", "name the new date and the option")

@case("the note tells each reader what does not change")
def _():
    has("Stays the same", r"order|first|next|list|report|label", "say what Tomas and the town can rely on")
    has("For the library", r"2\.3|open|extra", "say whether 2.3.0 can open the file")
    has("Not in this release", r"38|52|capital|find|search", "name the wish that is still open")
    has("Way back", r"rollback|2\.3\.0", "point to the way back", 2)

@case("the archive is complete and works alone")
def _():
    read(NEW)
    with open(NEW, encoding="utf-8") as f:
        data = json.load(f)
    if data["version"] != "2.4.0" or "vendor/tabular.py" not in data["files"]:
        return f"expected {NEW} with version 2.4.0 and with vendor/tabular.py, received {data['version']} and {len(data['files'])} files"
    folder = unpack(NEW)
    commands = ["version", ADD.format("frame", "aid", "Ben Okafor") + " --needed-by 2026-10-8", "next Jonas --needed-first", "next Tomas", "list --needed", "report 2026-09", "show R-020", "label R-020"]
    got, want = Desk(real(padded=False), folder).answers(*commands), Desk(real(padded=False)).answers(*commands)
    for command, a, b in zip(commands, want, got):
        same(f"the unpacked archive and {command!r}, compared with your folder. If it differs, pack again", a, b)

@case("everything that worked still works")
def _():
    like_before()
    scope()
    suite_passes(9)

done()
''',
    "m9": r'''
DOC = "docs/handoff.md"

def blocks():
    """The lines Limit, Command and Shows, three at a time, exactly as they are written."""
    found, now = [], {}
    for line in read(DOC).splitlines():
        m = re.match(r"\s*(?:[-*]\s+)?\**(Limit|Command|Shows)\**:\**\s*(.*\S)", line)
        if m:
            if m[1] == "Limit":
                now = {}
                found.append(now)
            now[m[1]] = m[2].strip()
    return [b for b in found if len(b) == 3]

def output(command):
    folder, text = copy_of_project(), ""
    for part in command.strip("`").split("&&"):
        words = shlex.split(part)
        if words[:3] != ["python3", "-m", "cafe.cli"]:
            raise Wrong(f"expected a command that starts with python3 -m cafe.cli, received {part.strip()!r}")
        r = python(folder, *words[1:])
        text += r.stdout + r.stderr
    return " ".join(text.split())

@case("each issue has a state")
def _():
    for number, state in ((33, "done"), (35, "done"), (38, "open"), (40, "done"), (41, "done")):
        got = fact(DOC, f"Issue {number}")
        if state not in got or len(got.split()) < 4:
            return f"expected 'Issue {number}' to say {state} and what the next person should know, received {got!r}"
    got = fact(DOC, "Issue 36")
    if not re.search(r"january|2\.3\.0|until|library", got):
        return f"expected 'Issue 36' to say how long 2.3.0 has to open our file, received {got!r}"

@case("the first step and the danger are named")
def _():
    for name in ("Do first", "Do not touch"):
        if len(fact(DOC, name).split()) < 5:
            return f"expected '{name}' to say it in at least five words, received {fact(DOC, name)!r}"

@case("two limits that nobody has told you")
def _():
    found = blocks()
    if len({b["Limit"].lower() for b in found}) < 2 or len({b["Command"] for b in found}) < 2:
        return f"expected at least two groups with the lines Limit, Command and Shows, received {len(found)} complete ones"
    short = [b["Limit"] for b in found if len(b["Limit"].split()) < 8]
    if short:
        return f"expected each limit in at least eight words, with what it means for people, received {short[0]!r}"

@case("each limit can be seen")
def _():
    found = blocks()
    if not found:
        return "expected at least one group with Limit, Command and Shows, received none"
    for b in found:
        got, want = output(b["Command"]), " ".join(b["Shows"].strip("`").split())
        if len(want) < 6 or want not in got:
            return f"given the command {b['Command']!r}, expected the text after Shows, {want!r}, in its output, received {got[:160]!r}"

@case("all tests pass in a clean folder")
def _():
    suite_passes(9)

@case("nothing was lost on the way")
def _():
    like_before()
    scope()

done()
''',
    "maint": r'''
ANA, PHONE = "Ana Lindt", "+49 30 5550 101"

def book():
    """Ana's two finished items, another Ana Lindt with another number, and a neighbour."""
    d = Desk(real())
    d.do("next Tomas", "finish R-009 repaired",
         ["add", "clock radio", "--kind", "radio", "--visitor", "Ben Okafor", "--phone", "+49 30 5550 112", "--note", "Ana Lindt fetches it, 030 or " + PHONE],
         ["add", "blanket", "--kind", "clothes", "--visitor", "ana lindt", "--phone", "+49 (30) 5550-101", "--note", "for ANA LINDT, call +49-30-5550-101"],
         "next Mei", "next Mei", "finish R-021 advice")
    return d

def files(d):
    folder, name = os.path.split(d.path)
    return {f: read(os.path.join(folder, f)) for f in os.listdir(folder) if f.startswith(name)}

FORGET = ["forget", PHONE]

@case("name and number are gone from all files")
def _():
    d = book()
    same("forget with the number of three finished items", ["removed from 3 items\n"], d.do(FORGET))
    for name, text in files(d).items():
        if "5550 101" in text or "5550-101" in text:
            return f"expected no trace of the phone number in any file next to the data, received one in {'the data file' if name.endswith('.json') else name[name.index('.json'):]}"
    for item in d.items():
        if item["id"] in ("R-003", "R-009", "R-021") and "ana lindt" in json.dumps(item).lower():
            return f"expected no trace of the name in {item['id']}, received {json.dumps(item)[:300]}"

@case("no older state remains")
def _():
    d = book()
    d.do(FORGET)
    for name, text in files(d).items():
        if '"R-003"' in text and '"phone": "+49 30 5550 101"' in text or "Ana Lindt brings it" in text:
            return f"expected no file with the state from before, received one that ends with {name[name.index('.json'):]}"

@case("what stands in place of the name")
def _():
    d = book()
    d.do(FORGET)
    got = {i["id"]: i for i in d.items()}
    same("visitor and phone of R-003", ("removed", ""), (got["R-003"]["visitor"], got["R-003"]["phone"]))
    same("the history of R-009", "2026-09-19 paused until 2026-9-28: new switch, removed brings it", got["R-009"]["history"][2])
    same("the note of R-009", "switch, call removed before 9", got["R-009"]["note"])

@case("other people keep their data")
def _():
    d = book()
    before = {i["id"]: i for i in d.items()}
    d.do(FORGET)
    after = {i["id"]: i for i in d.items()}
    mine = {"R-003", "R-009", "R-021"}
    for name in before:
        if name not in mine and name != "R-020":
            same(f"{name}, which belongs to somebody else", before[name], after.get(name))
    same("the other Ana Lindt", ("Ana Lindt", "+49 30 5550 164"), (after["R-006"]["visitor"], after["R-006"]["phone"]))
    same("the note of a neighbour that held the number", "Ana Lindt fetches it, 030 or removed", after["R-020"]["note"])

@case("the numbers for the town stay")
def _():
    d = book()
    before = d.do("report 2026-09", "report 2026-10")
    d.do(FORGET)
    same("both reports before and after", before, d.do("report 2026-09", "report 2026-10"))

@case("somebody who still has a thing here is not removed")
def _():
    d = Desk(real())
    before = d.items()
    got = d.do(FORGET)[0]
    if not got.startswith("cannot:") or "R-009" not in got or "R-003" in got:
        return f"given a visitor whose reading lamp R-009 is paused, expected a refusal that names R-009 and no finished item, received {got!r}"
    same("the file after the refusal, unchanged", True, d.items() == before)

@case("a number however it is typed, once and twice")
def _():
    for typed in ("+49305550101", "+49 (30) 5550-101"):
        d = book()
        same(f"forget with {typed}, twice", ["removed from 3 items\n", "removed from 0 items\n"], d.do(["forget", typed], ["forget", typed]))
    d = book()
    before = d.items()
    got = d.do(["forget", "101"], ["forget", ""], ["forget", "+49 30 5550 999"])
    same("a part of a number, and an unknown one", ("removed from 0 items\n", "removed from 0 items\n"), (got[0], got[2]))
    if not got[1].startswith("cannot:"):
        return f"given forget without a number, expected a refusal, received {got[1]!r}"
    same("the file after all three, unchanged", True, d.items() == before)

@case("the desk and the library go on")
def _():
    d = book()
    d.do(FORGET)
    same("label, and list with 2.3.0", ("R-003  2026-09-05\nteddy bear\nremoved\ntoy\n", True), (d.do("label R-003")[0], d.do("list", folder=OLD)[0].startswith("id ")))
    like_before()

done()
''',
    "world": r'''
import ast, atexit, hashlib, io, json, shlex, shutil, subprocess, tempfile
FROZEN, START = json.loads(r"""@FROZEN@"""), json.loads(r"""@START@""")
HERE = os.getcwd()
box = tempfile.mkdtemp()
atexit.register(shutil.rmtree, box, ignore_errors=True)
made = [0]

def digest(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()

def fresh(name=""):
    made[0] += 1
    path = os.path.join(box, f"{made[0]}{name}")
    return path

ARCHIVE = "releases/cafe-2.3.0.json"
if not os.path.isfile(ARCHIVE) or digest(ARCHIVE) != START[ARCHIVE]:
    say("FAIL", f"release 2.3.0 is untouched: expected {ARCHIVE} as it was at the start, received a changed or missing file. The checks compare with it, so put it back")
    sys.exit(1)

def unpack(archive, change=lambda path, text: text):
    folder = fresh()
    with open(archive, encoding="utf-8") as f:
        files = json.load(f)["files"]
    for path, lines in files.items():
        full = os.path.join(folder, *path.split("/"))
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            f.write(change(path, "\n".join(lines)))
    return folder

OLD = unpack(ARCHIVE)

def python(folder, *args, given=None, limit=8):
    try:
        return subprocess.run([sys.executable, "-B", *args], cwd=folder, input=given, capture_output=True, text=True, encoding="utf-8", timeout=limit,
                              env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8"})
    except subprocess.TimeoutExpired:
        raise Wrong(f"python3 {' '.join(args)[:80]} did not end within {limit} seconds")

DRIVER = """
import io, json, sys
sys.path.insert(0, ".")
from cafe.cli import run
answers = []
for argv in json.load(sys.stdin):
    out = io.StringIO()
    try:
        code = run(argv, out)
    except BaseException as e:
        code = "stopped with " + type(e).__name__ + ", " + str(e)
    answers.append([code, out.getvalue()])
print(json.dumps(answers))
"""

class Desk:
    """A data file, and any release that works on it. The day is 2026-10-03 unless a command says another."""
    def __init__(self, items=None, folder=HERE):
        self.path, self.folder = fresh(".json"), folder
        if items is not None:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump({"format": 3, "items": items}, f, ensure_ascii=False, indent=1)
    def answers(self, *commands, folder=None):
        argvs = []
        for command in commands:
            argv = shlex.split(command) if isinstance(command, str) else list(command)
            argvs.append(["--data", self.path] + ([] if "--today" in argv else ["--today", "2026-10-03"]) + argv)
        r = python(folder or self.folder, "-c", DRIVER, given=json.dumps(argvs))
        if r.returncode:
            raise Wrong(f"the program did not start: {(r.stderr.strip().splitlines() or ['no message'])[-1]}")
        return json.loads(r.stdout.splitlines()[-1])
    def do(self, *commands, folder=None):
        """The texts of the answers. A crash is an error of the program, not an answer."""
        result = self.answers(*commands, folder=folder)
        for command, (code, text) in zip(commands, result):
            if isinstance(code, str):
                raise Wrong(f"given the command {command!r}, expected an answer, the program {code}")
        return [text for _code, text in result]
    def items(self):
        with open(self.path, encoding="utf-8") as f:
            return json.load(f)["items"]

def real(padded=True):
    """The items of data/items.json, as they were at the start, on request with zeros in all dates."""
    with open("data/items.json", encoding="utf-8") as f:
        found = json.load(f)["items"]
    if padded:
        for item in found:
            for name in ("arrived", "until", "finished"):
                if item[name]:
                    item[name] = "-".join(part.zfill(2) for part in item[name].split("-"))
    return found

ADD = 'add "{}" --kind {} --visitor "{}" --phone "+49 30 5550 199"'
SATURDAY = [ADD.format("lamp, green", "lamp", "Nora Weiss"), ADD.format("robot", "toy", "Emil Novak") + ' --note "left arm\nand a wheel"',
            "next Tomas", "next Tomas", "next Mei", "next Jonas", "next Mei", "pause R-017 --until 2026-10-10", 'pause R-018 --until 2026-10-31 --because "glue"',
            "finish R-019 repaired", "finish R-020 advice", "finish R-009 sold", "next Nobody", "pause R-001 --until 2026-10-10", "add x --kind house --visitor A",
            "label R-013", "label R-020", "label R-099", "show R-009", "show R-017", "find lamp", "find Lamp", "find zzz", "find .", "list", "report 2026-09", "report 2026-10", "report 2026-9",
            "--today 2026-10-10 next Mei", "--today 2026-10-10 next Tomas", "--today 2026-10-31 next Jonas", "--today 2026-02-30 list", "--today 2026-10-31 list", "report 2026-10"]

def like_before(commands=SATURDAY, items=None):
    """Both releases do the same work on the same file. Every answer and the file have to be equal."""
    items = real() if items is None else items
    old, new = Desk(items, OLD), Desk(items)
    for command, a, b in zip(commands, old.answers(*commands), new.answers(*commands)):
        if a != b:
            pairs = [(x, y) for x, y in zip(a[1].split("\n") + [""] * 99, b[1].split("\n") + [""] * 99) if x != y]
            x, y = pairs[0] if pairs else (a[0], b[0])
            raise Wrong(f"given {command!r} after the same work, expected what 2.3.0 answers, {x!r}, received {y!r}")
    def plain(entries):
        return [{k: v for k, v in e.items() if k != "extra"} for e in entries]
    if plain(old.items()) != plain(new.items()):
        a, b = [(x, y) for x, y in zip(plain(old.items()), plain(new.items())) if x != y][0]
        raise Wrong(f"after the same work the file differs. Expected {[(k, a[k]) for k in a if a[k] != b.get(k)]} for {a['id']}, received {[(k, b.get(k)) for k in a if a[k] != b.get(k)]}")

def scope():
    for path, h in FROZEN.items():
        if not os.path.isfile(path):
            raise Wrong(f"{path} has nothing to do with this work. Expected it to be there, received nothing with that name")
        if digest(path) != h:
            raise Wrong(f"{path} has nothing to do with this work. Expected it unchanged, received another text. The history of the project has the old one")

def copy_of_project():
    folder = fresh()
    shutil.copytree(HERE, folder, ignore=shutil.ignore_patterns("_check.py", "__pycache__", ".git"))
    return folder

def write(folder, path, text):
    full = os.path.join(folder, *path.split("/"))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)

def suite(folder):
    r = python(folder, "-m", "unittest", "discover", "-s", "tests")
    m = re.search(r"Ran (\d+) test", r.stderr)
    return r.returncode == 0, int(m[1]) if m else 0, (r.stderr.strip().splitlines() or [""])[-1]

def suite_passes(least):
    ok, n, last = suite(copy_of_project())
    if not ok or n < least:
        raise Wrong(f"given python3 -m unittest discover -s tests, expected at least {least} passing tests, received {n} tests and {last!r}")

def with_run(change):
    """A copy of the project in which run() gets another command line."""
    folder = copy_of_project()
    text = read("cafe/cli.py")
    extra = f"\n\n_run = run\n\n\ndef run(argv, out):\n    argv = list(argv)\n    return _run({change}, out)\n\n\n"
    at = text.find("\nif __name__")
    write(folder, "cafe/cli.py", text + extra if at < 0 else text[:at] + extra + text[at:])
    return folder
''',
}
