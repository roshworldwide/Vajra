"""E05 lab X06: fan-out to slow screens."""
from authoring import lab
from strands.e05_harness import HARNESS

PORTS = r'''
"""The sending end of the connection to one screen. Sending never waits."""


class Port:
    def __init__(self, room):
        self.room = room               # how many bytes the connection can hold now
        self.received = bytearray()    # every byte that was accepted, in order
        self.broken = False
        self.closed = False

    def send(self, data):
        """Accept as many bytes as fit and return that number. It can be 0."""
        if self.broken:
            raise BrokenPipeError("the screen is gone")
        if self.closed:
            raise ValueError("send on a closed port")
        taken = data[:self.room]
        self.room -= len(taken)
        self.received += taken
        return len(taken)

    def close(self):
        self.closed = True

    def screen_reads(self, count):
        """The screen took `count` bytes out, so there is room again."""
        self.room += count
'''

HUB_HEAD = r'''
"""Sends race results from the timing desk to every screen in the swimming hall.

A result is one line: the lane, a bar, the text and a newline, encoded as UTF-8.

    join(name, port, mode)   Add a screen. It gets results published after this.
    publish(lane, text)      Queue a result for every screen. Never sends, waits or fails.
    pump()                   Give each connection as many bytes as it accepts now.
    backlog(name)            Bytes queued for this screen and not accepted yet.
                             0 for a screen that is not connected.
    close(rounds)            Call pump at most `rounds` times, stop early when nothing is
                             queued, close all ports, and return a sorted list of the
                             connected screens that did not get everything.
    left                     A dict: name of a removed screen -> "broken" or "too slow".

Modes:
    "every"    The screen must show every result in order. If a new result would take
               its backlog above `limit` bytes, the screen is removed as "too slow".
    "latest"   Only the newest result per lane matters. A queued result for the same lane
               is replaced and the new one keeps its place in the line. A result whose
               first bytes were already accepted must still be sent completely. The limit
               does not apply, because this backlog is bounded by the number of lanes.

A screen that is removed has its port closed and its queue dropped. No screen may delay
or damage what another screen receives.
"""
'''

HUB_V1 = HUB_HEAD + r'''

class Hub:
    def __init__(self, limit):
        self.limit = limit
        self.screens = {}      # name -> (port, mode, list of encoded results)
        self.left = {}

    def join(self, name, port, mode="every"):
        self.screens[name] = (port, mode, [])

    def publish(self, lane, text):
        line = f"{lane}|{text}\n".encode()
        for port, mode, queue in self.screens.values():
            queue.append(line)

    def pump(self):
        for port, mode, queue in self.screens.values():
            while queue:
                port.send(queue.pop(0))

    def backlog(self, name):
        if name not in self.screens:
            return 0
        return sum(len(line) for line in self.screens[name][2])

    def close(self, rounds):
        for _ in range(rounds):
            self.pump()
        return []
'''

HUB_SOL = HUB_HEAD + r'''

class Screen:
    """One connection: the rest of a started line, and the lines not started yet."""

    def __init__(self, port, mode):
        self.port = port
        self.mode = mode
        self.partial = b""     # what is left of a line whose start was accepted
        self.queue = []        # [lane, encoded line] pairs

    def backlog(self):
        return len(self.partial) + sum(len(line) for _, line in self.queue)

    def add(self, lane, line):
        if self.mode == "latest":
            for entry in self.queue:
                if entry[0] == lane:
                    entry[1] = line
                    return
        self.queue.append([lane, line])

    def send_what_fits(self):
        while self.partial or self.queue:
            if self.partial:
                accepted = self.port.send(self.partial)
                self.partial = self.partial[accepted:]
            else:
                line = self.queue[0][1]
                accepted = self.port.send(line)
                if accepted:                       # only now is the line started
                    self.partial = line[accepted:]
                    self.queue.pop(0)
            if accepted == 0:
                return


class Hub:
    def __init__(self, limit):
        self.limit = limit
        self.screens = {}
        self.left = {}

    def join(self, name, port, mode="every"):
        self.screens[name] = Screen(port, mode)
        self.left.pop(name, None)

    def _remove(self, name, reason):
        self.screens.pop(name).port.close()
        self.left[name] = reason

    def publish(self, lane, text):
        line = f"{lane}|{text}\n".encode()
        for name, screen in list(self.screens.items()):
            if screen.mode == "every" and screen.backlog() + len(line) > self.limit:
                self._remove(name, "too slow")
            else:
                screen.add(lane, line)

    def pump(self):
        for name, screen in list(self.screens.items()):
            try:
                screen.send_what_fits()
            except OSError:
                self._remove(name, "broken")

    def backlog(self, name):
        return self.screens[name].backlog() if name in self.screens else 0

    def close(self, rounds):
        for _ in range(rounds):
            if not any(screen.backlog() for screen in self.screens.values()):
                break
            self.pump()
        behind = sorted(name for name, screen in self.screens.items() if screen.backlog())
        for screen in self.screens.values():
            screen.port.close()
        self.screens.clear()
        return behind
'''

HUB_CUTS_LINES = HUB_HEAD + r'''

class Hub:
    def __init__(self, limit):
        self.limit, self.screens, self.left = limit, {}, {}

    def join(self, name, port, mode="every"):
        self.screens[name] = [port, mode, []]

    def publish(self, lane, text):
        line = f"{lane}|{text}\n".encode()
        for name, (port, mode, queue) in list(self.screens.items()):
            if mode == "latest":
                same = [entry for entry in queue if entry[0] == lane]
                if same:
                    same[0][1] = line
                    continue
            elif self.backlog(name) + len(line) > self.limit:
                self._drop(name, "too slow")
                continue
            queue.append([lane, line])

    def _drop(self, name, reason):
        self.screens.pop(name)[0].close()
        self.left[name] = reason

    def pump(self):
        for name, (port, mode, queue) in list(self.screens.items()):
            try:
                while queue:
                    sent = port.send(queue[0][1])
                    queue[0][1] = queue[0][1][sent:]
                    if queue[0][1]:
                        break
                    queue.pop(0)
            except BrokenPipeError:
                self._drop(name, "broken")

    def backlog(self, name):
        return sum(len(entry[1]) for entry in self.screens[name][2]) if name in self.screens else 0

    def close(self, rounds):
        for _ in range(rounds):
            self.pump()
        behind = sorted(n for n in self.screens if self.backlog(n))
        for port, _mode, _queue in self.screens.values():
            port.close()
        return behind
'''

lab(
    id="E05-X06", slot="transfer", title="One slow screen in the swimming hall", family="e05-slow-consumer-fanout", skill="backpressure", minutes=75,
    objective="Give each receiver its own bounded backlog, so that a slow or broken one cannot delay, damage or fill the memory of the others.",
    ticket="""
    At a swimming competition the timing desk sends results to every screen in the hall: the big board, the commentators' tablets and small screens at each lane. When one tablet lost its radio signal, all screens stopped. On another day the board showed half a line, "3|Mül", followed by a different result.

    The code in `hub.py` hands results to a connection and ignores the answer. A connection may take only part of the bytes, none at all, or raise an error. The hall's rules are at the top of `hub.py`. Screens in mode "every" need all results in order. Screens in mode "latest" only care about the newest result per lane. Implement the rules in `hub.py`. Memory per screen must stay bounded for a whole competition day, and the timing desk must never wait.
    """,
    files={"ports.py": PORTS, "hub.py": HUB_V1, "demo.py": r'''
"""A board that keeps up and a tablet with room for only 12 bytes."""
from hub import Hub
from ports import Port

hub = Hub(limit=60)
board, tablet = Port(10_000), Port(12)
hub.join("board", board)
hub.join("tablet", tablet, "latest")

for seconds in ("58.1", "57.9", "57.4"):
    hub.publish(3, "Müller " + seconds)
    hub.pump()

print("board: ", bytes(board.received))
print("tablet:", bytes(tablet.received), "waiting:", hub.backlog("tablet"))
'''},
    editable=["hub.py"],
    visible=HARNESS + r'''
hub_mod, ports = use("hub"), use("ports")
Hub, Port = hub_mod.Hub, ports.Port

@case("a screen that keeps up gets every line in order")
def _():
    h, p = Hub(100), Port(1000)
    h.join("board", p)
    h.publish(1, "Ada 60.0")
    h.publish(2, "Bo 61.5")
    h.pump()
    if bytes(p.received) != b"1|Ada 60.0\n2|Bo 61.5\n":
        return f"the board received {bytes(p.received)}"

@case("a line that fits only in part is continued later")
def _():
    h, p = Hub(100), Port(4)
    h.join("board", p)
    h.publish(1, "Ada 60.0")
    h.pump()
    p.screen_reads(100)
    h.pump()
    if bytes(p.received) != b"1|Ada 60.0\n":
        return f"the board received {bytes(p.received)}"

@case("a broken screen does not stop the others")
def _():
    h, bad, good = Hub(100), Port(100), Port(100)
    bad.broken = True
    h.join("tablet", bad)
    h.join("board", good)
    h.publish(1, "Ada 60.0")
    h.pump()
    if bytes(good.received) != b"1|Ada 60.0\n" or h.left.get("tablet") != "broken":
        return f"board got {bytes(good.received)}, left is {h.left}"

@case("a full 'latest' screen keeps one line per lane")
def _():
    h, p = Hub(100), Port(0)
    h.join("lane", p, "latest")
    for t in ("60.0", "59.0", "58.0"):
        h.publish(1, t)
        h.pump()
    p.screen_reads(1000)
    h.pump()
    if bytes(p.received) != b"1|58.0\n":
        return f"the lane screen received {bytes(p.received)}"

done()
''',
    heldout=HARNESS + r'''
import random
hub_mod, ports = use("hub"), use("ports")
Hub, Port = hub_mod.Hub, ports.Port

@case("one byte at a time still gives whole lines")
def _():
    h, p = Hub(500), Port(0)
    h.join("board", p)
    h.publish(3, "Müller 58.1")
    h.publish(4, "Þóra 58.2")
    expected = "3|Müller 58.1\n4|Þóra 58.2\n".encode()
    for i in range(len(expected)):
        p.screen_reads(1)
        h.pump()
        if h.backlog("board") != len(expected) - i - 1:
            return f"after {i + 1} bytes the backlog is {h.backlog('board')}, expected {len(expected) - i - 1}"
    if bytes(p.received) != expected:
        return f"received {bytes(p.received)}"

@case("a started line is completed even when a newer result arrives")
def _():
    h, p = Hub(500), Port(3)
    h.join("lane", p, "latest")
    h.publish(1, "60.0")
    h.pump()
    h.publish(1, "59.0")
    h.publish(1, "58.0")
    p.screen_reads(1000)
    h.pump()
    if bytes(p.received) != b"1|60.0\n1|58.0\n":
        return f"received {bytes(p.received)}, expected the started line and then the newest one"

@case("a replaced line keeps its place")
def _():
    h, p = Hub(500), Port(0)
    h.join("lane", p, "latest")
    for lane, t in ((1, "a"), (2, "b"), (3, "c"), (1, "d"), (2, "e")):
        h.publish(lane, t)
        h.pump()
    p.screen_reads(1000)
    h.pump()
    if bytes(p.received) != b"1|d\n2|e\n3|c\n":
        return f"received {bytes(p.received)}"

@case("the limit counts bytes and exactly the limit is allowed")
def _():
    line = "3|Müller\n".encode()
    h, p = Hub(2 * len(line)), Port(0)
    h.join("board", p)
    h.publish(3, "Müller")
    h.publish(3, "Müller")
    if h.left or h.backlog("board") != 2 * len(line):
        return f"two lines fill the limit exactly, but left is {h.left} and the backlog is {h.backlog('board')}"
    h.publish(3, "x")
    if h.left != {"board": "too slow"}:
        return f"the third line goes over the limit, but left is {h.left}"
    if not p.closed or h.backlog("board") != 0:
        return "the removed screen still has an open port or a queue"

@case("a line of 9 letters can need 10 bytes")
def _():
    h, p = Hub(19), Port(0)
    h.join("board", p)
    h.publish(3, "Müller")
    h.publish(3, "Müller")
    if h.left != {"board": "too slow"}:
        return f"20 bytes do not fit into a limit of 19, but left is {h.left}"

@case("the unsent rest of a started line counts towards the limit")
def _():
    h, p = Hub(12), Port(4)
    h.join("board", p)
    h.publish(1, "aaaaaaa")
    h.pump()
    h.publish(1, "bbb")
    if h.left or h.backlog("board") != 12:
        return f"6 unsent bytes plus 6 new ones is exactly 12, but left is {h.left}, backlog {h.backlog('board')}"
    h.publish(1, "")
    if h.left != {"board": "too slow"}:
        return "the backlog went above 12 bytes and the screen stayed"

@case("a 'latest' screen is never too slow and stays bounded all day")
def _():
    h, p = Hub(20), Port(0)
    h.join("lane", p, "latest")
    top = 0
    for i in range(5000):
        h.publish(i % 8, f"{i % 100:02}")
        h.pump()
        top = max(top, h.backlog("lane"))
    if h.left:
        return f"it was removed: {h.left}"
    if top > 8 * len(b"0|00\n"):
        return f"the backlog reached {top} bytes for 8 lanes of 5 bytes"

@case("two screens break in the same round")
def _():
    h = Hub(100)
    made = {n: Port(100) for n in ("a", "b", "c", "d")}
    for n, p in made.items():
        h.join(n, p)
    made["a"].broken = made["c"].broken = True
    h.publish(1, "ok")
    h.pump()
    h.publish(2, "ok")
    h.pump()
    if h.left != {"a": "broken", "c": "broken"}:
        return f"left is {h.left}"
    if any(bytes(made[n].received) != b"1|ok\n2|ok\n" for n in "bd"):
        return "a healthy screen missed a line"
    if not (made["a"].closed and made["c"].closed):
        return "the port of a broken screen was not closed"

@case("a late screen gets only later results")
def _():
    h, p = Hub(100), Port(100)
    h.publish(1, "early")
    h.join("late", p)
    h.publish(1, "later")
    h.pump()
    if bytes(p.received) != b"1|later\n":
        return f"received {bytes(p.received)}"

@case("close is bounded and names the screens that are behind")
def _():
    h = Hub(1000)
    fast, slow, dead = Port(1000), Port(3), Port(0)
    for n, p in (("fast", fast), ("slow", slow), ("dead", dead)):
        h.join(n, p)
    h.publish(1, "last result")
    got = h.close(3)
    if list(got) != ["dead", "slow"]:
        return f"close returned {got}, expected ['dead', 'slow']"
    if not (fast.closed and slow.closed and dead.closed):
        return "close left a port open"
    if bytes(fast.received) != b"1|last result\n":
        return "the fast screen missed the last result"

@case("close with nothing queued returns an empty list")
def _():
    h, p = Hub(10), Port(1)
    h.join("board", p)
    got = h.close(5)
    if list(got) != [] or not p.closed:
        return f"close returned {got}, port closed: {p.closed}"

@case("300 random days: every byte stream is made of whole, ordered lines")
def _():
    rng = random.Random(56)
    for day in range(300):
        h = Hub(10_000)
        a, b = Port(rng.randint(0, 9)), Port(rng.randint(0, 9))
        h.join("all", a)
        h.join("new", b, "latest")
        sent = []
        for i in range(rng.randint(1, 25)):
            lane = rng.randint(1, 3)
            h.publish(lane, f"é{i}")
            sent.append(f"{lane}|é{i}")
            if rng.random() < 0.7:
                h.pump()
            a.screen_reads(rng.randint(0, 6))
            b.screen_reads(rng.randint(0, 6))
        a.screen_reads(10_000)
        b.screen_reads(10_000)
        h.pump()
        if bytes(a.received).decode() != "".join(s + "\n" for s in sent):
            return f"day {day}: the 'every' screen is not the published sequence"
        lines = bytes(b.received).decode().split("\n")[:-1]
        damaged = [s for s in lines if s not in sent]
        if damaged:
            return f"day {day}: the 'latest' screen shows damaged lines {damaged}"
        for lane in "123":
            shown = [sent.index(s) for s in lines if s[0] == lane]
            published = [i for i, s in enumerate(sent) if s[0] == lane]
            if shown != sorted(shown):
                return f"day {day}: lane {lane} went back in time"
            if published and shown[-1:] != published[-1:]:
                return f"day {day}: lane {lane} does not end with its newest result"

done()
''',
    solution={"hub.py": HUB_SOL},
    wrong=[
        ("replaces a line that was already partly sent", {"hub.py": HUB_CUTS_LINES}),
        ("measures the limit in characters", {"hub.py": HUB_SOL.replace("screen.backlog() + len(line) > self.limit", "screen.backlog() + len(line.decode()) > self.limit")}),
        ("forgets to close the port of a removed screen", {"hub.py": HUB_SOL.replace("self.screens.pop(name).port.close()", "self.screens.pop(name)")}),
    ],
    hints=[
        "Start with the return value of `send`. Whatever it did not accept must be the first thing you offer next time.",
        "Keep the unsent rest of a started line apart from the lines that have not been started. Only the second group may be replaced.",
        "If `send` accepts 0 bytes of a new line, that line has not been started. Test this case with a port that has no room.",
        "You remove screens while you walk over them. Walk over a copy, for example `list(self.screens.items())`.",
        "Check the limit before you add: backlog plus the length of the encoded line. Is a backlog of exactly `limit` allowed?",
    ],
    notes="""
    This is backpressure from the producer's side: the timing desk cannot be slowed down, so the pressure has to end somewhere. The two modes are the two honest answers. "every" gives up the receiver, "latest" gives up old data. A solution that waits for the slow screen, or lets its queue grow, only moves the failure.

    The subtle state is the partly sent line. If it may be replaced, the screen shows half of one result joined to half of another, which is the "3|Mül" symptom. Also check that zero accepted bytes does not count as started.

    Alternative designs: one byte buffer per "every" screen instead of a list of lines, or one shared log with a position per screen. The shared log saves memory with many screens but needs a rule for the slowest reader. Both can pass.
    """,
    dims=["requirements", "correctness", "reliability", "performance", "design"], prereqs=("E05-L04",),
    failure_injection="Ports that accept a few bytes, no bytes, or raise BrokenPipeError, including two in one round.",
    recovery="A removed screen joins again under the same name and receives later results. The board operator resends the current standings.",
    change_request="A screen that joins again should first receive the newest known result of every lane. Decide how this interacts with the limit in mode every.",
)
