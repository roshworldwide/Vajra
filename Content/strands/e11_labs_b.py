"""E11-X03: a refresh and a failed save must not take away what somebody has typed."""
from authoring import lab
from strands.e05_harness import HARNESS

EDITOR_DOC = r'''
"""The notes of one beehive, as the editor on the tablet sees them. No window and no network in this file.

    text     what the field shows
    saved    the newest text that the server is known to have
    busy     None, "refresh" or "save"
    error    None, or the reason why the last request failed
    newer    None, or a text from the server that differs from the unsaved words of the person

type(text)               the person changes the field
start_refresh()          returns the number of the new request, or None while a save is running
start_save()             returns (number, text to send). Returns None if a save is running, if nothing has
                         changed, or if `newer` is waiting for a decision.
refreshed(number, text)  the server has answered a refresh with its text
save_ok(number)          the server has stored the text that was sent with this number
failed(number, reason)   the request with this number has failed
choose(which)            "mine" keeps the words in the field, "theirs" takes `newer`. Then nothing is waiting any more.

Rules
 1. Only the person takes away unsaved words: by typing, or with choose("theirs").
 2. An answer counts only if it belongs to the newest request, and only once. Every other answer changes nothing.
 3. If a refresh brings a new text and there are no unsaved words, the field shows the new text.
 4. If there are unsaved words and the server has a text that is new to us and differs from the field, it goes
    into `newer`. If the server has the same text as the field, nothing is waiting.
 5. While a save is running, the person can go on typing. The new words are still unsaved afterwards.
 6. A new request clears `error`. A failure changes nothing but `busy` and `error`.
"""

'''

EDITOR_1 = r'''
class Editor:
    def __init__(self, text=""):
        self.text = self.saved = text
        self.busy = self.error = self.newer = None
        self._number = 0
        self._sent = None

    def type(self, text):
        self.text = text

    def _start(self, what):
        self._number += 1
        self.busy, self.error = what, None
        return self._number

    def start_refresh(self):
        return None if self.busy == "save" else self._start("refresh")

    def start_save(self):
        if self.busy == "save" or self.text == self.saved or self.newer is not None:
            return None
        self._sent = self.text
        return self._start("save"), self.text

    def refreshed(self, number, text):
        self.busy = None
        self.text = self.saved = text

    def save_ok(self, number):
        self.busy = None
        self.saved = self.text

    def failed(self, number, reason):
        self.busy, self.error = None, reason

    def choose(self, which):
        if which == "theirs" and self.newer is not None:
            self.text = self.newer
        self.newer = None
'''

EDITOR_2 = EDITOR_1.replace('''        self.busy, self.error = None, reason
''', '''        self.busy, self.error = None, reason
        self.text = self.saved          # show what the server really has
''')

EDITOR_SOL = EDITOR_DOC + r'''
class Editor:
    def __init__(self, text=""):
        self.text = self.saved = text
        self.busy = self.error = self.newer = None
        self._number = 0
        self._sent = None

    def type(self, text):
        self.text = text

    def _start(self, what):
        self._number += 1
        self.busy, self.error = what, None
        return self._number

    def start_refresh(self):
        return None if self.busy == "save" else self._start("refresh")

    def start_save(self):
        if self.busy == "save" or self.text == self.saved or self.newer is not None:
            return None
        self._sent = self.text
        return self._start("save"), self.text

    def _accept(self, number):
        """True once for the newest request, False for every late or repeated answer."""
        if self.busy is None or number != self._number:
            return False
        self.busy = None
        return True

    def refreshed(self, number, text):
        if not self._accept(number):
            return
        unsaved, new_to_us = self.text != self.saved, text != self.saved
        self.saved = text
        if not unsaved:
            self.text = text
        if self.text == text:
            self.newer = None
        elif new_to_us:
            self.newer = text

    def save_ok(self, number):
        if self._accept(number):
            self.saved = self._sent             # the person may have typed on since then

    def failed(self, number, reason):
        if self._accept(number):
            self.error = reason

    def choose(self, which):
        if which == "theirs" and self.newer is not None:
            self.text = self.newer
        self.newer = None
'''

EDITOR_DEMO = r'''
"""One afternoon at hive 7. Run: python3 demo.py"""
from editor import Editor


def show(what, e):
    print(f"{what:34} field: {e.text!r:26} server: {e.saved!r:14} busy: {e.busy}  error: {e.error}  newer: {e.newer!r}")


e = Editor("queen seen")
e.type("queen seen, 6 frames")
show("typed two words", e)
number = e.start_refresh()
e.refreshed(number, "queen seen")
show("refresh, nothing new", e)
e.type("queen seen, 6 frames")
number, _text = e.start_save()
e.failed(number, "no network behind the barn")
show("save failed", e)
e.type("queen seen, 6 frames")
number, _text = e.start_save()
e.type("queen seen, 6 frames, calm")
e.save_ok(number)
show("typed on while saving", e)
print("can the last word be saved?", e.start_save() is not None)
'''

lab(
    id="E11-X03", slot="repair", title="The words that vanished behind the barn", family="e11-draft-kept", skill="draft-preservation", minutes=45,
    objective="Repair an editor so that refreshes, failures and late answers never take away words that a person has typed.",
    ticket="""
    A group of beekeepers writes notes at the hives with a tablet. The network behind the barn is poor. Three complaints lie on the table. "I had typed for five minutes. Then the page refreshed itself, and everything was gone." The second: "Saving failed, and my text went back to the old one." The third: "I typed one more word while it was saving. The app says that all is saved. The word is not on the server."

    A window is hard to test, so the team moved the behaviour into the class `Editor`. It has no window and no network. Its rules stand at the top of `editor.py`, and `python3 demo.py` plays an afternoon. The history of the folder shows that one of the three defects came with a change that was meant to help. Repair `editor.py`. All methods keep their names.
    """,
    files={"editor.py": EDITOR_DOC + EDITOR_2, "demo.py": EDITOR_DEMO}, editable=["editor.py"],
    history=[
        ("Editor for hive notes without a window", {"editor.py": EDITOR_DOC + EDITOR_1}),
        ("Play one afternoon in demo.py", {"demo.py": EDITOR_DEMO}),
        ("Show the text of the server after a failed save", {"editor.py": EDITOR_DOC + EDITOR_2}),
    ],
    visible=HARNESS + r'''
Editor = use("editor").Editor

@case("a refresh without news keeps the unsaved words")
def _():
    e = Editor("queen seen")
    e.type("queen seen, calm")
    e.refreshed(e.start_refresh(), "queen seen")
    if e.text != "queen seen, calm" or e.newer is not None:
        return f"the field shows {e.text!r}, newer is {e.newer!r}"

@case("a failed save keeps the words and can be repeated")
def _():
    e = Editor("a")
    e.type("ab")
    e.failed(e.start_save()[0], "no network")
    if (e.text, e.error) != ("ab", "no network"):
        return f"the field shows {e.text!r}, the error is {e.error!r}"
    again = e.start_save()
    if again is None or again[1] != "ab":
        return f"the second attempt sends {again}"

@case("without unsaved words the field follows the server")
def _():
    e = Editor("a")
    e.refreshed(e.start_refresh(), "b")
    if (e.text, e.saved) != ("b", "b"):
        return f"the field shows {e.text!r}"

done()
''',
    heldout=HARNESS + r'''
import random
Editor = use("editor").Editor

def state(e):
    return {"text": e.text, "saved": e.saved, "busy": e.busy, "error": e.error, "newer": e.newer}

def differs(e, **want):
    got = state(e)
    wrong = {k: got[k] for k in want if got[k] != want[k]}
    if wrong:
        return f"expected {want}, got {wrong}"

def editor(saved, text):
    e = Editor(saved)
    e.type(text)
    return e

@case("words typed during a save are still unsaved afterwards")
def _():
    e = editor("a", "ab")
    number, sent = e.start_save()
    e.type("abc")
    e.save_ok(number)
    why = differs(e, text="abc", saved="ab", busy=None, error=None)
    if why:
        return why
    if (e.start_save() or (0, None))[1] != "abc":
        return "the third letter can never be saved"

@case("a new text from the server waits beside the unsaved words")
def _():
    e = editor("a", "mine")
    e.refreshed(e.start_refresh(), "theirs")
    why = differs(e, text="mine", saved="theirs", newer="theirs", busy=None)
    if why:
        return why
    if e.start_save() is not None:
        return "a save was started before the person decided. It would overwrite the words of somebody else"
    e.choose("mine")
    if differs(e, text="mine", newer=None) or (e.start_save() or (0, None))[1] != "mine":
        return f"after choosing mine: {state(e)}"
    e = editor("a", "mine")
    e.refreshed(e.start_refresh(), "theirs")
    e.choose("theirs")
    return differs(e, text="theirs", saved="theirs", newer=None) or ("nothing is left to save" if e.start_save() else None)

@case("a waiting text survives a refresh without news, and follows one with news")
def _():
    e = editor("a", "mine")
    e.refreshed(e.start_refresh(), "theirs")
    e.refreshed(e.start_refresh(), "theirs")
    why = differs(e, text="mine", newer="theirs")
    if why:
        return why
    e.refreshed(e.start_refresh(), "theirs 2")
    why = differs(e, text="mine", newer="theirs 2", saved="theirs 2")
    if why:
        return why
    e.refreshed(e.start_refresh(), "mine")
    why = differs(e, text="mine", saved="mine", newer=None)
    if why:
        return why
    e = editor("a", "mine")
    e.refreshed(e.start_refresh(), "theirs")
    e.type("theirs")
    e.refreshed(e.start_refresh(), "theirs 2")
    why = differs(e, text="theirs 2", saved="theirs 2", newer=None)
    if why:
        return "the person typed the waiting text by hand, then came a refresh: " + why

@case("somebody else has saved the same words")
def _():
    e = editor("a", "ab")
    e.refreshed(e.start_refresh(), "ab")
    return differs(e, text="ab", saved="ab", newer=None)

@case("late answers change nothing")
def _():
    e = Editor("a")
    old, new = e.start_refresh(), e.start_refresh()
    e.refreshed(new, "new")
    e.refreshed(old, "old")
    why = differs(e, text="new", saved="new", busy=None)
    if why:
        return "the older of two refreshes came last: " + why
    e = editor("a", "ab")
    old = e.start_refresh()
    number, sent = e.start_save()
    e.refreshed(old, "a")
    why = differs(e, busy="save", text="ab", saved="a", newer=None)
    if why:
        return "a refresh from before the save was answered: " + why
    e.failed(old, "too slow")
    if differs(e, busy="save", error=None):
        return "the failure of an old refresh was shown as a failure of the save"
    e.save_ok(number)
    e.refreshed(old, "a")
    e.failed(number, "again")
    return differs(e, text="ab", saved="ab", busy=None, error=None)

@case("an answer counts only once")
def _():
    e = Editor("a")
    number = e.start_refresh()
    e.refreshed(number, "b")
    e.refreshed(number, "c")
    e.failed(number, "x")
    return differs(e, text="b", saved="b", error=None)

@case("a failure changes nothing but busy and error")
def _():
    for start in ("refresh", "save"):
        e = editor("a", "ab")
        number = e.start_refresh() if start == "refresh" else e.start_save()[0]
        e.failed(number, "no network")
        why = differs(e, text="ab", saved="a", busy=None, error="no network", newer=None)
        if why:
            return f"a failed {start}: {why}"
        e.start_refresh()
        if e.error is not None:
            return "a new request must clear the old error"

@case("requests that make no sense are not started")
def _():
    e = editor("a", "a")
    if e.start_save() is not None or e.busy is not None:
        return "nothing had changed, but a save was started"
    e.type("ab")
    e.start_save()
    if e.start_save() is not None or e.start_refresh() is not None or e.busy != "save":
        return "a second request was started during a save"

@case("typed words survive 300 random afternoons")
def _():
    for seed in range(300):
        rng = random.Random(seed)
        server, e, open_requests, story = "s0", Editor("s0"), [], []
        for step in range(25):
            what = rng.choice(["type", "refresh", "save", "answer", "answer", "answer", "other", "choose"])
            before, unsaved = e.text, e.text != e.saved
            if what == "type":
                e.type(f"typed {step}")
            elif what == "other":
                server = f"other {step}"
            elif what == "refresh":
                number = e.start_refresh()
                if number is not None:
                    open_requests.append((number, "refresh", server))
            elif what == "save":
                started = e.start_save()
                if started is not None:
                    open_requests.append((started[0], "save", started[1]))
            elif what == "choose" and e.newer is not None:
                e.choose(rng.choice(["mine", "theirs"]))
            elif what == "answer" and open_requests:
                number, kind, text = open_requests.pop(rng.randrange(len(open_requests)))
                if rng.random() < 0.3:
                    what = f"{kind} fails"
                    e.failed(number, "no network")
                elif kind == "refresh":
                    what = f"refresh brings {text!r}"
                    e.refreshed(number, text)
                else:
                    what, server = "save works", text
                    e.save_ok(number)
            story.append(what)
            if unsaved and e.text != before and what not in ("type", "choose"):
                return f"start value {seed}: unsaved {before!r} became {e.text!r} after {', '.join(story[-5:])}"
        if e.busy == "save":
            number, _kind, server = next(r for r in open_requests if r[1] == "save")
            e.save_ok(number)
        e.refreshed(e.start_refresh(), server)
        if e.saved != server or (e.text != server and e.start_save() is None and e.newer is None):
            return f"start value {seed}: at the end the server has {server!r}, the editor has {state(e)}"

done()
''',
    solution={"editor.py": EDITOR_SOL},
    wrong=[
        ("The draft now survives a refresh, but the text of the colleague is dropped without a word. The next save overwrites it.", {
            "editor.py": EDITOR_SOL.replace("            self.newer = text\n", "            pass                                # the person's words win\n")}),
        ("After a save, the present field counts as saved. A word that was typed during the save never reaches the server, and the app says that everything is safe.", {
            "editor.py": EDITOR_SOL.replace("self.saved = self._sent             # the person may have typed on since then", "self.saved = self.text")}),
        ("Answers are not compared with the newest request. A slow answer from before the save then brings the old text back into the editor.", {
            "editor.py": EDITOR_SOL.replace("if self.busy is None or number != self._number:", "if self.busy is None:")}),
    ],
    questions=[
        ("r1", "Which change in the history caused the second complaint?", "Show the text of the server after a failed save",
         "It was meant to show the truth, but the truth of a draft is that it exists only in the field.",
         ["Editor for hive notes without a window", "Play one afternoon in demo.py", "Show the text of the server after a failed save"]),
    ],
    hints=[
        "Run `demo.py` and mark each line in which the field lost words. Then find the line in `editor.py` that did it.",
        "Three texts play a role: the field, what the server has, and what was *sent*. The first version mixes up two of them in `save_ok`.",
        "In `refreshed`, calculate two facts before you change anything: are there unsaved words, and is the text of the server new to us?",
        "The methods for answers get a number that nobody looks at. When is it the newest one? And how do you notice that it was already answered?",
        "Write one small helper that returns True only for the newest open request. All three methods for answers begin with it.",
    ],
    notes="""
    The central idea is to keep three things apart: the draft, the last known text of the server, and the text that was sent. Each complaint comes from treating two of them as one.

    The third held-out surprise is the late answer. A refresh that was sent before a save knows nothing of the save. If its answer arrives afterwards, it looks new and is old. Numbers for the requests solve this without a clock.

    Rule 4 needs a decision and not an algorithm: if two people have written, the program must not choose for them. It shows both.

    One danger remains and is worth a conversation. Between the last refresh and the save, somebody else can save too. The editor cannot know. The change request shows the way out: the server has to help.
    """,
    dims=["correctness", "reliability", "requirements", "design"], prereqs=("E11-L02",),
    failure_injection="Failed and late answers, repeated answers, typing during a save, and a second person who changes the text.",
    change_request="Two tablets can still overwrite each other between a refresh and a save. The server could give every text a version number. Describe what the save must send, and what the server answers if the number is old.",
    recovery="If the rules get tangled, start with a table: one row for each method, one column for each field of the state.",
)
