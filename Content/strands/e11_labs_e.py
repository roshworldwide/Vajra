"""E11-X06: the complete behaviour of a list with an editor, for wardens of mountain huts."""
from authoring import lab
from strands.e05_harness import HARNESS

BOARD_DOC = r'''
"""The board with the jobs of a mountain hut: a list on the left, an editor on the right. No window, no network.

A job is {"id": 7, "text": "chop wood", "version": 3}. The server raises the version with each change.
A "draft" is what the field contains and the server does not have. Every job can have a draft of its own.

1. WHAT THE PERSON DOES    (a request is a dictionary, and None means: nothing happened)

press(key)      "down", "up"   select the next or previous job. At the ends nothing happens.
                               Only if the focus is on the list.
                "enter"        puts the focus on the field, if a job is selected
                "escape"       puts the focus on the list. The draft stays.
type(text)      The field now contains this text.
                Only if the focus is on the field and the job is not being deleted.
save()          sends the draft of the selected job: {"number", "id", "text", "version"}
                None if there is no draft, a request for this job is running, or a decision is waiting.
delete()        {"number", "id", "version"}. The focus goes to the list. The job stays until the server
                has answered. None if no job is selected, a request for this job is running, or a decision
                is waiting.
refresh()       {"number"}, or None while a save or delete is running.
decide(which)   If a decision is waiting for the selected job: "mine" keeps the draft, "theirs" drops it.
                If the server does not have the job any more, "theirs" removes it from the list.

2. WHAT THE NETWORK ANSWERS    (number is the one of the request. Every request has its own.)

loaded(number, jobs)      the answer to a refresh, all jobs in the order of the server
stored(number, version)   a save has worked, and this is the new version
deleted(number)           a delete has worked
conflict(number, job)     a save or delete was refused, because the server has this newer job,
                          or None if somebody has deleted it there
failed(number, reason)    no answer. The request had no effect.

An answer counts once. A refresh is outdated as soon as another refresh, a save or a delete is started.
Outdated and unknown answers change nothing.

3. RULES

a) A draft ends only in these ways: its words are the same as the text on the server, decide("theirs"),
   or this person deletes the job. The person can go on typing during a save, also back to the old text.
b) The server has a new version, and there is a draft with other words: the draft stays, and a decision is
   waiting. The next save sends the version of the server. A version that we know already asks for no new
   decision.
c) The same holds if the job was deleted on the server. Its version is then None. After a conflict the job
   keeps its place. After a refresh it stands behind all jobs of the server.
d) Without a draft the job takes the text of the server, or disappears with it.
e) If the selected job disappears, the next one of the old list that is still there is selected, otherwise
   the nearest one before it, otherwise the first of the new list. The focus goes to the list.
   If nothing is selected and jobs arrive, the first is selected.
f) If a delete is refused with None, the job is gone, as this person wanted.

4. WHAT THE WINDOW SHOWS: view() returns a dictionary

"rows"      a list of (id, words, mark). The words are the draft, or else the text of the server.
            The mark is the first that fits:
              "deleting", "saving"
              "decide"     a decision is waiting
              "failed"     the last save or delete of this job failed. This ends with the next type, save,
                           delete or decide, and with the end of the draft.
              "unsaved"    there is a draft
              ""           none of these
"selected"  the id, or None
"focus"     "list" or "field"
"field"     the words of the selected job, or None
"other"     If a decision is waiting for the selected job: the text on the server, or "" if it was deleted
            there. Otherwise None.
"error"     the reason of the last failed refresh, until the next refresh is started. Otherwise None.
"tab"       what can be reached with the Tab key, in this order:
              "list", "field", "mine", "theirs", "save", "delete", "refresh"
            Whatever would do nothing now is left out. "list" is always there, "field" if a job is selected.

5. WHAT IS SPOKEN: said is a list with all texts for the screen reader, oldest first

"Saved: <text that was sent>"
"Not saved: <reason>"      "Not deleted: <reason>"      "Not updated: <reason>"
"Changed by somebody else: <text on the server>"   when a decision begins to wait, when the text to decide
                                                   about changes, and when a delete is refused
"Deleted by somebody else: <draft>"                when a decision begins to wait because the job is gone
"Gone: <words>. Now on: <words>"                   when the selected job disappears
"Gone: <words>. The list is empty"                 when it was the last one
"Gone: <words>"                                    when this person has deleted a job that is not selected now
Nothing else is said, so that nobody is disturbed without reason.
"""

'''

BOARD_START = BOARD_DOC + r'''
class Board:
    def __init__(self, jobs):
        """The jobs of the last visit. The first one is selected, and the focus is on the list."""
        self.said = []
        raise NotImplementedError

    def view(self):
        raise NotImplementedError

    # ---- the person

    def press(self, key):
        raise NotImplementedError

    def type(self, text):
        raise NotImplementedError

    def save(self):
        raise NotImplementedError

    def delete(self):
        raise NotImplementedError

    def refresh(self):
        raise NotImplementedError

    def decide(self, which):
        raise NotImplementedError

    # ---- the network

    def loaded(self, number, jobs):
        raise NotImplementedError

    def stored(self, number, version):
        raise NotImplementedError

    def deleted(self, number):
        raise NotImplementedError

    def conflict(self, number, job):
        raise NotImplementedError

    def failed(self, number, reason):
        raise NotImplementedError
'''

BOARD_SOL = BOARD_DOC + r'''
class Board:
    def __init__(self, jobs):
        self.said = []
        self._jobs = {job["id"]: self._new(job) for job in jobs}
        self._selected = next(iter(self._jobs), None)
        self._focus = "list"
        self._error = None
        self._number = 0
        self._open = {}             # number: (what, id, text that was sent). Only answers to these requests count.

    @staticmethod
    def _new(job):
        return {"text": job["text"], "version": job["version"], "draft": None, "running": None, "waiting": False, "failed": False}

    # ---- the person

    def press(self, key):
        if key == "enter" and self._selected is not None:
            self._focus = "field"
        elif key == "escape":
            self._focus = "list"
        elif key in ("down", "up") and self._focus == "list" and self._jobs:
            ids = list(self._jobs)
            at = ids.index(self._selected) + (1 if key == "down" else -1)
            self._selected = ids[max(0, min(at, len(ids) - 1))]

    def type(self, text):
        job = self._jobs.get(self._selected)
        if job and self._focus == "field" and job["running"] != "deleting":
            job["draft"], job["failed"] = text, False
            self._tidy(job)

    def _can_send(self, job):
        return job is not None and job["running"] is None and not job["waiting"]

    def _can_save(self, job):
        return self._can_send(job) and job["draft"] is not None

    def _can_refresh(self):
        return not any(job["running"] for job in self._jobs.values())

    def _start(self, what, job_id=None, text=None):
        self._open = {n: request for n, request in self._open.items() if request[0] != "refresh"}     # an older refresh is outdated
        self._number += 1
        self._open[self._number] = (what, job_id, text)
        return self._number

    def save(self):
        job = self._jobs.get(self._selected)
        if not self._can_save(job):
            return None
        job["running"], job["failed"] = "saving", False
        return {"number": self._start("save", self._selected, job["draft"]), "id": self._selected, "text": job["draft"], "version": job["version"]}

    def delete(self):
        job = self._jobs.get(self._selected)
        if not self._can_send(job):
            return None
        job["running"], job["failed"], self._focus = "deleting", False, "list"
        return {"number": self._start("delete", self._selected), "id": self._selected, "version": job["version"]}

    def refresh(self):
        if not self._can_refresh():
            return None
        self._error = None
        return {"number": self._start("refresh")}

    def decide(self, which):
        job = self._jobs.get(self._selected)
        if job is None or not job["waiting"]:
            return
        job["waiting"] = job["failed"] = False
        if which == "theirs" and job["version"] is None:
            self._remove(self._selected)
        elif which == "theirs":
            job["draft"] = None

    # ---- the network

    def loaded(self, number, jobs):
        if not self._take(number, "refresh"):
            return
        old, words = list(self._jobs), {i: self._words(job) for i, job in self._jobs.items()}
        fresh = {}
        for job in jobs:
            known = self._jobs.get(job["id"])
            fresh[job["id"]] = known or self._new(job)
            if known:
                self._news(known, job)
        for job_id, job in self._jobs.items():
            if job_id not in fresh and job["draft"] is not None:
                fresh[job_id] = job
                self._news(job, None)
        self._jobs = fresh
        self._reselect(old, words)

    def stored(self, number, version):
        request = self._take(number, "save")
        if request:
            job = self._jobs[request[1]]
            job["text"], job["version"], job["running"] = request[2], version, None
            self._tidy(job)
            self.said.append(f"Saved: {request[2]}")

    def deleted(self, number):
        request = self._take(number, "delete")
        if request:
            self._remove(request[1])

    def conflict(self, number, job):
        request = self._take(number, "save", "delete")
        if not request:
            return
        what, job_id, _text = request
        mine = self._jobs[job_id]
        mine["running"] = None
        if what == "delete" and job is None:
            self._remove(job_id)
        else:
            self._news(mine, job, aloud=what == "delete")

    def failed(self, number, reason):
        request = self._take(number, "save", "delete", "refresh")
        if not request:
            return
        what, job_id, _text = request
        if what == "refresh":
            self._error = reason
        else:
            job = self._jobs[job_id]
            job["running"], job["failed"] = None, True
            self._tidy(job)
        self.said.append({"save": "Not saved: ", "delete": "Not deleted: ", "refresh": "Not updated: "}[what] + reason)

    # ---- helpers

    def _take(self, number, *kinds):
        """The open request with this number, once. Otherwise None."""
        return self._open.pop(number) if self._open.get(number, ("",))[0] in kinds else None

    @staticmethod
    def _words(job):
        return job["text"] if job["draft"] is None else job["draft"]

    def _tidy(self, job):
        """A draft with the words of the server is no draft. During a save we do not know yet what the server has."""
        if job["running"] is None and job["version"] is not None and job["draft"] == job["text"]:
            job["draft"], job["waiting"], job["failed"] = None, False, False

    def _news(self, job, server, aloud=False):
        """The server has this version of the job. None means that it has none."""
        version = server["version"] if server else None
        is_new = version != job["version"]
        job["text"], job["version"] = (server["text"] if server else ""), version
        self._tidy(job)
        if is_new and job["draft"] is not None:
            job["waiting"] = aloud = True
        if is_new and aloud:
            self.said.append(f"Changed by somebody else: {job['text']}" if server else f"Deleted by somebody else: {job['draft']}")

    def _remove(self, job_id):
        old, words = list(self._jobs), {i: self._words(job) for i, job in self._jobs.items()}
        del self._jobs[job_id]
        if job_id == self._selected:
            self._reselect(old, words)
        else:
            self.said.append(f"Gone: {words[job_id]}")

    def _reselect(self, old, words):
        """Find a new place if the selected job is not there any more."""
        gone = self._selected
        if gone in self._jobs:
            return
        if gone is None:
            self._selected = next(iter(self._jobs), None)
            return
        at = old.index(gone)
        near = [i for i in old[at + 1:] + old[:at][::-1] if i in self._jobs]
        self._selected = near[0] if near else next(iter(self._jobs), None)
        self._focus = "list"
        place = f"Now on: {self._words(self._jobs[self._selected])}" if self._jobs else "The list is empty"
        self.said.append(f"Gone: {words[gone]}. {place}")

    # ---- the picture

    def _mark(self, job):
        if job["running"]:
            return job["running"]
        return "decide" if job["waiting"] else "failed" if job["failed"] else "unsaved" if job["draft"] is not None else ""

    def view(self):
        job = self._jobs.get(self._selected)
        waiting = job is not None and job["waiting"]
        usable = [("list", True), ("field", job is not None), ("mine", waiting), ("theirs", waiting), ("save", self._can_save(job)),
                  ("delete", self._can_send(job)), ("refresh", self._can_refresh())]
        return {"rows": [(i, self._words(j), self._mark(j)) for i, j in self._jobs.items()], "selected": self._selected, "focus": self._focus,
                "field": self._words(job) if job else None, "other": job["text"] if waiting else None, "error": self._error,
                "tab": [name for name, works in usable if works]}
'''

DEMO = r'''
"""A morning at the hut. The warden types, the network comes and goes. Run: python3 demo.py"""
from board import Board


def show(what, board):
    v = board.view()
    print(f"\n{what}")
    for job_id, words, mark in v["rows"]:
        print(f"  {'>' if job_id == v['selected'] else ' '} {words:36} {mark}")
    print(f"    focus: {v['focus']}   Tab: {' '.join(v['tab'])}   other: {v['other']}")


board = Board([
    {"id": 1, "text": "chop wood", "version": 1},
    {"id": 2, "text": "air the blankets", "version": 1},
    {"id": 3, "text": "check the spring", "version": 4},
])
board.press("down")
board.press("enter")
board.type("air the blankets on the south side")
show("typed", board)
request = board.save()
board.failed(request["number"], "no signal in the valley")
show("save failed", board)
request = board.refresh()
board.loaded(request["number"], [
    {"id": 1, "text": "chop wood", "version": 1},
    {"id": 2, "text": "wash the blankets", "version": 2},
])
show("somebody else was faster", board)
board.decide("mine")
request = board.save()
board.stored(request["number"], 3)
show("saved", board)
print("\nspoken:", *board.said, sep="\n    ")
'''

lab(
    id="E11-X06", slot="transfer", title="No signal at the mountain hut", family="e11-offline-board", skill="draft-preservation", minutes=140,
    objective="Build the complete model of a list with an editor: drafts, failures, conflicts, selection, Tab order and spoken messages.",
    ticket="""
    The wardens of twelve mountain huts share a board with jobs. The signal comes and goes. The present app loses drafts when it refreshes, jumps to the top of the list when a job disappears, and overwrites what a colleague has written. One warden works with a screen reader and says: "It talks all the time, and it never says the one thing I need: where I am."

    The team wants to draw a new window. Before that, they want the *behaviour* in a class that can be tested without a window. The contract at the top of `board.py` was agreed on with the wardens. Write the class `Board`. The window will show `view()` and read out `said`, nothing else.

    `python3 demo.py` plays a morning. The contract is long, because each line answers a question that somebody would have asked later. Do not write everything at once. Go in this order, and keep the program working after each step: the list with keys and `view()`, drafts, saving with failures, refreshing without drafts, the lost place, and only then the decisions.
    """,
    files={"board.py": BOARD_START, "demo.py": DEMO}, editable=["board.py"],
    visible=HARNESS + r'''
Board = use("board").Board

def jobs(*texts):
    return [{"id": i, "text": text, "version": 1} for i, text in enumerate(texts, 1)]

@case("the board after the start")
def _():
    v = Board(jobs("wood", "stove")).view()
    want = {"rows": [(1, "wood", ""), (2, "stove", "")], "selected": 1, "focus": "list", "field": "wood", "other": None, "error": None, "tab": ["list", "field", "delete", "refresh"]}
    if v != want:
        return f"got {v}"

@case("every job keeps its own draft")
def _():
    b = Board(jobs("wood", "stove"))
    b.press("enter"); b.type("wood, dry"); b.press("escape"); b.press("down")
    v = b.view()
    if v["rows"] != [(1, "wood, dry", "unsaved"), (2, "stove", "")] or v["field"] != "stove":
        return f"got {v}"

@case("a failed save keeps the draft and is spoken")
def _():
    b = Board(jobs("wood"))
    b.press("enter"); b.type("wood, dry")
    b.failed(b.save()["number"], "no signal")
    if b.view()["rows"] != [(1, "wood, dry", "failed")] or b.said != ["Not saved: no signal"]:
        return f"rows {b.view()['rows']}, said {b.said}"

@case("a refresh keeps the draft and the place")
def _():
    b = Board(jobs("wood", "stove"))
    b.press("down"); b.press("enter"); b.type("stove, clean")
    b.loaded(b.refresh()["number"], [{"id": 9, "text": "roof", "version": 1}] + jobs("wood", "stove"))
    v = b.view()
    if v["rows"] != [(9, "roof", ""), (1, "wood", ""), (2, "stove, clean", "unsaved")] or v["selected"] != 2 or v["focus"] != "field" or b.said:
        return f"got {v}, said {b.said}"

done()
''',
    heldout=HARNESS + r'''
import random
Board = use("board").Board

def job(i, text, version=1):
    return {"id": i, "text": text, "version": version}

def jobs(*texts):
    return [job(i, text) for i, text in enumerate(texts, 1)]

def write(b, text):
    b.press("enter"); b.type(text)

def expect(b, story, said=None, **want):
    v = b.view()
    for key, value in want.items():
        if v[key] != value:
            return f"{story}: {key} is {v[key]!r}, expected {value!r}"
    if said is not None and sorted(b.said) != sorted(said):
        return f"{story}: said {b.said}, expected {said}"

def first(*results):
    return next((r for r in results if r), None)

@case("keys work only where they should")
def _():
    b = Board(jobs("a", "b", "c"))
    b.type("x")
    why = expect(b, "typed while the focus is on the list", rows=[(1, "a", ""), (2, "b", ""), (3, "c", "")])
    b.press("up")
    why = why or expect(b, "up at the top", selected=1)
    for _i in range(5):
        b.press("down")
    why = why or expect(b, "down at the end", selected=3)
    b.press("enter"); b.press("up"); b.press("x")
    why = why or expect(b, "up while the focus is on the field", selected=3, focus="field")
    b.press("escape"); b.press("up")
    return why or expect(b, "escape and up", selected=2, focus="list", said=[])

@case("an empty board")
def _():
    b = Board([])
    for key in ("down", "up", "enter", "escape"):
        b.press(key)
    b.type("x"); b.decide("theirs")
    if b.save() is not None or b.delete() is not None:
        return "there is nothing to save or delete"
    why = expect(b, "empty", rows=[], selected=None, focus="list", field=None, other=None, tab=["list", "refresh"], said=[])
    b.loaded(b.refresh()["number"], jobs("a", "b"))
    return why or expect(b, "jobs arrive", selected=1, focus="list", field="a", said=[])

@case("a save from start to end")
def _():
    b = Board(jobs("a", "b"))
    write(b, "a2")
    r = b.save()
    if {k: r.get(k) for k in ("id", "text", "version")} != {"id": 1, "text": "a2", "version": 1}:
        return f"the request is {r}"
    why = expect(b, "saving", rows=[(1, "a2", "saving"), (2, "b", "")], tab=["list", "field"])
    if b.save() is not None or b.delete() is not None or b.refresh() is not None:
        return "a second request was started during the save"
    b.stored(r["number"], 7)
    why = why or expect(b, "stored", rows=[(1, "a2", ""), (2, "b", "")], focus="field", tab=["list", "field", "delete", "refresh"], said=["Saved: a2"])
    b.type("a3")
    r = b.save()
    return why or (None if r["version"] == 7 else f"the next save must send version 7, got {r}")

@case("typing goes on during a save, also back to the old text")
def _():
    for later in ("a3", "a"):
        for end in ("stored", "failed"):
            b = Board(jobs("a"))
            write(b, "a2")
            r = b.save()
            b.type(later)
            why = expect(b, f"typed {later!r} during the save", rows=[(1, later, "saving")])
            if end == "stored":
                b.stored(r["number"], 2)
                why = why or expect(b, f"typed {later!r} during a save that worked", rows=[(1, later, "unsaved")], tab=["list", "field", "save", "delete", "refresh"], said=["Saved: a2"])
            else:
                b.failed(r["number"], "x")
                why = why or expect(b, f"typed {later!r} during a save that failed", rows=[(1, later, "failed" if later != "a" else "")], said=["Not saved: x"])
            if why:
                return why

@case("two jobs are saved at the same time")
def _():
    b = Board(jobs("a", "b"))
    write(b, "a2"); one = b.save()
    b.press("escape"); b.press("down")
    write(b, "b2"); two = b.save()
    b.failed(two["number"], "x")
    why = expect(b, "the second one failed first", rows=[(1, "a2", "saving"), (2, "b2", "failed")])
    if b.refresh() is not None:
        return "the first save is still running, so no refresh can start"
    b.stored(one["number"], 2)
    return why or expect(b, "then the first one worked", rows=[(1, "a2", ""), (2, "b2", "failed")], selected=2)

@case("the mark failed ends at the right moment")
def _():
    b = Board(jobs("a"))
    write(b, "a2"); b.failed(b.save()["number"], "x")
    b.type("a3")
    why = expect(b, "typed after a failure", rows=[(1, "a3", "unsaved")])
    b.failed(b.save()["number"], "x")
    b.loaded(b.refresh()["number"], [job(1, "a3", 2)])
    why = why or expect(b, "the server has the same words", rows=[(1, "a3", "")])
    b.failed(b.delete()["number"], "y")
    why = why or expect(b, "a delete failed", rows=[(1, "a3", "failed")], tab=["list", "field", "delete", "refresh"], said=["Not saved: x", "Not saved: x", "Not deleted: y"])
    b.delete()
    return why or expect(b, "deleting again", rows=[(1, "a3", "deleting")])

@case("deleting waits for the answer and keeps the place")
def _():
    for at, now, words in ((1, 2, "b"), (2, 3, "c"), (3, 2, "b")):
        b = Board(jobs("a", "b", "c"))
        for _i in range(at - 1):
            b.press("down")
        b.press("enter")
        r = b.delete()
        gone = "abc"[at - 1]
        why = expect(b, "deleting", selected=at, focus="list", tab=["list", "field"])
        b.press("enter"); b.type("zzz")
        why = why or expect(b, "typed into a job that is being deleted", field=gone)
        b.deleted(r["number"])
        why = why or expect(b, f"job {at} deleted", selected=now, focus="list", said=[f"Gone: {gone}. Now on: {words}"])
        if why:
            return why
    b = Board(jobs("a", "b"))
    r = b.delete()
    b.press("down"); b.press("enter")
    b.deleted(r["number"])
    why = expect(b, "deleted after the person has moved on", selected=2, focus="field", rows=[(2, "b", "")], said=["Gone: a"])
    b.deleted(b.delete()["number"])
    return why or expect(b, "the last job", selected=None, focus="list", said=["Gone: a", "Gone: b. The list is empty"])

@case("a refresh follows the server where there is no draft")
def _():
    b = Board(jobs("a", "b", "c", "d"))
    b.press("down"); b.press("enter")
    b.loaded(b.refresh()["number"], [job(4, "d2", 2), job(5, "e"), job(1, "a")])
    why = expect(b, "the selected job and its neighbour are gone", rows=[(4, "d2", ""), (5, "e", ""), (1, "a", "")], selected=4, focus="list", said=["Gone: b. Now on: d2"])
    b.loaded(b.refresh()["number"], [job(5, "e")])
    why = why or expect(b, "the selected job is gone again", selected=5)
    b.loaded(b.refresh()["number"], [])
    return why or expect(b, "all are gone", selected=None, said=["Gone: b. Now on: d2", "Gone: d2. Now on: e", "Gone: e. The list is empty"])

@case("if nothing comes after the lost place, the one before is taken")
def _():
    b = Board(jobs("a", "b", "c", "d"))
    for _i in range(3):
        b.press("down")
    b.loaded(b.refresh()["number"], [job(1, "a"), job(2, "b"), job(9, "new")])
    return expect(b, "the last two are gone", selected=2)

@case("a new version beside a draft waits for a decision")
def _():
    for which in ("mine", "theirs"):
        b = Board(jobs("a", "b"))
        write(b, "a, mine")
        b.loaded(b.refresh()["number"], [job(1, "a, theirs", 5), job(2, "b")])
        why = expect(b, "refresh with a new version", rows=[(1, "a, mine", "decide"), (2, "b", "")], other="a, theirs", focus="field",
                     tab=["list", "field", "mine", "theirs", "refresh"], said=["Changed by somebody else: a, theirs"])
        if b.save() is not None or b.delete() is not None:
            return "nothing can be sent before the decision"
        b.loaded(b.refresh()["number"], [job(1, "a, theirs", 5), job(2, "b")])
        why = why or expect(b, "refresh without news", rows=[(1, "a, mine", "decide"), (2, "b", "")], said=["Changed by somebody else: a, theirs"])
        b.decide(which)
        if which == "theirs":
            why = why or expect(b, "theirs", rows=[(1, "a, theirs", ""), (2, "b", "")], other=None)
        else:
            why = why or expect(b, "mine", rows=[(1, "a, mine", "unsaved"), (2, "b", "")], other=None)
            b.loaded(b.refresh()["number"], [job(1, "a, theirs", 5), job(2, "b")])
            why = why or expect(b, "a refresh with the known version after the decision", rows=[(1, "a, mine", "unsaved"), (2, "b", "")])
            r = b.save()
            if not r or r["version"] != 5:
                return f"after the decision the save must send version 5, got {r}"
        if why:
            return why

@case("a save that the server refuses")
def _():
    b = Board(jobs("a"))
    write(b, "mine")
    r = b.save()
    b.type("mine 2")
    b.conflict(r["number"], job(1, "theirs", 3))
    why = expect(b, "refused", rows=[(1, "mine 2", "decide")], other="theirs", said=["Changed by somebody else: theirs"])
    b.type("theirs")
    why = why or expect(b, "typed the words of the server", rows=[(1, "theirs", "")], other=None)
    b.type("mine 3")
    r = b.save()
    if not r or r["version"] != 3:
        return f"the save must send version 3, got {r}"
    b.conflict(r["number"], job(1, "mine 3", 4))
    return why or expect(b, "somebody else had the same words", rows=[(1, "mine 3", "")], other=None, said=["Changed by somebody else: theirs"])

@case("a job with a draft was deleted by somebody else")
def _():
    b = Board(jobs("a", "b", "c"))
    write(b, "a, mine")
    b.loaded(b.refresh()["number"], [job(3, "c"), job(2, "b")])
    why = expect(b, "gone in a refresh", rows=[(3, "c", ""), (2, "b", ""), (1, "a, mine", "decide")], selected=1, focus="field", other="", said=["Deleted by somebody else: a, mine"])
    b.loaded(b.refresh()["number"], [job(3, "c"), job(2, "b")])
    b.decide("mine")
    b.loaded(b.refresh()["number"], [job(3, "c"), job(2, "b")])
    why = why or expect(b, "mine, and two more refreshes", rows=[(3, "c", ""), (2, "b", ""), (1, "a, mine", "unsaved")], other=None, said=["Deleted by somebody else: a, mine"])
    r = b.save()
    if not r or r["version"] is not None:
        return f"the server has no version of this job, so the version must be None, got {r}"
    b.stored(r["number"], 1)
    why = why or expect(b, "saved anew", rows=[(3, "c", ""), (2, "b", ""), (1, "a, mine", "")])
    b = Board(jobs("a", "b", "c"))
    b.press("down"); write(b, "b, mine")
    b.conflict(b.save()["number"], None)
    why = why or expect(b, "gone at a save", rows=[(1, "a", ""), (2, "b, mine", "decide"), (3, "c", "")], other="")
    b.type("")
    why = why or expect(b, "an empty draft is a draft too", rows=[(1, "a", ""), (2, "", "decide"), (3, "c", "")])
    b.type("b, mine")
    b.decide("theirs")
    return why or expect(b, "theirs", rows=[(1, "a", ""), (3, "c", "")], selected=3, focus="list", said=["Deleted by somebody else: b, mine", "Gone: b, mine. Now on: c"])

@case("a delete that the server refuses")
def _():
    b = Board(jobs("a", "b"))
    b.conflict(b.delete()["number"], job(1, "a, important", 2))
    why = expect(b, "changed there, no draft", rows=[(1, "a, important", ""), (2, "b", "")], other=None, said=["Changed by somebody else: a, important"])
    r = b.delete()
    if r["version"] != 2:
        return f"the second delete must send version 2, got {r}"
    b.conflict(r["number"], None)
    why = why or expect(b, "already gone there", rows=[(2, "b", "")], selected=2)
    write(b, "b, mine")
    b.conflict(b.delete()["number"], job(2, "b2", 2))
    return why or expect(b, "changed there, with a draft", rows=[(2, "b, mine", "decide")], other="b2")

@case("outdated, repeated and unknown answers change nothing")
def _():
    b = Board(jobs("a"))
    old, new = b.refresh()["number"], b.refresh()["number"]
    b.loaded(old, []); b.failed(old, "x"); b.loaded(777, []); b.stored(777, 9); b.failed(777, "x"); b.deleted(new); b.stored(new, 4)
    why = expect(b, "outdated and unknown", rows=[(1, "a", "")], error=None, said=[])
    b.loaded(new, [job(1, "a2", 2)])
    b.loaded(new, []); b.failed(new, "x")
    why = why or expect(b, "the same answer twice", rows=[(1, "a2", "")], error=None, said=[])
    late = b.refresh()["number"]
    write(b, "a3")
    r = b.save()
    b.loaded(late, []); b.failed(late, "x")
    b.stored(r["number"], 3)
    b.loaded(late, [job(1, "a2", 2)]); b.stored(r["number"], 1); b.failed(r["number"], "x"); b.conflict(r["number"], None)
    return why or expect(b, "a refresh from before the save", rows=[(1, "a3", "")], error=None, said=["Saved: a3"])

@case("a failed refresh")
def _():
    b = Board(jobs("a"))
    write(b, "a2")
    b.failed(b.refresh()["number"], "no signal")
    why = expect(b, "failed", rows=[(1, "a2", "unsaved")], error="no signal", focus="field", said=["Not updated: no signal"])
    b.refresh()
    return why or expect(b, "started again", error=None)

@case("the view cannot be used to change the board")
def _():
    given = jobs("a", "b")
    b = Board(given)
    v = b.view()
    v["rows"].clear(); v["tab"].clear(); given[0]["text"] = "changed outside"
    return expect(b, "after changing the returned lists", rows=[(1, "a", ""), (2, "b", "")], tab=["list", "field", "delete", "refresh"])

@case("200 random days with a second warden")
def _():
    for seed in range(200):
        rng = random.Random(seed)
        server = {i: [f"s{i}", 1] for i in range(1, 5)}
        b, open_requests, story, clock = Board([job(i, t, v) for i, (t, v) in server.items()]), [], [], 1

        def on_server(i):
            return job(i, *server[i]) if i in server else None

        def serve(kind, r):
            """The server works on the request at once. The answer may come much later."""
            nonlocal clock
            clock += 1
            if rng.random() < 0.25:
                return "failed", "no signal"
            if kind == "refresh":
                return "loaded", [on_server(i) for i in server]
            if r["version"] != (server[r["id"]][1] if r["id"] in server else None) or (kind == "delete" and r["id"] not in server):
                return "conflict", on_server(r["id"])
            if kind == "delete":
                del server[r["id"]]
                return "deleted", None
            server[r["id"]] = [r["text"], clock]
            return "stored", clock

        for step in range(40):
            before = b.view()
            marks = {i: (words, mark) for i, words, mark in before["rows"]}
            what = rng.choice(["down", "up", "enter", "enter", "escape", "type", "type", "type", "save", "save", "delete", "refresh", "refresh", "other", "decide"] + ["answer"] * 5)
            free = set()                    # jobs whose draft may end now
            if what in ("down", "up", "enter", "escape"):
                b.press(what)
            elif what == "type":
                b.type(rng.choice([f"t{step}", "s1", "s2", ""]))
                free = {before["selected"]}
            elif what == "decide":
                which = rng.choice(["mine", "theirs"])
                b.decide(which)
                if which == "theirs" and "theirs" in before["tab"]:
                    free = {before["selected"]}
            elif what == "other":
                clock += 1
                i = rng.randint(1, 6)
                if i in server and rng.random() < 0.3:
                    del server[i]
                else:
                    server[i] = [f"o{step}", clock]
            elif what in ("save", "delete", "refresh"):
                r = getattr(b, what)()
                if (r is not None) != (what in before["tab"]):
                    return f"start value {seed}: Tab offers {before['tab']}, but {what}() returned {r}"
                if r is not None:
                    open_requests.append((r, what) + serve(what, r))
            elif open_requests:
                r, kind, method, value = open_requests.pop(rng.randrange(len(open_requests)))
                what = f"{method} for {kind}"
                getattr(b, method)(r["number"], *([] if method == "deleted" else [value]))
                if kind == "delete":
                    free = {r["id"]}
            story.append(what)
            v = b.view()
            now = {i: words for i, words, _m in v["rows"]}
            for i, (words, mark) in marks.items():
                if mark in ("unsaved", "failed", "decide", "saving") and i not in free and now.get(i) != words and not (mark == "failed" and words not in ("",) and not words.startswith("t")):
                    return f"start value {seed}: the draft {words!r} of job {i} became {now.get(i)!r} after {', '.join(story[-6:])}"
            if v["selected"] not in now and (now or v["selected"] is not None) or (v["focus"] == "field" and v["selected"] is None) or v["field"] != now.get(v["selected"]):
                return f"start value {seed}: selected is {v['selected']}, field {v['field']!r}, rows {v['rows']} after {', '.join(story[-6:])}"
        for r, kind, method, value in open_requests:
            getattr(b, method)(r["number"], *([] if method == "deleted" else [value]))
        r = b.refresh()
        if r is None:
            return f"start value {seed}: all answers have arrived, but refresh() returned None"
        b.loaded(r["number"], [on_server(i) for i in server])
        for i, words, mark in b.view()["rows"]:
            if mark == "" and (i not in server or server[i][0] != words):
                return f"start value {seed}: job {i} shows {words!r} without a mark, the server has {on_server(i)}"
        if set(server) - {i for i, _w, _m in b.view()["rows"]}:
            return f"start value {seed}: a job of the server is missing"

done()
''',
    solution={"board.py": BOARD_SOL},
    wrong=[
        ("After a save the draft is always dropped. Words that were typed while the save was running disappear in the moment in which the app says “Saved”.", {
            "board.py": BOARD_SOL.replace('''version, None
            self._tidy(job)''', '''version, None
            job["draft"] = None''')}),
        ("Typing the old text again during a save counts as no draft. The save then succeeds, and the person who wanted the old text back gets the new one.", {
            "board.py": BOARD_SOL.replace('''            job["draft"], job["failed"] = text, False
            self._tidy(job)''', '''            job["draft"], job["failed"] = (None if text == job["text"] and job["version"] is not None else text), False
            job["waiting"] = job["waiting"] and job["draft"] is not None''')}),
        ("When the selected job disappears, the selection jumps to the top of the list. With a long list and a screen reader the person has lost the place.", {
            "board.py": BOARD_SOL.replace("near = [i for i in old[at + 1:] + old[:at][::-1] if i in self._jobs]", "near = []")}),
        ("A refresh stays valid although a save was started after it. Its old answer then brings back the text from before the save.", {
            "board.py": BOARD_SOL.replace('''        self._open = {n: request for n, request in self._open.items() if request[0] != "refresh"}     # an older refresh is outdated
''', '''        if what == "refresh":
            self._open = {}
''')}),
    ],
    questions=[
        ("w1", "Why does `view()` leave a button out of `tab` when it would do nothing?", "Somebody who uses Tab would stop at a button that does nothing",
         "With a mouse one ignores a grey button. With Tab and a screen reader each stop costs time and raises the question what is wrong.",
         ["The list gets shorter for the computer", "Somebody who uses Tab would stop at a button that does nothing", "Python sorts it faster"]),
    ],
    hints=[
        "Keep the text of the server, its version and the draft in three separate places for each job. Many rules then follow by themselves.",
        "Keep the open requests in a dictionary from number to *what, job, sent text*. Take an entry out when its answer arrives. Outdated and repeated answers then find nothing.",
        "One small function can decide when a draft ends: the job has a version, no request is running, and the words are equal. Call it after typing, after answers and after news.",
        "Refresh and conflict bring the same thing: news about one job. Write one function for it, with `None` for a deleted job.",
        "For the lost place, remember the old order before you change the list. Look at the ones after it, then at the ones before it from near to far.",
        "Let `view()` and the methods use the same small questions, such as *can this job be saved?* Then the Tab order can never contradict the behaviour.",
    ],
    notes="""
    This is a complete screen without a pixel. All difficult parts of an editor for poor networks are here: several drafts, answers in the wrong order, a second person, a place that disappears, and messages for people who listen.

    A good solution has few concepts: server text, version, draft, one running request for each job, and one flag for a waiting decision. Marks, Tab order and words are calculated from them and never stored. If a solution stores the mark, look for the moment in which it becomes wrong.

    The finest case is typing the old text back during a save. The draft equals what the server had, but not what it will have in a second. The rule *a draft with the words of the server is no draft* must wait until the answer has arrived.

    Say clearly what is not proved. The model says what should be shown and spoken. Whether the real window does it, whether a long German text fits, and whether the messages are pleasant to hear must be tried in the running app, with a keyboard, with VoiceOver, and best of all with somebody who uses it every day.
    """,
    dims=["requirements", "correctness", "design", "reliability"], prereqs=("E11-L02", "E11-L03"),
    failure_injection="Failed, repeated and outdated answers, a second person who changes and deletes jobs, and 200 random days.",
    change_request="The wardens want an Undo for deleted jobs. Compare two designs: the row disappears at once and the delete is sent five seconds later, or it is sent at once and undone with a new save. What happens in each if the signal is lost?",
    recovery="Drop conflicts at first and treat every new version as in rule d. When everything else works, add the waiting decision.",
)
