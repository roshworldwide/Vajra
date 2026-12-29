"""C01 campus room booking. The starter, the solution and the checks are in the c01_* modules next to this file."""
import hashlib

from authoring import _d, project
from projects.c01_checks import CHECKS
from projects.c01_kit import KIT, swap
from projects.c01_solution import MAINTENANCE, SOLUTION
from projects.c01_starter import FILES

STORE_HASH = hashlib.sha256(_d(FILES["rooms/store.py"]).encode()).hexdigest()


def check(name, world=True):
    return KIT + (CHECKS["world"] if world else "") + CHECKS[name].replace("@STORE@", STORE_HASH)


project(
    id="C01", kind="capstone", title="Campus room booking", minutes=960, timeout=30,
    prereqs=("E01-L03", "E02-L02", "E03-L04", "E05-L02", "E06-L04", "E08-L03", "E10-L01"),
    story="""
    Brackwater College has a library in Hamburg and a small marine station in Halifax. Three rooms can be booked. Until January everybody wrote themselves into a spreadsheet, and Marit Lindqvist, the librarian, had to send people home because the Glass Room had been given to two groups.

    A student wrote a first program in a week and then graduated. You take it over. It confirms bookings that overlap, it lets anybody do anything, and it carries a rule engine with five classes for one rule. During the pilot week two people received a confirmation for a booking that later did not exist.

    You will bring it to release 1.0, move the old spreadsheet into it, change it when the caretaker asks for something new, and hand it to the next person. One sentence stays true from the first day to the last: **two confirmed bookings of one room never overlap.**
    """,
    constraints="""
    - A booking owns its start and not its end. In the notation of mathematics that is [start, end). 10:00 to 11:00 and 11:00 to 12:00 can both be confirmed.
    - The web page calls only `BookingDesk(store, rooms, people)`. Keep the names and the order of the parameters that a milestone gives you.
    - Every desk computer runs its own copy of the program. They share the file service and nothing else, so a lock inside one program does not help.
    - `rooms/store.py` belongs to college IT. You may call it. You may not change it.
    - What goes wrong is one of the four errors in `rooms/errors.py`. After an error the file is exactly as it was before.
    - Python 3.9 or newer, standard library only. No network, no waiting, no real clock. Time zones come from `zoneinfo`, which needs the time zone data of the computer. macOS has it.
    - The app cannot delete files. A module that contains nothing but a docstring counts as deleted.
    """,
    files=FILES,
    milestones=[
        dict(title="Write the rules down before the code", kind="write", check=check("m1", world=False), brief="""
        Read `docs/requests.md`. Seven messages from different people, and the rules are hidden in them. Write `docs/rules.md`. Around the lines below you may write whatever helps you. The check reads only these lines, in any order, and only for their facts:

        - `Start of a booking:` and `End of a booking:` each with the word `included` or `excluded`. The porter answers this without knowing it.
        - `Shortest booking:`, `Longest for a student:` and `Longest for a teacher:` in minutes.
        - `Case A:` to `Case E:` each with `allowed` or `refused`. You may add a reason behind it.
        - `Not in the first version:` with the three wishes that were turned down.
        - `Later:` with the wish that was accepted but has to wait.
        - `Open question:` with at least one real question that the messages leave open. It ends with a question mark.

        For the cases, the Glass Room is booked from 10:00 to 11:00 and free for the rest of the day. A student asks for:

        | Case | Wish |
        |---|---|
        | A | 11:00 to 12:00 |
        | B | 09:00 to 12:00 |
        | C | 08:00 to 10:00 |
        | D | 14:00 to 14:10 |
        | E | 10:59 to 11:30 |
        """),
        dict(title="One room that never holds two groups", kind="build", check=check("m2"), brief="""
        Run `demo.py`. It confirms Ana's wish from 08:30 to 12:30 although three bookings lie inside it. Make `BookingDesk.book(who, room, start, end)` keep the rules you wrote down.

        - Times are text such as `2026-03-04T10:00`, in the local time of the room. A booking may run past midnight.
        - On success the result is the record: a dict with `id`, `room`, `start`, `end`, `owner` and `status`, which is `"confirmed"`. No two records share an id.
        - If the room is taken, `Conflict` is raised. Its `clashes` lists the ids of **all** bookings in the way, earliest first. With bookings at 10:00 and 14:00, a wish from 09:00 to 16:00 names both.
        - An unknown room, text that is not a time, an end that is not after the start, and fewer than 15 minutes raise `BadRequest`. Exactly 15 minutes are fine.
        - A refused wish changes nothing in the file.
        - `confirmed(room)` returns the confirmed bookings of one room, earliest first.

        The limits for students and teachers come in the next milestone. Look for the smallest change that is right. You do not have to tidy up yet.
        """),
        dict(title="Who may do what, and changing your mind", kind="build", check=check("m3"), brief="""
        `docs/permissions.md` has a table that the library and the student council agreed on. Make the desk follow it. `people` maps each name to a dict with a `role`.

        - `book(who, room, start, end, owner=None)`: without `owner` the booking belongs to `who`. Only a librarian may name somebody else. An owner who is not in the list raises `BadRequest`, and so do too many minutes for the role.
        - `cancel(who, booking_id)` returns the record. It stays in the file for ever, with the status `"cancelled"` and with `cancelled_by`. Its time is free again at once.
        - Cancelling a second time is what happens when somebody clicks twice. It returns the record and changes nothing, not even `cancelled_by`.
        - `day(who, room, date)` answers "what is taken on 2026-03-04?" It returns a list of dicts with `start`, `end` and `owner`, earliest first, and `"busy"` in place of a name that this person may not see. A booking over midnight is part of both days. One that ends at midnight is not part of the next day.
        - Whatever the table does not allow raises `NotAllowed`. Somebody at the keyboard who is not in the list may do nothing. A booking id that does not exist raises `BadRequest`.

        Example: Ana has 09:00 to 10:00 and Dr Okafor has 11:00 to 12:00. Ana sees `ana` and `busy`. Dr Okafor sees both names. A visitor sees `busy` twice.
        """),
        dict(title="Take out the layer that earns nothing", kind="refactor", check=check("m4"), brief="""
        `rooms/engine.py` promises pluggable rules. It has a registry, a builder, a factory and profiles. There is one profile with one rule, and nobody has ever plugged in a second one. Everybody who wants to understand the overlap rule has to walk through five classes.

        Remove the layer. Afterwards the overlap rule is an ordinary function in a place where you would look for it, and `rooms/engine.py` holds no code.

        - Nothing changes for the people who use the desk: the same confirmations, the same errors, the same `clashes`.
        - The porter's computer starts `python3 tools/door_signs.py 2026-03-04` every morning. Its output must stay the same, letter by letter. Save the output before you begin, so that you can compare.
        - Do not build a smaller engine under another name. No class called engine, builder, factory or registry should be left.

        Before you delete anything, find every place that needs something from the module. An editor that lists imports will not show you all of them.
        """),
        dict(title="Two confirmations, one booking", kind="diagnose", check=check("m5", world=False), brief="""
        It is the week after the pilot. Two people stood in front of a door with a printed confirmation, and the file knew nothing about them. There is no error in the log. Do not change code yet. First find out what happened.

        Read `logs/pilot-week.log` next to `rooms/store.py` and `book` in `rooms/desk.py`. Keep a list of what the file holds after every line. Then write `docs/incident.md`. The check reads these lines:

        - `Lost bookings:` the owners who have a confirmation but no booking in the file after the last line.
        - `First wrong line:` date and time of the first call after which the file was wrong.
        - `Version D2 had read:` and `Version in the file when D2 saved:` two numbers, for the first loss.
        - `Would a second check before saving help:` starts with `yes` or `no`. Think of a desk that loads the file once more just before it saves.
        - `Call that closes the gap:` the name of the call in the file service.
        - `Prevention:` one thing that will keep this from coming back, and the role that owns it.

        One of the two losses has nothing to do with overlapping times. Explain it in your own words, because a repair that only looks at overlaps would miss it.
        """),
        dict(title="Two desks at the same moment", kind="repair", check=check("m6"), brief="""
        Repair what you described. After this milestone, whatever two desks do at the same moment, a confirmation and the file agree: whoever was told "confirmed" is in the file, once, and nobody else is.

        - Of two overlapping wishes exactly one is confirmed. The other person gets `Conflict`, as if they had come a second later.
        - Two wishes that do not overlap are both kept, with different ids.
        - Cancellations take part in this. A cancellation must not wipe out a booking that was made at the same moment.
        - If the file service refuses to save again and again, a desk stops trying and raises `Busy`. Choose a limit between 5 and 100 attempts. Nothing is booked then.

        `tools/turns.py` plays two desks in an order that you choose, without luck and without waiting. Use it to see the fault first:

        ```
        run(store, {"D1": job1, "D2": job2}, "D1 D2 D1 D2")
        ```

        The check plays all 128 orders of seven turns, and 150 seeded orders with five desks.
        """),
        dict(title="Every Wednesday, on two continents", kind="build", check=check("m7"), brief="""
        Now Dr Okafor's wish. `book_weekly(who, room, start, end, weeks, owner=None, zone=None)` books the same time on the clock for 1 to 20 weeks and returns the list of records. Teachers and librarians may use it. It books all weeks or none. If some weeks are taken, `Conflict` lists the clashes of the whole series.

        The rooms are in two time zones, see `zone` in `data/rooms.json`. A wish can also come from somebody who looks at a clock elsewhere: `book` gets the same extra parameter `zone=None`. Without it the times are those of the room.

        - Records keep `start` and `end` as local time of the room. They also get `start_utc` and `end_utc`, written like `2026-03-18T08:00Z`. Old records without these two fields still count.
        - Weekly means the same time on the clock on which the wish was made. A seminar at 09:00 in Hamburg starts at 08:00Z on 25 March and at 07:00Z on 1 April, because the clocks change on 29 March.
        - 10:00 in Halifax, weekly from 4 March, is 15:00, 14:00, 14:00, 14:00 and 15:00 in Hamburg. Halifax changes its clocks three weeks earlier.
        - On 29 March the clock in Hamburg jumps from 02:00 to 03:00. A wish that starts or ends in between raises `BadRequest`, and the text names the date. One such week refuses the whole series.
        - On 25 October 02:30 happens twice in Hamburg. The first one is meant.
        - Limits count the minutes that really pass. 01:00 to 04:00 on 29 March is 120 minutes.
        - An unknown zone raises `BadRequest`.
        """),
        dict(title="Release 1.0 with the old spreadsheet", kind="release", check=check("m8"), brief="""
        The library wants to switch off the spreadsheet on the day of the release. `docs/legacy.md` describes its export. Write `rooms/legacy.py` with two functions.

        `import_legacy(store, rooms, text)` adds the lines in their order and returns a report, a dict with these keys:

        | Key | Content |
        |---|---|
        | `confirmed`, `cancelled`, `held` | lists of new ids, in the order of the lines |
        | `rejected` | a list of dicts with `line` and `why`. The header is line 1 |
        | `repeated` | how many lines repeat an earlier line exactly |
        | `already` | how many bookings of the text were in the file before this run |

        - Line `101` becomes the record `L-101`, with the same fields as other records. The name is kept even if it is not in `people.json`. The limits in minutes do not apply to old lines.
        - A line that overlaps a confirmed booking, also one from an earlier line, gets the status `"held"`. It blocks nothing. A person decides.
        - Unusable lines are rejected with a reason and the rest is imported: an unknown room or state, a date or time that does not exist, an end that is not after the start, a wrong number of columns, a number that was used before for a different booking. Empty lines are skipped.
        - A second run adds nothing. A desk may book while the import runs, and the rule about overlaps holds.

        `remove_legacy(store)` is the way back. It removes every imported record, leaves everything else, and returns the removed ids. Ids that were given out are never given out again, also not after the way back.

        Then run the import with `data/bookings.json` and `data/legacy.csv` and write `docs/release-1.0.md` with the lines `Confirmed:`, `Cancelled:`, `Repeated lines:` (numbers), `Held for a person:` (ids), `Rejected lines:` (line numbers), `Way back:` (what to call) and `Who has to act:`.
        """),
        dict(title="The caretaker changes the rules", kind="change", check=check("m9"), brief="""
        Release 1.0 has been running for two weeks. Two messages arrive.

        > Caretaker: The Attic Studio is full of clay after every group. From Monday it needs 15 minutes of cleaning between two bookings. Only the studio.

        > Dr Duarte: I sometimes book two hours in a row, one by one. Nobody has to clean between me and me.

        A room can now have the setting `gap_minutes` in `data/rooms.json`. If it is missing, there is no gap.

        - Between bookings of two different owners at least that many minutes stay free, before and after. With ana from 10:00 to 11:00, ben can start at 11:15 or end at 09:45, not a minute closer.
        - Between two bookings of the same owner no gap is needed. They still may not overlap.
        - The rule is for new bookings, single and weekly. Bookings that were confirmed before the change stay confirmed, even without a gap.
        - Cancelled bookings need no cleaning. The day, the signs and the records show the real times, without the gap.
        - The import of the old spreadsheet ignores the gap. Those groups have already been told their times.

        Switch it on for the attic with 15 minutes. All other rooms work as before.
        """),
        dict(title="Hand it over", kind="write", check=check("m10"), brief="""
        In summer somebody else will look after this program. Leave them tests that they can trust and one page that they will read.

        **Tests.** `python3 -m unittest discover -s tests` must run from a clean folder and pass, with at least 8 tests. At least one of them has to play two desks at once with `rooms.store.Store` and `tools/turns.py`. The check tries your tests on a copy in which the file service accepts every save, and there one of them must fail. A test that cannot fail protects nobody.

        **Page.** `docs/handoff.md` has these lines:

        - `The rule that must never break:`
        - `Start of a booking:` and `End of a booking:`
        - `Run the tests:` the command
        - `Owner of the file service:`
        - `Undo release 1.1:` how to switch the cleaning gap off again
        - `Waiting for a decision:` the ids of the held bookings from your release note
        - `Limit:` at least two such lines. Each says something that the program does not do or does badly. Look for them, there are more than two.
        """),
    ],
    solution=SOLUTION,
    design_choices="""
    **How should two desks agree?** Three designs work.

    - *Load, change, save only if nobody saved in between, otherwise start again.* It needs nothing except `save_if`. The cost: under heavy use the same work is done several times, and you need a limit and an honest error when it is reached. For a library with a few bookings per minute this is the cheapest right answer.
    - *One desk takes a lock at the file service, works, and gives it back.* No repeated work. The cost: a desk that crashes while it holds the lock stops everybody, so you need an expiry, and then you need to think about a desk that wakes up after its lock expired. The file service offers no lock today.
    - *A database with a rule of its own against overlaps.* The rule then holds for every program, also for the one that somebody writes next year. The cost: a new system that somebody has to run, and IT has to agree.

    Checking a second time just before saving is not a fourth design. It makes the gap smaller and the fault rarer, which makes it harder to find.

    **Local time or UTC?** Conflicts are questions about moments, so they are decided in UTC. People plan with the clock on the wall, so a weekly series is counted there. Storing only UTC loses what the person meant if a country changes its rules for the clocks. Storing only local time makes one hour in October ambiguous. The records keep both, and the price is that the two could disagree. Only one place in the code writes them.

    **What to do with contradictions in old data?** Dropping them loses a promise that somebody has on paper. Confirming both breaks the one rule. Holding them for a person costs the librarian two phone calls.

    **Where does the cleaning gap live?** It could be added to the end of every booking. Then signs show wrong times and old bookings change their meaning. As part of the comparison it stays out of the data, and switching it off is one deleted line.
    """,
    debugging="""
    - **A fault that shows up in only some orders.** The message names the order, for example `D1 D2 D1 D1`. Put it into `tools/turns.py` and print the version at each `load` and each save. The first save that is based on an older version than the one in the file is the place.
    - **A random wish disagrees with the minute chart.** The message gives the room and the two times. Write these two bookings down as two lines on paper. There are only six ways in which two intervals can lie, and one of them is the one you forgot.
    - **A series is one hour off from some week on.** Print `start` and `start_utc` side by side. If the UTC time stays the same, the weeks were counted in UTC.
    - **A file is wrong after an error.** Look for a change that is saved before all checks are done.
    - **`No time zone found`.** The computer has no time zone data. That is not a fault in the program. Python looks in `/usr/share/zoneinfo` first and in the package `tzdata` second.
    """,
    refactor="""
    After milestone 8 the loop "load, change, save if nobody was faster" exists more than once. Look at the copies. Do they differ in anything except the change? If not, one function can take the change as a parameter. Import and way back live in another module with other errors, so also ask whether joining them makes either one harder to read.

    The function that decides about overlaps has gained a room, a zone and a gap over time. Check that there is still exactly one place in the program that compares two bookings. Two places will differ after the next change request.
    """,
    extensions=[
        "**Waiting list.** Somebody can wait for a taken time. When a booking is cancelled, the first person in the line gets an offer that ends after 30 minutes on an injected clock. Decide what happens if two offers would overlap.",
        "**A held booking is settled.** `settle(who, booking_id, keep)` lets the librarian confirm a held record if its time is free by then, or cancel it. Both decisions stay visible in the record.",
        "**A calendar feed.** Write the bookings of one room as an iCalendar text with time zones, and read it back with a parser that you write from the description of the format. Compare the two lists.",
        "**The same rule in a database.** Keep the bookings in SQLite. Let a trigger refuse overlaps and run your schedule tests against it. Compare what each version costs when somebody writes a second program.",
    ],
    rubric={
        "requirements": "The rules note decides all five cases from the messages, names what was left out, and asks at least one question that the messages do not answer. The change request in milestone 9 is answered for old, new, cancelled and imported bookings.",
        "correctness": "No order of desks and no import leads to two overlapping confirmed bookings. The record in the file always matches what the person was told. Both clock changes give the right moments.",
        "testing": "The learner's own tests play two desks at once and fail when the file service accepts stale saves. A boundary minute is tested on both sides, for example 11:14 and 11:15.",
        "design": "The rule engine is gone, and nothing replaced it but one function. Exactly one place compares two bookings, and exactly one place writes UTC times.",
        "reliability": "A refused save leads to a new attempt with fresh data, a limit, and `Busy`. The import can run twice and can be taken back without touching new bookings.",
        "performance": "The learner can say what one booking costs with 10,000 records (reading, comparing and writing all of them), and at which size that would no longer be acceptable.",
        "communication": "The incident note separates what was seen, the cause and the prevention, and blames no person. Release note and handoff give numbers and ids that a reader can check.",
    },
    wrong=[
        ("loads the file once more just before saving, and then saves without a condition", swap(SOLUTION, "rooms/desk.py", (
            """            version, bookings = self.store.load()
            result = change(bookings)
            if self.store.save_if(version, bookings):
                return result
""", """            change(self.store.load()[1])
            bookings = self.store.load()[1]
            result = change(bookings)
            self.store.save(bookings)
            return result
"""))),
        ("tries again with the new version number but with the old list", swap(SOLUTION, "rooms/desk.py", (
            """        for _ in range(TRIES):
            version, bookings = self.store.load()
            result = change(bookings)
            if self.store.save_if(version, bookings):
                return result
""", """        version, bookings = self.store.load()
        result = change(bookings)
        for _ in range(TRIES):
            if self.store.save_if(version, bookings):
                return result
            version = self.store.load()[0]
"""))),
        ("treats the end of a booking as taken", swap(SOLUTION, "rooms/overlap.py", (
            "if start < other_end + gap and other_start < end + gap:", "if start <= other_end + gap and other_start <= end + gap:"))),
        ("counts the weeks in UTC, so a seminar moves by an hour when the clocks change", swap(SOLUTION, "rooms/desk.py", (
            "        spans = [(days_later(start, 7 * n), days_later(end, 7 * n)) for n in range(weeks)]\n",
            """        clock = zone or self.rooms[room]["zone"]
        spans = []
        for n in range(weeks):
            shift = timedelta(days=7 * n)
            spans.append((on_the_wall(instant(start, clock) + shift, clock), on_the_wall(instant(end, clock) + shift, clock)))
"""), ("from rooms.errors import BadRequest, Busy", "from datetime import timedelta\n\nfrom rooms.errors import BadRequest, Busy"))),
        ("numbers new bookings by counting the records, so ids return after the way back", swap(SOLUTION, "rooms/desk.py", (
            'number = 1 + max((int(b["id"][1:]) for b in bookings if b["id"].startswith("B")), default=0)', "number = len(bookings) + 1"))),
        ("cleans only after the earlier booking and forgets the later one", swap(SOLUTION, "rooms/overlap.py", (
            "other_start < end + gap:", "other_start < end:"))),
    ],
    maintenance=dict(check=check("maint"), solution=MAINTENANCE, brief="""
    Four months later the library writes: "People cancel a booking to book another hour. In between, somebody else takes the old time, and then they have nothing. Can a booking be **moved**?"

    Add `BookingDesk.move(who, booking_id, start, end, zone=None)`. The booking keeps its id, its room and its owner, and gets new times. The result is the record.

    - It works completely or not at all. If the new time is taken, `Conflict` names the clashes and the old time stays booked. At no moment can another desk see the booking without a time.
    - A booking may overlap its own old time: 09:00 to 10:00 can move to 09:30 to 10:30.
    - The rules of booking hold: the limits in minutes of the person at the keyboard, the cleaning gap, the time zones, and the times that the clocks skip.
    - Who may cancel a booking may also move it. Everybody else gets `NotAllowed`. An unknown id, or a booking that is cancelled or held, raises `BadRequest`.
    - Two desks at the same moment are treated as in milestone 6.
    """),
)
