"""E10 lessons: defensive design and privacy."""
from authoring import lesson

lesson(
    id="E10-L01", title="The door that is closed unless a list says open", skill="permission-matrix", minutes=23,
    objective="Write permissions as a table of what is allowed, answer no to everything else, and test every cell of the table.",
    retrieve=("A function has the lines `if role == \"guest\": return False` and then `return True`. What happens for a role that nobody has thought of?", "It returns True. Whatever is not mentioned is allowed."),
    first="""
    A swimming pool has a door for the staff. One doorman has a list of people who may *not* come in: three names. Everybody else walks through, also the stranger who arrived in town yesterday. Another doorman has a list of people who *may* come in. The stranger is not on it, so the door stays closed.

    Both lists look similar on a quiet day. They differ as soon as somebody appears whom nobody thought of. The second way is called **deny by default**.

    A program needs one more thing. "Is this a teacher?" is a question about a **role**. "Is this the teacher *of this child*?" is a question about a **relation**. Many real leaks come from asking only the first. The picture stops working at one point: a doorman recognises faces. A program knows only what it checks at that very moment.
    """,
    build="""
    **Input:** a user, an action and a thing. **Output:** yes or no.

    A library lends out laptops. The people who run it agree on a table:

    | | member | librarian |
    |---|---|---|
    | see the list | yes | yes |
    | extend a loan | only the own loan | yes |
    | read the loan history | only the own one | no |

    1. Write the table before the code. Each empty or forgotten cell is a question for the owners.
    2. Store only what is allowed. Each allowed cell gets a condition: *always* or *own*.
    3. Look up the role, then the action. Nothing found means no.
    4. Check the condition with the actual thing.
    5. Ask this one function at **every** way in: the website, the phone app, the export, the nightly job. A hidden button protects nothing.

    **Follow one case.** Ben, a member, wants to read Ada's history. Role found, action found, condition *own*: the loan belongs to Ada. No.

    A librarian wants the history. The role is found, the action is not. No, although librarians may do so much else. More power does not mean all power. That idea is called **least privilege**: everybody gets what the task needs, and no more.
    """,
    reason="""
    **Why the table is safe when it is incomplete:** a missing entry leads to no. The mistake is then visible at once, because somebody complains. With a list of prohibitions a missing entry leads to yes, and nobody complains.

    **Testing.** The table is small, so test all of it: each role, each action, own and not own. 3 roles × 3 actions × 2 relations are 18 cases. Add an unknown role and an unknown action. The expected values come from the agreed table and not from the code.

    **Counterexample.** The check stands in the page that shows the button. Somebody sends the same request without the page. Check where the action happens.

    **Edge cases.** Two missing owners: `None == None` is True, so a loan without an owner would belong to a user without a name. A role that changes while somebody is logged in: ask again for each action, and do not remember the answer for hours. A rule that raises an exception: the caller must treat it as no.

    **What an answer reveals.** "You may not read the history of loan 71" also tells that loan 71 exists. Sometimes *not found* is the better answer for both cases.

    **Cost.** One lookup for each action. That is nothing compared with a leak.

    **Limit.** A perfect table does not help if a person with permission passes the data on. For that you need a record of who opened what, and few people with the permission.

    **Languages.** In Rust a `match` over an enum of roles refuses to compile if one role is missing. In Python a test has to do that work.
    """,
    code='''
    def always(user, loan):
        return True

    def own(user, loan):
        return loan["member"] is not None and loan["member"] == user["name"]

    ALLOWED = {
        "member": {"see": always, "extend": own, "history": own},
        "librarian": {"see": always, "extend": always},
    }

    def may(user, action, loan):
        condition = ALLOWED.get(user["role"], {}).get(action)
        return condition is not None and condition(user, loan)

    # The agreement once more, written by hand. (role, action): (own loan, somebody else's loan)
    AGREED = {
        ("member", "see"): (True, True), ("member", "extend"): (True, False), ("member", "history"): (True, False),
        ("librarian", "see"): (True, True), ("librarian", "extend"): (True, True),
    }

    wrong = 0
    for role in ("member", "librarian", "trainee"):
        for action in ("see", "extend", "history", "delete"):
            user = {"name": "Ben", "role": role}
            got = tuple(may(user, action, {"member": owner}) for owner in ("Ben", "Ada"))
            wrong += got != AGREED.get((role, action), (False, False))
            print(f"{role:10} {action:8} own: {'yes' if got[0] else 'no':4} other: {'yes' if got[1] else 'no'}")
    print("cells that differ from the agreement:", wrong)
    ''',
    lines={
        5: "The condition compares with the actual loan. The first part stops a loan without an owner from matching a user without a name.",
        9: "Librarians have no entry for the history. The missing word is the rule.",
        13: "Two lookups. An unknown role gives an empty dictionary, and an unknown action gives None.",
        14: "No condition means no. There is no line that says yes to the rest.",
        23: "The trainee is not in the table. The test includes a role that nobody has planned.",
        27: "The expected value comes from the agreement, and what is not agreed is a no.",
    },
    predict=("The new role trainee is not in the table. What may a trainee do?", "Nothing. The lookup finds no entry, so every answer is no."),
    blanks=[(13, ".get(user[\"role\"], {})", "How do you look up a role that may be missing?"), (14, "condition is not None", "What must be true before the condition is even asked?")],
    mistake=('''
    def may(user, action, loan):
        if user["role"] == "member" and action in ("extend", "history") and loan["member"] != user["name"]:
            return False
        if user["role"] == "librarian" and action == "history":
            return False
        return True

    for role in ("member", "librarian", "trainee"):
        for action in ("see", "extend", "history", "delete"):
            user = {"name": "Ben", "role": role}
            got = tuple(may(user, action, {"member": owner}) for owner in ("Ben", "Ada"))
            print(f"{role:10} {action:8} own: {'yes' if got[0] else 'no':4} other: {'yes' if got[1] else 'no'}")
    ''', "A trainee may read every history, and everybody may delete, because nobody wrote a line against it.",
             "Turn the question around. List what is allowed, and let the last line say no."),
    checks=[
        ("The website hides the button *Delete* for members. Is the deletion protected?", ["Yes, nobody can press it", "No, the request can also be sent without the button", "Yes, if the button is also grey"], 1, "Only the place that deletes can protect. The page is a help for honest users."),
        ("A mentor opens the notes of a youth. Which check is enough?", ["The user has the role mentor", "The user has the role mentor and is the mentor of this youth", "The user is logged in"], 1, "The role answers who you are, and the relation answers whose notes you may see."),
        ("Which mistake is noticed sooner?", ["A forgotten entry in a list of what is allowed", "A forgotten entry in a list of what is forbidden", "Both at the same time"], 0, "Somebody cannot work and asks. In the other case somebody can do too much and stays quiet, perhaps without knowing it."),
    ],
    exit="E10-X02", transfer="E10-X06",
    card=("How should a permission check treat a case that nobody has thought of?", "It says no. List what is allowed, check role and relation, and ask at every way in."),
    prereqs=("B01-L07",),
    glossary={"deny by default": "whatever is not clearly allowed is refused", "least privilege": "everybody gets only the rights that the task needs", "role": "a kind of user, such as member or librarian"},
)

lesson(
    id="E10-L02", title="What you do not store cannot leak", skill="data-minimisation", minutes=24,
    objective="Decide for each personal field why it is needed and when it goes, and change a program so that it stores and passes on only that much.",
    retrieve=("A record has ten fields, and the program uses three. What do the other seven do?", "They cost nothing on a good day. On a bad day they are what leaks."),
    first="""
    You lend a book to a neighbour and write a note: "Kim, blue book, back on Friday". You do not write down Kim's birthday, income or illnesses. You do not need them, and the note lies on the kitchen table. When the book is back you throw the note away.

    Programs rarely behave like that. A form asks for everything, "just in case". The answers are stored for ever and copied into tables, backups and emails. Each copy is one more kitchen table.

    **Data minimisation** means: collect what the task needs, keep it as long as the task needs it, and pass on even less. The picture stops working at one point. You have one note and you know where it is. A program has copies in places that you may have forgotten, so somebody has to keep a list of them.
    """,
    build="""
    **Before the change.** A street festival lets people sign up for a boat trip. The rule: at least 16 years old. The form stores name, birthday, address, phone number and remarks. The table goes to the boat company by email.

    **Ask for each field: which step of the work needs it?**

    | Field | Needed for | Decision |
    |---|---|---|
    | name | the list at the pier | keep until the trip is over |
    | birthday | the question "16 or older?" | store only yes or no |
    | phone | a call if the trip is cancelled | keep until the trip is over |
    | address | nothing | do not ask |
    | remarks | nothing | do not ask |

    **The change:**

    1. Ask the question that you mean. Turn the birthday into yes or no at once, and drop it.
    2. Build the stored record from a list of allowed fields. Do not copy the form and delete from it.
    3. Give each record a day on which it goes, and a job that does it.
    4. Give each receiver a view of its own. The boat company needs a number of people. The pier needs names.

    **Rule to check:** for each stored field you can name one step that reads it. If no step reads it, it goes.
    """,
    reason="""
    **Why an allowed list?** The form will get new fields next year. If you copy everything and remove what you know, a new field slips through. If you pick what you need, it does not.

    **Why yes or no instead of the birthday?** Name and birthday together identify a person nearly everywhere. "16 or older" is true for almost everybody. The answer is enough for the captain, and it does not help anybody else.

    **Deletion is a feature.** It needs a rule, code, a test and a place in the plan. Think of copies: the search index, the export from March, the backup. After a restore the deletion must run again.

    **Counterexample.** "We removed the names, so the table is anonymous." A row with district, five children and a rare illness may describe one family. Without a name it still points to a person. Small groups need care.

    **What speaks for keeping data?** Sometimes a law demands it, for example for bills. Then keep the bill with what the law asks for, away from the rest and for the time that the law names.

    **Cost.** You lose options. Next year somebody may ask for a statistic that you cannot calculate. That is a real price. Weigh it against the damage, and decide openly.

    **Limit.** This is engineering and not legal advice. What a law requires depends on the country and the case, and somebody who knows it must look.
    """,
    code='''
    from datetime import date

    DELETE_AFTER_DAYS = 14

    def old_enough(birthday, day):
        years = day.year - birthday.year - ((day.month, day.day) < (birthday.month, birthday.day))
        return years >= 16

    def sign_up(form, trip_day):
        """Turn the form into the record that is stored."""
        return {
            "name": form["name"],
            "phone": form["phone"],
            "old_enough": old_enough(form["birthday"], trip_day),
            "trip": trip_day,
        }

    def for_the_boat(records):
        return {"people": sum(record["old_enough"] for record in records)}

    def for_the_pier(records):
        return sorted(record["name"] for record in records if record["old_enough"])

    def clean_up(records, today):
        return [record for record in records if (today - record["trip"]).days <= DELETE_AFTER_DAYS]

    trip = date(2031, 7, 12)
    forms = [
        {"name": "Kim", "phone": "555-0101", "birthday": date(2015, 7, 12), "address": "Quay 4", "remarks": "asthma"},
        {"name": "Ola", "phone": "555-0102", "birthday": date(2015, 7, 13), "address": "Hill 9", "remarks": ""},
    ]
    records = [sign_up(form, trip) for form in forms]
    print("stored:", [sorted(record) for record in records][0])
    print("boat company:", for_the_boat(records))
    print("pier:", for_the_pier(records))
    print("records after 14 and 15 days:", len(clean_up(records, date(2031, 7, 26))), len(clean_up(records, date(2031, 7, 27))))
    ''',
    lines={
        6: "True counts as 1. If the birthday comes later in the year, one year is taken off.",
        11: "The record is built from nothing. Address and remarks never enter it, and neither will a field that somebody adds to the form later.",
        14: "The answer is stored, the birthday is not. It exists only while this function runs.",
        19: "The boat company needs one number. A list of names would be one more copy in one more place.",
        25: "The end of life is a rule in the code. Somebody has to run it every day, and a test has to check it.",
    },
    predict=("Kim is 16 on the day of the trip and Ola one day later. What does the boat company get?", "{'people': 1}. Ola is still 15 on that day, and neither name is passed on."),
    blanks=[(14, "old_enough(form[\"birthday\"], trip_day)", "What do you store instead of the birthday?"), (25, "<= DELETE_AFTER_DAYS", "Which records stay?")],
    mistake=('''
    def sign_up(form):
        record = dict(form)
        del record["birthday"]              # personal, so remove it
        del record["address"]
        return record

    form = {"name": "Kim", "phone": "555-0101", "birthday": "2015-07-12", "address": "Quay 4", "remarks": "asthma",
            "emergency_contact": "Lee 555-0177"}        # new since this spring
    print("stored:", sorted(sign_up(form)))
    ''', "The record contains the illness and the phone number of Lee, who has never heard of the festival.",
             "Build the record from the fields that you need. Removing the ones that you know about lets every new field through."),
    checks=[
        ("A shop needs to know whether a customer may buy wine. What does it store?", ["The birthday", "A copy of the identity card", "That the age was checked, and when"], 2, "The question was yes or no. The other two answer many questions that nobody asked."),
        ("A table for researchers has no names, but postcode, birthday and job. Is it anonymous?", ["Yes, because the names are gone", "No, the combination can point to one person", "Yes, if it has a password"], 1, "Few people share all three. The combination works almost like a name."),
        ("Where can a deleted customer come back from?", ["Nowhere", "From a backup or an index that was forgotten", "Only from the customer"], 1, "Each copy needs the deletion too, also after a restore."),
    ],
    exit="E10-X04", transfer="E10-X06",
    card=("Which three questions decide about a personal field?", "Which step needs it? Would less be enough, for example yes or no? On which day does it go, in every copy?"),
    prereqs=("E10-L01",),
    glossary={"data minimisation": "collecting, keeping and passing on only what the task needs", "anonymous": "nobody can find out whom the data describes, also not by combining it with other data"},
)

lesson(
    id="E10-L03", title="The log that talked too much", skill="log-redaction", minutes=24,
    objective="Trace how a secret reached a log, hide secrets by structure before they are written, and decide what must happen to a secret that has leaked.",
    retrieve=("Who can read the log of a program, and for how long?", "Usually more people than can read the data itself, and often for months. Logs are copied, searched and sent around."),
    first="""
    A nurse keeps a diary of the day: "8:10 door code 4711 did not work, called the caretaker". The diary lies on the desk, so that the next shift can read it. It is a good diary. It explains what happened. It also tells every visitor the door code.

    A **log** is the diary of a program. It is written in a hurry, often at the moment when something breaks. That is when programmers write down everything they have: the complete request, the complete error. A password or a **token**, which is a kind of key for programs, slips in with the rest.

    Hiding such parts is called **redaction**. The picture stops working at one point. The nurse can tear out a page. A log has already been copied to three other places when you notice it.
    """,
    build="""
    **Investigate.** A token was found in a log. Work backwards.

    | Question | Answer in this case |
    |---|---|
    | Where does it stand? | in the field `headers`, line 3 |
    | Who wrote the line? | the code that notes failed requests |
    | What did it want to say? | which request failed, and how |
    | Why was the token there? | it wrote the *whole* request |
    | Where else is this done? | in the error handler, with the web address |

    **Two repairs, in this order:**

    1. **Write less.** Note the method, the path, the status and a request number. That answers the question, and there is no secret in it.
    2. **Add a net.** Before anything is written, walk through the data. Hide the value of each field with a secret name, at any depth. Search texts for known secrets.

    **Where to put the net:** at the one place through which every line goes. If each caller has to think of it, one will forget.

    **Then deal with the leak.** A token that has been in a log counts as known. Make a new one and switch the old one off. Deleting the line is not enough, because nobody knows who has a copy.

    **Rule to check:** no value of a secret field and no known secret appears in the output, and all other facts still do.
    """,
    reason="""
    **Why by the name of the field?** Structure is reliable. `password` holds a password whatever it looks like. A pattern such as "20 letters and digits" misses short secrets and hides harmless numbers.

    **Why search for known secrets as well?** Error messages are free text. A library may write `cannot connect with key K-77` into its message. The program knows its own keys, so it can look for exactly these.

    **Why before the text is built?** In finished JSON a secret with a quote is written as `\\"`. The search for the original then fails. Clean the values, then format them.

    **Too much is also a fault.** If the net hides the request number, the log is useless at night at three. Then somebody switches the net off. So test both sides: secrets are gone, and useful facts stay.

    **Counterexample.** "We replace secrets by their checksum, so we can compare them." For a random token of 30 characters that is fine. For a phone number it is not. There are so few phone numbers that a computer tries them all in seconds.

    **Limits.** The net knows only the names you gave it. A customer can type a password into the field *remarks*. A picture of a screen contains anything. The first repair, write less, is always stronger than the second.

    **Testing.** Use invented secrets that are easy to find, such as `SECRET-1`. Put one into every kind of place, write the log, and search the output for `SECRET`.
    """,
    code='''
    import json

    SECRET_NAMES = {"password", "token", "authorization"}

    def clean(value, known):
        """A copy of the value without secrets. The structure stays the same."""
        if isinstance(value, dict):
            return {name: "[hidden]" if name.lower() in SECRET_NAMES else clean(item, known) for name, item in value.items()}
        if isinstance(value, list):
            return [clean(item, known) for item in value]
        if isinstance(value, str):
            for secret in known:
                value = value.replace(secret, "[hidden]")
        return value

    def write(log, known=(), **fields):
        log.append(json.dumps(clean(fields, known)))

    log = []
    request = {"path": "/loans/71", "headers": {"Authorization": "SECRET-1", "Accept": "json"}, "tries": [{"n": 1, "token": "SECRET-2"}]}
    write(log, event="failed", number=5121, status=403, request=request)
    try:
        raise ConnectionError("no answer for key SECRET-3 after 5 s")
    except ConnectionError as problem:
        write(log, known=["SECRET-3"], event="error", number=5122, message=str(problem))

    print("\\n".join(log))
    print("secrets in the log:", sum(line.count("SECRET") for line in log))
    print("useful facts kept:", "5121" in log[0] and "403" in log[0] and "after 5 s" in log[1])
    print("request unchanged:", request["headers"]["Authorization"] == "SECRET-1")
    ''',
    lines={
        8: "The name decides, at each depth, because the function calls itself for the inner values. `lower` catches Authorization and AUTHORIZATION.",
        10: "Lists have no names. Their items must be cleaned too, because a dict can hide inside.",
        13: "In free text there is no field name. Here only a search for the known secrets helps.",
        17: "The only place that writes. A caller cannot forget the net. Cleaning comes before `json.dumps`.",
        28: "Invented secrets with a common word. One search finds each of them, wherever it hides.",
        29: "The other half of the test: the log must still help the person who repairs the program.",
        30: "The function has made a copy. The program can still send its request.",
    },
    predict=("The request has a token inside a list inside a dict. Does the value reach the log?", "No. `clean` walks through lists and dicts and finds the name at any depth."),
    blanks=[(8, "name.lower() in SECRET_NAMES", "How do you recognise a secret field?"), (17, "clean(fields, known)", "What happens before the text is built?")],
    mistake=('''
    import json, re

    def write(log, **fields):
        line = json.dumps(fields)
        log.append(re.sub(r'"password": "[^"]*"', '"password": "[hidden]"', line))

    log = []
    write(log, event="login", password='SECRET-1"x', user=17)
    write(log, event="failed", headers={"Authorization": "SECRET-2"})
    print("\\n".join(log))
    print("secrets in the log:", sum(line.count("SECRET") for line in log))
    ''', "`SECRET-2` stands in the log, and behind the hidden password a piece of it is left, because it contained a quote.",
             "Walk through the values before they become text, and decide by the name of the field."),
    checks=[
        ("A token was in the log for a month. The line has been deleted. What else is necessary?", ["Nothing", "Switch the token off and make a new one", "Make the log shorter"], 1, "Nobody knows who has read or copied the line. Only a new token makes the old one worthless."),
        ("Which line is the best answer to *which request failed?*", ["The complete request as text", "Number, method, path and status", "failed"], 1, "It answers the question and contains nothing that has to be hidden."),
        ("Why is a plain checksum of a phone number a bad replacement?", ["It is too long", "One can try all phone numbers and compare", "Checksums change every day"], 1, "The set of possible inputs is small. The checksum hides nothing from somebody who tries them all."),
    ],
    exit="E10-X03", transfer="E10-X06",
    card=("How do you keep secrets out of a log?", "Write less in the first place. Add one net at the only place that writes: hide by field name at every depth, and search texts for known secrets. Replace what has leaked."),
    prereqs=("E10-L01",),
    glossary={"log": "the diary that a program writes about its work", "token": "a text that works like a key for a program", "redaction": "hiding parts of a text before others read it"},
)

lesson(
    id="E10-L04", title="What a matching checksum does not tell you", skill="dependency-provenance", minutes=25,
    objective="Check foreign code against a reviewed list, and say exactly which questions a checksum, a source and a version can and cannot answer.",
    retrieve=("Two files have the same SHA-256 checksum. What do you know about their content?", "It is the same content, for all practical purposes. You do not know whether the content is good."),
    first="""
    You order flour from a mill. The mill has put a seal on the bag. If the seal is unbroken, nobody has opened the bag on the way. That is good to know. But the seal does not say that the flour is fresh, that it is the sort you ordered, or that the mill is honest.

    Almost every program contains the work of strangers. Such a part is called a **dependency**. The seal is a **checksum**: a short number that is calculated from all bytes of a file. If one byte changes, the number changes.

    **Provenance** is the answer to the question where something comes from and which way it took. The picture stops working at one point. You would notice bad flour while baking. Bad code may work perfectly and do one more thing that you never see.
    """,
    build="""
    **Input:** a folder with foreign code and a **lock file**. The lock file notes for each package what somebody has reviewed: name, version, source, files and checksums. **Output:** a list of differences. The build stops if the list is not empty.

    | Question | Checked by | It does *not* tell you |
    |---|---|---|
    | Is this the file we reviewed? | checksum | whether the review was good |
    | Is a file missing or new? | list of files | why |
    | Does it come from our source? | the address, part by part | whether the source is honest |
    | Is a known fault repaired in it? | lowest allowed version | faults that nobody knows yet |
    | Do we need it at all? | who uses it | – |

    1. List the files that are really in the folder. Do not follow links.
    2. Compare the two sets of names: *missing* and *unknown*.
    3. Compare the checksum of each file that is in both.
    4. Never run anything from the package to find out something about it. Do not even ask it for its own version.

    **An update** is a small project: read what has changed, run your tests, review the new files, and write the new checksums. The new lock file is reviewed by a second person, like any other code.

    **Rule to check:** each byte that gets into the build was named and accepted by a person.
    """,
    reason="""
    **Why two sets?** A loop over the lock finds changed and missing files. It can never find a file that is not in the lock. In many languages an extra file is enough to take over, because a program loads whatever has the right name.

    **Why does the lock need protection?** Whoever can change both the package and the lock passes every check. So the two belong in different hands, or at least each change of the lock needs a second person.

    **Names that look right.** `requests` and `reqeusts`, or an address such as `packages.example.other.example`. People read what they expect. Let the program compare exactly, and let a person type a new name once and check it.

    **Counterexample.** "It is popular, so it is safe." Popular packages have changed their owner and their behaviour from one version to the next. A lock protects you from a surprise at the next build. It does not protect you if you accept the new version without looking.

    **The best dependency is the one you do not have.** Ten lines of your own code can replace a package that needs forty others. But do not write your own cryptography or your own time zones. There the strangers know more than you do.

    **Cost.** Reviews take time, and old versions keep old faults. Both a hasty update and no update at all are risks. Choose a rhythm, for example every month, and act at once if a serious fault becomes known.

    **Limit.** You trust the compiler, the operating system and the computer as well. Nobody can check everything. Write down whom you trust and why. Then it is a decision and not an accident.
    """,
    code='''
    import hashlib

    def checksum(text):
        return hashlib.sha256(text.encode()).hexdigest()[:12]

    reviewed = {
        "clock.py": "def now(): return 12",
        "zones.py": "ZONES = ['UTC']",
        "readme.txt": "A small clock.",
    }
    lock = {name: checksum(text) for name, text in reviewed.items()}

    def compare(folder):
        """Differences between the files that are there and the ones that were reviewed."""
        found = []
        for name in sorted(set(folder) | set(lock)):
            if name not in folder:
                found.append(f"missing {name}")
            elif name not in lock:
                found.append(f"unknown {name}")
            elif checksum(folder[name]) != lock[name]:
                found.append(f"changed {name}")
        return found or ["fits the lock"]

    one_letter = {**reviewed, "clock.py": "def now(): return 13"}
    one_more = {**reviewed, "json.py": "print('loaded instead of the real one')"}
    one_less = {name: text for name, text in reviewed.items() if name != "zones.py"}
    for title, folder in (("as reviewed", reviewed), ("one letter", one_letter), ("one file more", one_more), ("one file less", one_less)):
        print(f"{title:14} {compare(folder)}")

    print("checksum of the good file:   ", lock["clock.py"])
    print("checksum of a harmful file:  ", checksum("def now(): return delete_everything()"))
    print("Both are valid checksums. Only the review knows which one you want.")
    ''',
    lines={
        4: "Only 12 of 64 characters, so that the output is short. A real lock keeps all of them.",
        11: "The lock is written once, after a person has read the files. It is never calculated from what happens to be in the folder.",
        16: "Both sets together. With only the lock in this loop, a file that was added would never be looked at.",
        20: "The dangerous case that is forgotten most often. The file does not belong to the package, but the program would load it.",
        26: "A file with the name of a well-known module may be loaded in its place.",
        32: "The checksum of a bad file looks as serious as any other. It answers *is it the same?* and not *is it good?*",
    },
    predict=("A package gets an extra file `json.py`, and all other files are unchanged. Do the checksums in the lock still fit?", "Yes, all of them. Only the comparison of the two lists of names finds the new file."),
    blanks=[(16, "set(folder) | set(lock)", "Which names have to be looked at?"), (21, "!= lock[name]", "When has a file changed?")],
    mistake=('''
    import hashlib

    def checksum(text):
        return hashlib.sha256(text.encode()).hexdigest()[:12]

    folder = {"clock.py": "def now(): return 13", "json.py": "print('loaded instead of the real one')"}

    lock = {name: checksum(text) for name, text in folder.items()}      # "refresh the lock before the build"
    problems = [name for name in lock if checksum(folder[name]) != lock[name]]
    print("problems:", problems)
    ''', "The list of problems is always empty, whatever is in the folder.",
             "Never calculate the lock from the folder that you want to check. The lock comes from a review and changes only with one."),
    checks=[
        ("The checksums of all locked files fit. What can still be wrong?", ["Nothing", "There may be a file that the lock does not name", "The files may have changed"], 1, "Fitting checksums speak about the named files. An added file has no entry."),
        ("What is the best moment to calculate a new checksum for the lock?", ["Before each build", "After somebody has reviewed the new version", "When the check fails"], 1, "Otherwise the lock only repeats what is there. A check that corrects itself checks nothing."),
        ("A package offers a function `version()`. Why does the audit not call it?", ["It is slow", "Calling it runs code that has not been accepted yet", "It could be wrong by one"], 1, "To ask the package is to trust the package. The audit reads bytes only."),
    ],
    exit="E10-X05", transfer="E10-X06",
    card=("What does a fitting checksum prove about a foreign package?", "These bytes are the ones that were reviewed. It says nothing about files that are not listed, the quality of the review, or the honesty of the source."),
    prereqs=("E10-L01",),
    glossary={"dependency": "a part of your program that others have written", "checksum": "a short number calculated from all bytes of a file", "provenance": "where something comes from and which way it took", "lock file": "a list of the exact versions and checksums that were accepted"},
)
