"""C02 reading list: one check per milestone, and one for the maintenance ticket. Registers nothing."""

CHECKS = {
    "battery": r'''
import shelf.disk

class PowerCut(shelf.disk.PowerCut):
    pass

class Disk:
    """The check's own copy of the storage. `part` is how much of an append is written when the battery dies."""
    def __init__(self):
        self.files, self.written, self._left, self._part = {}, 0, None, 0.5
    def cut_after(self, steps, part=0.5):
        self._left, self._part = steps, part
    def _alive(self):
        if self._left is None:
            return True
        self._left -= 1
        return self._left >= 0
    def read(self, name):
        return self.files.get(name, "")
    def append(self, name, text):
        alive = self._alive()
        kept = text if alive else text[:len(text) - 1 if self._part == "all but the last" else int(len(text) * self._part)]
        self.files[name] = self.files.get(name, "") + kept
        self.written += len(kept)
        if not alive:
            raise PowerCut("the battery died")
    def replace(self, name, text):
        if not self._alive():
            raise PowerCut("the battery died")
        self.files[name] = text
        self.written += len(text)

PARTS = (0, 0.5, 0.9, "all but the last")

def on(disk, name="phone"):
    return Device(name, disk)
''',
    "m1": r'''
DOC = "docs/policy.md"

@case("different fields do not fight (case A)")
def _():
    same("rule 3 and case A, the title", "slow bread", fact(DOC, "Case A title"))
    same("rule 3 and case A, is it read", "yes", fact(DOC, "Case A read").split()[0].strip(",;"))

@case("the higher number wins (case B)")
def _():
    same("rule 2 and case B, where the laptop has made numbers 11 and 12", "rye bread", fact(DOC, "Case B title"))

@case("equal numbers are decided by name (case C)")
def _():
    same("rule 2 and case C, two changes with number 11", "sourdough", fact(DOC, "Case C title"))

@case("deletion against new titles (case D)")
def _():
    same("rule 4 and case D, the link on the phone afterwards (deleted or visible)", "deleted", fact(DOC, "Case D on the phone").split()[0].strip(",;"))
    same("rule 6 and case D, the title after somebody restores the link", "loaf", fact(DOC, "Case D after restoring"))

@case("wrong clocks do not matter (case E)")
def _():
    m = re.search(r"\d+", fact(DOC, "Case E number of the next change"))
    same("rule 1 and case E, the number of the laptop's next change", 12, int(m[0]) if m else None)

@case("the policy and its price are written down")
def _():
    rule = fact(DOC, "Deletion against a new title")
    if not re.search(r"delet\w* (wins|beats)", rule):
        return f"given rule 4, expected 'Deletion against a new title' to say that the deletion wins, received {rule!r}"
    price = fact(DOC, "Who can lose")
    if len(price.split()) < 8:
        return f"expected 'Who can lose' to describe one situation in which somebody is unhappy with the result, received {price!r}"

done()
''',
    "m10": r'''
import shutil, subprocess, tempfile
DOC = "docs/release-1.1.md"

def suite(folder):
    r = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"], cwd=folder, capture_output=True, text=True, timeout=8)
    m = re.search(r"Ran (\d+) test", r.stderr)
    return r.returncode == 0, int(m[1]) if m else 0, r.stderr.strip().splitlines()[-1:]

def tried_on(patch):
    """Run the learner's tests on a copy whose service or disk has one fault."""
    path, text = patch
    with tempfile.TemporaryDirectory() as d:
        copy_ = os.path.join(d, "copy")
        shutil.copytree(".", copy_, ignore=shutil.ignore_patterns("_check.py", "__pycache__"))
        with open(os.path.join(copy_, *path.split("/")), "a", encoding="utf-8") as f:
            f.write(text)
        return suite(copy_)

@case("the tests run in a clean folder and pass")
def _():
    ok, n, last = suite(".")
    if not ok or n < 8:
        return f"given python3 -m unittest discover -s tests, expected at least 8 passing tests, received {n} tests and {last}"

@case("the tests notice a service that loses changes")
def _():
    ok, n, last = tried_on(("shelf/service.py", "\n\n_right = Service.answer\n\n\ndef _wrong(self, request):\n    reply = _right(self, request)\n"
                            "    reply['changes'] = [c for n, c in enumerate(reply['changes'], reply['after'] + 1) if n % 3 or c['id'] in {x['id'] for x in request['changes']}]\n    return reply\n\n\nService.answer = _wrong\n"))
    if ok:
        return f"given a copy in which the service leaves out every third change of other devices, expected a failing test, received {n} passing tests. Does a test in the suite call your find_problem?"

@case("the tests notice storage that forgets")
def _():
    ok, n, last = tried_on(("shelf/disk.py", "\n\ndef _forgets(self, name, text):\n    self.written += len(text)\n\n\nDisk.append = _forgets\nDisk.replace = _forgets\n"))
    if ok:
        return f"given a copy in which nothing reaches the storage, expected a failing test, received {n} passing tests. One test must restart a device"

@case("the two rules are written down")
def _():
    got = fact(DOC, "Deletion against a new title")
    if not re.search(r"delet\w* (wins|beats)", got):
        return f"expected 'Deletion against a new title' to say that the deletion wins, received {got!r}"
    got = fact(DOC, "Equal numbers")
    if not re.search(r"later|last|alphabet|greater", got) or "name" not in got:
        return f"expected 'Equal numbers' to say which device wins, received {got!r}"

@case("a user's mistake and a bad release both have a way back")
def _():
    if "undo" not in fact(DOC, "Undo a change"):
        return f"expected 'Undo a change' to name the call, received {fact(DOC, 'Undo a change')!r}"
    got = fact(DOC, "Can version 1.0 read what 1.1 writes")
    if not re.match(r"(yes|no)\b", got) or len(got.split()) < 5:
        return f"expected 'Can version 1.0 read what 1.1 writes' to start with yes or no and to give the reason, received {got!r}"
    if len(fact(DOC, "Way back").split()) < 3:
        return f"expected 'Way back' to say what to do with the data, received {fact(DOC, 'Way back')!r}"

@case("at least two honest limits are listed")
def _():
    limits = [x for x in facts(DOC).get("limit", []) if len(x.split()) >= 6]
    if len(set(limits)) < 2:
        return f"expected two lines 'Limit: ...' that say what Shelf does not do, received {limits}"

done()
''',
    "m2": r'''
@case("a link that is saved while an answer is on its way is not lost")
def _():
    service, phone, laptop, _ids = pair("Bread")
    reply = service.answer(phone.request())
    phone.add("https://example.org/t", "Tunnels")
    phone.receive(reply)
    agree("Tunnels was saved between a request and its reply", ["Bread", "Tunnels"], phone)
    talk(service, phone, laptop)
    agree("one more round", ["Bread", "Tunnels"], laptop)

@case("a new title and a read mark are both kept")
def _():
    for first in ("phone", "laptop"):
        service, phone, laptop, (bread,) = pair("Bread")
        phone.rename(bread, "Slow bread")
        laptop.mark(bread)
        settle(service, *([phone, laptop] if first == "phone" else [laptop, phone]))
        agree(f"a new title on the phone, a read mark on the laptop, and the {first} connects first", [("Slow bread", True)], phone, laptop,
              show=lambda d: [(x["title"], x["read"]) for x in d.items()])

@case("both devices add links without a network")
def _():
    service, phone, laptop, _ids = pair()
    a = [phone.add(f"https://example.org/p{n}", f"p{n}") for n in range(3)]
    b = [laptop.add(f"https://example.org/l{n}", f"l{n}") for n in range(3)]
    same("six new links, the number of different ids", 6, len(set(a + b)))
    settle(service, phone, laptop)
    agree("three links from each device", ["l0", "l1", "l2", "p0", "p1", "p2"], phone, laptop)

@case("waiting counts what the service has not confirmed")
def _():
    service, phone, laptop, (bread,) = pair("Bread")
    same("everything is confirmed", 0, phone.waiting())
    phone.rename(bread, "Rye")
    phone.add("https://example.org/t", "Tunnels")
    same("one new title and one new link", 2, phone.waiting())
    reply = service.answer(phone.request())
    phone.mark(bread)
    same("three changes, two of them are on their way", 3, phone.waiting())
    phone.receive(reply)
    same("the reply has brought two of the three back", 1, phone.waiting())
    talk(service, phone)
    same("one more round", 0, phone.waiting())

@case("one action is one change, and a change is JSON")
def _():
    phone = Device("phone")
    item = phone.add("https://example.org/b", "Bread")
    same("one new link, the number of changes in the request", 1, len(phone.request()["changes"]))
    phone.rename(item, "Rye")
    phone.mark(item)
    request = phone.request()
    same("a link, a title and a read mark", (3, 3), (len(request["changes"]), len({c["id"] for c in request["changes"]})))
    same("the request written as JSON and read again", request, plain(request))
    same("the device and the cursor in the request", ("phone", 0), (request["device"], request["after"]))

@case("the list has the promised form and order")
def _():
    phone = Device("phone")
    ids_ = {t: phone.add(f"https://example.org/{t}", t) for t in ("pears", "Apples", "figs")}
    want = [{"id": ids_[t], "link": f"https://example.org/{t}", "title": t, "read": False} for t in ("Apples", "figs", "pears")]
    same("pears, Apples and figs", want, phone.items())
    phone.mark(ids_["figs"])
    phone.mark(ids_["figs"], False)
    same("marked as read and then as unread", False, phone.items()[1]["read"])
    refuses("a new title for the id 'nothing'", Gone, lambda: phone.rename("nothing", "x"))

done()
''',
    "m3": r'''
import hashlib

@case("the higher number wins, also 10 against 9")
def _():
    for order in ("phone first", "laptop first"):
        service, phone, laptop, (bread,) = pair("Bread")
        for n in range(8):
            phone.rename(bread, f"phone {n}")
        for n in range(9):
            laptop.rename(bread, f"laptop {n}")
        settle(service, *([phone, laptop] if order == "phone first" else [laptop, phone]))
        agree(f"8 new titles on the phone (numbers 2 to 9), 9 on the laptop (2 to 10), {order}", ["laptop 8"], phone, laptop)

@case("equal numbers go to the later name")
def _():
    for order in ("phone first", "laptop first"):
        service, phone, laptop, (bread,) = pair("Bread")
        phone.rename(bread, "Sourdough")
        laptop.rename(bread, "Rye")
        settle(service, *([phone, laptop] if order == "phone first" else [laptop, phone]))
        agree(f"two titles with number 2, {order}", ["Sourdough"], phone, laptop)

@case("a device counts on from the highest number it has seen")
def _():
    service, phone, laptop, (bread,) = pair("Bread")
    for n in range(20):
        phone.rename(bread, f"phone {n}")
    talk(service, phone, laptop)
    laptop.rename(bread, "after reading all of them")
    settle(service, laptop, phone)
    agree("20 titles from the phone, then one from the laptop, which knew them", ["after reading all of them"], phone, laptop)
    phone.add("https://example.org/n", "News")
    other = Device("aaa")
    talk(service, phone, other)
    other.rename(bread, "from a new device")
    settle(service, other, phone)
    agree("a new device that has read everything", ["from a new device", "News"], phone, other)

@case("an old reply that arrives late changes nothing")
def _():
    service, phone, laptop, (bread,) = pair("Bread")
    old = service.answer(laptop.request())
    phone.rename(bread, "Rye")
    phone.add("https://example.org/n", "News")
    talk(service, phone, laptop)
    before = (laptop.items(), laptop.request()["after"])
    laptop.receive(old)
    same("a reply from before two changes, the list and 'after' of the laptop", before, (laptop.items(), laptop.request()["after"]))

@case("replies in every order, each one twice")
def _():
    service, phone, laptop, (bread,) = pair("Bread")
    tablet = Device("tablet")
    replies = []
    for n in range(4):
        phone.rename(bread, f"title {n}") if n % 2 else phone.add(f"https://example.org/{n}", f"link {n}")
        talk(service, phone)
        replies.append(service.answer(tablet.request()))
    want = titles(phone)
    for order in itertools.permutations(range(4)):
        tablet = Device("tablet")
        for n in order + order[::-1]:
            tablet.receive(copy.deepcopy(replies[n]))
        same(f"replies in the order {order} and back, the list and 'after'", (want, 5), (titles(tablet), tablet.request()["after"]))

@case("a lost reply costs nothing")
def _():
    service, phone, laptop, (bread,) = pair("Bread")
    phone.rename(bread, "Rye")
    for _n in range(3):
        service.answer(phone.request())
    same("three requests without a reply, changes that still wait", 1, phone.waiting())
    talk(service, phone, laptop)
    same("the next round arrives, the changes that wait and the length of the log", (0, 2), (phone.waiting(), service.answer(phone.request())["cursor"]))
    agree("one new title", ["Rye"], phone, laptop)

@case("150 seeded weeks end as the numbers say")
def _():
    names = ("laptop", "phone", "tablet")
    for seed in range(150):
        rng, service = random.Random(seed), Service()
        devices = {n: Device(n) for n in names}
        high, known = dict.fromkeys(names, 0), {}
        best, way = {}, []
        for step in range(24):
            name, action = rng.choice(names), rng.random()
            d = devices[name]
            here = d.items()
            before = {c["id"] for c in d.request()["changes"]}
            if action < 0.5:
                high[name] += 1
                if action < 0.15 or not here:
                    item, field = d.add(f"https://example.org/{step}", f"t{step}"), "title"
                    best[item] = {"title": ((high[name], name), f"t{step}"), "read": ((high[name], name), False)}
                else:
                    x = rng.choice(here)
                    item, field = x["id"], rng.choice(["title", "title", "read"])
                    value = f"t{step}" if field == "title" else not x["read"]
                    d.rename(item, value) if field == "title" else d.mark(item, value)
                    best[item][field] = max(best[item][field], ((high[name], name), value))
                new = [c["id"] for c in d.request()["changes"] if c["id"] not in before]
                same(f"seed {seed}, one action on the {name}, the number of new changes in its request", 1, len(new))
                known[new[0]] = high[name]
            elif action < 0.75:
                reply = service.answer(d.request())
                way += [(name, reply)] * rng.choice((0, 1, 1, 2))
            elif way:
                to, reply = way.pop(rng.randrange(len(way)))
                devices[to].receive(copy.deepcopy(reply))
                high[to] = max([high[to]] + [known[c["id"]] for c in reply["changes"]])
        settle(service, *devices.values())
        want = sorted((v["title"][1], i, v["read"][1]) for i, v in best.items())
        for d in devices.values():
            got = sorted((x["title"], x["id"], x["read"]) for x in d.items())
            same(f"seed {seed}, all changes and their numbers, title, id and read mark on the {d.name}", want, got)

@case("the service of the other team is untouched")
def _():
    if hashlib.sha256(read("shelf/service.py").encode()).hexdigest() != "@SERVICE@":
        return "shelf/service.py belongs to Noor's team. Expected it unchanged, received a different file. Put the repair into the device"

done()
''',
    "m4": r'''
@case("a deleted link stays deleted when an old title arrives")
def _():
    for order in ("phone first", "laptop first"):
        service, phone, laptop, (bread, news) = pair("Bread", "News")
        laptop.delete(bread)
        phone.rename(bread, "Rye")
        phone.rename(bread, "Loaf")
        phone.mark(bread)
        settle(service, *([phone, laptop] if order == "phone first" else [laptop, phone]))
        agree(f"a deletion on the laptop, two titles and a read mark on the phone, {order}", ["News"], phone, laptop)
        agree(f"the same, {order}, the bin", [("Loaf", True)], phone, laptop, show=lambda d: [(x["title"], x["read"]) for x in d.bin()])

@case("late and repeated replies do not bring it back")
def _():
    service, phone, laptop, (bread,) = pair("Bread")
    fresh = Device("tablet")
    old = [service.answer(d.request()) for d in (phone, laptop, fresh)]
    talk(service, fresh)
    laptop.delete(bread)
    settle(service, laptop, phone, fresh)
    for d, reply in zip((phone, laptop, fresh), old):
        d.receive(reply)
        d.receive(old[2])
    agree("replies from before the deletion arrive again", [], phone, laptop, fresh)

@case("a restored link shows the winning title")
def _():
    service, phone, laptop, (bread,) = pair("Bread")
    laptop.delete(bread)
    phone.rename(bread, "Rye")
    settle(service, laptop, phone)
    laptop.restore(bread)
    settle(service, laptop, phone)
    agree("deleted on the laptop, renamed on the phone, then restored", ["Rye"], phone, laptop)
    agree("the bin after restoring", [], phone, laptop, show=lambda d: d.bin())

@case("between deleting and restoring the higher number wins")
def _():
    service, phone, laptop, (bread,) = pair("Bread")
    phone.delete(bread)
    settle(service, phone, laptop)
    phone.restore(bread)
    laptop.restore(bread)
    laptop.delete(bread)
    settle(service, phone, laptop)
    agree("the phone restores (3), the laptop restores (3) and deletes again (4)", [], phone, laptop)
    phone.restore(bread)
    settle(service, phone, laptop)
    agree("the phone restores once more (5)", ["Bread"], phone, laptop)

@case("clicking twice makes no second change")
def _():
    service, phone, laptop, (bread,) = pair("Bread")
    phone.restore(bread)
    same("restoring a link that is not in the bin, changes that wait", 0, phone.waiting())
    phone.delete(bread)
    phone.delete(bread)
    same("deleting twice, changes that wait", 1, phone.waiting())
    phone.restore(bread)
    phone.restore(bread)
    same("restoring twice, changes that wait", 2, phone.waiting())

@case("a deleted link cannot be edited where the deletion is known")
def _():
    service, phone, laptop, (bread,) = pair("Bread")
    phone.delete(bread)
    refuses("a new title for a link in the bin", Gone, lambda: phone.rename(bread, "Rye"))
    refuses("a read mark for a link in the bin", Gone, lambda: phone.mark(bread))
    laptop.rename(bread, "Rye")
    talk(service, phone, laptop)
    refuses("the same on the laptop, after it has heard of the deletion", Gone, lambda: laptop.mark(bread))
    for name in ("delete", "restore"):
        refuses(f"{name} for the id 'nothing'", Gone, lambda: getattr(phone, name)("nothing"))

@case("the bin has the form and the order of the list")
def _():
    service, phone, laptop, made = pair("pears", "Apples", "figs", "plums")
    for item in made[:3]:
        laptop.delete(item)
    talk(service, laptop, phone)
    agree("three deleted links", [(made[1], "Apples"), (made[2], "figs"), (made[0], "pears")], phone, laptop, show=lambda d: [(x["id"], x["title"]) for x in d.bin()])
    same("the fields of an entry in the bin", ["id", "link", "read", "title"], sorted(phone.bin()[0]))
    agree("the search does not look into the bin", [], phone, laptop, show=lambda d: d.search("figs"))

done()
''',
    "m5": r'''
import ast

def rank(c):
    return c["n"], c["by"]

class Good:
    """A small device that follows docs/decisions.md. Each class below breaks one thing."""
    def __init__(self, name):
        self.name, self.log, self.mine, self.cursor, self.high = name, {}, {}, 0, 0
    def _make(self, item, **values):
        n = self.high + 1
        c = {"id": f"{n}.{self.name}", "n": n, "by": self.name, "item": item or f"{n}.{self.name}", "set": values}
        self.mine[c["id"]] = c
        self._learn(c)
        return c["item"]
    def _learn(self, c):
        self.log.setdefault(c["id"], c)
        self.high = max(self.high, c["n"])
    def _wins(self, item, field):
        found = [c for c in self.log.values() if c["item"] == item and field in c["set"]]
        return max(found, key=rank)["set"][field] if found else None
    def _need(self, item, alive=True):
        if self._wins(item, "link") is None or alive and self._wins(item, "gone"):
            raise Gone(item)
    def add(self, link, title): return self._make(None, link=link, title=title, read=False, gone=False)
    def rename(self, item, title): self._need(item); self._make(item, title=title)
    def mark(self, item, read=True): self._need(item); self._make(item, read=read)
    def delete(self, item):
        self._need(item, False)
        if not self._wins(item, "gone"): self._make(item, gone=True)
    def restore(self, item):
        self._need(item, False)
        if self._wins(item, "gone"): self._make(item, gone=False)
    def _list(self, gone):
        every = {c["item"] for c in self.log.values()}
        found = [{"id": i, **{f: self._wins(i, f) for f in ("link", "title", "read")}} for i in every if self._wins(i, "link") and bool(self._wins(i, "gone")) == gone]
        return sorted(found, key=lambda x: (x["title"].casefold(), x["id"]))
    def items(self): return self._list(False)
    def bin(self): return self._list(True)
    def search(self, wanted): return [x for x in self.items() if wanted.casefold() in x["title"].casefold()]
    def waiting(self): return len(self.mine)
    def request(self): return {"device": self.name, "after": self.cursor, "changes": list(self.mine.values())}
    def receive(self, reply):
        if reply["after"] > self.cursor:
            return
        for c in reply["changes"]:
            self._learn(c)
            self.mine.pop(c["id"], None)
        self.cursor = max(self.cursor, reply["cursor"])

class LastArrival(Good):
    """What arrives last wins."""
    def _learn(self, c):
        self.log.pop(c["id"], None)
        super()._learn(c)
    def _wins(self, item, field):
        found = [c for c in self.log.values() if c["item"] == item and field in c["set"]]
        return found[-1]["set"][field] if found else None

class NoTieRule(Good):
    """Equal numbers are decided by whatever came first."""
    def _wins(self, item, field):
        found = [c for c in self.log.values() if c["item"] == item and field in c["set"]]
        return max(found, key=lambda c: c["n"])["set"][field] if found else None

class ForgetsWaiting(Good):
    """Every reply empties the list of changes that still have to be sent."""
    def receive(self, reply):
        super().receive(reply)
        self.mine = {}

class Revives(Good):
    """All devices agree, but a new title with a higher number takes a link out of the bin."""
    def _wins(self, item, field):
        if field != "gone":
            return super()._wins(item, field)
        found = [c for c in self.log.values() if c["item"] == item]
        return max(found, key=rank)["set"].get("gone", False) if found else None

class AlwaysEmpty(Good):
    """All devices agree, because all of them show nothing."""
    def _list(self, gone):
        return []

class OldTitles(Good):
    """All devices agree on the first title that a link ever had."""
    def _wins(self, item, field):
        found = [c for c in self.log.values() if c["item"] == item and field in c["set"]]
        return (min if field == "title" else max)(found, key=rank)["set"][field] if found else None

converge = use("tests.converge")
if not callable(getattr(converge, "find_problem", None)):
    say("FAIL", "find_problem exists: expected a function find_problem(Device, Service) in tests/converge.py, received none")
    sys.exit(1)

def judge(kind):
    result = converge.find_problem(kind, Service)
    if not (result is None or isinstance(result, str) and result.strip()):
        raise Wrong(f"given {kind.__name__}, expected None or a text, received {result!r}")
    return result

@case("a device that follows the decisions passes")
def _():
    same("a correct device written by somebody else", None, judge(Good))

@case("your own device passes")
def _():
    same("shelf.device.Device", None, judge(Device))

@case("a device where the last arrival wins is caught")
def _():
    if judge(LastArrival) is None:
        return "given a device that shows whatever arrived last, expected a text that describes the problem, received None"

@case("a device without a rule for equal numbers is caught")
def _():
    if judge(NoTieRule) is None:
        return "given a device that lets the first arrival win when two numbers are equal, expected a problem, received None. Do two devices ever rename the same link at the same time in your weeks?"

@case("a device that forgets waiting changes is caught")
def _():
    if judge(ForgetsWaiting) is None:
        return "given a device that empties its waiting changes with every reply, expected a problem, received None. Does anything happen between a request and its reply in your weeks?"

@case("a device on which a late title revives a deleted link is caught")
def _():
    if judge(Revives) is None:
        return "given three devices that agree with each other but break rule 4 of docs/decisions.md, expected a problem, received None. A link that was deleted and never restored belongs into the bin"

@case("agreeing on an empty list is not enough")
def _():
    if judge(AlwaysEmpty) is None:
        return "given three devices that always show an empty list and an empty bin, expected a problem, received None. Equal lists are not yet right lists"

@case("agreeing on the first title is not enough")
def _():
    if judge(OldTitles) is None:
        return "given three devices that ignore every new title, expected a problem, received None"

@case("the same seeds give the same answer")
def _():
    a, b = judge(NoTieRule), judge(NoTieRule)
    same("the same faulty device twice", a, b)
    if not re.search(r"\d", a or ""):
        return f"expected the text to name the seed, so that somebody can play it again, received {a!r}"

done()
''',
    "m6": r'''
def shelf(*wanted):
    d = Device("phone")
    for n, t in enumerate(wanted):
        d.add(f"https://example.org/{n}", t)
    return d

def finds(d, typed, *expected):
    same(f"the search {typed!r}", sorted(expected), sorted(titles_of(d.search(typed))))

def titles_of(found):
    return [x["title"] for x in found]

COMPOSED, SPLIT = "\u00c9cole de voile", "E\u0301cole buissonni\u00e8re"

@case("two ways to store the same letter find each other")
def _():
    d = shelf(COMPOSED, SPLIT, "Bread")
    finds(d, "\u00e9cole", COMPOSED, SPLIT)
    finds(d, "e\u0301cole", COMPOSED, SPLIT)
    finds(d, "buissonnie\u0300re", SPLIT)

@case("accents on Latin letters can be left out")
def _():
    d = shelf(COMPOSED, SPLIT, "Vieille ecole", "\u00c5ngstr\u00f6m")
    finds(d, "ecole", COMPOSED, SPLIT, "Vieille ecole")
    finds(d, "\u00c9COLE", COMPOSED, SPLIT, "Vieille ecole")
    finds(d, "angstrom", "\u00c5ngstr\u00f6m")

@case("large and small letters do not matter, also for sharp s")
def _():
    d = shelf("Stra\u00dfenbahn", "STRASSENKUNST", "Strand")
    finds(d, "strasse", "Stra\u00dfenbahn", "STRASSENKUNST")
    finds(d, "STRA\u00dfE", "Stra\u00dfenbahn", "STRASSENKUNST")
    finds(d, "stra", "Stra\u00dfenbahn", "STRASSENKUNST", "Strand")

@case("in other scripts a mark makes another letter")
def _():
    school, cuckoo = "\u304c\u3063\u3053\u3046", "\u304b\u3063\u3053\u3046"
    d = shelf(school, cuckoo)
    finds(d, "\u304c", school)
    finds(d, "\u304b\u3099", school)
    finds(d, "\u304b\u3063", cuckoo)

@case("letters copied from a PDF or typed in full width are found")
def _():
    d = shelf("The \ufb01rst \ufb02ight", "\uff2a\uff21\uff3a\uff3a in Osaka")
    finds(d, "first flight", "The \ufb01rst \ufb02ight")
    finds(d, "jazz", "\uff2a\uff21\uff3a\uff3a in Osaka")

@case("all words must be there, in any order")
def _():
    d = shelf("Bread, slow and easy", "Sharing bread on slow trains", "Slow food")
    finds(d, "slow bread", "Bread, slow and easy", "Sharing bread on slow trains")
    finds(d, "train  shar", "Sharing bread on slow trains")
    finds(d, "slow bread rye")

@case("an empty search shows the whole list in its order")
def _():
    d = shelf("b", "C", "a")
    for typed in ("", "   "):
        same(f"the search {typed!r}", ["a", "b", "C"], titles_of(d.search(typed)))

@case("a search changes no title")
def _():
    d = shelf(SPLIT)
    same("the title that was found, exactly as it was saved", [SPLIT], titles_of(d.search("ecole")))
    same("the changes that wait", 1, d.waiting())

@case("the titles from the users work")
def _():
    all_titles = json.loads(read("data/titles.json"))["titles"]
    d = shelf(*all_titles)
    same("'ecole' in data/titles.json, the number of links", 3, len(d.search("ecole")))
    same("'slow bread' in data/titles.json, the number of links", 2, len(d.search("slow bread")))
    same("'strasse' in data/titles.json, the number of links", 2, len(d.search("strasse")))

done()
''',
    "m7": r'''
DOC = "docs/incident.md"

@case("the broken promise is found")
def _():
    got = fact(DOC, "Shown as saved before it was on the disk")
    if "08:20:45.104" not in got:
        return f"given logs/battery-day.log, expected the time of the screen line that came too early, received {got!r}"

@case("both lost changes are named")
def _():
    got = fact(DOC, "Lost changes")
    for title in ("night trains", "ferry"):
        if title not in got:
            return f"given logs/battery-day.log, expected 'Lost changes' to name two titles, received {got!r}"

@case("the second loss is explained")
def _():
    got = fact(DOC, "Why the second one was lost")
    if not (re.search(r"half|torn|unfinished|incomplete|no end|without an end|partial|broken|41", got) and re.search(r"same line|glued|joined|attached|appended|behind|added to|end of|one line", got)):
        return f"given line 42 of the file at 09:02 and at 11:47, expected what was in this line and where the next change was written, received {got!r}"

@case("the right order of disk and screen is written down")
def _():
    got = fact(DOC, "Right order")
    d, s = re.search(r"disk|file|storage", got), re.search(r"screen|saved|show", got)
    if not d or not s or d.start() > s.start():
        return f"expected 'Right order' to name the disk first and the screen second, received {got!r}"

@case("the repair at the start is described")
def _():
    got = fact(DOC, "What must happen at the start")
    if not re.search(r"cut|remov|drop|trim|repair|delet|discard|replac|clos|end", got):
        return f"expected 'What must happen at the start' to say what is done with an unfinished line, received {got!r}"

@case("a prevention has an owner")
def _():
    got = fact(DOC, "Prevention")
    if len(got.split()) < 8 or not re.search(r"\b(own|owns|owner|owned|by|responsible)\b", got):
        return f"expected a line 'Prevention' that says what will be done and who owns it, received {got!r}"

done()
''',
    "m8": r'''
def everything(d):
    return d.items(), d.bin(), d.waiting(), d.request()

@case("a restart changes nothing")
def _():
    disk, service = Disk(), Service()
    phone, laptop = on(disk), Device("laptop")
    a, b = phone.add("https://example.org/a", "Apples"), phone.add("https://example.org/b", "Bread")
    talk(service, phone)
    phone.rename(a, "Pears")
    phone.mark(b)
    phone.delete(b)
    talk(service, laptop)
    laptop.rename(a, "Figs")
    talk(service, laptop)
    before = everything(phone)
    same("a restart with three waiting changes: list, bin, waiting and request", before, everything(on(disk)))
    talk(service, phone)
    before = everything(phone)
    same("a restart after a sync: list, bin, waiting and request", before, everything(on(disk)))

@case("what was promised survives a cut at every step")
def _():
    for part in PARTS:
        for steps in range(12):
            disk, promised = Disk(), []
            disk.cut_after(steps, part)
            try:
                d = on(disk)
                for n in range(12):
                    d.add("https://example.org", f"link {n:02}")
                    promised.append(f"link {n:02}")
            except PowerCut:
                pass
            disk.cut_after(None)
            got = titles(on(disk))
            if got[:len(promised)] != promised or len(got) > len(promised) + 1:
                return f"given a cut after {steps} steps with {part} of the text written, expected {promised}, received {got}"

@case("the first change after a cut is not lost either")
def _():
    for part in PARTS:
        disk = Disk()
        on(disk).add("https://example.org", "before")
        disk.cut_after(0, part)
        try:
            on(disk).add("https://example.org", "during")
        except PowerCut:
            pass
        disk.cut_after(None)
        on(disk).add("https://example.org", "after 1")
        on(disk).add("https://example.org", "after 2")
        got = [t for t in titles(on(disk)) if t != "during"]
        same(f"a cut with {part} of the text written, then two more links, each after a restart", ["after 1", "after 2", "before"], got)

@case("two cuts in a row do no harm")
def _():
    for first, second in itertools.product(PARTS, repeat=2):
        for steps in (0, 1):
            disk = Disk()
            on(disk).add("https://example.org", "before")
            for left, part in ((0, first), (steps, second)):
                disk.cut_after(left, part)
                try:
                    on(disk).add("https://example.org", "x")
                except PowerCut:
                    pass
            disk.cut_after(None)
            on(disk).add("https://example.org", "after")
            got = [t for t in titles(on(disk)) if t != "x"]
            same(f"cuts with {first} and {second} of the text written", ["after", "before"], got)

@case("a cut while a reply is taken in loses nothing")
def _():
    for part in PARTS:
        for steps in range(5):
            service, disk = Service(), Disk()
            laptop, phone = Device("laptop"), on(disk)
            phone.add("https://example.org", "mine")
            for n in range(3):
                laptop.add("https://example.org", f"link {n}")
            talk(service, laptop)
            reply = service.answer(phone.request())
            disk.cut_after(steps, part)
            try:
                phone.receive(reply)
            except PowerCut:
                pass
            disk.cut_after(None)
            phone = on(disk)
            if "mine" not in titles(phone):
                return f"given a cut after {steps} steps of receive, expected the own link to be there, received {titles(phone)}"
            settle(service, phone, laptop)
            for d in (phone, laptop):
                same(f"a cut after {steps} steps of receive with {part} written, then two rounds, the {d.name}", ["link 0", "link 1", "link 2", "mine"], titles(d))
            same("changes that still wait", 0, phone.waiting())

@case("a reply that leaves a gap is not believed")
def _():
    service, laptop, disk = Service(), Device("laptop"), Disk()
    phone = on(disk)
    laptop.add("https://example.org", "one")
    talk(service, laptop)
    saved = dict(disk.files)
    talk(service, phone)
    laptop.add("https://example.org", "two")
    talk(service, laptop)
    late = service.answer(phone.request())
    disk.files = saved
    phone = on(disk)
    phone.receive(late)
    talk(service, phone)
    same("the storage is as old as last week, and a reply for places 2 to 2 arrives. After the next round", ["one", "two"], titles(phone))

@case("60 seeded weeks with dying batteries still converge")
def _():
    for seed in range(60):
        rng, service = random.Random(seed), Service()
        names = ("laptop", "phone")
        disks = {n: Disk() for n in names}
        devices = {n: on(disks[n], n) for n in names}
        promised = set()
        for step in range(30):
            name = rng.choice(names)
            d, disk = devices[name], disks[name]
            if rng.random() < 0.25:
                disk.cut_after(rng.randrange(2), rng.choice(PARTS))
            try:
                action, here = rng.random(), d.items()
                if action < 0.4 or not here:
                    d.add("https://example.org", f"t{step:02}")
                    promised.add(f"t{step:02}")
                elif action < 0.6:
                    d.mark(rng.choice(here)["id"])
                else:
                    d.receive(service.answer(d.request()))
            except PowerCut:
                disk.cut_after(None)
                devices[name] = on(disk, name)
        for disk in disks.values():
            disk.cut_after(None)
        devices = {n: on(disks[n], n) for n in names}
        settle(service, *devices.values())
        a, b = (devices[n].items() for n in names)
        same(f"seed {seed}, the list of the laptop and the list of the phone", a, b)
        lost = promised - {x["title"] for x in a}
        same(f"seed {seed}, links that were promised and are gone", set(), lost)

@case("one new title does not rewrite the whole storage")
def _():
    disk = Disk()
    d = on(disk)
    made = [d.add(f"https://example.org/{n}", f"A title of a normal length, number {n}") for n in range(1000)]
    before = disk.written
    d.rename(made[500], "New")
    used = disk.written - before
    if used > 2000:
        return f"given a list with 1,000 links and one new title, expected at most 2,000 characters written, received {used}"
    same("the title after a restart", "New", next(x["title"] for x in on(disk).items() if x["id"] == made[500]))

done()
''',
    "m9": r'''
def short(history):
    return [(h["by"], h["what"], h["value"]) for h in history]

@case("the history lists every change, the lowest number first")
def _():
    service, phone, laptop, (bread, news) = pair("Bread", "News")
    phone.rename(bread, "Rye")
    talk(service, phone, laptop)
    laptop.mark(bread)
    laptop.rename(bread, "Blub")
    laptop.delete(bread)
    laptop.restore(bread)
    settle(service, laptop, phone)
    want = [("phone", "added", "Bread"), ("phone", "title", "Rye"), ("laptop", "read", True), ("laptop", "title", "Blub"), ("laptop", "deleted", True), ("laptop", "deleted", False)]
    agree("six changes of one link", want, phone, laptop, show=lambda d: short(d.history(bread)))
    same("the number of different values in 'change'", 6, len({h["change"] for h in phone.history(bread)}))
    refuses("the history of 'nothing'", Gone, lambda: phone.history("nothing"))

@case("a title that lost at the same time is in the history too")
def _():
    service, phone, laptop, (bread,) = pair("Bread")
    phone.rename(bread, "Sourdough")
    laptop.rename(bread, "Rye")
    settle(service, laptop, phone)
    agree("two titles with the same number", ["Bread", "Rye", "Sourdough"], phone, laptop, show=lambda d: [h["value"] for h in d.history(bread)])

@case("one wrong title can be undone on another device")
def _():
    service, phone, laptop, (bread,) = pair("Slow bread")
    laptop.rename(bread, "Blub")
    settle(service, laptop, phone)
    wrong = phone.history(bread)[-1]["change"]
    same("undoing the title 'Blub' on the phone", True, phone.undo(wrong))
    same("the title on the phone at once", ["Slow bread"], titles(phone))
    settle(service, phone, laptop)
    agree("one more round", ["Slow bread"], phone, laptop)
    same("the history keeps the mistake and the repair", ["Slow bread", "Blub", "Slow bread"], [h["value"] for h in laptop.history(bread)])

@case("an undo returns to the value before that change")
def _():
    service, phone, laptop, (bread,) = pair("one")
    phone.rename(bread, "two")
    phone.mark(bread)
    phone.rename(bread, "three")
    phone.undo(phone.history(bread)[-1]["change"])
    same("one, two, read, three, then undo three", [("two", True)], [(x["title"], x["read"]) for x in phone.items()])
    phone.undo(next(h["change"] for h in phone.history(bread) if h["what"] == "read"))
    same("then undo the read mark", [("two", False)], [(x["title"], x["read"]) for x in phone.items()])

@case("an undo can itself be undone")
def _():
    service, phone, laptop, (bread,) = pair("one")
    phone.rename(bread, "two")
    phone.undo(phone.history(bread)[-1]["change"])
    same("two undone", ["one"], titles(phone))
    same("undoing the undo", True, phone.undo(phone.history(bread)[-1]["change"]))
    same("the title", ["two"], titles(phone))

@case("deleting and restoring can be undone")
def _():
    service, phone, laptop, (bread,) = pair("Bread")
    laptop.delete(bread)
    settle(service, laptop, phone)
    same("undoing the deletion on the phone", True, phone.undo(phone.history(bread)[-1]["change"]))
    settle(service, phone, laptop)
    agree("the deletion is undone", ["Bread"], phone, laptop)
    phone.undo(phone.history(bread)[-1]["change"])
    same("undoing the restoring", ([], ["Bread"]), (titles(phone), [x["title"] for x in phone.bin()]))

@case("what is no longer in effect is not undone")
def _():
    service, phone, laptop, (bread,) = pair("Bread")
    phone.rename(bread, "Rye")
    phone.rename(bread, "Loaf")
    waiting, h = phone.waiting(), phone.history(bread)
    for change, given in ((h[1]["change"], "a title that was replaced later"), (h[0]["change"], "the change that added the link"), ("no such change", "an unknown change id")):
        same(f"undo of {given}", False, phone.undo(change))
    same("the title and the changes that wait", (["Loaf"], waiting), (titles(phone), phone.waiting()))
    phone.delete(bread)
    same("undo of the title while the link is in the bin", False, phone.undo(h[2]["change"]))

@case("two people undo the same mistake")
def _():
    service, phone, laptop, (bread,) = pair("Slow bread")
    tablet = Device("tablet")
    talk(service, tablet)
    tablet.rename(bread, "Blub")
    settle(service, tablet, phone, laptop)
    wrong = phone.history(bread)[-1]["change"]
    same("undo on the phone and on the laptop", (True, True), (phone.undo(wrong), laptop.undo(wrong)))
    settle(service, phone, laptop, tablet)
    agree("two undos at the same time", ["Slow bread"], phone, laptop, tablet)

done()
''',
    "maint": r'''
def trio(*wanted):
    service, disks = Service(), {n: Disk() for n in ("laptop", "phone", "tablet")}
    laptop, phone, tablet = (on(disks[n], n) for n in ("laptop", "phone", "tablet"))
    if not hasattr(phone, "clean"):
        raise Wrong("expected Device to have a method clean, received none")
    made = [phone.add(f"https://example.org/{t}", t) for t in wanted]
    settle(service, phone, laptop, tablet)
    return service, disks, laptop, phone, tablet, made

def rounds(service, *devices):
    for _n in range(3):
        talk(service, *devices)

def on_disk(disk):
    return " ".join(disk.files.values())

@case("a link that everybody knows to be deleted is removed on all devices")
def _():
    service, disks, laptop, phone, tablet, (bread, news) = trio("Bread", "News")
    phone.delete(bread)
    rounds(service, phone, laptop, tablet)
    same("the ids that clean returns", [bread], phone.clean())
    settle(service, phone, laptop, tablet)
    for d in (phone, laptop, tablet):
        same(f"after cleaning, list and bin on the {d.name}", (["News"], []), (titles(d), d.bin()))
        refuses(f"restoring it on the {d.name}", Gone, lambda: d.restore(bread))
    same("a second clean", [], laptop.clean())

@case("it waits for a device that has not heard of the deletion")
def _():
    service, disks, laptop, phone, tablet, (bread,) = trio("Bread")
    phone.delete(bread)
    same("clean before anybody else knows", [], phone.clean())
    rounds(service, phone, laptop)
    same("the tablet has been in a drawer since the deletion, clean on the phone", [], phone.clean())
    same("the bin of the phone", ["Bread"], [x["title"] for x in phone.bin()])
    rounds(service, tablet, laptop, phone)
    same("the tablet is back, clean on the laptop", [bread], laptop.clean())

@case("the text is gone from the storage of every device")
def _():
    service, disks, laptop, phone, tablet, (bread, news) = trio("Secretplan", "News")
    laptop.rename(bread, "Secretplan two")
    settle(service, laptop, phone, tablet)
    phone.delete(bread)
    rounds(service, phone, laptop, tablet)
    phone.clean()
    same("the title in the storage of the phone right after clean", False, "Secretplan" in on_disk(disks["phone"]))
    settle(service, phone, laptop, tablet)
    for name, disk in disks.items():
        same(f"the title in the storage of the {name}", False, "Secretplan" in on_disk(disk))
        same(f"the other link after a restart of the {name}", ["News"], titles(on(disk, name)))

@case("late replies do not bring a removed link back")
def _():
    service, disks, laptop, phone, tablet, (bread, news) = trio("Bread", "News")
    fresh = service.answer({"device": "phone", "after": 0, "changes": []})
    phone.delete(bread)
    old = service.answer(phone.request())
    rounds(service, phone, laptop, tablet)
    laptop.clean()
    settle(service, laptop, phone, tablet)
    for reply in (fresh, old, fresh):
        phone.receive(copy.deepcopy(reply))
        same("old replies arrive after the removal, list and bin", (["News"], []), (titles(phone), phone.bin()))
    phone = on(disks["phone"])
    phone.receive(copy.deepcopy(fresh))
    same("the same after a restart", (["News"], []), (titles(phone), phone.bin()))

@case("the removal beats a restore from the same moment")
def _():
    for order in itertools.permutations(range(3)):
        service, disks, laptop, phone, tablet, (bread, news) = trio("Bread", "News")
        phone.delete(bread)
        rounds(service, phone, laptop, tablet)
        tablet.restore(bread)
        tablet.rename(bread, "Rye")
        phone.clean()
        devices = [(laptop, phone, tablet)[n] for n in order]
        rounds(service, *devices)
        for d in devices:
            same(f"clean on the phone, restore on the tablet, order {order}, list and bin on the {d.name}", (["News"], []), (titles(d), d.bin()))
            same(f"changes that wait on the {d.name}", 0, d.waiting())

@case("changes that still wait survive the cleaning")
def _():
    service, disks, laptop, phone, tablet, (bread, news) = trio("Bread", "News")
    phone.delete(bread)
    rounds(service, phone, laptop, tablet)
    phone.rename(news, "Old news")
    phone.add("https://example.org/n", "Tunnels")
    phone.clean()
    phone = on(disks["phone"])
    settle(service, phone, laptop, tablet)
    agree("a title and a link from before the cleaning", ["Old news", "Tunnels"], phone, laptop, tablet)

@case("the battery may die at every step of the cleaning")
def _():
    for part in PARTS:
        for steps in range(6):
            service, disks, laptop, phone, tablet, (bread, news, figs) = trio("Bread", "News", "Figs")
            phone.delete(bread)
            phone.delete(figs)
            rounds(service, phone, laptop, tablet)
            disks["phone"].cut_after(steps, part)
            try:
                phone.clean()
            except PowerCut:
                pass
            disks["phone"].cut_after(None)
            phone = on(disks["phone"])
            same(f"a cut after {steps} steps with {part} written, the list", ["News"], titles(phone))
            rounds(service, phone, laptop, tablet)
            phone.clean()
            settle(service, phone, laptop, tablet)
            for d in (phone, laptop, tablet):
                same(f"a cut after {steps} steps, then another clean, list and bin on the {d.name}", (["News"], []), (titles(d), d.bin()))

@case("a device that joins later sees the same list")
def _():
    service, disks, laptop, phone, tablet, (bread, news) = trio("Bread", "News")
    phone.delete(bread)
    rounds(service, phone, laptop, tablet)
    phone.clean()
    talk(service, phone)
    new = on(Disk(), "watch")
    talk(service, new)
    same("a new watch, list and bin", (["News"], []), (titles(new), new.bin()))

done()
''',
    "world": r'''
import copy, itertools, json, random
device_mod = use("shelf.device")
Device, Gone = device_mod.Device, device_mod.Gone

class Mixed(Exception):
    pass

def plain(value):
    return json.loads(json.dumps(value))

class Service:
    """The check's own copy of the sync service. It refuses what docs/service.md forbids."""
    def __init__(self):
        self._log, self._by_id, self._seen = [], {}, {}
    def answer(self, request):
        request = plain(request)
        for change in request["changes"]:
            known = self._by_id.get(change["id"])
            if known is not None and known != change:
                raise Mixed(f"change id {change['id']!r} came with two different contents: {known} and {change}")
        for change in request["changes"]:
            if change["id"] not in self._by_id:
                self._by_id[change["id"]] = change
                self._log.append(change)
        name, after = request["device"], request["after"]
        self._seen[name] = max(after, self._seen.get(name, 0))
        return plain({"device": name, "after": after, "cursor": len(self._log), "changes": self._log[after:], "all_seen": min(self._seen.values())})

def talk(service, *devices):
    for d in devices:
        d.receive(service.answer(d.request()))

def titles(d):
    return [x["title"] for x in d.items()]

def pair(*wanted):
    """A phone and a laptop that both know these titles. Returns service, phone, laptop and the ids."""
    service, phone, laptop = Service(), Device("phone"), Device("laptop")
    made = [phone.add(f"https://example.org/{t}", t) for t in wanted]
    talk(service, phone, laptop, phone)
    return service, phone, laptop, made

def settle(service, *devices):
    talk(service, *devices, *devices)

def agree(given, expected, *devices, show=titles):
    for d in devices:
        same(f"{given}, the list on the {d.name}", expected, show(d))
''',
}
