"""Incidents 5 and 6: a clock that stood still for seven minutes, and a batch that takes longer than its lease."""


def c(text, right, why):
    return {"text": text, "right": right, "why": why}


def clue(id, at, kind, text, noise=False):
    return {"id": id, "at": at, "kind": kind, "text": text, "noise": noise}


def move(id, title, stage, reversible, good, result):
    return {"id": id, "title": title, "stage": stage, "reversible": reversible, "good": good, "result": result}


incidents = [
    {
        "id": "inc-slow-clock",
        "title": "Signed in, and out again",
        "brief": """
        A volunteer organisation plans its shifts on a website. After signing in, the browser holds a token. It says who you are, when it was issued, and that it ends 60 minutes later. Four servers can issue tokens and check them. Each request goes to any of the four, and one page needs six requests.

        It is 14:56 on a Wednesday. Each chart covers 14:00 to 14:55 in steps of five minutes.
        """,
        "clues": [
            clue("c1", "14:41", "Report", "“I sign in, see my shifts for a second, and then I am back at the sign-in page.”"),
            clue("c2", "14:43", "Report", "The help desk: “We tell people to sign out and in again. For some minutes it helps nobody. Then it suddenly works, and we do not know why.”"),
            clue("c3", "14:45", "Metric", "2.7 % of all requests are refused. Before 14:25 it was 0.1 %."),
            clue("c4", "14:46", "Report", "Since Monday passwords need at least 12 characters. A volunteer is sure that this broke the sign-in.", True),
            clue("c5", "14:48", "Log", "`14:41:07 server 3: refused, token not valid yet (issued 14:47:31)`. All refusals of this kind come from server 3."),
            clue("c6", "14:49", "Deploy", "No release this week. The key that signs the tokens was last changed 40 days ago."),
            clue("c7", "14:50", "Log", "`server 1: profile pictures answered slowly, 900 ms`", True),
            clue("c8", "14:52", "Trace", "Request 5d3c: the front door sends it to server 3 at 14:52:10.2. Server 3 writes it down at 14:45:09.2. The answer is back at 14:52:10.3."),
            clue("c9", "14:53", "Log", "Host log: server 3 was paused at 14:20:04 to move it to another computer, and continued at 14:27:05."),
            clue("c10", "14:54", "Metric", "Server 3 uses as much processor and memory as the others. Its health check is green."),
            clue("c11", "14:55", "Report", "One volunteer has the problem on the phone but not on the laptop. The sign-in on the laptop was at 14:05, the one on the phone two minutes ago."),
            clue("c12", "14:56", "Log", "`server 3: time service not running, last comparison 9 days ago`"),
        ],
        "series": [
            {"name": "Refused requests, all servers", "unit": "%", "values": [0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 2.1, 2.3, 2.6, 2.7, 2.9, 3.0]},
            {"name": "Refused requests, server 3", "unit": "%", "values": [0.1, 0.1, 0.1, 0.1, 0, 0, 8.1, 8.9, 10.1, 10.5, 11.3, 11.7]},
            {"name": "Sign-ins", "unit": "a minute", "values": [150, 148, 152, 151, 149, 150, 171, 188, 203, 215, 226, 234]},
        ],
        "impact": [
            c("Nearly everybody who has just signed in. For the next seven minutes most of their pages throw them out.", True, "A page sends six requests. The chance that none of them reaches server 3 is 0.75 multiplied six times, or 18 %. So 82 of 100 pages fail."),
            c("A quarter of all people, because one of four servers is wrong", False, "People do not belong to one server. Each request can go to any of them, so the trouble moves around."),
            c("People who signed in more than seven minutes ago mostly notice nothing", True, "Their tokens are old enough, also for the slow clock. This is why the laptop works and the phone does not."),
            c("Only 3 % of the people, because 3 % of the requests are refused", False, "One refused request spoils a whole page, and the same few fresh tokens are hit again and again. Requests are not people."),
        ],
        "moves": [
            move("m1", "Split the refused requests by server", "investigate", True, True, "Servers 1, 2 and 4: 0.1 %. Server 3: more than 11 %."),
            move("m2", "Ask all four servers for the time at the same moment", "investigate", True, True, "Servers 1, 2 and 4 agree within 0.02 seconds. Server 3 is 421 seconds behind. That is the length of its pause."),
            move("m3", "Take server 3 out of the rotation", "mitigate", True, True, "Done at 14:58. The other three rise to 60 % processor use. Fresh sign-ins work at once, and you still have server 3 in its faulty state to look at."),
            move("m4", "Switch off the check of the token times", "mitigate", True, False, "The refusals stop, and so does the end of every token. A token copied from a lost phone would now work until somebody remembers this switch."),
            move("m5", "Change the signing key, so that everybody starts with a clean token", "mitigate", False, False, "9,400 people are signed out at once. Now everybody holds a fresh token, and fresh tokens are the ones that server 3 refuses."),
            move("m6", "Put a note on the page: “Please sign in again”", "mitigate", True, False, "This is what the help desk already advises. Each new sign-in produces a new token and starts the seven minutes again."),
        ],
        "cause": [
            c("The new password rule", False, "Signing in succeeds, the token exists and is correctly signed. It is refused later, because of its time."),
            c("The clock of server 3 is 421 seconds behind, so fresh tokens from the others seem to come from the future", True, "At 14:47:31 a token is issued. Server 3 believes it is 14:41:07 and refuses it. After seven minutes even its slow clock has passed the time of issue."),
            c("Nobody measured the clock. The time service had been off for 9 days, and the health check was green.", True, "The pause made the fault visible. The missing comparison with the correct time let it stay."),
            c("The signing key is wrong on server 3", False, "Then server 3 would refuse all tokens of the others, also the one from 14:05."),
        ],
        "verify": [
            c("See the refusals go down", False, "Each single token heals by itself after seven minutes. On a quiet afternoon the curve falls even if nothing is repaired."),
            c("Sign in at another server, send 20 requests with this fresh token straight to server 3, and see none refused", True, "Do this after its clock is right and before it returns to the rotation. It tests the one combination that failed."),
            c("Watch all four servers for 15 minutes of normal sign-ins without a single “not valid yet”", True, "15 minutes are more than twice the seven minutes in which the fault could hide."),
        ],
        "prevention": [
            c("Compare the clock in the health check, and take a server out when it is more than 2 seconds off", True, "The fault becomes visible on the server that has it, and before a person meets it."),
            c("Accept tokens that seem to come from up to 10 minutes in the future", False, "This hides a wrong clock instead of finding it. The next one may be 11 minutes behind, and other things on that server need the time as well."),
            c("Allow a difference of 30 seconds when checking token times", True, "Real clocks never agree exactly, so a small allowance is reasonable. It would not have covered 421 seconds, so it cannot replace the health check."),
            c("Never move a server to another computer again", False, "Moves are normal. A server must be able to notice that it slept."),
        ],
        "followup": """
        Between 14:27 and 14:58 server 3 also wrote changes of shifts into the database, 1,312 of them, each with its own idea of the time.

        On Thursday two people argue. Both changed the same shift, and the later change should count. One change went through server 3. What can you still prove from the stored times? Would you correct the 1,312 rows, mark them, or leave them alone? Say what you need to know first.
        """,
        "test": '''
        """Four servers with hand-set clocks. A fresh token must be accepted wherever a request may go."""

        LIFE = 3600
        ALLOWANCE = 30


        class Server:
            def __init__(self, name, behind):
                self.name, self.behind = name, behind

            def clock(self, true_time):
                return true_time - self.behind

            def issue(self, true_time):
                return self.clock(true_time)

            def accepts(self, issued, true_time):
                now = self.clock(true_time)
                return issued - ALLOWANCE <= now < issued + LIFE


        def old_health(server, true_time):
            return True                                         # it only asked: do you answer?


        def new_health(server, true_time):
            return abs(server.clock(true_time) - true_time) <= 2


        def first_refusal(servers, healthy, start=100_000):
            rotation = [s for s in servers if healthy(s, start)]
            assert len(rotation) >= 2, "too few servers left"
            for issuer in rotation:
                token = issuer.issue(start)
                for checker in rotation:
                    for later in (0, 1, 60, 419, 1800):
                        if not checker.accepts(token, start + later):
                            return f"token from {issuer.name} refused by {checker.name} after {later} s"
            return None


        fleet = [Server("server 1", 0), Server("server 2", 0), Server("server 3", 421), Server("server 4", 1)]
        for name, health in (("the old health check", old_health), ("the new health check", new_health)):
            fault = first_refusal(fleet, health)
            print(f"caught in {name}: {fault}" if fault else f"passed for {name}: every fresh token is accepted everywhere")
        ''',
        "model_summary": """
        **For volunteers.** On Wednesday from 14:27 to 14:58 many of you were signed out right after signing in. Your password was fine, and nobody else had access to your account. You do not need to do anything. If you changed a shift during this time, please look at it once more.

        **For maintainers.** Server 3 was paused for 421 seconds while it moved to another computer. When it continued, its clock went on from the old time. The service that corrects the clock had been off for 9 days. Tokens carry their time of issue, and server 3 refused each token that was younger than seven minutes by its own clock. One page needs six requests, so 82 of 100 fresh pages failed. Our advice to sign in again made it worse.

        We took server 3 out at 14:58, started the time service and compared the clocks. After 20 direct requests with a fresh token it returned at 15:40.

        **Next.** The operations lead adds the clock to the health check, with a limit of 2 seconds. We test it each quarter by setting one clock back in the rehearsal system. The help desk gets a list of messages that must reach us at once.

        **Unsure.** We do not know who switched off the time service, and we are looking at how a server can run without it. The 1,312 changes written by server 3 have times that are seven minutes too early.
        """,
    },
    {
        "id": "inc-reminder-lease",
        "title": "The reminder that came three times",
        "brief": """
        A service reminds patients of tomorrow's appointment by text message. Reminders wait in a queue in batches of 200. A worker takes a batch, hands the messages one by one to a gateway, and then acknowledges the batch. If the queue hears nothing for 60 seconds, it gives the same batch to another worker. This time is called the **lease**.

        It is 18:45. Each chart covers 17:00 to 18:45 in steps of five minutes.
        """,
        "clues": [
            clue("c1", "18:31", "Report", "“My mother received the same reminder three times, each about a minute after the other.”"),
            clue("c2", "18:33", "Report", "A dental practice: “Patients phone us and ask whether they have three appointments.”"),
            clue("c3", "18:34", "Metric", "500 reminders a minute are due, as on every weekday. The gateway receives 1,500 a minute."),
            clue("c4", "18:35", "Deploy", "The worker was last released twelve days ago."),
            clue("c5", "18:36", "Report", "The practices received an update of their calendar program this morning. A colleague thinks that it now stores appointments twice.", True),
            clue("c6", "18:38", "Log", "`batch 7731 taken: worker 4 at 18:20:00, worker 11 at 18:21:00, worker 2 at 18:22:00`"),
            clue("c7", "18:39", "Log", "`worker 4: batch 7731 done at 18:22:20, 200 sent, acknowledged`. Workers 11 and 2 report the same later, also without an error."),
            clue("c8", "18:40", "Metric", "The gateway needs 0.7 seconds for a message. At 17:00 it was 0.2 seconds."),
            clue("c9", "18:41", "Log", "`cleanup removed 3 GB of old logs`", True),
            clue("c10", "18:42", "Report", "The operator of the gateway: “Much traffic this evening, so we answer more slowly. We lose nothing and repeat nothing.”"),
            clue("c11", "18:43", "Log", "Settings of the queue: lease 60 s, not extended while a worker is busy, no limit for deliveries."),
            clue("c12", "18:45", "Metric", "Errors in all workers during the last three hours: 0."),
        ],
        "series": [
            {"name": "Gateway, time for one message", "unit": "s", "values": [0.2, 0.2, 0.21, 0.2, 0.2, 0.21, 0.22, 0.24, 0.28, 0.34, 0.42, 0.5, 0.57, 0.66, 0.7, 0.7, 0.71, 0.7, 0.7, 0.71, 0.7, 0.7]},
            {"name": "Messages handed to the gateway", "unit": "a minute", "values": [500, 498, 502, 500, 501, 499, 500, 500, 502, 990, 1000, 1004, 998, 1490, 1500, 1503, 1497, 1500, 1502, 1498, 1500, 1500]},
            {"name": "Reminders due", "unit": "a minute", "values": [500, 498, 502, 500, 501, 499, 500, 500, 502, 498, 500, 502, 499, 500, 500, 501, 499, 500, 501, 499, 500, 500]},
        ],
        "impact": [
            c("Patients who are due a reminder since about 17:45. They get it two or three times.", True, "The second chart leaves the third at 17:45, first to twice and then to three times its height."),
            c("The practices, which now answer worried calls", True, "They did nothing and carry a part of the cost. Tell them before they ask."),
            c("Patients miss their appointments, because reminders are lost", False, "Nothing is lost so far. Keep it that way when you choose what to do."),
            c("Nobody, because no worker reports an error", False, "Each worker did its own work correctly. The fault lies between them, where no worker looks."),
        ],
        "moves": [
            move("m1", "Follow one batch through the logs of all workers", "investigate", True, True, "Batch 7731 was taken at 18:20, 18:21 and 18:22. It was acknowledged at 18:22:20, which is 140 seconds after the start. 200 × 0.7 seconds are 140 seconds."),
            move("m2", "Look at one patient: appointments, reminders in the queue, messages sent", "investigate", True, True, "1 appointment, 1 reminder, 3 messages. The copies appear after the queue, so the calendar program is not involved."),
            move("m3", "Start 20 more workers, so that the queue is empty sooner", "mitigate", True, False, "The gateway becomes slower still, 0.95 seconds for a message. A batch now takes 190 seconds, and that is time for a fourth delivery."),
            move("m4", "Pause all workers. The queue keeps the reminders.", "mitigate", True, True, "From 18:47 nothing is sent. The appointments are tomorrow, so an hour's delay harms nobody, and it gives you time to think."),
            move("m5", "Raise the lease from 60 seconds to 10 minutes", "mitigate", True, True, "New batches are sent once, because 140 seconds fit with room to spare. The price: if a worker stops in the middle, its batch waits for up to ten minutes. This evening that is acceptable."),
            move("m6", "Empty the queue", "mitigate", False, False, "No more copies, and no more reminders either. 6,200 patients will hear nothing about tomorrow, and there is no list of who they are."),
            move("m7", "Release a worker that acknowledges first and sends afterwards", "mitigate", True, False, "The copies stop. At 19:10 a worker restarts after 80 of 200 messages. The queue has already forgotten the batch, and 120 people never get a reminder."),
        ],
        "cause": [
            c("A batch needs 140 seconds, and the queue waits only 60 before it gives the batch away again", True, "The limit was crossed at 0.3 seconds for a message, because 200 × 0.3 = 60. The first chart passes it just before 17:45."),
            c("The calendar program stores appointments twice", False, "For the patient we checked there is one appointment and one reminder."),
            c("The worker never asks whether this reminder was already sent", True, "Every queue of this kind may deliver twice. The worker relied on that never happening."),
            c("The gateway sends each message three times", False, "It received 1,500 a minute from us. The copies are already in our own numbers."),
        ],
        "verify": [
            c("The workers still report no errors", False, "They reported none during the incident. This sign cannot change, so it cannot tell you anything."),
            c("For an hour, messages sent equal reminders due, and no reminder number appears twice", True, "The first part compares two totals. The second part also finds a copy that is hidden by a loss."),
            c("In a rehearsal the gateway is slowed to 0.7 seconds, and each reminder goes out once", True, "Tonight the gateway may become faster again by itself. The rehearsal keeps the condition that caused the fault."),
        ],
        "prevention": [
            c("Store a receipt for each reminder, and send only when the receipt is new", True, "Then a second delivery finds the receipt and sends nothing. Decide what a receipt without a finished message means, because a worker can stop in between."),
            c("Use batches of 20 and renew the lease while a worker is alive", True, "Now 14 seconds of work stand against 60 seconds of lease. Copies become rare. They do not become impossible, so the receipt stays necessary."),
            c("Ask the gateway to stay below 0.3 seconds", False, "Your correctness would then depend on somebody else's busy evening."),
            c("Watch the ratio of messages sent to reminders due, and call somebody above 1.05", True, "This number was wrong at 17:45. The first complaint came at 18:31."),
            c("Switch to a queue that never delivers twice", False, "The queue cannot see whether the text message went out. After a silence it must guess, or give up the reminder."),
        ],
        "followup": """
        The receipts work. The key is the number of the appointment, and nobody has received a copy since.

        In May a practice moves an appointment from Tuesday to Thursday. The number stays the same. On Wednesday the worker finds a receipt and sends nothing, and the patient misses Thursday. What exactly is “the same reminder”? Write the rule in one sentence, then choose the key.
        """,
        "test": '''
        """One batch, slow gateway, virtual time in milliseconds. Who gets how many messages?"""
        from collections import Counter

        BATCH, LEASE = 200, 60_000


        def messages(per_message, receipts):
            """The queue hands the batch out again whenever a lease ends before the first acknowledgement."""
            first_done = BATCH * per_message
            starts = range(0, first_done, LEASE)
            steps = sorted((start + i * per_message, start, i) for start in starts for i in range(BATCH))
            sent, known = Counter(), set()
            for _, _, reminder in steps:
                if receipts:
                    if reminder in known:
                        continue
                    known.add(reminder)          # stored before the message leaves
                sent[reminder] += 1
            return sent


        def worst(receipts):
            """The highest number of copies for each gateway speed."""
            result = {}
            for per_message in (200, 299, 301, 700):
                sent = messages(per_message, receipts)
                assert len(sent) == BATCH, "a reminder was lost"
                result[per_message] = max(sent.values())
            return result


        for name, receipts in (("the old worker", False), ("the worker with receipts", True)):
            copies = worst(receipts)
            text = ", ".join(f"{ms} ms: {n}" for ms, n in copies.items())
            print(f"caught in {name}: messages for one reminder by gateway speed {text}" if max(copies.values()) > 1
                  else f"passed for {name}: {text}")
        ''',
        "model_summary": """
        **For patients and practices.** On Monday evening from 17:45 to 18:47 reminders were sent two or three times. Each patient has only the appointment in the calendar. No appointment was changed, and no message went to a wrong person. We are sorry for the extra calls.

        **For maintainers.** A worker sends 200 reminders and then acknowledges the batch. The queue waits 60 seconds for this and then gives the batch to the next worker. The gateway slowed down from 0.2 to 0.7 seconds for a message, so a batch took 140 seconds instead of 40. Up to three workers sent the same batch. None of them saw an error.

        We paused the workers at 18:47, raised the lease to ten minutes and continued at 19:05. Until 20:05 we sent 36,500 messages for 36,500 reminders, and no number appeared twice.

        **Next.** The owner of the worker adds a receipt for each reminder and smaller batches. A rehearsal with a slow gateway and a stopped worker checks both. The team on duty gets an alarm for the ratio of sent to due.

        **Unsure.** If a worker stops between storing the receipt and sending, one reminder may be lost. We have to decide whether to risk a copy or a gap in that case.
        """,
    },
]
