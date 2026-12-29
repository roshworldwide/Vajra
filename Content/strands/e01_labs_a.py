from authoring import lab
from strands.e01_kit import CHECK

lab(
    id="E01-X01", slot="reading", title="What did the tool library really ask for?", family="e01-late-fee-reading",
    skill="request-to-examples", minutes=25,
    objective="Read a short request thread next to a draft program, and separate what is settled, what is open and what was ruled out.",
    ticket="""
    A neighbourhood tool library wants to charge for tools that come back late. The request is in `request.txt`. A colleague wrote a draft in `fees.py` over lunch and says it is finished.

    Mara at the front desk will tell members about the fees on Monday, so a wrong amount will be argued about in person. Before anyone builds more, read both files and answer the questions. Work out each amount by hand first. You do not need to change anything.
    """,
    files={
        "request.txt": """
From: Mara (front desk)
Late tools are a problem. Please charge a late fee.
Hand tools cost 1 per day, and day one is the day after the due date.
It should not get silly, so stop at 10.
If a member could not return a tool because we were closed, they should not
pay for that.

From: Tomas (workshop)
Agree. Power tools should cost more, maybe 3 a day?
A drill that is a week late should hurt a bit.

From: Mara
Yes, 3 a day for power tools.
Let us start simple. No emails and no blocked accounts for now.
""",
        "fees.py": '''
DAILY = {"hand": 1, "power": 3}
CAP = 10


def late_fee(kind, due_day, returned_day, closed_days=()):
    """Days are whole numbers, counted from the start of the year."""
    if returned_day <= due_day:
        return 0
    late = returned_day - due_day
    closed = 0
    for day in closed_days:
        if due_day < day <= returned_day:
            closed += 1
    fee = (late - closed) * DAILY[kind]
    if fee > CAP:
        fee = CAP
    return fee
''',
        "desk.py": '''
from fees import late_fee


def line(member, tool, kind, due_day, returned_day, closed_days=()):
    """The sentence Mara reads out at the desk."""
    fee = late_fee(kind, due_day, returned_day, closed_days)
    if fee == 0:
        return f"{member}: {tool} is back, nothing to pay"
    return f"{member}: {tool} is back, please pay {fee}"


if __name__ == "__main__":
    print(line("Ines", "hand saw", "hand", 40, 43))
    print(line("Omar", "drill", "power", 40, 44))
    print(line("Lea", "chisel", "hand", 40, 42, closed_days=(41,)))
''',
    },
    editable=[], visible=None, heldout=None, solution={}, wrong=[],
    questions=[
        ("q1", "`desk.py` prints three lines when it runs. What amount does the draft ask Omar to pay for the drill?", "10",
         "Omar is 44 − 40 = 4 days late. 4 · 3 = 12, and the draft limits every fee to 10.", ["3", "4", "10", "12"]),
        ("q2", "Mara wrote “stop at 10” before power tools came up. Which example shows that the limit for power tools is still open?",
         "A power tool 4 days late: 10 or 12?",
         "4 days cost 12 without a limit and 10 with it, so the two readings differ here. At 3 days the fee is 9 in both readings. For hand tools Mara already settled the limit.",
         ["A power tool 3 days late: 9 or 10?", "A power tool 4 days late: 10 or 12?", "A hand tool 12 days late: 10 or 12?", "A power tool returned on time: 0 or 3?"]),
        ("q3", "A chisel (hand tool) is due on day 40. The library is closed on day 40 and open again on day 41, when the member brings it back. What does the draft charge?", "1",
         "`due_day < day` leaves out day 40 itself, so no closed day is subtracted and one late day costs 1. The member could not have returned it on the due date, so this contradicts what Mara asked for.",
         ["0", "1", "2", "10"]),
        ("q4", "Which of these did the thread rule out for now?", "Emailing a member whose drill is late",
         "Mara wrote “No emails and no blocked accounts for now”. That makes both of them agreed non-goals. The other options are part of the request.",
         ["Charging nothing for closed days", "Emailing a member whose drill is late", "A higher daily price for power tools", "A limit on the fee for a hand tool"]),
        ("q5", "Tomas wrote “A drill that is a week late should hurt a bit.” What is that sentence worth as an acceptance example?",
         "Nothing yet: it has an input but no amount",
         "An acceptance example needs an exact outcome. “Hurt a bit” fits 10 and 21, which are the two amounts still under discussion.",
         ["It settles the fee at 21", "It settles the fee at 10", "Nothing yet: it has an input but no amount", "It proves that the limit is wrong"]),
        ("q6", "Which question would waste Mara's time because the thread already answers it?",
         "A tool comes back one day after the due date. Is that day charged?",
         "“Day one is the day after the due date” settles it. The other three have no answer in the thread.",
         ["A drill is 7 days late. Is it 10 or 21?", "A tool comes back one day after the due date. Is that day charged?",
          "The library was closed on the due date itself. Does the member pay for the next day?", "A tool is due on Friday and never comes back. When do we stop waiting?"]),
    ],
    hints=[
        "Make two lists while you read `request.txt`: sentences that contain an exact number, and sentences that contain a feeling.",
        "For each amount, first count the late days on paper. Then multiply. Then apply the limit. Keep the three steps apart.",
        "Look closely at `due_day < day <= returned_day`. Which closed day would matter to a member but is left out by this condition?",
        "An example shows an open question only if two readings give different numbers for it. Work out both numbers for each option.",
    ],
    notes="""
    The draft is not bad code. It settles two questions silently: the limit applies to power tools, and a closed due date does not count. The learner should notice that both came from the author and not from Mara.

    q2 is the core. A strong answer computes both readings and sees that 3 days (9 against 9) proves nothing, while 4 days (10 against 12) does. If the learner picks the hand tool, ask which sentence of the thread settles it.

    Good follow-up talk: write the message to Mara. It should contain two inputs with two outcomes each, and no general request to “clarify”.
    """,
    dims=["requirements", "communication"],
    change_request="Mara answers: the limit is 10 for hand tools and 25 for power tools, and a closed due date moves the due date to the next open day. Write the three examples you would add before you touch the code.",
    recovery="Nothing can break here. Reread `request.txt` from the top and mark who said what.",
)

lab(
    id="E01-X02", slot="implement", title="Someone cancelled the pottery class", family="e01-waitlist-slice",
    skill="smallest-useful-slice", minutes=30,
    objective="Build one small behaviour from an example table, end to end, and leave the agreed extras out.",
    ticket="""
    A pottery studio takes 8 people per class and keeps a waiting list on paper. When somebody cancels, the desk has to work out who gets the free seat. Last month they phoned the wrong person. Twice, a mistyped name let somebody in although no seat was free.

    The wishes were long: text messages, priority for members, monthly statistics. The studio agreed to start with one thing. **When a booked person cancels, the first person on the waiting list gets the seat, and the desk sees who it was.**

    Finish `cancel` in `waitlist.py`. The agreed examples are in `examples.txt`. `desk.py` already calls your function and prints the result. Leave everything in the “later” list alone.
    """,
    files={
        "examples.txt": """
Agreed with the studio on 4 May.

booked     waiting    who cancels   booked after   waiting after   moved
Ana, Bo    Cy, Dev    Ana           Bo, Cy         Dev             Cy
Ana        nobody     Ana           nobody         nobody          nobody
Ana        Cy, Dev    Dev           Ana            Cy              nobody

A name that is on neither list changes nothing. The desk will retype it.

Later, not now: text messages, priority for members, statistics.
""",
        "waitlist.py": '''
def cancel(booked, waiting, name):
    """Remove `name` and fill a free seat from the waiting list.

    booked and waiting are lists of names, first come first.
    Returns three things: the new booked list, the new waiting list,
    and the name that moved into the class (None if nobody did).
    """
    new_booked = [person for person in booked if person != name]
    return new_booked, waiting, None
''',
        "desk.py": '''
from waitlist import cancel


def show(names):
    return ", ".join(names) if names else "nobody"


def handle(booked, waiting, name):
    """Everything the desk sees after one cancellation, as a list of lines."""
    new_booked, new_waiting, moved = cancel(booked, waiting, name)
    lines = [
        f"before: {show(booked)} (waiting: {show(waiting)})",
        f"after:  {show(new_booked)} (waiting: {show(new_waiting)})",
    ]
    if moved is not None:
        lines.append(f"phone {moved}: a seat is free")
    return lines


if __name__ == "__main__":
    print("\\n".join(handle(["Ana", "Bo"], ["Cy", "Dev"], "Ana")))
''',
    },
    editable=["waitlist.py"],
    visible=CHECK + r'''
def go(booked, waiting, name):
    from waitlist import cancel
    b, w, moved = cancel(list(booked), list(waiting), name)
    return list(b), list(w), moved


check("a booked person cancels and the first in line moves up",
      lambda: differs(go(["Ana", "Bo"], ["Cy", "Dev"], "Ana"), (["Bo", "Cy"], ["Dev"], "Cy")))
check("nobody is waiting",
      lambda: differs(go(["Ana"], [], "Ana"), ([], [], None)))
check("a waiting person gives up their place",
      lambda: differs(go(["Ana"], ["Cy", "Dev"], "Dev"), (["Ana"], ["Cy"], None)))
finish()
''',
    heldout=CHECK + r'''
def go(booked, waiting, name):
    from waitlist import cancel
    b, w, moved = cancel(list(booked), list(waiting), name)
    return list(b), list(w), moved


def typo():
    return differs(go(["Ana", "Bo"], ["Cy"], "Anna"), (["Ana", "Bo"], ["Cy"], None))


def first_waiting_leaves():
    return differs(go(["Ana"], ["Cy", "Dev"], "Cy"), (["Ana"], ["Dev"], None))


def desk_lines():
    from desk import handle
    got = handle(["Ana", "Bo"], ["Cy", "Dev"], "Bo")
    want = ["before: Ana, Bo (waiting: Cy, Dev)", "after:  Ana, Cy (waiting: Dev)", "phone Cy: a seat is free"]
    return differs(got, want, "the desk output")


def desk_typo():
    from desk import handle
    got = handle(["Ana"], ["Cy"], "Zed")
    return differs(got, ["before: Ana (waiting: Cy)", "after:  Ana (waiting: Cy)"], "the desk output")


def every_small_case():
    from itertools import permutations
    names = ["A", "B", "C", "D"]
    for size in range(5):
        for order in permutations(names, size):
            for cut in range(size + 1):
                booked, waiting = list(order[:cut]), list(order[cut:])
                for name in names:
                    b, w, moved = go(booked, waiting, name)
                    left = [p for p in booked + waiting if p != name]
                    seats = len(booked) if waiting or name not in booked else len(booked) - 1
                    if b + w != left or len(b) != seats:
                        return f"booked {booked}, waiting {waiting}, {name} cancels: got {b} and {w}"
                    want = waiting[0] if name in booked and waiting else None
                    if moved != want:
                        return f"booked {booked}, waiting {waiting}, {name} cancels: moved is {moved!r}, expected {want!r}"


check("a mistyped name changes nothing", typo)
check("the first person on the waiting list gives up", first_waiting_leaves)
check("the desk sees before, after and whom to phone", desk_lines)
check("the desk is not told to phone anyone after a typo", desk_typo)
check("order and seat count are right for every small class", every_small_case)
finish()
''',
    solution={"waitlist.py": '''
def cancel(booked, waiting, name):
    """Remove `name` and fill a free seat from the waiting list.

    booked and waiting are lists of names, first come first.
    Returns three things: the new booked list, the new waiting list,
    and the name that moved into the class (None if nobody did).
    """
    new_booked = [person for person in booked if person != name]
    new_waiting = [person for person in waiting if person != name]
    moved = None
    if name in booked and new_waiting:
        moved = new_waiting[0]
        new_booked.append(moved)
        new_waiting = new_waiting[1:]
    return new_booked, new_waiting, moved
'''},
    wrong=[
        ("changes the caller's lists, so the desk prints a wrong “before” line", {"waitlist.py": '''
def cancel(booked, waiting, name):
    moved = None
    if name in booked:
        booked.remove(name)
        if waiting:
            moved = waiting.pop(0)
            booked.append(moved)
    elif name in waiting:
        waiting.remove(name)
    return booked, waiting, moved
'''}),
        ("fills a seat for a mistyped name", {"waitlist.py": '''
def cancel(booked, waiting, name):
    if name in waiting:
        return booked, [p for p in waiting if p != name], None
    new_booked = [p for p in booked if p != name]
    if not waiting:
        return new_booked, [], None
    return new_booked + [waiting[0]], waiting[1:], waiting[0]
'''}),
    ],
    hints=[
        "There are four situations: the name is booked and someone waits, booked and nobody waits, only waiting, or unknown. Write down the expected result for each.",
        "A seat becomes free in only one way. Which list must contain the name for that?",
        "Build new lists instead of changing the ones you were given. `desk.py` prints the old lists after it has called you.",
        "Take the name out of both lists first. Then ask: was the name booked, and is anybody still waiting? Only then move one person.",
        "`if name in booked and new_waiting:` guards the move. Inside it, remember `new_waiting[0]`, append it to the booked list, and keep `new_waiting[1:]`.",
    ],
    notes="""
    The first visible check looks like the whole task. The third example is the one that shapes the code: leaving the waiting list frees no seat. The typo case is in the ticket as a story and in `examples.txt` as one sentence. A learner who only reads the table will miss it.

    Mutating the arguments passes all visible checks because they pass copies. `desk.py` shows the damage: the “before” line prints the state after the change. Returning the same list object for an unknown name is fine as long as nothing is changed.

    Any extra feature, such as a member priority flag, is a sign that the learner built the wish list and not the slice.
    """,
    dims=["requirements", "correctness"],
    questions=[("p1", "Before you run anything: Dev is on the waiting list and cancels. How many people should the desk phone?", "0",
                "Dev had no seat, so no seat became free.", ["0", "1", "2"])],
    change_request="The studio now sells pairs of seats: “Ana and guest” takes two places. Which of your four situations changes, and what question do you ask before you write code?",
    recovery="Put the original `waitlist.py` back and rerun the visible check. The first and third checks should fail and the second should pass.",
)

lab(
    id="E01-X03", slot="repair", title="Free shipping and the 25 kilogram parcel", family="e01-shipping-decisions",
    skill="rule-conflicts", minutes=40,
    objective="Follow a decision log in which later entries replace earlier ones, and make the program match the decisions that are in force today.",
    ticket="""
    The warehouse of a small garden shop is losing money. Yesterday a customer ordered soil for 62.00, the parcel weighed 25 kg, and the checkout charged nothing for shipping. The courier billed the shop 8.00 for handling.

    To reproduce it, run `python3 checkout.py`. The three original rules are in `rules.txt`. They contradict each other in places, and the owner settled those cases in `decisions.txt` over the last month. The code was last touched on 3 March.

    Bring `shipping.py` in line with every decision that is still in force. Do not change the amounts for orders that no decision mentions. `checkout.py` belongs to another team, so leave it as it is.
    """,
    files={
        "rules.txt": """
R1  Standard shipping costs 5.00. Express shipping costs 12.00.
R2  Orders of 50.00 or more ship free.
R3  Parcels over 20 kg pay a handling charge of 8.00.
""",
        "decisions.txt": """
Newest entry last.

D1  2 March. Question: an order of 50.00 or more weighs over 20 kg.
    R2 says free, R3 says 8.00. Which one wins?
    Decision: R2 wins, everything is free.

D2  9 March. Question: is the standard fee charged on 50.00 exactly?
    Decision: no. R2 says "or more" and means it.

D3  16 March. The courier now bills us for every heavy parcel.
    Decision: replaces D1. Free shipping removes the 5.00 standard fee and
    nothing else. The handling charge is always paid.

D4  23 March. Question: an order of 50.00 or more is sent by express.
    Decision: the customer pays the difference to standard shipping, 7.00.

D5  30 March. Question: a 60.00 order with a 15.00 voucher. Free or not?
    Decision: not free. What counts is the amount after the voucher.
""",
        "shipping.py": '''
STANDARD = 500
EXPRESS = 1200
HANDLING = 800
FREE_FROM = 5000
HEAVY_ABOVE_KG = 20


def shipping_cents(goods_cents, voucher_cents, weight_kg, express):
    """What the customer pays for shipping, in cents."""
    if goods_cents >= FREE_FROM:
        return 0
    fee = EXPRESS if express else STANDARD
    if weight_kg > HEAVY_ABOVE_KG:
        fee += HANDLING
    return fee
''',
        "checkout.py": '''
from shipping import shipping_cents


def money(cents):
    return f"{cents // 100}.{cents % 100:02d}"


def summary(goods_cents, voucher_cents=0, weight_kg=1, express=False):
    """The lines a customer sees before paying."""
    shipping = shipping_cents(goods_cents, voucher_cents, weight_kg, express)
    lines = [f"Goods     {money(goods_cents)}"]
    if voucher_cents:
        lines.append(f"Voucher  -{money(voucher_cents)}")
    lines.append("Shipping  free" if shipping == 0 else f"Shipping  {money(shipping)}")
    lines.append(f"Total     {money(goods_cents - voucher_cents + shipping)}")
    return lines


if __name__ == "__main__":
    print("\\n".join(summary(6200, weight_kg=25)))
''',
    },
    editable=["shipping.py"],
    visible=CHECK + r'''
def ship(*order):
    from shipping import shipping_cents
    return shipping_cents(*order)


check("62.00 of soil at 25 kg pays the handling charge", lambda: differs(ship(6200, 0, 25, False), 800, "shipping"))
check("62.00 at 3 kg is still free", lambda: differs(ship(6200, 0, 3, False), 0, "shipping"))
check("20.00 at 3 kg still pays the standard fee", lambda: differs(ship(2000, 0, 3, False), 500, "shipping"))
finish()
''',
    heldout=CHECK + r'''
def ship(*order):
    from shipping import shipping_cents
    return shipping_cents(*order)


def table(rows):
    def run():
        for order, want in rows:
            got = ship(*order)
            if got != want:
                goods, voucher, kg, express = order
                return (f"goods {goods / 100:.2f}, voucher {voucher / 100:.2f}, {kg} kg, "
                        f"{'express' if express else 'standard'}: got {got}, expected {want} cents")
    return run


def screen():
    from checkout import summary
    got = summary(6000, voucher_cents=1500, weight_kg=21, express=True)
    return differs(got, ["Goods     60.00", "Voucher  -15.00", "Shipping  20.00", "Total     65.00"], "the checkout screen")


check("decision D2: 50.00 exactly is free, 49.99 is not", table([((5000, 0, 1, False), 0), ((4999, 0, 1, False), 500)]))
check("decision D3: heavy parcels always pay handling", table([((5000, 0, 21, False), 800), ((90000, 0, 40, False), 800)]))
check("rule R3: 20 kg is not over 20 kg", table([((5000, 0, 20, False), 0), ((1000, 0, 20, False), 500), ((1000, 0, 21, False), 1300)]))
check("decision D4: express costs the difference", table([((5000, 0, 1, True), 700), ((8000, 0, 30, True), 1500)]))
check("decision D5: the voucher counts first", table([((6000, 1500, 1, False), 500), ((6000, 1000, 1, False), 0), ((6000, 1001, 1, True), 1200)]))
check("orders no decision mentions keep their amounts", table([((1000, 0, 1, True), 1200), ((1000, 0, 25, True), 2000), ((0, 0, 1, False), 500)]))
check("the customer sees the right summary", screen)
finish()
''',
    solution={"shipping.py": '''
STANDARD = 500
EXPRESS = 1200
HANDLING = 800
FREE_FROM = 5000
HEAVY_ABOVE_KG = 20


def shipping_cents(goods_cents, voucher_cents, weight_kg, express):
    """What the customer pays for shipping, in cents. Follows decisions D2 to D5."""
    fee = EXPRESS if express else STANDARD
    if goods_cents - voucher_cents >= FREE_FROM:
        fee -= STANDARD
    if weight_kg > HEAVY_ABOVE_KG:
        fee += HANDLING
    return fee
'''},
    wrong=[
        ("repairs only the parcel from the ticket", {"shipping.py": '''
STANDARD = 500
EXPRESS = 1200
HANDLING = 800
FREE_FROM = 5000


def shipping_cents(goods_cents, voucher_cents, weight_kg, express):
    handling = HANDLING if weight_kg > 20 else 0
    if goods_cents >= FREE_FROM:
        return handling
    return (EXPRESS if express else STANDARD) + handling
'''}),
        ("follows D3 to D5 but makes express free from 50.00, then adds 7.00 on heavy parcels only", {"shipping.py": '''
STANDARD = 500
EXPRESS = 1200
HANDLING = 800


def shipping_cents(goods_cents, voucher_cents, weight_kg, express):
    free = goods_cents - voucher_cents >= 5000
    heavy = weight_kg > 20
    fee = 0 if free else (EXPRESS if express else STANDARD)
    if heavy:
        fee += HANDLING
        if free and express:
            fee += EXPRESS - STANDARD
    return fee
'''}),
    ],
    hints=[
        "Read `decisions.txt` from the bottom to the top. Which entry says that it replaces another one?",
        "Make a table with three yes/no columns: 50.00 or more after the voucher, over 20 kg, express. It has 8 rows. Fill in the amount for each one by hand.",
        "The early `return 0` answers before the other rules are asked. That is how the conflict was hidden.",
        "D3 says exactly what “free” removes: the 5.00 standard fee and nothing else. Try to read D4 with the same sentence.",
        "Start with the fee for the chosen speed. Subtract the standard fee if the order qualifies. Add handling if it is heavy. No branch needs to know about another.",
    ],
    notes="""
    The neat observation is that D3 and D4 are one rule. If “free” means “minus 5.00”, then express at 50.00 costs 12.00 − 5.00 = 7.00 without a special case. A learner who writes four nested branches can also pass, and should be asked to explain the fifth decision in that structure.

    The common wrong turn is to repair the reported parcel and stop. The ticket asks for every decision in force. A second one is to follow D1, because it is the entry that names the reported situation most directly.

    Alternative: a lookup table with 8 entries. It is honest and easy to review, but it hides the reason for each number.
    """,
    dims=["requirements", "correctness", "communication"],
    questions=[
        ("p1", "Which entry in `decisions.txt` is no longer in force?", "D1", "D3 says “replaces D1”. The code still behaves as D1 asks.", ["D1", "D2", "D4", "D5"]),
        ("p2", "Before you change the code: what should a 60.00 order with a 15.00 voucher pay for standard shipping at 2 kg, in cents?", "500",
         "After the voucher 45.00 remain. That is below 50.00, so the standard fee applies.", ["0", "500", "700", "1200"]),
    ],
    change_request="A new entry arrives: “D6: members never pay the standard fee, whatever the amount.” Decide what a member with a heavy express parcel pays, and say which older decision you used to answer it.",
    recovery="Restore `shipping.py`. The first visible check should fail and the other two should pass. Then change one line at a time.",
)
