"""Incidents 1 and 2: a bad release that hides below the alarm, and a cache that empties all at once."""


def c(text, right, why):
    return {"text": text, "right": right, "why": why}


def clue(id, at, kind, text, noise=False):
    return {"id": id, "at": at, "kind": kind, "text": text, "noise": noise}


def move(id, title, stage, reversible, good, result):
    return {"id": id, "title": title, "stage": stage, "reversible": reversible, "good": good, "result": result}


incidents = [
    {
        "id": "inc-release-amounts",
        "title": "The school class that could not pay",
        "brief": """
        A ferry line sells tickets on its website. Four servers share the work. It is 11:30 on a Tuesday, and you are on call.

        The help desk has a small pile of complaints. The alarm is silent. Each chart covers 10:00 to 11:30 in steps of five minutes. The number next to a chart is its latest value.
        """,
        "clues": [
            clue("c1", "10:52", "Report", "A teacher phones: “I want to pay for 31 pupils. The page says *Something went wrong*. I have tried three times.”"),
            clue("c2", "10:58", "Metric", "96 of 100 payment attempts succeed. The alarm rings below 95, so nobody was called."),
            clue("c3", "11:02", "Report", "The payment provider announces maintenance for tonight, 23:00 to 23:30.", True),
            clue("c4", "11:04", "Log", "`WARN certificate for mail.internal expires in 19 days`", True),
            clue("c5", "11:06", "Report", "The help desk has 14 complaints since 10:30. All are groups, lorries or families with cabins. Nobody with a single ticket has called."),
            clue("c6", "11:09", "Log", "`ERROR pay booking=88214 ValueError: invalid literal for int() with base 10: '1,240'`"),
            clue("c7", "11:10", "Metric", "Server 2 uses 71 % of its processor, the others about 40 %. It has been like this since last week, because server 2 also builds the timetable.", True),
            clue("c8", "11:12", "Deploy", "Release 4.18 reached all four servers between 10:20 and 10:28. Its notes say: “New receipt layout. Tidied the code for amounts.”"),
            clue("c9", "11:14", "Trace", "Booking 88214: price 1240.00, shown as `1,240.00`, handed to the payment step, error after 3 ms. The payment provider was never called."),
            clue("c10", "11:16", "Report", "Two people at the phones found a way around it. They split large groups into two bookings, and both halves go through."),
            clue("c11", "11:18", "Log", "The test run of 4.18 was green: 212 tests. The largest amount in the test data is 640.00."),
            clue("c12", "11:20", "Deploy", "Release 4.17 is still on every server. Switching back takes about 90 seconds. Release 4.18 did not change the database."),
        ],
        "series": [
            {"name": "Failed payments, all", "unit": "%", "values": [0.1, 0.2, 0.1, 0.1, 0.2, 2.1, 4.0, 3.8, 4.3, 4.1, 3.9, 4.2, 4.4, 4.0, 3.7, 4.1, 4.2, 4.0, 4.1]},
            {"name": "Failed payments, 1,000 euros and more", "unit": "%", "values": [0, 0, 0, 0, 0, 52, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100]},
            {"name": "Payment attempts", "unit": "a minute", "values": [41, 43, 42, 44, 43, 42, 44, 45, 43, 42, 44, 46, 45, 44, 43, 45, 46, 44, 45]},
        ],
        "impact": [
            c("Everybody who buys a ticket right now", False, "96 of 100 attempts still succeed. Calling this a total outage would send people to the wrong place."),
            c("Everybody whose booking costs 1,000 euros or more. Not one of them can pay.", True, "The second chart stands at 100 % since 10:30. For this group the shop is closed."),
            c("Nobody yet, because the alarm has not rung", False, "The alarm watches one total. A small group with a complete failure fits below its line."),
            c("About 4 in 100 attempts, but a much larger share of the money, because these are the largest bookings", True, "Around 120 attempts have failed so far. Count what people lose, and not only how many requests failed."),
        ],
        "moves": [
            move("m1", "Sort the failed payments by server, by payment method and by amount", "investigate", True, True, "Servers and payment methods fail equally often. The amount separates them cleanly: nothing below 1,000.00 fails, everything from 1,000.00 up does."),
            move("m2", "Compare the first failure with the release times", "investigate", True, True, "The first failure is from 10:22, on the first server that received 4.18. The hour before has none of this kind."),
            move("m3", "Read everything that changed in 4.18 before touching anything", "investigate", True, False, "There are 2,300 changed lines, most of them layout. After half an hour you have an idea, and 50 more payments have failed. This reading can wait until people can pay."),
            move("m4", "Restart all four servers", "mitigate", False, False, "For a minute nobody can buy anything, and whoever was halfway through a booking starts again. Then the servers come back with the same release and the same failure."),
            move("m5", "Write a quick repair and send 4.19 to all four servers at once", "mitigate", True, False, "The repair goes out at 11:58, unread by anybody else. It works for the comma. That is luck: you changed code in a hurry while a tested version was one switch away."),
            move("m6", "Switch all four servers back to 4.17", "mitigate", True, True, "Done at 11:33. The next booking above 1,000 euros is paid at 11:34. You have not proved the cause yet, and you did not need to."),
        ],
        "cause": [
            c("The payment provider refuses large sums", False, "The trace ends after 3 ms, before the provider was called. It never saw these payments."),
            c("The new code for amounts cannot read the comma in `1,240.00`", True, "From 1,000 up, the screen text contains a comma. `int(\"1,240\")` raises an error, and the log shows exactly that text."),
            c("Server 2 is overloaded", False, "It was just as busy last week, and all four servers fail equally often."),
            c("No test used an amount of 1,000 or more, and the alarm looked only at the total", True, "This did not break the payment. It explains why the fault got out and why it stayed for an hour."),
        ],
        "verify": [
            c("Watch bookings from 1,000 euros up until about twenty have been paid without an error", True, "This is the group that suffered. At fewer than two a minute, that takes some ten minutes. Three good ones would be thin evidence."),
            c("Check that more than 95 % of all payments succeed", False, "They did so during the whole incident. This number cannot tell the two states apart."),
            c("Check that the release tool reports 4.17 on four servers", False, "You need this, but it only tells you what is installed. It says nothing about what customers see."),
            c("Pay a test booking of 1,240.00 from start to receipt", True, "One controlled example goes through the exact step that failed. Do it together with the real numbers."),
        ],
        "prevention": [
            c("Pass amounts between the parts as whole cents, and turn them into text only for the screen", True, "Then no program has to read what was written for people. The comma cannot come back in another form."),
            c("Remind everybody to be more careful with amounts", False, "Everybody was careful. A rule that depends on memory has no way to fail loudly."),
            c("Add 999.99, 1,000.00 and 1,234,567.00 to the tests that go from screen to payment", True, "The first two sit on both sides of the boundary, the third has two commas."),
            c("Send a release to one server first, and compare failures by size of booking before going on", True, "The group from 1,000 up would have shown 100 % failures on one server after a few minutes."),
            c("Forbid releases before noon", False, "The same fault would then have started after noon."),
        ],
        "followup": """
        The repaired code removes commas before it reads the amount. All tests are green.

        Next week a new route opens. In that country people write `1.240,00`, and the new form sends exactly that. What does your repaired code make of `1.240`? Is it one euro and 24 cents, or 1,240 euros? Decide which part of the system is allowed to answer this question, and what it should do with a text it cannot be sure about.
        """,
        "test": '''
        """A small model of the payment step. Every amount must survive the way from the screen to the payment."""


        def show(cents):
            """What the screen shows, and what the payment step receives."""
            return f"{cents // 100:,}.{cents % 100:02d}"


        def read_418(text):
            whole, part = text.split(".")
            return int(whole) * 100 + int(part)


        def read_repaired(text):
            whole, part = text.split(".")
            return int(whole.replace(",", "")) * 100 + int(part)


        def first_fault(read):
            for cents in (0, 5, 64000, 99999, 100000, 124000, 123456700):
                try:
                    got = read(show(cents))
                except ValueError as error:
                    return f"{show(cents)} stops with: {error}"
                if got != cents:
                    return f"{show(cents)} became {got} cents"
            return None


        for name, read in (("release 4.18", read_418), ("the repair", read_repaired)):
            fault = first_fault(read)
            print(f"caught in {name}: {fault}" if fault else f"passed for {name}: 7 amounts arrive unchanged")
        ''',
        "model_summary": """
        **For customers.** On Tuesday from 10:22 to 11:33 it was not possible to pay for bookings of 1,000 euros or more. Smaller bookings were not affected. No money was taken for the failed attempts. If you gave up, please try again. The help desk will phone every group that left its number.

        **For maintainers.** Release 4.18 changed how the payment step reads amounts. It received the text made for the screen, and `1,240.00` contains a comma that `int` does not accept. About 120 attempts failed. We switched back to 4.17 at 11:33, and the next 23 large bookings were paid.

        The fault stayed for over an hour for two reasons. Our largest test amount was 640.00. The alarm watches all payments together, and 96 % looked healthy.

        **Next.** The maintainer of the payment step changes the interface to whole cents by Friday. The release manager adds a comparison by size of booking to the one-server stage. We check it with a rehearsal in which one server fails on purpose for large amounts.

        **Unsure.** We do not know how many people gave up after the first error and never called.
        """,
    },
    {
        "id": "inc-cache-hour",
        "title": "Every hour, on the hour",
        "brief": """
        A public website shows the water quality of 412 bathing places. Its start page contains a map with the trend of the last seven days. Computing the map is slow, so the finished map is kept in a cache. New measurements arrive once an hour. A visit that has waited 30 seconds gives up, and its database statement is cancelled.

        It is 11:14 on the first hot Monday of the year, and the page is white. Each chart covers 08:00 to 11:10 in steps of five minutes.
        """,
        "clues": [
            clue("c1", "11:03", "Report", "A lifeguard writes: “The page has been white for three minutes. At ten it did this too, but only for half a minute.”"),
            clue("c2", "11:04", "Metric", "The database has used all 8 processors since 11:00. From 10:01 to 10:59 it used 9 % of them."),
            clue("c3", "11:05", "Report", "Heat wave on the radio news. There are nearly four times as many visitors as at eight o'clock."),
            clue("c4", "11:06", "Log", "All 100 database connections are busy. All 100 run the same statement, the one for the map."),
            clue("c5", "11:07", "Log", "`WARN backup server: disk 81 % full`", True),
            clue("c6", "11:08", "Deploy", "The last release was on Friday at 16:00. It gave the quality labels new colours.", True),
            clue("c7", "11:09", "Log", "`06:00:00 warm-up: stored map and 412 place pages, all end at 07:00:00`. The same rule applies to every later copy: it ends at the next full hour."),
            clue("c8", "11:10", "Report", "A colleague suspects an attack, because thousands of requests come from a few addresses. All of those addresses belong to mobile phone networks, where many customers share one address.", True),
            clue("c9", "11:11", "Trace", "The first map after 08:00 was ready after 18 seconds, after 09:00 it took 25, after 10:00 it took 29."),
            clue("c10", "11:12", "Trace", "A visit at 11:00:01: map not in cache, statement started, cancelled after 30 s, nothing stored. All visits since then look like this."),
            clue("c11", "11:13", "Log", "At night, when it runs alone, the map statement needs 3.1 seconds of one processor."),
            clue("c12", "11:14", "Metric", "The cache uses 22 % of its memory. No entry was ever pushed out to make room."),
        ],
        "series": [
            {"name": "Visits", "unit": "a minute", "values": [700, 720, 745, 770, 800, 830, 865, 900, 940, 980, 1020, 1060, 1100, 1130, 1165, 1200, 1240, 1280, 1320, 1365, 1410, 1455, 1500, 1550, 1600, 1660, 1730, 1800, 1880, 1960, 2040, 2130, 2220, 2310, 2410, 2510, 2600, 2680, 2750]},
            {"name": "Longest wait for a page", "unit": "s", "values": [18, 0.3, 0.2, 0.3, 0.2, 0.2, 0.3, 0.2, 0.3, 0.2, 0.2, 0.3, 25, 0.3, 0.2, 0.2, 0.3, 0.2, 0.3, 0.3, 0.2, 0.2, 0.3, 0.2, 29, 0.3, 0.2, 0.3, 0.2, 0.3, 0.2, 0.2, 0.3, 0.2, 0.3, 0.2, 30, 30, 30]},
            {"name": "Copies of the map statement", "unit": "at once", "values": [100, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 100, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 100, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 100, 100, 100]},
        ],
        "impact": [
            c("Everybody who has opened the start page since 11:00, about 2,700 visits a minute", True, "The longest wait has been at the 30 second limit since then, and nothing new was stored in the cache."),
            c("People at the bathing places, who cannot see whether the water is safe", True, "This is why a white page matters here. A short note by phone or on the radio can help them before the site does."),
            c("Only visitors with mobile phones", False, "Many visitors use phones today, so they dominate the complaints. Everybody waits for the same map."),
            c("Hardly anybody, because it always goes away after some seconds", False, "It did so at 8, 9 and 10 o'clock, each time a little later. This time it has lasted 14 minutes."),
        ],
        "moves": [
            move("m1", "List the running database statements and group equal ones", "investigate", True, True, "One statement, 100 times. The database works hard on one answer that a single run would give to all."),
            move("m2", "Work out how long 100 copies need on 8 processors", "investigate", True, True, "100 × 3.1 seconds are 310 seconds of work. Shared among 8 processors that is about 39 seconds for each copy. The limit is 30. Only a copy with a head start can get to the end."),
            move("m3", "Raise the limit from 100 to 400 connections", "mitigate", True, False, "Now 400 copies share the 8 processors, and each would need about 155 seconds. They are further from the end than before. Set it back quickly."),
            move("m4", "Clear the whole cache so that everything is fresh", "mitigate", False, False, "The place pages that had been renewed since 11:00 are gone as well. The map was not in the cache anyway. What you deleted has to be computed again under full load."),
            move("m5", "Show the old map while one process computes the new one", "mitigate", True, True, "The setting `serve_old_while_refreshing` exists and was off. The map of 10 o'clock is still on the disk. At 11:16 the page answers within 0.3 seconds, and within a minute the new map is stored."),
            move("m6", "Block the busiest addresses", "mitigate", True, False, "Four mobile networks lose access. That is a third of all visitors, and among them are the people at the water."),
        ],
        "cause": [
            c("Too many visitors for this database", False, "At 10:55 there were 2,500 visits a minute, and the database was almost idle. One map for all of them would be enough. The visitors only decide how bad the full hour gets."),
            c("The map ends for everybody at the same moment, and every visit then starts the same slow computation itself", True, "One missing entry turns into 100 equal statements that slow each other down."),
            c("An attack from a few addresses", False, "Mobile networks place thousands of customers behind one address. An attack would also not wait for the full hour."),
            c("After 30 seconds a visit is cancelled, and its half-finished map is thrown away", True, "At 10:00 the first copy was ready after 29 seconds, just in time. At 11:00 the 100 copies were there sooner, each one was a little slower, and none reached the end. The work of 14 minutes left nothing behind."),
        ],
        "verify": [
            c("Look at the page times at 11:40", False, "At 10:40 they were fine as well, and 20 minutes later nothing worked. Between two full hours this fault cannot be seen."),
            c("Watch 12:00 pass, with page times below a second", True, "The full hour is when the fault shows itself. Any other moment is a weaker test."),
            c("Count the map statements during the next refresh. There should be one.", True, "This checks the mechanism and not only its result. It would hold even if visitors stayed away by chance."),
        ],
        "prevention": [
            c("Let one process refresh an entry while all others get the old value", True, "It removes the crowd at the moment of refresh, for every entry and any number of visitors."),
            c("Let the 412 place pages end at different minutes instead of all at the full hour", True, "This spreads many entries over time. It does nothing for one popular entry like the map, so it only helps next to the first measure."),
            c("Put somebody in front of the screen at every full hour", False, "This turns a program fault into a duty roster."),
            c("Let the map end every minute, so that a bad phase is over sooner", False, "The phase of 11:00 did not end at all, because no copy was finished. You would meet the dangerous moment sixty times an hour."),
        ],
        "followup": """
        A week later the cache computer is replaced. The new one starts empty at 10:00 on a sunny morning, and its disk is empty too.

        Your repair shows the old map while a new one is computed. Now there is no old map. What does the first visitor see, and what do the next 100 see during the following three seconds? Write down the rule for an entry that has never existed.
        """,
        "test": '''
        """A model with a hand-moved clock. How often is one map computed when it ends under load?"""

        WORK = 3100          # one computation needs 3,100 ms
        HOUR = 3_600_000     # the map ends at the full hour
        VISIT_EVERY = 23     # about 2,600 visits a minute


        def every_visit_computes(now, cache, started):
            if now >= cache["ends"]:
                started.append(now)


        def one_refreshes(now, cache, started):
            if now >= cache["ends"] and not cache["busy"]:
                cache["busy"] = True
                started.append(now)          # all others get the old map


        def computations(visit):
            """Even if the database were never slowed down, how many computations begin?"""
            cache, started = {"ends": HOUR, "busy": False}, []
            for now in range(HOUR - 600, HOUR + 6000, VISIT_EVERY):
                if started and cache["ends"] == HOUR and now >= started[0] + WORK:
                    cache.update(ends=2 * HOUR, busy=False)        # the first result arrives
                visit(now, cache, started)
            return len(started)


        for name, visit in (("the old page", every_visit_computes), ("the repair", one_refreshes)):
            n = computations(visit)
            print(f"caught in {name}: one map was computed {n} times" if n != 1 else f"passed for {name}: one map, computed once")
        ''',
        "model_summary": """
        **For the public.** On Monday from 11:00 to 11:16 the bathing water page did not open. It was also slow for up to half a minute after 8, 9 and 10 o'clock. The measurements themselves were never lost or wrong. For some seconds after each full hour you may now see the map of the hour before, with its time next to it.

        **For maintainers.** The cached map ends at every full hour. From that moment each visit computed it again, up to the limit of 100 connections. 100 copies on 8 processors slow each other down. At 08:00 the first copy was ready after 18 seconds, at 10:00 after 29. Visits give up after 30 seconds, and then their statement is cancelled. At 11:00 there were 2,600 visits a minute, and no copy reached the end any more.

        We switched on `serve_old_while_refreshing` at 11:16 and watched 12:00. One statement ran for 3 seconds, and the longest wait for a page was 0.3 seconds.

        **Next.** The owner of the start page makes this setting the default and spreads the ends of the place pages over the hour. A load rehearsal in June lets the map end under 6,000 visits a minute and counts the statements.

        **Unsure.** We have not tested the start with an empty cache.
        """,
    },
]
