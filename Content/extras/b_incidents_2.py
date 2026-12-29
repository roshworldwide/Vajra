"""Incidents 3 and 4: a table that grew sixty times overnight, and retries that kept a short pause alive."""


def c(text, right, why):
    return {"text": text, "right": right, "why": why}


def clue(id, at, kind, text, noise=False):
    return {"id": id, "at": at, "kind": kind, "text": text, "noise": noise}


def move(id, title, stage, reversible, good, result):
    return {"id": id, "title": title, "stage": stage, "reversible": reversible, "good": good, "result": result}


incidents = [
    {
        "id": "inc-table-growth",
        "title": "Half a minute to open class 7B",
        "brief": """
        Forty schools use one web program to record who is present. Teachers open the class list at the start of the first lesson. Next to each name the list shows how often this pupil was absent during the last two weeks.

        It is Monday, 08:15. Teachers are waiting and nobody has released anything. Each chart covers 07:00 to 08:15 in steps of five minutes.
        """,
        "clues": [
            clue("c1", "08:02", "Report", "Three schools phone within five minutes: “The class list needs half a minute. We are writing on paper.”"),
            clue("c2", "08:03", "Metric", "Half of the class lists need more than 27 seconds. Last Monday at the same time it was 0.2 seconds, with just as many lists."),
            clue("c3", "08:04", "Deploy", "The last release was twelve days ago."),
            clue("c4", "08:05", "Report", "The school in the valley has had new wireless routers since Saturday. A teacher there is sure that they are the reason.", True),
            clue("c5", "08:06", "Metric", "The database uses all 8 processors. Its disk is almost idle, and no statement waits for a lock."),
            clue("c6", "08:07", "Log", "Most time goes into `SELECT day, status FROM marks WHERE pupil_id = ? AND day >= ?`. Each run reads 2,400,000 rows and returns about 6."),
            clue("c7", "08:08", "Log", "`WARN 3 failed sign-ins for user caretaker`", True),
            clue("c8", "08:09", "Trace", "Class 7B has 28 pupils. The page runs that statement 28 times, one after the other. With nobody else around, each run takes 0.24 seconds."),
            clue("c9", "08:10", "Report", "Team calendar, Sunday 21:00: “Import of the old attendance records done. 2,360,000 rows added, all sums agree.”"),
            clue("c10", "08:11", "Log", "Asked for its plan, the database answers `SCAN marks`."),
            clue("c11", "08:12", "Metric", "The web servers use 64 % of their memory, as on every other day.", True),
            clue("c12", "08:13", "Deploy", "A setting `show_absence_count` can hide the two-week number without a release. Marking who is present works without it."),
            clue("c13", "08:14", "Log", "On an idle copy, an index on `(pupil_id, day)` was built in 9 seconds. The statement then read 7 rows."),
        ],
        "series": [
            {"name": "Time to open a class list, half of them", "unit": "s", "values": [6.7, 6.7, 6.8, 6.8, 6.9, 7.2, 7.9, 9.4, 13, 17, 21, 25, 27, 28, 28, 27]},
            {"name": "Class lists asked for", "unit": "a minute", "values": [4, 6, 9, 14, 22, 35, 48, 61, 72, 84, 95, 102, 98, 91, 84, 76]},
            {"name": "Rows read by the database", "unit": "million a second", "values": [4.5, 6.7, 10.1, 15.7, 24.6, 39.2, 53.8, 68.3, 80, 80, 80, 80, 80, 80, 80, 80]},
        ],
        "impact": [
            c("Teachers in all forty schools who open a class list this morning", True, "The slow part is the shared database, so every school meets it. The three that phoned are only the first."),
            c("Only the school in the valley, because of its new routers", False, "Three schools phoned, and the page time is measured on our side of the network."),
            c("Pupils may be missing from the records, because attendance is being written on paper", True, "Somebody has to type those sheets in later. Tell the schools to keep the paper."),
            c("Nobody, because each list does open in the end", False, "28 seconds in front of a class is long enough to give up. The paper proves it."),
        ],
        "moves": [
            move("m1", "Ask the database how it runs the slowest statement", "investigate", True, True, "`SCAN marks`: it reads the table from the first row to the last, 28 times for one class."),
            move("m2", "Compare the size of the table with last week", "investigate", True, True, "Friday: 40,000 rows. Today: 2,400,000. That is 60 times as many, and a scan takes 60 times as long. 4 ms became 240 ms."),
            move("m3", "Ask every school to measure its internet speed", "investigate", True, False, "Forty phone calls later you have forty good results. The first lesson is over."),
            move("m4", "Hide the two-week number with `show_absence_count`", "mitigate", True, True, "At 08:17 class lists open in 0.1 seconds. Teachers miss one number for a day. They can record attendance again."),
            move("m5", "Start four more web servers", "mitigate", True, False, "The web servers were not busy. The database still reads 80 million rows a second and cannot read more. Nothing changes for the teachers."),
            move("m6", "Delete the rows that were imported on Sunday", "mitigate", False, False, "The lists are fast again. But since Sunday evening the offices have corrected 1,140 of these old records, and the corrections are gone with them."),
            move("m7", "Build the missing index right now, in the middle of the rush", "mitigate", True, False, "In this database a normal index build blocks writing. On busy processors it takes 70 seconds, and in this time nobody can record attendance. Afterwards all is fast. Hide the number first, then build the index in peace."),
        ],
        "cause": [
            c("The import damaged the attendance records", False, "All sums agree, and the lists show correct names and marks. The new rows are right. There are only many of them."),
            c("The statement reads the whole table for each pupil, and the table grew 60 times overnight", True, "28 pupils × 2,400,000 rows are 67 million rows for one class list."),
            c("More teachers than usual opened their lists", False, "Last Monday had the same number of lists and took 0.2 seconds."),
            c("The index was missing from the first day. With 40,000 rows nobody could notice.", True, "A cost that grows with the table stays hidden while the table is small. The data changed, and the old code met its limit."),
        ],
        "verify": [
            c("After the index is built, the statement reads about ten rows instead of 2,400,000", True, "This measures the cause itself. It is true at any hour, also when nobody is waiting."),
            c("The page opens quickly for you at 09:30", False, "At 09:30 hardly anybody opens a list. One fast page then says little about 100 lists a minute."),
            c("On Tuesday at 07:55, with the number visible again, half of the lists open within 0.3 seconds", True, "This is the same rush with the same feature. It compares like with like."),
        ],
        "prevention": [
            c("Test the frequent statements against a copy with ten times today's rows, and fail when the work grows with the table", True, "Count the work and not the seconds. Then the test gives the same answer on every computer."),
            c("Give every column its own index", False, "Each index takes space and makes every write slower. Choose indexes for statements that really run."),
            c("Measure the most used pages before and after a large import, and plan how to take it back", True, "Ten minutes on Sunday evening would have shown a page time of seven seconds."),
            c("Never import old data again", False, "The schools need these records. The rule would protect the program from its purpose."),
        ],
        "followup": """
        The index on `(pupil_id, day)` is in place. Now the offices ask for a new list: all pupils who are absent today, in all classes.

        The statement ends with `WHERE day = ?`. Does the new index help it? Think of a phone book that is sorted by surname and then by first name, and look for everybody whose first name is Kim. Predict the plan first, then ask the database.
        """,
        "test": '''
        """The table grows ten times. The work for one pupil must not grow with it."""
        import sqlite3

        QUESTION = "SELECT day, status FROM marks WHERE pupil_id = ? AND day >= ?"


        def work(pupils, index):
            """Counts the steps of the database engine, in units of 50. No clock is involved."""
            db = sqlite3.connect(":memory:")
            db.execute("CREATE TABLE marks (pupil_id INTEGER, day INTEGER, status TEXT)")
            db.executemany("INSERT INTO marks VALUES (?, ?, 'present')", ((p, d) for d in range(20) for p in range(pupils)))
            if index:
                db.execute("CREATE INDEX marks_pupil_day ON marks (pupil_id, day)")
            steps = 0

            def tick():
                nonlocal steps
                steps += 1
                return 0

            db.set_progress_handler(tick, 50)
            assert len(db.execute(QUESTION, (7, 10)).fetchall()) == 10
            return steps, db.execute("EXPLAIN QUERY PLAN " + QUESTION, (7, 10)).fetchone()[3]


        for name, index in (("the table without an index", False), ("the repaired table", True)):
            (small, _), (large, plan) = work(100, index), work(1000, index)
            print(f"caught in {name}: work grew from {small} to {large} units. Plan: {plan}" if large > 2 * small + 5
                  else f"passed for {name}: {small} units, then {large}. Plan: {plan}")
        ''',
        "model_summary": """
        **For the schools.** On Monday morning until 08:17 class lists opened very slowly. No attendance record was lost. If you wrote on paper, please type it in today. The number of absences in the last two weeks was hidden until the evening and is back now.

        **For maintainers.** On Sunday we imported 2,360,000 old records, and all of them are correct. The class list asks once per pupil for recent absences. No index supported this question, so each run read the whole table. With 40,000 rows a run took 4 ms. With 2,400,000 it took 240 ms, 28 times per class, and from 07:40 the database had no processor left.

        We hid the number at 08:17. At 16:30 we built an index on `(pupil_id, day)`. On Tuesday at 07:55 half of the lists opened within 0.2 seconds, with 101 lists a minute.

        **Next.** The database owner adds a test that counts the work of the ten most used statements on a large copy. It runs before each release and before each import. We review it after the next import in March.

        **Unsure.** The page still asks 28 times where one statement could do. We have not measured what that costs.
        """,
    },
    {
        "id": "inc-retry-storm",
        "title": "Forty seconds that lasted half an hour",
        "brief": """
        People choose cinema seats in a phone app. The app asks a web server, the web server asks the booking service, and the booking service asks the seat store. The seat store is the only one that knows which seats are free.

        It is Friday, 18:58. Nobody can see a seat plan. Each chart covers 18:20 to 18:58 in steps of two minutes.
        """,
        "clues": [
            clue("c1", "18:47", "Report", "“The wheel turns, then it says *Please try again*. My friends get the same.” There are 40 messages like this."),
            clue("c2", "18:48", "Metric", "The seat store receives about 5,400 calls a second. At 18:28 it was 200. It can answer about 2,000."),
            clue("c3", "18:49", "Metric", "About 200 people a second open a film, as on every Friday evening."),
            clue("c4", "18:50", "Report", "Advance sales for a big film start tonight at 20:00. Several people are sure that this is the reason.", True),
            clue("c5", "18:51", "Log", "Seat store: `18:30:02 planned switch to second machine`, then `18:30:42 ready`. No errors since."),
            clue("c6", "18:52", "Log", "Seat store: `answered after 2.7 s, caller left 1.9 s ago`. This line repeats thousands of times."),
            clue("c7", "18:53", "Trace", "One person taps one film. The seat store receives 27 calls for it within 22 seconds, each given up after 0.8 seconds."),
            clue("c8", "18:54", "Log", "`Ticket printer in hall 3 is offline`", True),
            clue("c9", "18:55", "Deploy", "Yesterday the booking service received release 2.9: “On an error, try again up to two times.” The app and the web server have done the same for a year."),
            clue("c10", "18:56", "Report", "The seat store switches machines every month. Until now everything was normal again within a minute."),
            clue("c11", "18:57", "Report", "The newsletter went out at 18:00 and 4,000 people opened it. The marketing team asks whether they caused this.", True),
            clue("c12", "18:58", "Deploy", "The number of retries is a setting in the web server and in the booking service. A change needs no release and works within seconds."),
        ],
        "series": [
            {"name": "Calls to the seat store", "unit": "a second", "values": [201, 198, 204, 199, 200, 4100, 5350, 5410, 5380, 5440, 5400, 5370, 5420, 5390, 5400, 5430, 5380, 5410, 5400, 5390]},
            {"name": "Seat plans shown", "unit": "a second", "values": [201, 198, 204, 199, 200, 0, 0, 3, 2, 4, 1, 3, 2, 2, 5, 3, 2, 4, 3, 2]},
            {"name": "People opening a film", "unit": "a second", "values": [201, 198, 204, 199, 200, 203, 198, 200, 199, 201, 200, 199, 201, 200, 200, 201, 199, 200, 200, 200]},
        ],
        "impact": [
            c("Everybody who wants to choose a seat, since 18:30", True, "Of 200 people a second, about three see a plan. That is an outage for practically everyone."),
            c("The people who opened the newsletter", False, "4,000 people within an hour are about one a second. All 200 a second are affected."),
            c("People with a ticket in their phone may still get in, if the door check does not need the seat store. Ask before you announce it.", True, "Say clearly what still works, but only after somebody has checked it. At 18:58 people are standing at the doors."),
            c("Nobody after 18:30:42, because the seat store reported that it was ready", False, "The store is running and has no spare second. “Ready” describes the machine and not what people get."),
        ],
        "moves": [
            move("m1", "Follow one single tap through all four programs", "investigate", True, True, "App 3 attempts, for each of them the web server 3, for each of those the booking service 3. 3 × 3 × 3 = 27 calls."),
            move("m2", "Put the number of people next to the number of calls", "investigate", True, True, "200 people and 5,400 calls a second. The people have not changed, the calls per person have."),
            move("m3", "Raise the time limit from 0.8 to 10 seconds, so that calls can finish", "mitigate", True, False, "Now each program holds many more open calls while it waits. After three minutes the web servers run out of memory as well."),
            move("m4", "Restart the seat store", "mitigate", False, False, "It is away for 40 seconds, comes back empty and finds 5,400 calls a second waiting. This is the situation of 18:30 once more."),
            move("m5", "Set the retries of the web server and the booking service to zero", "mitigate", True, True, "Only the app still tries up to three times. That is at most 600 calls a second, and the store can answer 2,000. At 19:01 the seat plans are back."),
            move("m6", "Let at most 1,500 calls a second reach the seat store and refuse the others at once", "mitigate", True, True, "The store answers in time again, so its work reaches people. Many still see an error for some minutes, and then the calls fall by themselves, because successful calls are not repeated."),
        ],
        "cause": [
            c("The rush for the advance sale", False, "It starts at 20:00, and the number of people opening a film is flat."),
            c("Three programs in a row each try three times, so one tap can become 27 calls", True, "Until yesterday it was 3 × 3 = 9, or 1,800 calls a second at the worst. The store could just manage that. With 5,400 it cannot catch up."),
            c("The second machine of the seat store is broken", False, "It answers 2,000 calls a second without errors. The answers come too late, because too much is asked."),
            c("The switch at 18:30 started it, and the retries kept it going after the switch was over", True, "Two questions, two answers. Only the second one explains why 40 seconds became half an hour."),
        ],
        "verify": [
            c("The seat store answers a test call from your desk", False, "It answered during the outage as well. Each answer was too late for the person waiting."),
            c("There is about one call for each person, and as many seat plans as people opening a film", True, "Both numbers were far apart since 18:30. When they meet again, the loop is broken."),
            c("Rehearse a 40 second pause on a quiet morning, with new settings, and watch it recover alone", True, "The fault only shows after a pause. Without a pause you have tested the easy case."),
        ],
        "prevention": [
            c("Let only one program retry, with growing random waits and a limit for all retries together", True, "For example: retries may add at most 10 % to the normal calls. In a real outage the limit is reached at once and the load stays bounded."),
            c("Buy a seat store that can answer 5,400 calls a second", False, "The next program in the row that tries three times turns 27 into 81. The cost of the multiplication would only be paid later."),
            c("Let the seat store refuse work above its limit, and drop calls whose caller has already left", True, "Then it spends its time on answers that somebody still wants."),
            c("Never switch machines again", False, "The switch is planned practice for a failure. Without it, the first real failure would be the first test."),
        ],
        "followup": """
        Showing a seat plan twice does no harm. The team now wants the same retry code for a new call: “Reserve seat 14 in row F.”

        A call is given up after 0.8 seconds without an answer. List what may have happened to the seat. What must the call carry, and what must the seat store remember, before anybody may repeat it?
        """,
        "test": '''
        """Counts how many calls one tap causes while the seat store does not answer."""


        class SeatStore:
            def __init__(self):
                self.calls = 0

            def plan(self):
                self.calls += 1
                raise TimeoutError("no answer")


        def with_retries(call, retries):
            """Wraps a call so that it is repeated after an error."""
            def wrapped():
                for attempt in range(retries + 1):
                    try:
                        return call()
                    except TimeoutError:
                        if attempt == retries:
                            raise
            return wrapped


        def calls_for_one_tap(app, web, booking):
            store = SeatStore()
            tap = with_retries(with_retries(with_retries(store.plan, booking), web), app)
            try:
                tap()
            except TimeoutError:
                pass
            return store.calls


        PEOPLE, STORE_CAN_ANSWER = 200, 2000        # both per second
        for name, retries in (("release 2.9", (2, 2, 2)), ("the repair", (2, 0, 0))):
            calls = calls_for_one_tap(*retries)
            load = PEOPLE * calls
            print(f"caught in {name}: {calls} calls for one tap, {load} a second. The store cannot catch up." if load > STORE_CAN_ANSWER
                  else f"passed for {name}: {calls} calls for one tap, {load} a second at most")
        ''',
        "model_summary": """
        **For cinema guests.** On Friday from 18:30 to 19:01 the app could not show seat plans, so no seats could be booked. Tickets that were already bought stayed valid. Nobody was charged twice.

        **For maintainers.** At 18:30 the seat store switched machines and was silent for 40 seconds, as planned. During this time the app, the web server and the booking service each repeated their failed calls twice. One tap became up to 27 calls. 200 people a second produced 5,400 calls a second, and the store can answer 2,000. It answered calls that had already been given up, so they were repeated again. The load kept itself alive after the store was back.

        The third layer of retries arrived yesterday with release 2.9. With two layers the worst case was 1,800 calls, just below the limit. At 19:00 we set the retries of the web server and the booking service to zero. One minute later 197 plans a second were shown.

        **Next.** The owner of the app keeps the only retry, with random waits and a limit of 10 %. The owner of the seat store adds a limit for accepted calls. Both are checked in a rehearsal with a 40 second pause on the first Tuesday of next month.

        **Unsure.** We assume that people also tapped again by hand. We have no count of it.
        """,
    },
]
