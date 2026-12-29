"""E07 lab X06: a line protocol over a real socket pair, with one command that must not be repeated blindly."""
from authoring import lab
from strands.e05_harness import HARNESS

DEVICE = r'''
"""The dosing pump of a public aquarium, behind a real pair of sockets.

You send one line per request:       <id> <command>\n
The pump answers with one line:      <id> <result>\n

    LEVEL        result "OK 12.5"   litres left in the tank, changes nothing
    DOSE 0.4     result "OK"        adds 0.4 litres to the water, or "ERR text" and adds nothing
    STATUS 17    result "DONE" if the pump carried out the DOSE with id 17, else "NEVER"

  * Lines that begin with "*" are notices. The pump may send one at any time.
  * The pump handles lines in the order in which they were sent. When it is busy it may
    drop a line completely. A dropped line is never carried out later.
  * An answer can be late, can arrive in pieces, or can be lost although the pump did the
    work. Ids belong to the pump's memory, so never use one twice.

`plan` has one word per line the pump receives. After the last word everything is "ok".
    ok, drop, lost (work done, no answer), late:S (answer after S seconds), pieces,
    notice (a notice comes first), error (ERR, nothing done), hangup (work done, then closed)
"""
import socket


class Clock:
    def __init__(self):
        self.now = 0.0


class Pump:
    def __init__(self, plan=(), level=20.0):
        self.clock = Clock()
        self.sock, self._far = socket.socketpair()      # `sock` is your end
        self.sock.setblocking(False)
        self._far.setblocking(False)
        self.plan = list(plan)
        self.level = level
        self.doses = {}             # id -> litres, everything really added to the water
        self.received = []          # (time, line)
        self._input = b""
        self._due = []              # (time, pieces of an answer, or None for closing)
        self._speaking = None       # an answer that has begun but is not complete
        self._closed = False

    def wait(self, seconds):
        """Let time pass, but return early as soon as something arrives on `sock`."""
        self._work()
        end = self.clock.now + max(0.0, seconds)
        # An answer that has begun is finished before another one starts.
        item = self._speaking or (self._due.pop(0) if self._due and self._due[0][0] <= end else None)
        if item is None or item[0] > end:
            self.clock.now = end
            return
        at, pieces = item
        self.clock.now = max(self.clock.now, at)
        if pieces is None:
            self._far.close()
            self._closed = True
            self._due.clear()
            return
        self._far.sendall(pieces[0])
        self._speaking = (self.clock.now + 0.1, pieces[1:]) if pieces[1:] else None

    def _work(self):
        """Read every complete line that was sent, and act on it."""
        while not self._closed:
            try:
                data = self._far.recv(4096)
            except BlockingIOError:
                break
            if not data:
                break
            self._input += data
        while b"\n" in self._input:
            line, self._input = self._input.split(b"\n", 1)
            self.received.append((self.clock.now, line.decode()))
            self._handle(line.decode(), self.plan.pop(0) if self.plan else "ok")

    def _handle(self, line, event):
        if event == "drop":
            return
        number, command, *rest = line.split()
        if command == "LEVEL":
            result = f"OK {self.level:g}"
        elif command == "STATUS":
            result = "DONE" if rest[0] in self.doses else "NEVER"
        elif event == "error":
            result = "ERR valve blocked"
        else:
            self.doses[number] = float(rest[0])
            self.level -= float(rest[0])
            result = "OK"
        answer = f"{number} {result}\n".encode()
        at = self.clock.now + (float(event[5:]) if event.startswith("late:") else 0.1)
        if event == "notice":
            self._due.append((at, ["* level low, about ½ full\n".encode()]))
        if event == "pieces":
            self._due.append((at, [answer[i:i + 1] for i in range(len(answer))]))
        elif event == "hangup":
            self._due.append((at, None))
        elif event != "lost":
            self._due.append((at, [answer]))
        self._due.sort(key=lambda item: item[0])
'''

CLIENT_DOC = r'''
"""The aquarium's side of the pump connection.

  level(budget)     The litres left, as a float. Repeats the question after REPEAT seconds of
                    silence. Raises TimeoutError when `budget` seconds are over, and
                    ConnectionError when the pump has closed the connection.

  dose(ml, budget)  Adds `ml` litres at most once and returns what is known afterwards:
                      "done"      the pump carried it out
                      "refused"   the pump answered ERR
                      "not done"  the pump never got it, and there was no time to try again
                      "unknown"   it may or may not have happened
                    After REPEAT seconds of silence it asks STATUS for that dose, and again
                    every REPEAT seconds. After NEVER it may send the dose once more, with a
                    new id. It raises Unresolved, and sends nothing, while an earlier dose
                    is still unknown.

  resolve(budget)   Finds out what became of the unknown dose: "done", "not done" or still
                    "unknown". Returns None if no dose is open. It never adds anything.

  notices           A list of all notices so far, without the "* " at the start.

An answer counts only for the request with its id. A late answer to an older question is
ignored, except that a late OK or ERR for the open dose settles that dose. If the
connection is closed, dose and resolve return "unknown" when a dose is open.
"""
'''

CLIENT_V1 = CLIENT_DOC + r'''
REPEAT = 2.0


class Unresolved(Exception):
    pass


class PumpClient:
    def __init__(self, pump):
        self.pump = pump            # pump.sock, pump.wait(seconds), pump.clock.now
        self.next_id = 1
        self.notices = []

    def ask(self, command, budget):
        """Send a command and return the next line that arrives."""
        end = self.pump.clock.now + budget
        while self.pump.clock.now < end:
            self.pump.sock.sendall(f"{self.next_id} {command}\n".encode())
            self.next_id += 1
            self.pump.wait(REPEAT)
            try:
                return self.pump.sock.recv(100).decode().split(" ", 1)[1].strip()
            except BlockingIOError:
                continue
        raise TimeoutError(command)

    def level(self, budget):
        return float(self.ask("LEVEL", budget).split()[1])

    def dose(self, ml, budget):
        return "done" if self.ask(f"DOSE {ml}", budget) == "OK" else "refused"

    def resolve(self, budget):
        return None
'''

CLIENT_SOL = CLIENT_DOC + r'''
REPEAT = 2.0


class Unresolved(Exception):
    pass


class PumpClient:
    def __init__(self, pump):
        self.pump = pump
        self.next_id = 1
        self.notices = []
        self.rest = b""             # bytes of a line that is not complete yet
        self.answers = {}           # id -> result, only for ids we still wait for
        self.open_dose = None       # the id of a dose with an unknown outcome

    # One layer turns bytes into lines and lines into answers.

    def _send(self, command):
        number, self.next_id = str(self.next_id), self.next_id + 1
        self.pump.sock.sendall(f"{number} {command}\n".encode())
        return number

    def _receive(self):
        """Take everything that has arrived. Return False if nothing was there."""
        try:
            data = self.pump.sock.recv(4096)
        except BlockingIOError:
            return False
        if not data:
            raise ConnectionError("the pump closed the connection")
        *lines, self.rest = (self.rest + data).split(b"\n")
        for line in lines:
            text = line.decode()
            if text.startswith("*"):
                self.notices.append(text[1:].strip())
            else:
                number, result = text.split(" ", 1)
                self.answers[number] = result
        return True

    def _await(self, ids, until):
        """Wait for an answer to one of `ids`. Return (id, result) or None at `until`."""
        while True:
            for number in ids:
                if number in self.answers:
                    return number, self.answers.pop(number)
            if not self._receive():
                left = until - self.pump.clock.now
                if left <= 0:
                    return None
                self.pump.wait(left)

    # The next layer knows which commands may be repeated.

    def level(self, budget):
        end = self.pump.clock.now + budget
        while self.pump.clock.now < end:
            number = self._send("LEVEL")
            answer = self._await([number], min(end, self.pump.clock.now + REPEAT))
            if answer:
                return float(answer[1].split()[1])
        raise TimeoutError("no level from the pump")

    def dose(self, ml, budget):
        if self.open_dose is not None:
            raise Unresolved(f"dose {self.open_dose} is still unknown")
        end = self.pump.clock.now + budget
        outcome = "not done"
        while outcome == "not done" and self.pump.clock.now < end:
            self.open_dose = self._send(f"DOSE {ml}")
            outcome = self._settle(end, ask_first=False)
        return outcome

    def resolve(self, budget):
        if self.open_dose is None:
            return None
        return self._settle(self.pump.clock.now + budget, ask_first=True)

    def _settle(self, end, ask_first):
        """Find out what became of the open dose. Only questions are sent from here."""
        waiting_for = [self.open_dose]
        try:
            while self.pump.clock.now < end:
                if ask_first:
                    waiting_for.append(self._send(f"STATUS {self.open_dose}"))
                ask_first = True
                answer = self._await(waiting_for, min(end, self.pump.clock.now + REPEAT))
                if answer:
                    self.open_dose = None
                    return {"OK": "done", "DONE": "done", "NEVER": "not done"}.get(answer[1], "refused")
        except ConnectionError:
            pass
        return "unknown"
'''

lab(
    id="E07-X06", slot="transfer", title="Did the pump add it or not?", family="e07-correlated-line-protocol", skill="timeouts-and-retries", minutes=120,
    objective="Write a client for a line protocol over real sockets that matches late and broken-up answers to the right question and never repeats an effect it cannot rule out.",
    ticket="""
    A public aquarium controls a dosing pump from a computer in the office. A dose that is given twice can kill the fish, and a dose that is forgotten makes them ill. In May the connection was bad for one morning. The old client sent `DOSE` again after two seconds of silence, and the tank got three doses. Another time it read the late answer to a level question as the answer to a dose, and reported a dose that never happened.

    The protocol is described at the top of `device.py`, and the behaviour that the keepers want is at the top of `pump_client.py`. Rewrite the client. It talks through a real socket that does not block: `recv` raises `BlockingIOError` when nothing has arrived. `pump.wait(seconds)` lets time pass and returns early when something arrives. There is no other clock. If the outcome of a dose is not known, the client must say so and must not guess.
    """,
    files={"device.py": DEVICE, "pump_client.py": CLIENT_V1, "demo.py": r'''
"""A bad morning: the first dose is carried out, but the answer is lost."""
from device import Pump
from pump_client import PumpClient

pump = Pump(["lost", "late:3", "ok"])
client = PumpClient(pump)
print("dose:", client.dose(0.5, budget=10))
print("level:", client.level(budget=10))
print("really added:", pump.doses)
print("sent:", pump.received)
'''},
    editable=["pump_client.py"],
    visible=HARNESS + r'''
device, pc = use("device"), use("pump_client")

def world(*plan):
    p = device.Pump(plan)
    return p, pc.PumpClient(p)

@case("a calm morning")
def _():
    p, c = world()
    got = [c.level(5), c.dose(0.5, 5), c.level(5)]
    if got != [20.0, "done", 19.5] or list(p.doses.values()) != [0.5]:
        return f"got {got}, the pump added {p.doses}"

@case("a lost answer does not lead to a second dose")
def _():
    p, c = world("lost")
    got = c.dose(0.5, 10)
    if got != "done" or list(p.doses.values()) != [0.5]:
        return f"got {got!r}, the pump added {p.doses}"

@case("an answer that comes in single bytes")
def _():
    p, c = world("pieces")
    if c.level(5) != 20.0:
        return "the level is wrong"

@case("a dose the pump never received is sent again")
def _():
    p, c = world("drop")
    got = c.dose(0.5, 10)
    if got != "done" or list(p.doses.values()) != [0.5]:
        return f"got {got!r}, the pump added {p.doses}"

done()
''',
    heldout=HARNESS + r'''
import random
device, pc = use("device"), use("pump_client")

def world(*plan):
    p = device.Pump(plan)
    return p, pc.PumpClient(p)

def sent(p):
    return [line.split()[1] for t, line in p.received]

@case("a late answer to a level question is not taken for a dose")
def _():
    p, c = world("late:3", "ok", "drop", "drop", "drop", "drop", "drop")
    first = c.level(6)
    got = c.dose(0.5, 6)
    if first != 20.0 or got != "unknown" or p.doses:
        return f"level {first}, dose {got!r}, the pump added {p.doses}"

@case("half an answer is kept until the rest arrives")
def _():
    for cut in range(1, 9):
        p, c = world("pieces", "ok", "ok")
        try:
            c.level(cut / 10)
        except TimeoutError:
            pass
        got = [c.level(5), c.dose(1, 5)]
        if got != [20.0, "done"]:
            return f"the first question ended after {cut / 10} seconds, then the client returned {got}"

@case("notices are collected and never taken for an answer")
def _():
    p, c = world("notice", "notice")
    got = c.level(5), c.dose(0.5, 5)
    if got != (20.0, "done") or c.notices != ["level low, about ½ full"] * 2:
        return f"got {got}, notices {c.notices}"

@case("a refused dose is reported and not repeated")
def _():
    p, c = world("error")
    got = c.dose(0.5, 10)
    if got != "refused" or sent(p) != ["DOSE"]:
        return f"got {got!r}, sent {sent(p)}"
    if c.dose(0.5, 5) != "done":
        return "the next dose must be possible"

@case("silence to the end is reported as unknown, within the budget")
def _():
    p, c = world("lost", *["drop"] * 20)
    got = c.dose(0.5, 7)
    if got != "unknown":
        return f"got {got!r}"
    if p.clock.now > 7.0001 or sent(p).count("DOSE") != 1:
        return f"it took {p.clock.now:.1f} seconds and sent {sent(p)}"
    if sent(p).count("STATUS") != 3:
        return f"the status was asked {sent(p).count('STATUS')} times in 7 seconds, expected 3"

@case("no new dose while one is unknown, and resolve settles it")
def _():
    for event, expected, total in (("lost", "done", 1), ("drop", "not done", 0)):
        p, c = world(event, "drop", "drop", "drop")
        if c.dose(0.5, 6) != "unknown":
            return f"{event}: six silent seconds must give unknown"
        n = len(p.received)
        try:
            c.dose(0.5, 6)
            return f"{event}: a new dose was accepted while the first is unknown"
        except pc.Unresolved:
            pass
        p.wait(0)
        if any(line.split()[1] == "DOSE" for t, line in p.received[n:]):
            return f"{event}: a dose was sent although the first is unknown"
        got = c.resolve(6)
        if got != expected or len(p.doses) != total:
            return f"{event}: resolve returned {got!r}, the pump added {p.doses}"
        if c.resolve(6) is not None or c.dose(1, 6) != "done":
            return f"{event}: after resolve the client must be free again"

@case("a very late OK settles the open dose")
def _():
    p, c = world("late:9", *["drop"] * 9)
    first = c.dose(0.5, 4)
    second = c.resolve(8)
    if (first, second) != ("unknown", "done") or len(p.doses) != 1:
        return f"got {first!r} and then {second!r}, the pump added {p.doses}"

@case("the connection closes after the work was done")
def _():
    p, c = world("hangup")
    got = c.dose(0.5, 10)
    if got != "unknown" or p.clock.now > 1:
        return f"got {got!r} after {p.clock.now:.1f} seconds"
    p, c = world("hangup")
    try:
        got = c.level(10)
    except ConnectionError:
        return None
    return f"level returned {got} on a closed connection"

@case("after NEVER without time for another attempt the dose is not done")
def _():
    p, c = world("drop", "late:1")
    got = c.dose(0.5, 3)
    if got != "not done" or p.doses or c.dose(0.5, 5) != "done":
        return f"got {got!r}, the pump added {p.doses}"

@case("level gives up in time and uses a new id for each question")
def _():
    p, c = world(*["drop"] * 9)
    try:
        c.level(5)
        return "a level without any answer"
    except TimeoutError:
        pass
    ids = [line.split()[0] for t, line in p.received]
    if len(ids) != 3 or len(set(ids)) != 3 or p.clock.now > 5.0001:
        return f"questions {p.received}, finished at {p.clock.now}"

@case("400 random mornings: the report always fits the water")
def _():
    for day in range(400):
        rng = random.Random(7600 + day)
        words = ["ok", "ok", "drop", "lost", "late:1", "late:2.5", "late:6", "pieces", "notice", "error"]
        p = device.Pump([rng.choice(words) for _i in range(30)])
        c = pc.PumpClient(p)
        sure, open_ml = 0, None
        for step in range(6):
            begin, budget = p.clock.now, rng.choice([1, 3, 6, 9])
            what = rng.choice(["level", "dose", "dose", "resolve"])
            if what == "level":
                try:
                    c.level(budget)
                except TimeoutError:
                    pass
            elif what == "dose" and open_ml is None:
                got = c.dose(1, budget)
                sure += got == "done"
                open_ml = 1 if got == "unknown" else None
            elif what == "resolve":
                got = c.resolve(budget)
                if (got is None) != (open_ml is None):
                    return f"day {day}: resolve returned {got!r}"
                sure += got == "done"
                open_ml = open_ml if got == "unknown" else None
            if p.clock.now - begin > budget + 1e-6:
                return f"day {day}: {what} took {p.clock.now - begin:.1f} of {budget} seconds"
            real = len(p.doses)
            if real != sure and not (open_ml and real == sure + 1):
                return f"day {day} after {what}: the pump added {real} doses, the client reported {sure}" + (" and one unknown" if open_ml else "")

done()
''',
    solution={"pump_client.py": CLIENT_SOL},
    wrong=[
        ("sends the dose again after silence", {"pump_client.py": CLIENT_SOL.replace('waiting_for.append(self._send(f"STATUS {self.open_dose}"))', 'return "not done"')}),
        ("throws away half a line when a new question begins", {"pump_client.py": CLIENT_SOL.replace("        number, self.next_id = str(self.next_id), self.next_id + 1\n", "        number, self.next_id = str(self.next_id), self.next_id + 1\n        self.rest = b\"\"\n")}),
        ("treats a closed connection as a dose that did not happen", {"pump_client.py": CLIENT_SOL.replace('        except ConnectionError:\n            pass\n', '        except ConnectionError:\n            self.open_dose = None\n            return "not done"\n')}),
        ("forgets an unknown dose and allows the next one", {"pump_client.py": CLIENT_SOL.replace("        if self.open_dose is not None:\n            raise Unresolved(f\"dose {self.open_dose} is still unknown\")\n", "        self.open_dose = None\n")}),
    ],
    hints=[
        "Build two layers. The lower one turns bytes into lines and files each answer under its id. The upper one decides what to send and when.",
        "Keep the unfinished end of the input between calls. After `split(b\"\\n\")` the last element is always the unfinished part.",
        "Which of the three commands can be repeated without harm? For the other one, which command tells you what happened?",
        "The pump handles lines in order and never carries out a dropped line later. So what exactly does NEVER prove, and when is a new DOSE safe?",
        "Store the id of the dose as soon as it is sent. Clear it only when you have proof: OK, ERR, DONE or NEVER.",
        "While you wait for a STATUS answer, also accept a late answer to the dose itself. Both settle the same question.",
    ],
    notes="""
    Two ideas from earlier labs meet here: framing and ambiguous outcomes. The first makes sure that an answer is complete, the id makes sure that it belongs to the question, and only then is there anything to decide about the dose.

    NEVER is a proof only because of two sentences in the protocol: lines are handled in order, and dropped lines are never done later. Ask the learner what would change with two connections or a queue in between. Then NEVER would only mean *not yet*, and the client would need a different contract, for example an id chosen by the client that the pump remembers.

    The explicit `unknown` is part of the design, not a failure of the client. Check that the budget covers everything and that a closed connection ends the wait at once. Good alternatives keep a dictionary of open requests or write the reader as a generator.
    """,
    dims=["requirements", "correctness", "reliability", "design"], prereqs=("E07-L03", "E07-L01"),
    failure_injection="Dropped lines, lost, late and broken-up answers, notices between answers, and a connection that closes after the work was done.",
    recovery="After a restart of the office computer the open dose id must be read from a file. Until STATUS answers, a keeper checks the level by hand.",
    change_request="A second pump shares the same connection, and its answers are mixed with the first. Decide what an id must contain now, and which assumption about order still holds.",
)
