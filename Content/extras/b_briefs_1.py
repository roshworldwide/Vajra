"""Design briefs 1 to 4: small load with a hard deadline, printed links, senders that never sleep, one minute a year."""


def c(text, right, why):
    return {"text": text, "right": right, "why": why}


briefs = [
    {
        "id": "brief-school-lunch",
        "title": "Lunch orders before nine",
        "brief": """
        A school kitchen cooks for 1,200 pupils. Today a sheet of paper goes from class to class, and the kitchen counts by hand. The school wants an app: choose one of three meals until 09:00, then the kitchen prints one page with three totals.

        Nearly everybody orders during the last 15 minutes. A day has 96 quarters of an hour, so the peak factor is set to 96. One order takes about 220 bytes and is kept for 200 school days.
        """,
        "people": 1200, "per_day": 1, "peak": 96, "bytes": 220, "days": 200,
        "ask": [
            "May a pupil change or cancel an order, and until when?",
            "What does the kitchen do at 09:00 if the app cannot be reached?",
            "Who may see that a pupil ordered the meal without nuts?",
            "Does an order at 09:00:00 still count, and whose clock decides?",
            "What happens to a pupil who did not order?",
        ],
        "simplest": """
        One program on one small computer with one database file. At the peak there are 1.3 orders a second, and any computer can do that.

        One table, `orders`, with pupil, day, meal and time of the last change. The pair (pupil, day) is unique, so a second order replaces the first one. No queue, no cache and no second server are needed.

        The server's clock decides about 09:00, and the answer to the pupil says so. At 09:01 the program writes the three totals into a page that the kitchen can open and print. The same page is sent by mail. If the program is down, the kitchen uses the average of the last four same weekdays. Ask the kitchen whether it agrees, because this is its decision.

        The hard part is not the load. It is the one moment a day at which the answer must exist.
        """,
        "twist": """
        In spring the kitchen adds a fourth meal: fresh fish. There are only 60 portions a day. On the first day 74 pupils received the message “Fish ordered”.

        The program had counted the fish orders, found fewer than 60 and then stored the new order.
        """,
        "broke": [
            c("One small computer is no longer fast enough", False, "The load is still 1.3 orders a second. Even one computer can run two orders at the same time, and that is enough for this fault."),
            c("Orders do not depend on each other", True, "Until now every order could be accepted by itself. With 60 portions the answer to one pupil depends on all the others. Counting and storing must become one step."),
            c("A pupil orders only once", False, "The unique pair still holds. The 74 orders come from 74 different pupils."),
            c("Totals are only needed once, after the deadline", True, "The number of fish portions must now be right at every moment before 09:00. It has turned from a report into a rule."),
        ],
        "review": [
            "Is it written down whether 09:00:00 is still in time?",
            "Can two pupils receive the last portion? Name the exact step that prevents it.",
            "Does the kitchen get its page when the school's internet is down?",
            "Which data about food and health do you store, who sees it, and when is it deleted?",
            "Would a machine or service in your drawing be missed if you removed it?",
        ],
    },
    {
        "id": "brief-poster-links",
        "title": "Short links on printed posters",
        "brief": """
        A town prints codes on posters, benches and bus stops. A phone reads the code, calls a short address like `/k7f2`, and is sent on to a long address. The town wants to know how often each code is used.

        On a busy day 500,000 people scan two codes each. After a concert the load can be 20 times the average. Each scan is stored with 120 bytes and kept for a year.
        """,
        "people": 500000, "per_day": 2, "peak": 20, "bytes": 120, "days": 365,
        "ask": [
            "Do we need every single scan, or a number for each code and day?",
            "How long does a printed code have to work? Ten years on a bench is normal.",
            "Who may create codes, and who checks where they lead?",
            "What should a person see when a code has been withdrawn?",
            "How fast must the page open on a slow phone connection?",
        ],
        "simplest": """
        One table maps the code to its target: code, long address, owner, created, active. A few thousand rows fit into the memory of one server, so a lookup costs almost nothing. The peak is about 231 scans a second.

        A scan does two things: answer with the redirect, then add one to a counter for (code, day). The counter may be written every few seconds from memory. If the server stops, a few seconds of counting are lost, and the town has agreed to that.

        Storing each scan would mean a million rows a day and 44 GB a year. Nobody has asked a question yet that needs them. The counters need one row for each code and day.

        A second server with the same table is worth its price here, because the printed codes cannot be changed. If the only server fails, every poster in town fails.
        """,
        "twist": """
        The swimming pool moves its website. The owner changes the target of the code on 40 benches. New visitors reach the new page. Many regular visitors still land on the old one, weeks later, and the counters show that their scans never arrive.

        The redirect was sent with status 301, “moved permanently”.
        """,
        "broke": [
            c("A printed code leads to the same address for ever", True, "The code on the bench is permanent, its target is not. Status 301 told browsers the opposite."),
            c("The server is asked at each scan", True, "Browsers may keep a permanent redirect and then skip the server. This also explains the missing counts. Send 302 or 307, or limit how long a redirect may be kept."),
            c("The table fits into memory", False, "It still does. The table on the server is correct, and the old answer lives in the phones."),
            c("The second server has an old copy of the table", False, "Then new visitors would sometimes see the old page too, and the scans would be counted."),
        ],
        "review": [
            "Which status does your redirect use, and how long may a phone keep it?",
            "What can go wrong if anybody may choose the target address?",
            "Do you store more about people than the town's question needs?",
            "What do people see when the code is unknown or withdrawn?",
            "Which cost grows with the number of scans, and which with the number of codes?",
        ],
    },
    {
        "id": "brief-bus-positions",
        "title": "Where is my bus?",
        "brief": """
        900 buses drive for a city. Each one sends its position every 5 seconds, day and night, also from the depot. That is 17,280 messages a day from each bus. The screens at the stops show how many minutes away the next bus is.

        A position has 64 bytes. The city wants to keep 30 days to study delays. Machines send evenly, so the peak is only 1.5 times the average.
        """,
        "people": 900, "per_day": 17280, "peak": 1.5, "bytes": 64, "days": 30,
        "ask": [
            "How old may a position be before a screen must stop showing minutes?",
            "Does a parked bus have to report every 5 seconds?",
            "Who uses the 30 days of history, and does it need every position?",
            "Can a position be linked to a driver? Who may see that?",
            "What happens in tunnels and on roads without a network?",
        ],
        "simplest": """
        One program receives the positions. It keeps the latest one for each bus in memory, 900 entries in all. The screens ask only this small table.

        The history is a file for each hour, and new positions are added at the end. 180 messages a second of 64 bytes are 11.5 kB a second. In 30 days this makes about 30 GB. The people who study delays read whole files, so a database is not needed for the start.

        If the program restarts, the table in memory is complete again after 5 seconds, because each bus reports. So it does not have to be saved. Each entry shows its age. Above 60 seconds the screens show the timetable and say that it is the timetable.

        Reducing the reports of parked buses would save more than any clever storage. Ask first whether that is allowed.
        """,
        "twist": """
        The buses get a new device. Without a network it stores its positions and sends them all when it is back. A bus leaves a tunnel and sends 48 positions within a second, and sometimes they arrive in the wrong order.

        Now the screens show buses that jump back two stops and then forward again.
        """,
        "broke": [
            c("The newest message is the newest position", True, "This was true while each bus sent one position at a time. Compare the time in the message with the stored one, and keep the later."),
            c("180 messages a second are the whole load", False, "48 extra messages do no harm. The program can take them, but it draws the wrong conclusion from them."),
            c("Every bus reports every 5 seconds, so a gap means that the bus is gone", True, "A gap can now be a tunnel, and old positions follow later. “Last seen” and “no longer driving” are different facts."),
            c("30 days of history fit on one disk", False, "The number of positions stays the same. They only arrive later."),
        ],
        "review": [
            "Can a screen show old data without saying so?",
            "Which clock does the time in a message come from, and what if it is wrong?",
            "What is lost when the receiving program restarts, and how long does it take to recover?",
            "Did you ask whether all 15.5 million positions a day are needed?",
            "Is it possible to follow one driver through the day? Should it be?",
        ],
    },
    {
        "id": "brief-exam-results",
        "title": "Results at eight o'clock",
        "brief": """
        Once a year 80,000 pupils get their exam results online at 08:00. Each of them looks three times that day. Nearly all of it happens in the first six minutes, which is one 240th of a day. For each view the program stores 200 bytes, so that it can answer complaints for a year.

        The results are ready the evening before. Nobody may see them early.
        """,
        "people": 80000, "per_day": 3, "peak": 240, "bytes": 200, "days": 365,
        "ask": [
            "How does a pupil prove who they are, and when do they receive that secret?",
            "How bad is it if somebody waits two minutes? How bad is it if somebody sees a wrong result?",
            "Can a result still change after 08:00?",
            "May schools see the results of their pupils earlier than the pupils?",
            "What is the plan if the page does not work at 08:00?",
        ],
        "simplest": """
        The results are known the evening before, so nothing has to be computed at 08:00. During the night a program writes one finished page for each pupil, 80,000 small files. At 08:00 the servers only look up a file and send it.

        The peak is 667 views a second. The daily average of 2.8 a second would have suggested that no planning is needed. The average is useless here, because the whole day happens in six minutes.

        The name of the file must not be guessable. Each pupil received a letter with a long random code. The program compares the code, checks the time on its own clock, and then sends the page. Before 08:00 it answers “not yet”, and it writes that down as well.

        Two rented servers for one week are enough. The most valuable preparation is a rehearsal one week earlier, with invented pupils and 1,000 views a second.
        """,
        "twist": """
        At 07:10 a teacher finds a mistake in the marking key for chemistry. 2,300 results have to change. The pages were written at midnight and copied to both servers. The person who runs that program is on a train, and it needs 50 minutes for all pupils.
        """,
        "broke": [
            c("The results do not change after the evening before", True, "All the preparation rested on this. Prepared pages are fast because they are copies, and a copy must be made again when its source changes."),
            c("It is enough to be able to write all pages at once", True, "50 minutes from 07:10 leave no time to look at the pages. A program that rewrites only 2,300 pages needs about 90 seconds."),
            c("Two servers can send 667 pages a second", False, "They still can. The problem is what the pages say."),
            c("The random codes are safe", False, "The codes have not changed, and nobody has seen a page before 08:00."),
        ],
        "review": [
            "How do you replace some pages on both servers so that nobody sees the old and the new result in turn?",
            "Is there a moment at which somebody decides whether to start or to wait? Who is it?",
            "Can a pupil see another result by changing something in the address?",
            "What does the page say to somebody who comes at 07:59?",
            "Which number did you use for the peak, and what is it based on?",
        ],
    },
]
