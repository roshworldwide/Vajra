"""E07 labs X01-X04: HTTP meaning, framing, retries, cache tests."""
from authoring import lab
from strands.e05_harness import HARNESS

lab(
    id="E07-X01", slot="reading", title="What the recipe server promises", family="e07-http-meaning-reading", skill="http-semantics", minutes=25,
    objective="Predict status codes and stored state for repeated and conditional requests, and explain which requests a client may repeat after silence.",
    ticket="""
    A cooking club shares recipes through a small server. Members report three things. A recipe sometimes appears twice after a bad connection. A correction by one member disappeared when another member saved. And the phone app downloads recipes again although nothing changed.

    The server and the client's retry rule are both short. Before anybody changes them, the club wants to know which of the three reports the protocol can already prevent and which behaviour comes from how the client uses it. Read both files, answer the questions on paper, then use `try_it.py` to check yourself.
    """,
    files={
        "server.py": r'''
"""A recipe server without a network: handle() receives a request and returns a response."""
import json
import zlib


class Server:
    def __init__(self):
        self.recipes = {7: "Pancakes: flour, milk, egg", 8: "Tea: water, leaves"}
        self.next_id = 9

    @staticmethod
    def etag(text):
        """A short mark that changes when the content changes."""
        return f'"{zlib.crc32(text.encode()):08x}"'

    def handle(self, method, path, headers=None, body=""):
        """Return (status, headers, body)."""
        headers = headers or {}
        parts = path.strip("/").split("/")
        if parts[0] != "recipes":
            return 404, {}, ""
        if method == "POST" and len(parts) == 1:
            try:
                text = json.loads(body)["text"]
            except (ValueError, KeyError, TypeError):
                return 400, {}, "the body needs a text"
            number, self.next_id = self.next_id, self.next_id + 1
            self.recipes[number] = text
            return 201, {"Location": f"/recipes/{number}"}, ""

        number = int(parts[1]) if len(parts) == 2 and parts[1].isdigit() else None
        if number not in self.recipes:
            return 404, {}, ""
        current = self.recipes[number]
        if method == "GET":
            if headers.get("If-None-Match") == self.etag(current):
                return 304, {"ETag": self.etag(current)}, ""
            return 200, {"ETag": self.etag(current)}, current
        if method == "PUT":
            if "If-Match" in headers and headers["If-Match"] != self.etag(current):
                return 412, {}, "somebody else changed this recipe"
            self.recipes[number] = body
            return 200, {"ETag": self.etag(body)}, ""
        if method == "DELETE":
            del self.recipes[number]
            return 204, {}, ""
        return 405, {}, ""
''',
        "retry_rule.py": r'''
"""What the phone app does after a request. status is None if no answer came."""

SAFE_TO_REPEAT = {"GET", "PUT", "DELETE"}


def next_action(method, status):
    if status is None:
        return "repeat" if method in SAFE_TO_REPEAT else "ask the user"
    if status in (502, 503, 504):
        return "wait, then repeat" if method in SAFE_TO_REPEAT else "ask the user"
    if 400 <= status < 500:
        return "stop"
    return "done"
''',
        "try_it.py": r'''
"""A place to test a prediction."""
from server import Server

server = Server()
print(server.handle("GET", "/recipes/8"))
print(server.handle("PUT", "/recipes/8", body="Tea: water, leaves, lemon"))
print(server.handle("GET", "/recipes/8"))
print(server.handle("GET", "/recipes/99"))
''',
    },
    editable=[], visible=None, heldout=None, solution={}, wrong=[],
    questions=[
        ("q1", "A fresh server has 2 recipes. The same valid `POST /recipes` arrives twice, because the first answer was lost. How many recipes are stored now?", "4",
         "POST creates something new each time. The server cannot see that the second request is a repetition. This is the recipe that appears twice.", ["2", "3", "4"]),
        ("q2", "The same `PUT /recipes/8` with the same body arrives twice. What is stored afterwards?", "The new text once, as after a single PUT",
         "PUT says *make it like this*. Doing it twice gives the same state. Such a method is called idempotent.", ["Two copies of the new text", "The new text once, as after a single PUT", "The old text"]),
        ("q3", "The app has recipe 7 and its ETag. Nothing changed. It sends GET with `If-None-Match` and that ETag. What comes back?", "304 with an empty body",
         "304 means: your copy is still good. The app must show its stored copy. The third report comes from an app that never sends this header.", ["200 with the recipe", "304 with an empty body", "412", "204"]),
        ("q4", "Ana and Ben both loaded recipe 7. Ana saves with `If-Match`. Then Ben saves with `If-Match` and the ETag from before. What happens to Ben's request?", "412, and Ana's text stays",
         "Ben's ETag no longer fits. The server refuses and Ben can load the new version first. Without `If-Match` the server would accept, and Ana's correction would be lost.",
         ["200, and Ana's text is replaced", "412, and Ana's text stays", "304, and both texts are merged"]),
        ("q5", "`DELETE /recipes/7` arrives twice. Which two status codes are sent?", "204, then 404",
         "The answers differ but the state after one or two requests is the same: recipe 7 is gone. Idempotent describes the state, not the answer.", ["204, then 204", "204, then 404", "204, then 405"]),
        ("q6", "According to `retry_rule.py`, what does the app do when a POST gets no answer at all?", "ask the user",
         "The recipe may or may not have been stored. Repeating could store it twice, and giving up could lose it. A key that names the request would let the server recognise a repetition.", ["repeat", "wait, then repeat", "stop", "ask the user"]),
    ],
    hints=[
        "For each request, write down two separate things: the status that is sent, and what is stored afterwards.",
        "Ask for each method: if I do it twice, is the stored state different from doing it once?",
        "Follow the two headers in `server.py`. One is a question: has it changed? The other is a condition: only if it has not changed.",
        "No answer is not the same as *it did not happen*. The request may have arrived and only the answer was lost.",
    ],
    notes="""
    The key distinction is between the answer and the effect. Q1, Q2 and Q5 ask about it in three forms. Learners often call DELETE "not idempotent" because the second answer is 404. The definition is about the effect on the server.

    Q4 connects to the lost update from the concurrency strand: If-Match is a version check before a write. Q6 prepares for idempotency keys. Ask the learner to assign each of the three reports: doubled recipes come from repeating POST, lost corrections from saving without If-Match, and repeated downloads from asking without If-None-Match. The server already supports the last two.
    """,
    dims=["correctness", "communication"], prereqs=("E07-L02",),
)

READER_DOC = r'''
"""Reading whole messages from the return machine in the library.

Every message starts with exactly four digits: the number of BYTES in the text that
follows. The text is UTF-8. Two messages follow each other without anything between.

    0005hello0003bye   means   "hello", then "bye"

`receive(n)` waits for data and returns at least 1 and at most n bytes. It may return
fewer than you asked for, at any point. It returns b"" when the other side has closed.
"""
'''

lab(
    id="E07-X02", slot="implement", title="The scanner that sends half a title", family="e07-exact-reads", skill="byte-stream-framing", minutes=28,
    objective="Read exactly the bytes of one message from a stream that delivers them in pieces of any size.",
    ticket="""
    A library has a machine for returned books. It sends each title to the desk computer. On the developer's own computer it always worked. In the library, titles sometimes arrive as "The Name of the R", and the next message then starts with "ose0012". After that every title is wrong until somebody restarts the program.

    The network delivers bytes, not messages. One message may arrive in several pieces, and two messages may arrive together. Write two functions in `reader.py`: `read_exact` collects a fixed number of bytes, and `read_message` uses it twice, once for the length and once for the text. When the machine closes the connection between two messages, that is a normal end. When it closes in the middle, the desk must get an error and not a shortened title.
    """,
    files={
        "reader.py": READER_DOC + r'''

def read_exact(receive, count):
    """Return exactly `count` bytes. Raise ConnectionError if the connection ends first."""
    return receive(count)


def read_message(receive):
    """Return the next text, or None if the connection ended before a new message."""
    size = int(receive(4))
    return read_exact(receive, size).decode()
''',
        "pieces.py": r'''
"""A stand-in for the network. It hands out the bytes in pieces that you choose."""


class Pieces:
    def __init__(self, data, sizes):
        """`sizes` is used round and round: [3, 1] gives pieces of 3, 1, 3, 1 … bytes."""
        self.data = data
        self.sizes = sizes
        self.calls = 0

    def receive(self, limit):
        if limit <= 0:
            raise ValueError("ask for at least 1 byte")
        size = min(limit, self.sizes[self.calls % len(self.sizes)])
        self.calls += 1
        piece, self.data = self.data[:size], self.data[size:]
        return piece


def pack(*texts):
    """Build the bytes the machine would send for these texts."""
    out = b""
    for text in texts:
        body = text.encode()
        out += f"{len(body):04}".encode() + body
    return out
''',
        "demo.py": r'''
"""The same two titles, delivered in big and in small pieces."""
from pieces import Pieces, pack
from reader import read_message

for sizes in ([100], [5], [1]):
    wire = Pieces(pack("The Name of the Rose", "Emma"), sizes)
    try:
        print(sizes, repr(read_message(wire.receive)), repr(read_message(wire.receive)))
    except Exception as error:
        print(sizes, "failed:", type(error).__name__, error)
''',
    },
    editable=["reader.py"],
    visible=HARNESS + r'''
pieces, reader = use("pieces"), use("reader")

@case("one message in one piece")
def _():
    got = reader.read_message(pieces.Pieces(pieces.pack("Emma"), [100]).receive)
    if got != "Emma":
        return f"got {got!r}"

@case("one message in pieces of 5 bytes")
def _():
    got = reader.read_message(pieces.Pieces(pieces.pack("The Name of the Rose"), [5]).receive)
    if got != "The Name of the Rose":
        return f"got {got!r}"

done()
''',
    heldout=HARNESS + r'''
import socket
pieces, reader = use("pieces"), use("reader")
Pieces, pack = pieces.Pieces, pieces.pack

@case("three messages, delivered in many different ways")
def _():
    texts = ["Emma", "", "The Name of the Rose"]
    for sizes in ([1], [2], [3], [7], [1, 9], [4, 1, 1], [1000]):
        wire = Pieces(pack(*texts), sizes)
        got = [reader.read_message(wire.receive) for _i in range(4)]
        if got != texts + [None]:
            return f"pieces of {sizes}: got {got}"

@case("the length counts bytes, and a letter may be cut in two")
def _():
    texts = ["Die Blechtrommel für Müller", "雪国", "naïve"]
    for sizes in ([1], [2], [5, 1]):
        wire = Pieces(pack(*texts), sizes)
        got = [reader.read_message(wire.receive) for _i in range(3)]
        if got != texts:
            return f"pieces of {sizes}: got {got}"

@case("a connection that ends inside the text is an error")
def _():
    for cut in range(5, 9):
        wire = Pieces(b"0005hello"[:cut], [100])
        try:
            got = reader.read_message(wire.receive)
        except ConnectionError:
            continue
        return f"only {cut} of 9 bytes arrived, but the desk got {got!r}"

@case("a connection that ends inside the length is an error")
def _():
    for cut in (1, 2, 3):
        try:
            got = reader.read_message(Pieces(b"0005"[:cut], [100]).receive)
        except ConnectionError:
            continue
        return f"{cut} of 4 digits arrived, but the result was {got!r}"

@case("a connection that ends right after the length is an error")
def _():
    try:
        got = reader.read_message(Pieces(b"0005", [100]).receive)
    except ConnectionError:
        return None
    return f"the text never came, but the result was {got!r}"

@case("read_exact does not take bytes of the next message")
def _():
    wire = Pieces(b"abcdef", [100])
    first = reader.read_exact(wire.receive, 2)
    second = reader.read_exact(wire.receive, 3)
    if (first, second, wire.data) != (b"ab", b"cde", b"f"):
        return f"got {first!r} and {second!r}, and {wire.data!r} is left"
    if reader.read_exact(wire.receive, 0) != b"":
        return "reading 0 bytes must give b''"

@case("a real pair of sockets")
def _():
    left, right = socket.socketpair()
    try:
        right.sendall(pack("Dune", "Été")[:6])
        right.sendall(pack("Dune", "Été")[6:])
        right.shutdown(socket.SHUT_WR)
        got = [reader.read_message(left.recv) for _i in range(3)]
    finally:
        left.close()
        right.close()
    if got != ["Dune", "Été", None]:
        return f"got {got}"

done()
''',
    solution={"reader.py": READER_DOC + r'''

def read_exact(receive, count):
    """Return exactly `count` bytes. Raise ConnectionError if the connection ends first."""
    data = b""
    while len(data) < count:
        piece = receive(count - len(data))
        if piece == b"":
            raise ConnectionError(f"the connection ended after {len(data)} of {count} bytes")
        data += piece
    return data


def read_message(receive):
    """Return the next text, or None if the connection ended before a new message."""
    first = receive(1)
    if first == b"":
        return None
    size = int(first + read_exact(receive, 3))
    return read_exact(receive, size).decode()
'''},
    wrong=[
        ("treats every end of the connection as a normal end", {"reader.py": r'''
def read_exact(receive, count):
    data = b""
    while len(data) < count:
        piece = receive(count - len(data))
        if not piece:
            break
        data += piece
    return data


def read_message(receive):
    head = read_exact(receive, 4)
    if len(head) < 4:
        return None
    return read_exact(receive, int(head)).decode()
'''}),
        ("decodes each piece on its own", {"reader.py": r'''
def read_exact(receive, count):
    data = b""
    while len(data) < count:
        piece = receive(count - len(data))
        if not piece:
            raise ConnectionError("ended early")
        data += piece
    return data


def read_message(receive):
    first = receive(1)
    if not first:
        return None
    size = int(first + read_exact(receive, 3))
    text = ""
    while size > 0:
        piece = receive(size)
        if not piece:
            raise ConnectionError("ended early")
        size -= len(piece)
        text += piece.decode()
    return text
'''}),
    ],
    questions=[("p1", "The starting code calls `receive(4)` for the length. The bytes come one at a time. What does `int(...)` see for `0005hello`?", "0",
                "`receive(4)` may return a single byte, `0`. The program then reads a message of length 0 and everything after it is out of step.", ["0", "5", "0005", "an error"])],
    hints=[
        "Run `demo.py`. With pieces of 100 bytes the code works. What changes with pieces of 5?",
        "`receive(n)` promises *at most* n bytes. How many bytes are still missing after the first piece?",
        "Keep a variable with what you have so far. Repeat while it is too short, and ask only for the missing number.",
        "An empty piece means that nothing will ever come again. In `read_exact` that is always an error.",
        "`read_message` must tell apart *ended before the first digit* and *ended later*. Read the first byte by itself.",
        "Turn bytes into text once, at the very end, when all bytes of the text are there.",
    ],
    notes="""
    The invariant in `read_exact`: `data` holds everything received so far, and exactly `count − len(data)` bytes are missing. Asking for more than the missing number would take bytes of the next message.

    The first wrong patch is common in real code. It turns a cut connection into a slightly shorter title, which nobody notices. Insist on the difference between *no more messages* and *a message was cut*. An equally good solution keeps a buffer in an object and takes complete messages out of it. That one may receive more than it needs, as long as it keeps the rest.
    """,
    dims=["correctness", "reliability"], prereqs=("E07-L01",),
    change_request="The machine will soon send a kind of message with more than 9999 bytes. Propose a change to the format that old desks can detect.",
)

CLOCK = r'''
"""Time that moves only when the program waits."""


class Clock:
    def __init__(self):
        self.now = 0.0

    def sleep(self, seconds):
        if seconds < 0:
            raise ValueError("cannot sleep a negative time")
        self.now += seconds
'''

CANTEEN = r'''
"""The canteen's order service, in this process. `plan` decides what goes wrong.

One word per request, in order. After the last word everything is "ok".
    ok             the request is handled in 0.1 seconds
    lost request   the service never sees it, the caller waits until its timeout
    lost reply     the service handles it, but the caller waits until its timeout
    busy           status 503 with the header Retry-After: 2, nothing is stored
"""


class TimedOut(Exception):
    pass


class Reply:
    def __init__(self, status, body="", headers=None):
        self.status = status
        self.body = body
        self.headers = headers or {}


class Canteen:
    MEALS = {"soup", "pasta", "curry"}

    def __init__(self, clock, plan=()):
        self.clock = clock
        self.plan = list(plan)
        self.orders = []          # (student, meal), in the order they were stored
        self.replies = {}         # Idempotency-Key -> (order, reply)
        self.requests = []        # (time, headers, timeout) of everything that was sent

    def post_order(self, student, meal, headers, timeout):
        """Send one request. Return a Reply or raise TimedOut after `timeout` seconds."""
        if timeout <= 0:
            raise ValueError("the timeout must be positive")
        self.requests.append((self.clock.now, dict(headers), timeout))
        event = self.plan.pop(0) if self.plan else "ok"
        if event == "busy":
            self.clock.sleep(min(0.1, timeout))
            return Reply(503, headers={"Retry-After": "2"})
        reply = self._store(student, meal, headers.get("Idempotency-Key")) if event != "lost request" else None
        if event == "ok" and timeout >= 0.1:
            self.clock.sleep(0.1)
            return reply
        self.clock.sleep(timeout)
        raise TimedOut(f"no answer within {timeout} seconds")

    def _store(self, student, meal, key):
        if meal not in self.MEALS:
            return Reply(400, f"no such meal: {meal}")
        if key is not None and key in self.replies:
            order, reply = self.replies[key]
            return reply if order == (student, meal) else Reply(422, "this key was used for another order")
        self.orders.append((student, meal))
        reply = Reply(201, str(len(self.orders)))
        if key is not None:
            self.replies[key] = ((student, meal), reply)
        return reply
'''

ORDER_DOC = r'''
"""Sends lunch orders to the canteen.

place_order(canteen, clock, student, meal, budget) returns the order number as text.

  1. One call creates at most one order, however often the request is repeated.
     Two calls are two orders, even for the same student and meal.
  2. All attempts and pauses together take at most `budget` seconds. One attempt waits
     at most 3 seconds. A pause that does not fit into the remaining time is not
     started. The call then gives up at once.
  3. After a timeout it pauses 0.5 seconds, then 1, 2, 4 ... and tries again.
     After a 503 it pauses for the number of seconds in Retry-After.
  4. Any other status from 400 to 499 raises Rejected at once. Repeating would not help.
  5. When the time is up it raises GaveUp. `unknown` is True if the order may exist, and
     False if the canteen certainly has no order from this call.
"""
from canteen import TimedOut
from keys import new_key


class Rejected(Exception):
    pass


class GaveUp(Exception):
    def __init__(self, unknown):
        super().__init__("the order may exist" if unknown else "no order was placed")
        self.unknown = unknown
'''

ORDER_V1 = ORDER_DOC + r'''

def place_order(canteen, clock, student, meal, budget):
    while clock.now < budget:
        try:
            reply = canteen.post_order(student, meal, {"Idempotency-Key": new_key()}, timeout=3)
        except TimedOut:
            clock.sleep(0.5)
            continue
        if reply.status == 201:
            return reply.body
        clock.sleep(0.5)
    raise GaveUp(unknown=False)
'''

ORDER_SOL = ORDER_DOC + r'''

ATTEMPT_LIMIT = 3


def place_order(canteen, clock, student, meal, budget):
    deadline = clock.now + budget
    key = new_key()                 # one key for this call, not one per attempt
    maybe_stored = False
    backoff = 0.5
    while clock.now < deadline:
        try:
            timeout = min(ATTEMPT_LIMIT, deadline - clock.now)
            reply = canteen.post_order(student, meal, {"Idempotency-Key": key}, timeout)
        except TimedOut:
            maybe_stored = True     # silence says nothing about what the canteen did
            pause = backoff
            backoff *= 2
        else:
            if reply.status == 201:
                return reply.body
            if 400 <= reply.status < 500:
                raise Rejected(reply.body)
            pause = float(reply.headers.get("Retry-After", backoff))
        if clock.now + pause >= deadline:
            break
        clock.sleep(pause)
    raise GaveUp(unknown=maybe_stored)
'''

lab(
    id="E07-X03", slot="repair", title="Three lunches for one student", family="e07-retry-deadline-repair", skill="timeouts-and-retries", minutes=45,
    objective="Repair a retry loop so that a lost answer cannot create a second order, the total time is bounded, and an unknown outcome is reported as unknown.",
    ticket="""
    A school canteen takes orders through an app. On Monday the network was poor. Eleven students got two or three lunches and were charged for each. One student waited 40 seconds for an error message, although the app promises an answer within 10. Another was told "no order was placed" and then found a paid lunch on the counter.

    The canteen's service is fine. It even accepts an `Idempotency-Key`: a second request with the same key returns the first answer and stores nothing new. The fault is in the app's `client.py`. Repair `place_order` so that it follows the five rules at the top of the file. Time comes from the given clock and moves only when somebody waits, so every run is exact.
    """,
    files={
        "clock.py": CLOCK, "canteen.py": CANTEEN,
        "keys.py": r'''
"""Names for requests. Every call gives a new one."""
import itertools

_numbers = itertools.count(1)


def new_key():
    return f"order-{next(_numbers)}"
''',
        "client.py": ORDER_V1,
        "demo.py": r'''
"""Monday's network, played back."""
from canteen import Canteen
from client import GaveUp, place_order
from clock import Clock

for plan in (["ok"], ["lost reply", "ok"], ["busy", "lost request", "ok"], ["lost reply"] * 9):
    clock = Clock()
    canteen = Canteen(clock, plan)
    try:
        result = "order " + place_order(canteen, clock, "Ada", "soup", budget=10)
    except GaveUp as gave_up:
        result = f"gave up, {gave_up}"
    print(f"{result}; stored {len(canteen.orders)}; {clock.now:.1f} seconds; {len(canteen.requests)} requests")
''',
    },
    editable=["client.py"],
    visible=HARNESS + r'''
clock_mod, canteen_mod, client = use("clock"), use("canteen"), use("client")

def world(plan):
    c = clock_mod.Clock()
    return c, canteen_mod.Canteen(c, plan)

@case("a calm day: one order")
def _():
    c, s = world([])
    got = client.place_order(s, c, "Ada", "soup", 10)
    if got != "1" or s.orders != [("Ada", "soup")]:
        return f"returned {got!r}, stored {s.orders}"

@case("a lost answer does not create a second order")
def _():
    c, s = world(["lost reply", "ok"])
    got = client.place_order(s, c, "Ada", "soup", 10)
    if got != "1" or len(s.orders) != 1:
        return f"returned {got!r}, stored {s.orders}"

@case("nine lost answers end within 10 seconds")
def _():
    c, s = world(["lost reply"] * 9)
    try:
        client.place_order(s, c, "Ada", "soup", 10)
        return "no answer ever came, but an order number was returned"
    except client.GaveUp:
        pass
    if c.now > 10.0001:
        return f"it took {c.now:.1f} seconds"

done()
''',
    heldout=HARNESS + r'''
import random
clock_mod, canteen_mod, client = use("clock"), use("canteen"), use("client")

def world(plan, start=0.0):
    c = clock_mod.Clock()
    c.now = start
    return c, canteen_mod.Canteen(c, plan)

def outcome(s, c, meal="soup", budget=10, student="Ada"):
    try:
        return "order " + client.place_order(s, c, student, meal, budget)
    except client.GaveUp as e:
        return "unknown" if e.unknown else "none"
    except client.Rejected:
        return "rejected"

@case("two calls for the same student and meal are two orders")
def _():
    c, s = world(["lost reply", "ok", "lost reply", "ok"])
    got = [outcome(s, c), outcome(s, c)]
    if got != ["order 1", "order 2"] or len(s.orders) != 2:
        return f"got {got}, stored {s.orders}"

@case("a wrong meal is rejected without a second request")
def _():
    c, s = world([])
    got = outcome(s, c, meal="lobster")
    if got != "rejected" or len(s.requests) != 1:
        return f"got {got} after {len(s.requests)} requests"

@case("a wrong meal is also rejected after a timeout")
def _():
    c, s = world(["lost request"])
    got = outcome(s, c, meal="lobster")
    if got != "rejected" or len(s.requests) != 2:
        return f"got {got} after {len(s.requests)} requests"

@case("the budget counts from the call, not from the start of the clock")
def _():
    c, s = world(["lost request", "ok"], start=5000.0)
    got = outcome(s, c)
    if got != "order 1":
        return f"at clock time 5000 the call ended with {got}"

@case("the pauses double after each timeout")
def _():
    c, s = world(["lost request"] * 4)
    outcome(s, c, budget=60)
    times = [round(t, 3) for t, h, w in s.requests]
    if times != [0, 3.5, 7.5, 12.5, 19.5]:
        return f"requests were sent at {times}, expected [0, 3.5, 7.5, 12.5, 19.5]"

@case("a busy canteen gets the pause it asks for")
def _():
    c, s = world(["busy", "busy"])
    got = outcome(s, c)
    times = [round(t, 3) for t, h, w in s.requests]
    if got != "order 1" or times != [0, 2.1, 4.2]:
        return f"got {got}, requests at {times}, expected [0, 2.1, 4.2]"

@case("only refusals: certainly no order, and no useless waiting")
def _():
    c, s = world(["busy"] * 20)
    got = outcome(s, c, budget=5)
    if got != "none" or s.orders:
        return f"got {got}, stored {s.orders}"
    if c.now > 4.31:
        return f"the next pause does not fit after 4.3 seconds, but the call ended at {c.now:.1f}"

@case("one silence among refusals makes the outcome unknown")
def _():
    c, s = world(["lost reply"] + ["busy"] * 20)
    got = outcome(s, c)
    if got != "unknown" or len(s.orders) != 1:
        return f"got {got} although the canteen stored {s.orders}"

@case("the last attempt waits only as long as time is left")
def _():
    c, s = world(["lost request"] * 20)
    got = outcome(s, c, budget=5)
    waits = [round(w, 3) for t, h, w in s.requests]
    if got != "unknown" or waits != [3, 1.5] or round(c.now, 3) != 5:
        return f"got {got}, attempts waited {waits}, finished at {c.now:.2f}, expected [3, 1.5] and 5"

@case("500 random networks keep all promises")
def _():
    rng = random.Random(73)
    for n in range(500):
        plan = [rng.choice(["ok", "lost request", "lost reply", "busy"]) if rng.random() < 0.8 else "busy" for _i in range(rng.randint(0, 7))]
        budget = rng.choice([1, 2.5, 5, 10, 30])
        c, s = world(plan, start=rng.choice([0, 17.0]))
        begin = c.now
        got = outcome(s, c, budget=budget)
        info = f"network {n}, plan {plan}, budget {budget}: {got}, stored {len(s.orders)}"
        if len(s.orders) > 1:
            return info
        if c.now - begin > budget + 1e-6:
            return f"{info}, took {c.now - begin:.2f} seconds"
        if got == "none" and s.orders or got.startswith("order") and not s.orders:
            return info
        if got == "unknown" and all(e == "busy" for e in plan[:len(s.requests)]):
            return f"{info}, although every request was refused"

done()
''',
    solution={"client.py": ORDER_SOL},
    wrong=[
        ("makes the key from student and meal, so a second real order disappears", {"client.py": ORDER_SOL.replace("key = new_key()", 'key = f"{student}-{meal}"')}),
        ("bounds the number of attempts but lets each one wait the full 3 seconds", {"client.py": ORDER_SOL.replace("timeout = min(ATTEMPT_LIMIT, deadline - clock.now)", "timeout = ATTEMPT_LIMIT")}),
        ("reports the last attempt only, and forgets an earlier silence", {"client.py": ORDER_SOL.replace("            pause = float(reply", "            maybe_stored = False\n            pause = float(reply")}),
        ("never repeats after a timeout", {"client.py": ORDER_SOL.replace("            pause = backoff\n            backoff *= 2", "            break")}),
    ],
    questions=[("p1", "The starting code sends an Idempotency-Key with every request. Why are there still duplicate orders?", "Every attempt gets a new key, so the canteen sees different orders",
                "The key must name the *order the student wants*, not the attempt. It has to be created once, before the loop.",
                ["The canteen ignores the key", "Every attempt gets a new key, so the canteen sees different orders", "The key is too short"])],
    hints=[
        "Run `demo.py` and look at the second line. The canteen stored two orders. Which two keys did it see?",
        "Create the key once per call. A key made from the content is also wrong: a student may really want two soups.",
        "Compute a deadline at the start, `clock.now + budget`, and use only the remaining time from then on. Both the wait and the pause must fit.",
        "A timeout means *no answer*, not *no order*. Remember that it happened, even if later answers are clear refusals.",
        "Sort the answers into three groups: success, a refusal that repeating cannot change, and a refusal that may change later.",
    ],
    notes="""
    Four separate decisions are mixed in the starting loop: what identifies the order, when to stop, how long to wait, and what to tell the student. Good repairs make each one visible.

    The unknown state is the important one. After a lost answer the client cannot know. Reporting "no order was placed" was the third complaint. A later 503 does not remove the doubt, because it says something about that attempt only. A client may also resolve the doubt by asking the canteen for the order with this key, if such a request exists. Accept pauses with a random part only if they come from a given source, because the rules here fix the numbers.

    The wrong patch without repetition is safe but breaks the purpose: students go hungry on every weak network.
    """,
    dims=["requirements", "correctness", "reliability"], prereqs=("E07-L03",),
    failure_injection="A plan of lost requests, lost replies and refusals, played on a manual clock.",
    recovery="For an unknown order the app keeps the key and asks again later with the same key. The canteen then returns the first answer or stores the order once.",
    change_request="The canteen will forget keys after one hour. Decide what the app may still do with an order that has been unknown since yesterday.",
)

CACHE_DOC = r'''
"""Fetches pages of the city museum and keeps copies.

get(path, language="en") returns (status, body). Its contract:

  1. A 200 answer with "Cache-Control: max-age=N" is stored. While its age is less than
     N seconds, get returns the copy without asking the server.
  2. Afterwards it asks again and sends the stored mark in "If-None-Match".
     Answer 304: the copy is still good. Return it with status 200, and count its age
     from now. Answer 200: the new page replaces the copy.
  3. "Cache-Control: no-store" is never stored.
  4. Any answer that is not 200 or 304 is returned as it is and never stored. The old copy
     stays for a later question to the server.
  5. A copy belongs to one path, including everything after "?", and to one language.

The client calls transport.send(path, headers) with the header "Accept-Language", and
reads the time from clock.now.
"""
'''

CACHE_V1 = CACHE_DOC + r'''

class CachedClient:
    def __init__(self, transport, clock):
        self.transport = transport
        self.clock = clock
        self.copies = {}       # (path, language) -> [body, etag, max_age, stored_at]

    def get(self, path, language="en"):
        copy = self.copies.get((path, language))
        if copy and self.clock.now - copy[3] < copy[2]:
            return 200, copy[0]
        headers = {"Accept-Language": language}
        if copy:
            headers["If-None-Match"] = copy[1]
        status, answer, body = self.transport.send(path, headers)
        if status == 304 and copy:
            copy[3] = self.clock.now
            return 200, copy[0]
        control = answer.get("Cache-Control", "no-store")
        if status == 200 and control.startswith("max-age="):
            self.copies[(path, language)] = [body, answer.get("ETag", ""), int(control[8:]), self.clock.now]
        return status, body
'''

CACHE_MUTANTS = r'''
def make(fault=None):
    """A separately written cache client, with one fault switched on."""
    class Client:
        def __init__(self, transport, clock):
            self._ask, self._clock, self._pages = transport.send, clock, {}

        def _key(self, path, language):
            if fault == "ignores the part after the question mark":
                path = path.split("?")[0]
            return path if fault == "mixes up the languages" else (language, path)

        def get(self, path, language="en"):
            key, now = self._key(path, language), self._clock.now
            page = self._pages.get(key)
            if page:
                fresh = now < page["until"] or (fault == "keeps a copy one moment too long" and now == page["until"])
                if fresh or fault == "never asks the server again":
                    return 200, page["body"]
            ask = {"Accept-Language": language}
            if page and fault != "asks again without the stored mark":
                ask["If-None-Match"] = page["mark"]
            status, head, body = self._ask(path, ask)
            if status == 304 and page:
                if fault != "asks every time after the first 304":
                    page["until"] = now + page["life"]
                if fault == "returns the empty body of a 304":
                    return 200, body
                return 200, page["body"]
            rule = head.get("Cache-Control", "")
            life = int(rule.split("=")[1]) if rule.startswith("max-age") else None
            if fault == "stores pages marked no-store" and life is None:
                life = 60
            if fault == "stores error pages" and status >= 400:
                self._pages[key] = {"body": body, "mark": "", "life": 60, "until": now + 60}
                return status, body
            if fault == "throws the copy away after an error" and status >= 400:
                self._pages.pop(key, None)
            if status == 200 and life is not None:
                if page and fault == "keeps the old page when a new one arrives":
                    page["until"] = now + life
                    return 200, page["body"]
                self._pages[key] = {"body": body, "mark": head.get("ETag", ""), "life": life, "until": now + life}
            return status, body
    return Client

def verdict(run, client):
    try:
        run(client)
    except Exception as e:
        return f"{type(e).__name__}: {e}"
    return None
'''

lab(
    id="E07-X04", slot="testdesign", title="Tests for a client that remembers pages", family="e07-http-cache-tests", skill="http-semantics", minutes=45,
    objective="Turn five caching rules into tests with a scripted server and a manual clock, so that stale, mixed-up and wrongly stored answers are caught.",
    ticket="""
    The guide app of a city museum keeps copies of pages to save mobile data. Last winter visitors saw opening hours from the week before, German pages in the English app, and for one hour the text "server error" instead of the map. Each fault was found by a visitor and not by a test.

    A volunteer has rewritten the client twice since then. Write `run(Client)` in `test_cache.py`. It receives a class with the contract at the top of `cache.py` and raises `AssertionError` when a rule is broken. `museum.py` gives you a clock you move by hand and a server that returns the answers you list and writes down every request. Do not look into the client's own fields. Another correct version may be built differently.
    """,
    files={
        "museum.py": r'''
"""A manual clock and a scripted server for tests."""


class Clock:
    def __init__(self):
        self.now = 1000.0


class Script:
    """Answers with the listed (status, headers, body) in order and records each request."""

    def __init__(self, *answers):
        self.answers = list(answers)
        self.requests = []          # (path, headers) of every request that was sent

    def send(self, path, headers):
        self.requests.append((path, dict(headers)))
        if not self.answers:
            raise AssertionError(f"unexpected request for {path}")
        return self.answers.pop(0)


def page(body, mark, max_age=60):
    return 200, {"ETag": mark, "Cache-Control": f"max-age={max_age}"}, body


NOT_MODIFIED = (304, {}, "")
''',
        "cache.py": CACHE_V1,
        "test_cache.py": r'''
"""Tests for the museum's page cache. `run` receives a client class."""
from museum import Clock, Script, page


def run(Client):
    clock, server = Clock(), Script(page("Open 9 to 5", "m1"))
    client = Client(server, clock)
    assert client.get("/hours") == (200, "Open 9 to 5")
    assert client.get("/hours") == (200, "Open 9 to 5")
    assert len(server.requests) == 1, "a fresh copy needs no second request"


if __name__ == "__main__":
    from cache import CachedClient
    run(CachedClient)
    print("the current version passes")
''',
    },
    editable=["test_cache.py"],
    visible=HARNESS + CACHE_MUTANTS + r'''
tests, cache = use("test_cache"), use("cache")

@case("your tests accept the current version")
def _():
    why = verdict(tests.run, cache.CachedClient)
    if why:
        return f"a correct client was rejected with {why}"

@case("your tests catch a client that never asks the server again")
def _():
    if verdict(tests.run, make("never asks the server again")) is None:
        return "the tests passed, so no test moves the clock past max-age yet"

done()
''',
    heldout=HARNESS + CACHE_MUTANTS + r'''
tests, cache = use("test_cache"), use("cache")

@case("accepts the current version")
def _():
    why = verdict(tests.run, cache.CachedClient)
    if why:
        return why

@case("accepts another correct version with different insides")
def _():
    why = verdict(tests.run, make())
    if why:
        return f"rejected with {why}"

for fault in ("never asks the server again", "keeps a copy one moment too long", "asks again without the stored mark",
              "returns the empty body of a 304", "asks every time after the first 304", "keeps the old page when a new one arrives",
              "stores pages marked no-store", "stores error pages", "throws the copy away after an error",
              "ignores the part after the question mark", "mixes up the languages"):
    @case(f"rejects a client that {fault}")
    def _():
        if verdict(tests.run, make(fault)) is None:
            return "every test passed on this broken client"

done()
''',
    solution={"test_cache.py": r'''
"""Tests for the museum's page cache. `run` receives a client class."""
from museum import NOT_MODIFIED, Clock, Script, page


def setup(Client, *answers):
    clock, server = Clock(), Script(*answers)
    return Client(server, clock), clock, server


def fresh_until_max_age(Client):
    client, clock, server = setup(Client, page("old", "m1", 60), page("new", "m2", 60))
    assert client.get("/hours") == (200, "old")
    clock.now += 59.5
    assert client.get("/hours") == (200, "old")
    assert len(server.requests) == 1, "the copy is younger than 60 seconds"
    clock.now += 0.5
    assert client.get("/hours") == (200, "new"), "at exactly 60 seconds the copy is too old"
    assert client.get("/hours") == (200, "new"), "the new page must replace the copy"
    assert len(server.requests) == 2


def asks_with_the_mark_and_renews(Client):
    client, clock, server = setup(Client, page("map", "m7", 60), NOT_MODIFIED, page("map 2", "m8", 60), NOT_MODIFIED)
    client.get("/map")
    clock.now += 61
    assert client.get("/map") == (200, "map"), "304 means that the copy is still good"
    assert server.requests[1][1].get("If-None-Match") == "m7", server.requests[1]
    clock.now += 59
    assert client.get("/map") == (200, "map")
    assert len(server.requests) == 2, "a 304 makes the copy fresh again"
    clock.now += 1
    assert client.get("/map") == (200, "map 2")
    clock.now += 60
    assert client.get("/map") == (200, "map 2")
    assert server.requests[3][1].get("If-None-Match") == "m8", "the mark must belong to the newest copy"


def no_store_is_not_stored(Client):
    private = (200, {"ETag": "t", "Cache-Control": "no-store"}, "ticket 1")
    client, _, server = setup(Client, private, (200, {"Cache-Control": "no-store"}, "ticket 2"))
    assert client.get("/ticket") == (200, "ticket 1")
    assert client.get("/ticket") == (200, "ticket 2")
    assert len(server.requests) == 2


def errors_are_returned_and_not_stored(Client):
    client, clock, server = setup(Client, (500, {}, "server error"), page("map", "m1", 60), (503, {}, "busy"), NOT_MODIFIED)
    assert client.get("/map") == (500, "server error")
    assert client.get("/map") == (200, "map"), "an error must not be kept"
    clock.now += 60
    assert client.get("/map") == (503, "busy")
    assert client.get("/map") == (200, "map"), "the old copy is still there for the next question"
    assert server.requests[3][1].get("If-None-Match") == "m1"


def copies_do_not_mix(Client):
    client, _, server = setup(Client, page("room 1", "a"), page("room 2", "b"), page("Raum 1", "c"))
    assert client.get("/room?n=1") == (200, "room 1")
    assert client.get("/room?n=2") == (200, "room 2"), "the part after ? belongs to the page"
    assert client.get("/room?n=1", "de") == (200, "Raum 1"), "each language has its own copy"
    assert server.requests[2][1].get("Accept-Language") == "de"
    assert client.get("/room?n=1") == (200, "room 1")
    assert client.get("/room?n=1", "de") == (200, "Raum 1")
    assert len(server.requests) == 3


def run(Client):
    fresh_until_max_age(Client)
    asks_with_the_mark_and_renews(Client)
    no_store_is_not_stored(Client)
    errors_are_returned_and_not_stored(Client)
    copies_do_not_mix(Client)


if __name__ == "__main__":
    from cache import CachedClient
    run(CachedClient)
    print("the current version passes")
'''},
    wrong=[
        ("checks bodies but never the requests that were sent", {"test_cache.py": r'''
from museum import NOT_MODIFIED, Clock, Script, page


def run(Client):
    clock, server = Clock(), Script(page("old", "m1"), page("new", "m2"), NOT_MODIFIED)
    client = Client(server, clock)
    assert client.get("/hours") == (200, "old")
    clock.now += 60
    assert client.get("/hours") == (200, "new")
    clock.now += 60
    assert client.get("/hours") == (200, "new")
    client = Client(Script((500, {}, "error"), page("map", "m")), clock)
    assert client.get("/map") == (500, "error")
    assert client.get("/map") == (200, "map")
'''}),
        ("tests only far beyond the limit and in one language", {"test_cache.py": r'''
from museum import NOT_MODIFIED, Clock, Script, page


def run(Client):
    clock, server = Clock(), Script(page("a", "m1"), NOT_MODIFIED, page("b", "m2"))
    client = Client(server, clock)
    client.get("/x?n=1")
    clock.now += 500
    assert client.get("/x?n=1") == (200, "a")
    assert server.requests[1][1]["If-None-Match"] == "m1"
    assert client.get("/x?n=2") == (200, "b")
'''}),
    ],
    hints=[
        "Write one small test per rule. Begin each with its own clock, script and client, so that no copy is left over from another test.",
        "The script records every request. How many were sent, and with which headers, matters as much as the body.",
        "For *less than N seconds* test two moments: just before N, and exactly N.",
        "After a 304, move the clock almost N seconds forward. Should there be a request?",
        "Let an error arrive while an old copy exists. What does rule 4 say about the next question to the server?",
        "Ask for two pages that differ only after `?`, then for one page in two languages, and then for the first one again.",
    ],
    notes="""
    A cache has two outputs: the answer to the caller and the requests it sends. Tests that look only at answers miss the faults that waste requests or forget the mark. The scripted server also fails a test by itself when an unexpected request arrives, which is a useful property. Point it out.

    The boundary at exactly N is worth a discussion. The contract says *less than*, so age N is too old. Any choice is fine as long as contract and test agree. Reject tests that read `client.copies`. A small model that predicts the next answer and is compared over a random sequence of steps is an excellent advanced solution.
    """,
    dims=["testing", "requirements"], prereqs=("E07-L02",),
    failure_injection="Eleven client versions, each breaking one rule of the contract.",
    change_request="When the server is unreachable, the app should show an old copy with a note about its age. Extend the contract and the tests, and say which existing rule changes.",
)
