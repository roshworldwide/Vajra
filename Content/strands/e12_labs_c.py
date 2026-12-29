"""E12-X04: an alert is a test that runs all the time."""
from authoring import lab
from strands.e05_harness import HARNESS

RECORDINGS = r'''
"""Invented recordings to try an alert with. You may add your own here or in your own file.

A recording is a list with one entry for each minute: (requests, failed), or None if no data arrived.
"""
import random


def recording(parts, seed=0):
    """parts is a list of (minutes, requests per minute, share of failures), or (minutes, None) for missing data."""
    rng = random.Random(seed)
    result = []
    for minutes, traffic, *share in parts:
        for _ in range(minutes):
            if traffic is None:
                result.append(None)
            else:
                requests = round(rng.uniform(0.8, 1.2) * traffic) if traffic >= 5 else rng.randint(0, 2 * traffic)
                result.append((requests, sum(rng.random() < share[0] for _ in range(requests))))
    return result


def play(wake, minutes):
    """The minutes (counted from 1) in which the alert is on. Each minute it sees only the past."""
    return [now for now in range(1, len(minutes) + 1) if wake(minutes[:now])]


if __name__ == "__main__":
    from alert import wake
    for name, parts in {
        "a normal day": [(120, 120, 0.005)],
        "a third fails from minute 61 to 80": [(60, 120, 0.005), (20, 120, 0.33), (40, 120, 0.005)],
        "a quiet night": [(180, 1, 0.02)],
    }.items():
        on = play(wake, recording(parts))
        print(f"{name:38} on in {len(on)} minutes, first {on[0] if on else '-'}, last {on[-1] if on else '-'}")
'''

ALERT_DOC = r'''
"""When is a person woken? The service accepts orders for a pharmacy that delivers medicine.

The objective: 99 of 100 requests work, measured over 30 days. The other one percent is the error budget.

wake(minutes) is called once a minute. `minutes` has one entry for each minute so far, oldest first, at most the last
180. The last entry is the present minute. An entry is (requests, failed), or None if no data arrived.
It returns True if a person is needed now, otherwise False. It must not remember anything between two calls.

"Day" means 100 to 200 requests a minute, "night" means 0 to 3. The shares below are averages. Chance
moves each minute, so leave a margin. Your alert is judged with several recordings for each rule.

It must be on
  A. in the day, when 30 % or more fail:               from the 6th bad minute at the latest, until the fault ends
  B. in the day, when 4 % to 30 % fail:                from the 30th bad minute at the latest, until the fault ends
  C. in the night, when everything fails:              from the 20th bad minute at the latest, until the fault ends
  D. when no data arrives:                             from the 10th missing minute in a row, until data arrives again

It must be off
  E. as long as 1 % or fewer fail, by day and in the evening with 10 to 20 requests a minute
  F. during and after one single bad minute, whatever its share, if everything else is fine
  G. in the night, as long as 2 % or fewer fail. That is one failure from time to time.
  H. if single minutes are missing and the rest is fine
  I. from the 10th good minute after a fault has ended
"""

'''

ALERT_SOL = ALERT_DOC + r'''
# (minutes to look back, share of failures, failures needed). One rule is enough to wake somebody.
RULES = [
    (5, 0.15, 8),           # A: large and sudden
    (30, 0.025, 20),        # B: small and lasting
    (15, 0.50, 8),          # C: nearly everything, with little traffic
]


def share_without_the_worst(minutes):
    """Failures and their share, leaving out the minute with most failures. So one bad minute alone never counts."""
    known = sorted((m for m in minutes if m is not None), key=lambda m: m[1])[:-1]
    failed = sum(f for _requests, f in known)
    return failed, failed / max(1, sum(requests for requests, _f in known))


def wake(minutes):
    if len(minutes) >= 10 and all(m is None for m in minutes[-10:]):
        return True
    _failed, now = share_without_the_worst(minutes[-7:])
    for length, share, enough in RULES:
        failed, average = share_without_the_worst(minutes[-length:])
        if failed >= enough and average >= share and now >= share * 0.6:
            return True
    return False
'''

JUDGE = r'''
import random
alert = use("alert")

def recording(parts, seed):
    rng, result = random.Random(seed), []
    for minutes, traffic, *share in parts:
        for _i in range(minutes):
            if traffic is None:
                result.append(None)
            else:
                requests = rng.randint(*traffic)
                result.append((requests, sum(rng.random() < share[0] for _j in range(requests))))
    return result

DAY, EVENING, NIGHT = (100, 200), (10, 20), (0, 3)
memory = {}

def on(parts, seed):
    """The minutes, counted from 1, in which somebody is woken."""
    key = (str(parts), seed)
    if key not in memory:
        minutes = recording(parts, seed)
        memory[key] = {now for now in range(1, len(minutes) + 1) if alert.wake(minutes[max(0, now - 180):now])}
    return memory[key]

def must(parts, on_from=None, on_to=None, off=(), seeds=range(4)):
    """On in all minutes from on_from to on_to, off in all minutes of the ranges in off."""
    for seed in seeds:
        got = on(parts, seed)
        if on_from is not None:
            silent = [m for m in range(on_from, on_to + 1) if m not in got]
            if silent:
                return f"recording {parts}, start value {seed}: nobody is woken in minute {silent[0]}, although somebody is needed from {on_from} to {on_to}"
        for a, b in off:
            noisy = [m for m in range(a, b + 1) if m in got]
            if noisy:
                return f"recording {parts}, start value {seed}: somebody is woken in minute {noisy[0]}, although nobody is needed from {a} to {b}"
'''

lab(
    id="E12-X04", slot="testdesign", title="Whom do you wake at three?", family="e12-alert-rule", skill="error-budget", minutes=55,
    objective="Design an alert that notices real faults in time and stays silent for noise, and judge it with recordings that you make yourself.",
    ticket="""
    A pharmacy delivers medicine to people who cannot leave their homes. At night one person carries the phone for technical faults. The present alert calls whenever *any* request fails. It rings five times a night, always for nothing. In March the person had switched it to silent. That night the service was down for four hours.

    An alert is a test that runs all the time. Like a test it can fail in two ways: it can stay green when something is broken, or be red when all is well. The team has written down when a person is needed and when not. The nine rules stand at the top of `alert.py`.

    Write `wake`. You cannot see the recordings with which it will be judged. So make your own: `recordings.py` has a function for it, and `python3 recordings.py` plays three examples. Build at least one recording for each rule before you trust your alert.
    """,
    files={
        "alert.py": ALERT_DOC + r'''
def wake(minutes):
    now = minutes[-1]
    return now is not None and now[1] > 0
''',
        "recordings.py": RECORDINGS,
    },
    editable=["alert.py", "recordings.py"],
    visible=HARNESS + JUDGE + r'''
@case("a third of the requests fails for twenty minutes")
def _():
    return must([(60, DAY, 0.005), (20, DAY, 0.33), (40, DAY, 0.005)], 66, 80, [(1, 60), (90, 120)])

@case("a normal day wakes nobody")
def _():
    return must([(120, DAY, 0.005)], off=[(1, 120)])

@case("a quiet night wakes nobody")
def _():
    return must([(120, NIGHT, 0.02)], off=[(1, 120)])

done()
''',
    heldout=HARNESS + JUDGE + r'''
@case("A: large faults by day")
def _():
    for share in (0.30, 0.5, 1.0):
        why = must([(40, DAY, 0.005), (15, DAY, share), (25, DAY, 0.005)], 46, 55, [(1, 40)])
        if why:
            return why

@case("B: small faults that last")
def _():
    for share in (0.04, 0.08, 0.2):
        why = must([(60, DAY, 0.005), (50, DAY, share), (20, DAY, 0.005)], 90, 110, [(1, 60)])
        if why:
            return why

@case("C: everything fails in the night")
def _():
    return must([(60, NIGHT, 0.01), (45, NIGHT, 1.0)], 80, 105, [(1, 60)], range(8))

@case("D: no data")
def _():
    return must([(30, DAY, 0.005), (25, None), (30, DAY, 0.005)], 40, 55, [(1, 36), (56, 85)]) or must([(30, NIGHT, 0.0), (15, None), (5, NIGHT, 0.0)], 40, 45, [(1, 36), (46, 50)])

@case("E: exactly the objective, by day and in the evening")
def _():
    return must([(170, DAY, 0.01)], off=[(1, 170)]) or must([(170, EVENING, 0.01)], off=[(1, 170)], seeds=range(8))

@case("F: one single bad minute")
def _():
    for share in (0.2, 0.6, 1.0):
        for traffic in (DAY, (200, 200)):
            why = must([(50, DAY, 0.005), (1, traffic, share), (50, DAY, 0.005)], off=[(1, 101)])
            if why:
                return why
    return must([(1, DAY, 1.0), (40, DAY, 0.005)], off=[(1, 41)])

@case("G: single failures in the night")
def _():
    return must([(170, NIGHT, 0.02)], off=[(1, 170)], seeds=range(10))

@case("H: single missing minutes")
def _():
    parts = [(12, DAY, 0.005), (1, None), (7, DAY, 0.005), (3, None)] * 5
    why = must(parts, off=[(1, 115)])
    if why:
        return why
    return must([(40, DAY, 0.005)] + [(4, DAY, 0.4), (1, None)] * 4, 47, 60, [(1, 40)])

@case("I: silent again soon after the repair")
def _():
    for share, length in ((1.0, 60), (0.3, 30), (0.05, 60)):
        why = must([(40, DAY, 0.005), (length, DAY, share), (60, DAY, 0.005)], off=[(1, 40), (50 + length, 100 + length)])
        if why:
            return why
    return must([(40, NIGHT, 0.01), (40, NIGHT, 1.0), (40, NIGHT, 0.01)], off=[(90, 120)])

@case("the first minutes of a new service, and no memory between calls")
def _():
    for minutes in ([(0, 0)], [None], [(150, 1)], [(0, 0)] * 30, [None] * 9):
        if alert.wake(list(minutes)):
            return f"somebody is woken for {minutes[:3]} and so on, {len(minutes)} minutes"
    bad = [(150, 0)] * 20 + [(150, 60)] * 8
    good = [(150, 0)] * 28
    if [bool(alert.wake(list(m))) for m in (bad, good, bad, good, good, bad)] != [True, False, True, False, False, True]:
        return "the same minutes gave different answers, depending on earlier calls"

done()
''',
    solution={"alert.py": ALERT_SOL},
    wrong=[
        ("The alert looks at the average of the last five minutes only. A small fault that uses up the whole budget in a week stays under the limit and is never noticed.", {
            "alert.py": ALERT_SOL.replace('''    (30, 0.025, 20),        # B: small and lasting
''', '')}),
        ("Every share counts, no matter how few requests there were. At night one failure among three requests is a third, and somebody is woken for it.", {
            "alert.py": ALERT_DOC + r'''
def wake(minutes):
    if len(minutes) >= 10 and all(m is None for m in minutes[-10:]):
        return True
    for length, limit in ((5, 0.15), (30, 0.025)):
        known = [m for m in minutes[-length:] if m is not None]
        requests, failed = sum(r for r, f in known), sum(f for r, f in known)
        if requests and failed / requests >= limit and failed >= 3:
            return True
    return False
'''}),
        ("Missing data is treated like a quiet minute without failures. When the server dies completely, it sends nothing, and the alert is content.", {
            "alert.py": ALERT_SOL.replace('''    if len(minutes) >= 10 and all(m is None for m in minutes[-10:]):
        return True
''', '')}),
        ("The long look back is used alone. After a repair the bad half hour is still in it, so the phone rings on although everything works.", {
            "alert.py": ALERT_SOL.replace(" and now >= share * 0.6", "")}),
    ],
    questions=[
        ("t1", "The budget is 1 % over 30 days. Suddenly 4 % of the requests fail, all the time. After how many days is the budget of the 30 days used up?", "7.5",
         "The budget is spent four times as fast as planned. 30 / 4 = 7.5 days. So half an hour of patience is fine, and a week is not.", ["30", "7.5", "1"]),
        ("t2", "The alert rang five times each night for nothing. What was the real damage?", "The person stopped trusting it and switched it to silent",
         "An alert that is usually wrong trains people to ignore it. Then it fails on the one night when it is right.",
         ["The phone bill", "The person stopped trusting it and switched it to silent", "The server became slower"]),
    ],
    hints=[
        "Write a recording for each of the nine rules first, and note in which minutes the alert must be on. Then your rule can be judged after every change.",
        "One look back cannot do everything. A short one finds large faults quickly. A long one finds small faults that last. Combine two or three with *or*.",
        "At night a share means little. Ask additionally for a number of failures, for example at least 8.",
        "One single bad minute can carry many failures into an average. What happens if you leave out the worst minute before you calculate?",
        "To become silent soon after a repair, combine the long look back with a short one: it was bad for a while, *and* it is still bad now.",
        "`None` is not (0, 0). Count missing minutes in a rule of their own.",
    ],
    notes="""
    The lab treats an alert as a test with two kinds of errors. The rules pull in opposite directions, so no single limit solves it. Two windows of different length are the usual answer in practice, and the learner arrives at them by necessity.

    Making recordings is the core of the work. A learner who only changes numbers until the visible check is green will fail the held-out recordings. Ask to see the list of recordings.

    The numbers of the solution are not the only right ones. Look for a margin: a limit in the middle between what must ring and what must not. A limit that only just fits will fail by chance.

    A useful question at the end: which of the nine rules would you give up first, and who would have to agree?
    """,
    dims=["testing", "reliability", "requirements"], prereqs=("E12-L04",),
    failure_injection="Recordings with large, small and short faults, quiet nights, missing minutes and repairs, each with several start values.",
    change_request="The pharmacy pays for each minute of data that is stored. One reading a minute for each of 300 servers costs 90 euros a month. Which readings would you keep every minute, which every ten minutes, and which rules would become slower?",
)
