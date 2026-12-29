"""E10 labs X01-X03: reading a permission matrix, deny by default, hiding synthetic secrets in a log."""
from authoring import lab
from strands.e05_harness import HARNESS

lab(
    id="E10-X01", slot="reading", title="Who can read the mentor's notes?", family="e10-matrix-reading", skill="permission-matrix", minutes=25,
    objective="Compare a written permission table with the code, and find every place where the code allows more than was agreed.",
    ticket="""
    A youth centre has a small app. Mentors write notes after each meeting, and some notes are very personal. The centre agreed on a table that says who may do what. Ben is sixteen. Last week somebody in the kitchen repeated a sentence from the notes about Ben. That person has never been Ben's mentor.

    Nobody has broken into anything. The app gave the notes away by itself. Read the agreed table and the code, and compare them line by line. Everything here is invented: the people, the notes and the numbers. Answer on paper first, then try the calls in `try_it.py`.
    """,
    files={
        "rules.txt": r'''
Who may do what. Agreed on 3 March.

                       youth       mentor                  office
read a profile         own only    the people they mentor  everybody
read meeting notes     own only    the people they mentor  nobody
write meeting notes    no          the people they mentor  no
change a phone number  own only    no                      everybody

Whatever is not in this table is forbidden.
''',
        "people.py": r'''
"""Invented people. A youth has one mentor."""
PEOPLE = {
    "ada": {"role": "youth", "mentor": "max", "phone": "555-0101"},
    "ben": {"role": "youth", "mentor": "mia", "phone": "555-0102"},
    "max": {"role": "mentor"},
    "mia": {"role": "mentor"},
    "olu": {"role": "office"},
    "gil": {"role": "guest"},            # new since May
}
NOTES = {"ada": "Wants to change school.", "ben": "Sleeps badly since the move."}
LOG = []                                 # the kitchen computer shows the last lines of this log


class Denied(Exception):
    pass
''',
        "app.py": r'''
"""What the buttons of the app do. `user` is logged in, `target` is the person on the page."""
from people import LOG, NOTES, PEOPLE, Denied


def read_profile(user, target):
    is_mentor = PEOPLE[target].get("mentor") == user
    if user == target or is_mentor or PEOPLE[user]["role"] == "office":
        return PEOPLE[target]
    raise Denied


def read_notes(user, target):
    if PEOPLE[user]["role"] == "youth" and user != target:
        raise Denied
    LOG.append(f"{user} opened the notes of {target}: {NOTES[target]}")
    return NOTES[target]


def write_notes(user, target, text):
    if PEOPLE[user]["role"] != "mentor":
        raise Denied
    NOTES[target] = text


def change_phone(user, target, phone):
    allowed = {"youth": user == target, "office": True}
    if not allowed.get(PEOPLE[user]["role"], False):
        raise Denied
    PEOPLE[target]["phone"] = phone
''',
        "try_it.py": r'''
"""A place to test a prediction."""
import app
from people import LOG, Denied

for user, target in (("ada", "ada"), ("ada", "ben"), ("max", "ada")):
    try:
        print(f"{user} reads the notes of {target}:", app.read_notes(user, target))
    except Denied:
        print(f"{user} reads the notes of {target}: denied")
print("log:", LOG)
''',
    },
    editable=[], visible=None, heldout=None, solution={}, wrong=[],
    questions=[
        ("q1", "Max is Ada's mentor. What happens when Max opens Ben's notes, and what does the table say?", "The code shows them, the table forbids it",
         "`read_notes` refuses only other youths. It never asks whether Max is the mentor of Ben.", ["The code shows them, the table allows it", "The code shows them, the table forbids it", "The code refuses, the table forbids it"]),
        ("q2", "How many of the six people can open Ada's notes in the app?", "5",
         "Only Ben is refused. Ada, Max, Mia, Olu and Gil get the text. By the table it should be two: Ada and Max.", ["2", "3", "5", "6"]),
        ("q3", "The role guest was added in May, and nobody wrote rules for it. Which function gives Gil something about Ada?", "read_notes",
         "It lists who is refused, so everybody else is let in. The other three say who is allowed, so an unknown role gets nothing about Ada.", ["read_profile", "read_notes", "write_notes", "change_phone"]),
        ("q4", "Mia writes a note about Ada. What do the code and the table say?", "The code allows it, the table forbids it",
         "The function checks the role and not the relation. Being *a* mentor is not the same as being *Ada's* mentor.", ["Both allow it", "The code allows it, the table forbids it", "Both forbid it"]),
        ("q5", "Mia, Ben's own mentor, opens Ben's notes. Nothing is wrong with that. How can the sentence reach the kitchen?", "The log contains the text of the note",
         "The log line was meant to show who opened what. It copies the note itself to a place with other readers.", ["The log contains the text of the note", "read_profile returns the notes", "The note is saved twice"]),
        ("q6", "Which function follows the table completely?", "change_phone",
         "A youth changes only the own number, the office changes every number, and all other roles get the answer no by default. `read_profile` is close, but it also lets a guest read the own page, which the table does not mention.",
         ["read_notes", "write_notes", "change_phone"]),
    ],
    hints=[
        "Make a table with the six people as rows and the function `read_notes` as one column. Write yes or no for each, only from the code.",
        "Read each `if` aloud. Does it say who may enter, or who may not?",
        "The table has two kinds of entry: a role, and a relation between two people. Look for the place where each relation is checked.",
        "Follow the text of a note through the program. Name every place where a copy of it ends up.",
    ],
    notes="""
    Three patterns are worth naming. `read_notes` lists the forbidden ones, so each new role is allowed by accident. This is *allow by default*. `write_notes` checks the role and forgets the relation. And the log is a second way out that no permission check guards.

    q2 is the core. The learner has to fill in a whole column and not only the case of the ticket. A good follow-up: let the learner say how a test could go through all roles, all actions and all pairs of people, since the numbers are small.

    Some learners will notice that `read_profile` returns the complete record. Whether a mentor needs the phone number is a question of data minimisation, which comes in the next lesson.
    """,
    dims=["requirements", "correctness", "communication"], prereqs=("E10-L01",),
)

GUARD_DOC = r'''
"""Who may do what with the instruments of a music school.

may(user, action, instrument) returns True or False.

    user         {"name": "Kim", "role": "student", "active": True}
    instrument   {"id": 7, "borrower": "Kim", "teacher": "Lee"}
                 borrower: who has it at home. teacher: who is responsible for it.
                 Both may be None.

                 student            teacher                 keeper
    look         always             always                  always
    borrow       if it is free      if it is free           never
    give_back    if they have it    if they have it         always
    repair       never              if they are responsible always
    sell         never              never                   always

    "if it is free" means that borrower is None.

An account that is not active may do nothing. Neither may an unknown role, and nobody may do
an unknown action. If something is missing in the data, the answer is no. The function never
raises an exception and changes nothing.
"""

'''

lab(
    id="E10-X02", slot="implement", title="The cello that anybody could sell", family="e10-deny-by-default", skill="permission-matrix", minutes=30,
    objective="Turn a permission table into data and one short function that answers no whenever it is not sure.",
    ticket="""
    A music school lends out 140 instruments. In spring somebody pressed the wrong button and sold a cello in the app, for 0 euros. The person was a student. The buttons were hidden for students on the website, but not in the phone app, and nothing behind the buttons checked who was asking.

    The school has now written down who may do what. The table is at the top of `guard.py`. Write the function `may`, which every button and every other way into the system will ask. It must say no to everything that the table does not clearly allow. That includes roles that somebody will invent next year, accounts that were closed, and records with missing fields.
    """,
    files={
        "guard.py": GUARD_DOC + r'''
def may(user, action, instrument):
    return True
''',
        "demo.py": r'''
"""Print the whole table as the function sees it."""
from guard import may

free = {"id": 1, "borrower": None, "teacher": "Lee"}
at_home = {"id": 2, "borrower": "Kim", "teacher": "Lee"}
people = [{"name": "Kim", "role": "student", "active": True}, {"name": "Lee", "role": "teacher", "active": True},
          {"name": "Ola", "role": "keeper", "active": True}]

for action in ("look", "borrow", "give_back", "repair", "sell"):
    for title, instrument in (("free", free), ("with Kim", at_home)):
        row = [f"{person['name']}: {'yes' if may(person, action, instrument) else 'no':3}" for person in people]
        print(f"{action:10} {title:9}", "  ".join(row))
''',
    },
    editable=["guard.py"],
    visible=HARNESS + r'''
guard = use("guard")
KIM = {"name": "Kim", "role": "student", "active": True}
OLA = {"name": "Ola", "role": "keeper", "active": True}
CELLO = {"id": 7, "borrower": None, "teacher": "Lee"}

@case("a student cannot sell, a keeper can")
def _():
    got = guard.may(KIM, "sell", CELLO), guard.may(OLA, "sell", CELLO)
    if got != (False, True):
        return f"student and keeper: {got}"

@case("a student borrows a free cello and gives back only the own one")
def _():
    mine, other = {**CELLO, "borrower": "Kim"}, {**CELLO, "borrower": "Lee"}
    got = [guard.may(KIM, "borrow", CELLO), guard.may(KIM, "borrow", other), guard.may(KIM, "give_back", mine), guard.may(KIM, "give_back", other)]
    if got != [True, False, True, False]:
        return f"borrow free, borrow taken, give back own, give back other: {got}"

@case("a closed account may do nothing")
def _():
    if guard.may({**OLA, "active": False}, "sell", CELLO) is not False:
        return "a keeper who left the school can still sell"

done()
''',
    heldout=HARNESS + r'''
import copy
guard = use("guard")
ACTIONS = ["look", "borrow", "give_back", "repair", "sell"]

def table(role, action, name, borrower, teacher):
    """The agreed table once more, as a checker would write it."""
    if role == "keeper":
        return action != "borrow"
    if role not in ("student", "teacher"):
        return False
    if action == "look":
        return True
    if action == "borrow":
        return borrower is None
    if action == "give_back":
        return borrower == name
    if action == "repair":
        return role == "teacher" and teacher == name
    return False

for role in ("student", "teacher", "keeper"):
    @case(f"every line of the table for the role {role}")
    def _():
        for action in ACTIONS:
            for borrower in (None, "Kim", "Lee"):
                for teacher in (None, "Kim", "Lee"):
                    user = {"name": "Kim", "role": role, "active": True}
                    thing = {"id": 7, "borrower": borrower, "teacher": teacher}
                    got, want = guard.may(user, action, thing), table(role, action, "Kim", borrower, teacher)
                    if got is not want:
                        return f"Kim, {role}, wants to {action}, borrower {borrower}, teacher {teacher}: should be {want}, got {got!r}"

@case("unknown roles and unknown actions get a no")
def _():
    thing = {"id": 7, "borrower": None, "teacher": "Kim"}
    for role in ("guest", "Keeper", "", None, "admin", ["keeper"]):
        for action in ACTIONS:
            got = guard.may({"name": "Kim", "role": role, "active": True}, action, thing)
            if got is not False:
                return f"role {role!r}, action {action}: got {got!r}"
    for role in ("student", "teacher", "keeper"):
        for action in ("paint", "SELL", "", None, ["sell"]):
            got = guard.may({"name": "Kim", "role": role, "active": True}, action, thing)
            if got is not False:
                return f"role {role}, unknown action {action!r}: got {got!r}"

@case("active must be exactly True")
def _():
    thing = {"id": 7, "borrower": None, "teacher": "Kim"}
    for user in ({"name": "Kim", "role": "keeper"}, {"name": "Kim", "role": "keeper", "active": None}, {"name": "Kim", "role": "keeper", "active": "no"}):
        got = guard.may(user, "sell", thing)
        if got is not False:
            return f"{user} may sell: got {got!r}"

@case("two missing names do not count as equal")
def _():
    got = [guard.may({"role": "student", "active": True}, "give_back", {"id": 7, "teacher": "Lee"}),
           guard.may({"name": None, "role": "student", "active": True}, "give_back", {"id": 7, "borrower": None, "teacher": None}),
           guard.may({"role": "teacher", "active": True}, "repair", {"id": 7, "borrower": None})]
    if got != [False] * 3:
        return f"a user without a name, an instrument without borrower or teacher: {got}"

@case("a missing field never means free")
def _():
    got = guard.may({"name": "Kim", "role": "student", "active": True}, "borrow", {"id": 7, "teacher": "Lee"})
    if got is not False:
        return "the record does not say whether the instrument is free, but it can be borrowed"

@case("strange input gives a no and no exception")
def _():
    good_user, good_thing = {"name": "Kim", "role": "keeper", "active": True}, {"id": 7, "borrower": None, "teacher": None}
    for user, thing in ((None, good_thing), ({}, good_thing), ("Kim", good_thing), (good_user, None), ({"role": {}}, good_thing)):
        try:
            got = guard.may(user, "sell", thing)
        except Exception as e:
            return f"may({user!r}, 'sell', {thing!r}) raised {type(e).__name__}. A caller that forgets to catch it may go on"
        if got is not False:
            return f"may({user!r}, 'sell', {thing!r}) gave {got!r}"

@case("nothing is changed")
def _():
    user, thing = {"name": "Kim", "role": "student", "active": True}, {"id": 7, "borrower": None, "teacher": None}
    before = copy.deepcopy((user, thing))
    for action in ACTIONS:
        guard.may(user, action, thing)
    if (user, thing) != before:
        return "asking has changed the data"

done()
''',
    solution={"guard.py": GUARD_DOC + r'''
def always(user, instrument):
    return True


def is_free(user, instrument):
    return "borrower" in instrument and instrument["borrower"] is None


def has_it(user, instrument):
    return bool(user.get("name")) and instrument.get("borrower") == user["name"]


def is_responsible(user, instrument):
    return bool(user.get("name")) and instrument.get("teacher") == user["name"]


# Only what is allowed stands here. Everything else is a no.
ALLOWED = {
    "student": {"look": always, "borrow": is_free, "give_back": has_it},
    "teacher": {"look": always, "borrow": is_free, "give_back": has_it, "repair": is_responsible},
    "keeper": {"look": always, "give_back": always, "repair": always, "sell": always},
}


def may(user, action, instrument):
    if type(user) is not dict or type(instrument) is not dict or user.get("active") is not True:
        return False
    role = user.get("role")
    if type(role) is not str or type(action) is not str:
        return False
    condition = ALLOWED.get(role, {}).get(action)
    return condition is not None and condition(user, instrument)
'''},
    wrong=[
        ("The function lists what students and teachers may not do. A role that nobody has thought of, such as a guest, is not on the list and may do everything.", {"guard.py": GUARD_DOC + r'''
def may(user, action, instrument):
    if user.get("active") is not True:
        return False
    name, role = user.get("name"), user.get("role")
    if role in ("student", "teacher"):
        if action == "sell" or (action == "repair" and (role == "student" or instrument.get("teacher") != name)):
            return False
        if action == "give_back" and instrument.get("borrower") != name:
            return False
    if action == "borrow" and (role == "keeper" or instrument.get("borrower") is not None):
        return False
    return True
'''}),
        ("The comparison of two missing names gives True. A user without a name may give back an instrument that nobody has borrowed.", {"guard.py": GUARD_DOC + r'''
def may(user, action, instrument):
    if type(user) is not dict or type(instrument) is not dict or user.get("active") is not True:
        return False
    role, name = user.get("role"), user.get("name")
    if role == "keeper":
        return action in ("look", "give_back", "repair", "sell")
    if role not in ("student", "teacher"):
        return False
    if action == "look":
        return True
    if action == "borrow":
        return "borrower" in instrument and instrument["borrower"] is None
    if action == "give_back":
        return instrument.get("borrower") == name
    return action == "repair" and role == "teacher" and instrument.get("teacher") == name
'''}),
    ],
    questions=[("p1", "Next year the school adds the role *parent* and forgets to change the function. What should a parent be able to do?", "nothing",
                "A forgotten rule should cause a question at the desk, and not a sold cello.", ["look only", "the same as a student", "nothing"])],
    hints=[
        "Start with `return False` and add only what the table allows. What does an unknown role get now, without any extra line?",
        "The table has three kinds of entry: never, always, and a condition. Which conditions occur? There are three.",
        "Try a dictionary of dictionaries: first the role, then the action, then a small function that checks the condition.",
        "`None == None` is True in Python. When could both the name and the borrower be None?",
        "`instrument.get(\"borrower\")` gives None for *free* and also for *missing*. The contract treats them differently. How can you tell them apart?",
    ],
    notes="""
    The lab is about the direction of the question. A list of permissions fails safely: what is missing is forbidden. A list of prohibitions fails openly.

    The table as data has a second advantage: one can print it and compare it with the agreement. A chain of `if` with the same behaviour is equally correct.

    Two details separate careful solutions. Two missing names are equal for Python. And a missing field is not the same as an empty one. Both come from real data, for example after an import. An exception would also stop the action, but only if every caller handles it well. The contract asks for a plain no.
    """,
    dims=["requirements", "correctness", "design"], prereqs=("E10-L01",),
    failure_injection="Unknown roles and actions, missing names, missing fields and values of the wrong type.",
    change_request="A teacher who is away may name a substitute for two weeks. Add this to the table first. What must happen on the first day after the two weeks if nobody does anything?",
)

LOGBOOK_DOC = r'''
"""The log of a home energy monitor. Users send this file to the support team.

Logbook(known_secrets=())
    known_secrets   texts that must never appear in the log, for example the key of the electricity company
write(event, **fields)
    Adds one line of JSON to `lines` and returns it: {"event": ..., and all fields}.
    Fields hold text, numbers, True, False, None, lists, dicts with text keys, and exceptions.
    An exception is written as {"type": "ValueError", "message": "..."}.

What is hidden is replaced by the text [hidden]:
    1. The whole value of a field with a secret name, at any depth. Upper and lower case, "-" and "_"
       make no difference: Api-Key, api_key and APIKEY are the same name.
    2. In any text that contains a web address, the values of query parameters with a secret name:
       https://x.example/v1?day=3&token=[hidden]&zone=2
    3. In any text, the word after "Bearer", in upper or lower case.
    4. Every known secret, in any text and at any depth.
Everything else stays as it is, because the support team needs it. The structure stays too, and the data
of the caller is not changed.
"""
import json

SECRET_NAMES = {"password", "token", "accesstoken", "apikey", "authorization", "cookie", "phone", "email"}

'''

lab(
    id="E10-X03", slot="repair", title="The support file that contained the keys", family="e10-log-redaction", skill="log-redaction", minutes=50,
    objective="Hide secrets in structured logs at every depth and in every text, while the facts that help the support team stay readable.",
    ticket="""
    A home energy monitor writes a log. When something is wrong, users send the log to the support team. Somebody on the team noticed that they could read a customer's phone number and the key for the electricity company in it. The key would allow anyone to change the contract. The files are stored for a year and copied to a second company.

    The logbook already hides a field called `password`. But the log lines have grown. Secrets now stand inside nested data, in web addresses, in headers and in error messages. `python3 demo.py` shows four such lines. All values in this lab are invented.

    Repair `logbook.py` so that it keeps the rules at its top. The team still needs the rest: which device, which day, which status. A log that hides everything is no help either.
    """,
    files={
        "logbook.py": LOGBOOK_DOC + r'''
class Logbook:
    def __init__(self, known_secrets=()):
        self.known_secrets = known_secrets
        self.lines = []

    def write(self, event, **fields):
        if "password" in fields:
            fields["password"] = "[hidden]"
        line = json.dumps({"event": event, **fields}, ensure_ascii=False, default=str)
        self.lines.append(line)
        return line
''',
        "demo.py": r'''
"""Four lines from a normal day. All values are invented."""
from logbook import Logbook

log = Logbook(known_secrets=["KEY-93-violet"])
log.write("login", user=17, password="correct horse")
log.write("request", url="https://grid.example/v1/usage?day=3&token=t0k-8841&zone=2", status=200)
log.write("reply", status=403, headers={"Date": "Mon", "Authorization": "Bearer abc.def"}, body={"devices": [{"id": 4, "Api-Key": "k-77"}]})
log.write("crash", device=4, error=ValueError("cannot read KEY-93-violet in line 12"))
print("\n".join(log.lines))
''',
    },
    editable=["logbook.py"],
    visible=HARNESS + r'''
import json
logbook = use("logbook")

def entry(*args, known=(), **fields):
    return json.loads(logbook.Logbook(known).write(*args, **fields))

@case("a secret inside nested data is hidden, its neighbours stay")
def _():
    got = entry("reply", body={"devices": [{"id": 4, "token": "t-1"}]})
    want = {"event": "reply", "body": {"devices": [{"id": 4, "token": "[hidden]"}]}}
    if got != want:
        return f"got {got}"

@case("a token in a web address is hidden")
def _():
    got = entry("request", url="https://grid.example/v1?day=3&token=t0k-8841&zone=2")["url"]
    if got != "https://grid.example/v1?day=3&token=[hidden]&zone=2":
        return f"got {got}"

@case("an ordinary line stays as it is")
def _():
    got = entry("measured", device=4, watts=[210, 215.5], ok=True, note=None)
    if got != {"event": "measured", "device": 4, "watts": [210, 215.5], "ok": True, "note": None}:
        return f"got {got}"

done()
''',
    heldout=HARNESS + r'''
import copy, json
logbook = use("logbook")

def entry(*args, known=(), **fields):
    return json.loads(logbook.Logbook(known).write(*args, **fields))

@case("every secret name in every spelling, at three depths")
def _():
    for name in ("password", "Password", "TOKEN", "access_token", "Access-Token", "accessToken", "api_key", "Api-Key", "APIKEY", "Authorization", "cookie", "phone", "E-Mail", "email"):
        got = entry("x", a={name: "s3cret"}, b=[1, {"c": [{name: "s3cret", "n": 1}]}], **{name: "s3cret"})
        want = {"event": "x", "a": {name: "[hidden]"}, "b": [1, {"c": [{name: "[hidden]", "n": 1}]}], name: "[hidden]"}
        if got != want:
            return f"the name {name}: got {got}"

@case("a secret field is hidden as a whole, whatever it holds")
def _():
    for value in ({"first": "abc", "second": "def"}, ["abc", "def"], 4911, None, ""):
        got = entry("x", token=value)
        if got != {"event": "x", "token": "[hidden]"}:
            return f"token={value!r} gave {got}"

@case("names that only look similar stay readable")
def _():
    fields = {"tokens_left": 3, "phone_model": "A4", "emails_sent": 2, "cookies": "off", "keyboard": "de", "passwords_checked": True}
    got = entry("x", **fields)
    if got != {"event": "x", **fields}:
        return f"got {got}"

@case("web addresses keep everything except the secret values")
def _():
    tries = {
        "https://g.example/v1?token=a1": "https://g.example/v1?token=[hidden]",
        "https://g.example/v1?api-key=a1&day=3": "https://g.example/v1?api-key=[hidden]&day=3",
        "GET https://g.example/v1?day=3&Access_Token=a%20b#top failed": "GET https://g.example/v1?day=3&Access_Token=[hidden]#top failed",
        "https://g.example/token/4?tokens=3": "https://g.example/token/4?tokens=3",
        "https://g.example/v1?email=kim%40mail.example&phone=555&zone=2": "https://g.example/v1?email=[hidden]&phone=[hidden]&zone=2",
        "see https://a.example/?token=1 and https://b.example/?x=2&token=3": "see https://a.example/?token=[hidden] and https://b.example/?x=2&token=[hidden]",
        "is the token=5 or 6?": "is the token=5 or 6?",
    }
    for text, want in tries.items():
        for got in (entry("x", url=text)["url"], entry("x", list=[{"deep": text}])["list"][0]["deep"]):
            if got != want:
                return f"{text!r} should become {want!r}, got {got!r}"

@case("the word after Bearer is hidden in any text")
def _():
    for text, want in (("Bearer abc.def-1", "Bearer [hidden]"), ("sent header bearer XYZ== and waited", "sent header bearer [hidden] and waited"),
                       ("the bearer", "the bearer"), ("BEARER a1, then Bearer b2", "BEARER [hidden] then Bearer [hidden]")):
        got = entry("x", header=text)["header"]
        if got != want and got != want.replace("] then", "], then"):
            return f"{text!r} should become {want!r}, got {got!r}"

@case("known secrets are hidden wherever they stand")
def _():
    known = ["KEY-93-violet", "KEY-93", "a+b(c"]
    got = entry("used KEY-93-violet", known=known, note="twice KEY-93-violet/KEY-93-violet", deep={"list": ["xa+b(cx", 7]})
    want = {"event": "used [hidden]", "note": "twice [hidden]/[hidden]", "deep": {"list": ["x[hidden]x", 7]}}
    if got != want:
        return f"got {got}"

@case("a known secret with quotes or special letters is hidden too")
def _():
    line = logbook.Logbook(['pa"ss\\1', "müller-key"]).write("x", note='it was pa"ss\\1 and müller-key')
    if json.loads(line)["note"] != "it was [hidden] and [hidden]":
        return f"got {json.loads(line)['note']!r}"

@case("an empty known secret hides nothing")
def _():
    if entry("x", known=["", "zz"], note="abc")["note"] != "abc":
        return "the empty text was replaced everywhere"

@case("exceptions keep their type, and their message follows the rules")
def _():
    got = entry("crash", known=["KEY-93"], error=ValueError("no KEY-93 at https://g.example/?token=5&day=2"), more=[KeyError("day")])
    want = {"event": "crash", "error": {"type": "ValueError", "message": "no [hidden] at https://g.example/?token=[hidden]&day=2"},
            "more": [{"type": "KeyError", "message": str(KeyError("day"))}]}
    if got != want:
        return f"got {got}"

@case("the caller's data is not changed")
def _():
    body = {"token": "t", "list": [{"phone": "555"}], "url": "https://g.example/?token=1"}
    before = copy.deepcopy(body)
    log = logbook.Logbook(["zz"])
    log.write("x", body=body)
    if body != before:
        return f"the program goes on with {body}"
    if len(log.lines) != 1 or json.loads(log.lines[0])["body"]["token"] != "[hidden]":
        return f"lines: {log.lines}"

done()
''',
    solution={"logbook.py": LOGBOOK_DOC.replace("import json\n", "import json\nimport re\n") + r'''
HIDDEN = "[hidden]"
ADDRESS = re.compile(r"https?://\S+")
PARAMETER = re.compile(r"([?&])([^=&#\s]+)=([^&#\s]*)")
BEARER = re.compile(r"\b(bearer)(\s+)\S+", re.IGNORECASE)


def is_secret(name):
    return name.lower().replace("-", "").replace("_", "") in SECRET_NAMES


def hide_parameter(match):
    before, name, value = match.groups()
    return f"{before}{name}={HIDDEN if is_secret(name) else value}"


class Logbook:
    def __init__(self, known_secrets=()):
        # The longest first. Otherwise a short secret would leave the rest of a longer one behind.
        self.known_secrets = sorted((s for s in known_secrets if s), key=len, reverse=True)
        self.lines = []

    def _clean_text(self, text):
        for secret in self.known_secrets:
            text = text.replace(secret, HIDDEN)
        text = ADDRESS.sub(lambda address: PARAMETER.sub(hide_parameter, address.group()), text)
        return BEARER.sub(rf"\1\2{HIDDEN}", text)

    def _clean(self, value):
        """A new value with the same structure and without secrets."""
        if isinstance(value, BaseException):
            return {"type": type(value).__name__, "message": self._clean_text(str(value))}
        if isinstance(value, dict):
            return {name: HIDDEN if is_secret(name) else self._clean(item) for name, item in value.items()}
        if isinstance(value, (list, tuple)):
            return [self._clean(item) for item in value]
        return self._clean_text(value) if isinstance(value, str) else value

    def write(self, event, **fields):
        # Clean the values first and build the JSON afterwards. In finished JSON a secret with a quote looks different.
        line = json.dumps(self._clean({"event": event, **fields}), ensure_ascii=False)
        self.lines.append(line)
        return line
'''},
    wrong=[
        ("The secret names are hidden at every depth, but texts are never searched. Web addresses, headers and error messages still carry the keys.", {"logbook.py": LOGBOOK_DOC + r'''
def clean(value):
    if isinstance(value, BaseException):
        return {"type": type(value).__name__, "message": str(value)}
    if isinstance(value, dict):
        return {k: "[hidden]" if k.lower().replace("-", "").replace("_", "") in SECRET_NAMES else clean(v) for k, v in value.items()}
    return [clean(v) for v in value] if isinstance(value, (list, tuple)) else value


class Logbook:
    def __init__(self, known_secrets=()):
        self.known_secrets = known_secrets
        self.lines = []

    def write(self, event, **fields):
        self.lines.append(json.dumps(clean({"event": event, **fields}), ensure_ascii=False))
        return self.lines[-1]
'''}),
        ("Every name that contains the word token, phone or email is hidden. The team can no longer see how many tokens were left or which phone model was used.", {"logbook.py": LOGBOOK_DOC.replace("import json\n", "import json\nimport re\n") + r'''
def secret(name):
    return any(word in name.lower().replace("-", "").replace("_", "") for word in SECRET_NAMES)


class Logbook:
    def __init__(self, known_secrets=()):
        self.known = sorted(filter(None, known_secrets), key=len, reverse=True)
        self.lines = []

    def text(self, value):
        for known in self.known:
            value = value.replace(known, "[hidden]")
        value = re.sub(r"([?&])([^=&#\s]+)=([^&#\s]*)", lambda m: f"{m[1]}{m[2]}=" + ("[hidden]" if secret(m[2]) else m[3]), value)
        return re.sub(r"\b(bearer\s+)\S+", r"\1[hidden]", value, flags=re.I)

    def clean(self, value):
        if isinstance(value, BaseException):
            return {"type": type(value).__name__, "message": self.text(str(value))}
        if isinstance(value, dict):
            return {k: "[hidden]" if secret(k) else self.clean(v) for k, v in value.items()}
        if isinstance(value, (list, tuple)):
            return [self.clean(v) for v in value]
        return self.text(value) if isinstance(value, str) else value

    def write(self, event, **fields):
        self.lines.append(json.dumps(self.clean({"event": event, **fields}), ensure_ascii=False))
        return self.lines[-1]
'''}),
    ],
    questions=[("p1", "The known secrets are `KEY-93` and `KEY-93-violet`. The program replaces the short one first. What is left of the text `KEY-93-violet`?", "[hidden]-violet",
                "The long secret no longer occurs after the first replacement, so half of it stays readable. Replace the longest first.", ["[hidden]", "[hidden]-violet", "KEY-93-violet"])],
    hints=[
        "Run `demo.py` and mark every secret in the four lines. For each one, say how a program could recognise it: by the name of the field, by the form of the text, or because it is known.",
        "Write a function that takes any value and returns a cleaned one. What does it do with a dict, a list, a text, a number and an exception? It calls itself for the parts.",
        "Make one helper for names. Remove `-` and `_`, use lower case, then look into the set. Compare whole names and not parts of them.",
        "Clean the values *before* you turn them into JSON. How does a quote inside a secret look in finished JSON?",
        "For web addresses, search for `?` or `&`, a name, `=`, and a value that ends at `&`, `#` or a space. Decide by the name whether the value is replaced.",
    ],
    notes="""
    The safest rule works on structure: hide by the name of the field, at every depth. Text needs more care, because it has no structure. Known secrets catch what no pattern can recognise.

    Watch the balance. A log that hides too little leaks. A log that hides too much is useless, and somebody will switch the hiding off. The test with `tokens_left` guards that side.

    Order matters in two places: the longest known secret first, and cleaning before JSON. Many solutions search the finished JSON line. That works until a secret contains a quote.

    No filter is complete. A better answer to the ticket has a second part: do not pass secrets to the log at all. And a key that has been in a log for a year must be replaced by a new one, because nobody can call the copies back.
    """,
    dims=["requirements", "correctness", "reliability"], prereqs=("E10-L03",),
    failure_injection="Synthetic secrets in names, lists, headers, web addresses and error messages, with quotes and with overlapping values.",
    change_request="The team wants to see that two lines contain the *same* key without seeing the key. Why is a plain checksum of a phone number a poor choice, and what would you store?",
)
