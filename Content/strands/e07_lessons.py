"""E07 lessons: networking and HTTP semantics."""
from authoring import lesson

lesson(
    id="E07-L01", title="The network delivers bytes, not messages", skill="byte-stream-framing", minutes=24,
    objective="Explain how a request travels from a name to a stream of bytes, and write a loop that takes complete messages out of pieces of any size.",
    retrieve=("A function returns *at most* 10 letters of a text. You need exactly 10. What do you have to do?", "Call it again until you have 10, and handle the case that the text ends first."),
    first="""
    You read a story to a friend over the phone, and the line cuts out for moments. Your friend writes down every sound that arrives. You say "HELLO" and then "BYE". The paper may say "HEL", then "LOBYE". No letter is lost and the order is right. But where does one word end?

    A network connection works the same way. **TCP** promises that bytes arrive in order or that the connection breaks. It does not remember how you grouped them when you sent them.

    So the two sides agree on a rule that marks the end of each message. That is called **framing**. One rule is "every message ends with a newline". Another is "first the length, then the text". The picture stops working at one point: a friend can guess that "LOBYE" is two words. A program cannot.
    """,
    build="""
    **The way of a request.** You type a name. DNS translates it into an address such as 192.0.2.7. Your computer opens a TCP connection to that address and a port. If the page is encrypted, both sides agree on keys. Only then do your bytes travel. Each step can fail in its own way, so "the network is broken" is not yet a diagnosis.

    **Input:** pieces of bytes. **Output:** complete lines. **State:** the unfinished rest.

    | Piece arrives | Rest before | Complete lines | Rest after |
    |---|---|---|---|
    | `HEL` | – | – | `HEL` |
    | `LO\\nBY` | `HEL` | `HELLO` | `BY` |
    | `E\\n` | `BY` | `BYE` | – |

    1. Add the new piece to the rest.
    2. While the rest contains a newline, cut off the first line and hand it out.
    3. Keep what is left for the next piece.
    4. If the connection ends and the rest is not empty, the last message was cut. Report it.

    **Invariant:** the handed-out lines, with their newlines, plus the rest are exactly the bytes received so far. Nothing is lost and nothing is counted twice.
    """,
    reason="""
    **Correct for every way of cutting:** by the invariant the result depends only on the bytes, not on the pieces. You can test this. Cut the same bytes at every possible place and compare the lines.

    **Ends:** step 2 removes at least one byte each time.

    **Cost:** each byte is received once. Adding pieces to a long `bytes` value copies it each time, which can become O(n²) for one huge message. A `bytearray` or a list of pieces avoids that.

    **Counterexample.** One `recv` per message works on your own computer, because small messages often arrive whole. Then a slow network cuts them, and the fault appears far away from the person who wrote it.

    **Edge cases.** A letter such as ü has two bytes in UTF-8, and a piece can end between them. So collect bytes and translate into text only when the message is complete. Limit the length of the rest too. Otherwise a sender that never sends a newline fills your memory.

    **Alternative.** A length in front allows any byte inside the message and tells you early how much is coming. Newlines are easier to read, but the text must not contain one. HTTP uses both: lines for the headers, `Content-Length` for the body.

    **Languages.** Rust offers `read_exact` and `BufRead::read_line`, which do these loops for you. In C++ with plain sockets you write the loop yourself, exactly as here.
    """,
    code=r'''
    def split_lines(pieces):
        """Return (complete lines, unfinished rest)."""
        rest = b""
        lines = []
        for piece in pieces:
            rest += piece
            while b"\n" in rest:
                line, rest = rest.split(b"\n", 1)
                lines.append(line.decode())
        return lines, rest

    sent = "HELLO\nMüller\nBYE\n".encode()
    print(split_lines([b"HEL", b"LO\nBY", b"E\n"]))

    results = set()
    for first in range(len(sent) + 1):
        for second in range(first, len(sent) + 1):
            lines, rest = split_lines([sent[:first], sent[first:second], sent[second:]])
            results.add((tuple(lines), rest))
    print(len(results), "different result for all ways to cut", len(sent), "bytes:", results)
    print("cut connection:", split_lines([sent[:10]]))
    ''',
    lines={
        3: "The rest lives outside the loop. If it started empty for each piece, a message that spans two pieces would be lost.",
        6: "First join, then search. The newline may be in this piece while the beginning came earlier.",
        7: "`while`, not `if`: one piece can contain the end of several messages.",
        8: "`split(…, 1)` cuts at the first newline only. Everything behind it belongs to later messages.",
        9: "Bytes become text only when the line is complete. That is why ü survives a cut in the middle.",
        16: "Try every pair of cutting points. One lucky example would prove nothing.",
        21: "A connection that ends early leaves a rest. The caller must notice it.",
    },
    predict=("The pieces are `HEL`, `LO\\nBY`, `E\\n`. How many lines does the function return, and what is the rest?", "Two lines, HELLO and BYE, and an empty rest."),
    blanks=[(6, "rest += piece", "What do you do with a new piece before you look for a newline?"), (7, "while", "One piece may complete several lines. Which word repeats the step?")],
    mistake=(r'''
    def split_lines(pieces):
        lines = []
        for piece in pieces:
            for line in piece.split(b"\n"):
                if line:
                    lines.append(line.decode(errors="replace"))
        return lines, b""

    sent = "HELLO\nMüller\nBYE\n".encode()
    print(split_lines([b"HEL", b"LO\nBY", b"E\n"]))
    print(split_lines([sent[:8], sent[8:]]))
    ''', "It returns `HEL`, `LO`, `BY`, `E`: four lines instead of two. The ü turns into two strange signs.",
             "Keep the unfinished rest between pieces, and decode a line only when it is complete."),
    checks=[
        ("The sender calls `send` twice with 5 bytes. How many `recv` calls does the receiver need?", ["Exactly two", "One", "Any number from 1 to 10"], 2, "The bytes arrive in order, but the grouping is not kept. Each `recv` returns at least one byte."),
        ("Where do you turn bytes into text?", ["In every piece", "When a message is complete", "Before joining the pieces"], 1, "A piece can end in the middle of a letter."),
        ("The connection closes and the rest holds `BY`. What does that mean?", ["The message BY is complete", "The last message was cut", "Nothing"], 1, "Without the end mark you cannot know what is missing. Treat it as an error."),
    ],
    exit="E07-X02", transfer="E07-X06",
    card=("Why can one `recv` not be trusted to return one message, and what do you keep between calls?", "TCP keeps the order of bytes, not their grouping. Keep the unfinished rest and cut complete messages out of it."),
    prereqs=("B01-L07",),
    glossary={"TCP": "a connection that delivers bytes in order or breaks", "DNS": "the service that translates a name into an address", "framing": "the rule that marks where a message ends"},
)

lesson(
    id="E07-L02", title="What a request promises", skill="http-semantics", minutes=24,
    objective="Choose a method and read a status code by its meaning, and use an ETag to avoid downloading or overwriting something that has changed.",
    retrieve=("Two people read the same number and both write back a new one. What is lost, and what could reveal it?", "One update is lost. A version that is compared before writing would reveal it."),
    first="""
    You talk to a librarian through a small window. "Show me card 7" changes nothing, so you may ask ten times. "Card 7 shall read *Emma*" also has the same result if you say it twice. "Add a new card" is different: say it twice and there are two cards.

    HTTP has a word for each kind. **GET** asks. **PUT** says *make it like this*. **DELETE** says *let it be gone*. **POST** says *process this*, often *add this*. A method that gives the same state however often you repeat it is **idempotent**.

    The answer begins with a number, the **status code**. 200 means it worked. 404 means there is no such thing. 500 means the server failed. The picture stops working at one point: a librarian remembers your face. A server treats every request as if it had never seen you, unless you send something that tells it who you are.
    """,
    build="""
    **A request** has a method, a path, headers and perhaps a body. **A response** has a status, headers and perhaps a body.

    | First digit | Meaning | What should the client do? |
    |---|---|---|
    | 2 | it worked | go on |
    | 3 | look elsewhere, or your copy is still good (304) | follow, or use the copy |
    | 4 | the request is wrong as it is | change it, do not repeat it |
    | 5 | the server could not do it | wait, then perhaps repeat |

    Two codes with a 4 are special: 408 and 429 ask you to come back later.

    **ETag:** a short mark for one version of a page. It has two uses.

    1. *Has it changed?* Send GET with `If-None-Match: mark`. If the version is the same, the answer is 304 without a body.
    2. *Write only if nobody else did.* Send PUT with `If-Match: mark`. If the version has changed, the answer is 412 and nothing is stored.

    **A safe update, step by step:**

    1. GET the page and keep its mark.
    2. Change your copy.
    3. PUT it with `If-Match` and the mark.
    4. On 412 begin again at step 1 with the new version.

    **Invariant:** a write that succeeds was based on the version it replaces.
    """,
    reason="""
    **Why step 3 is enough.** The server compares and writes in one step. So if two editors start from version A, only the first PUT finds A. The second finds B and is refused. It is the version check from the concurrency strand, carried by two headers.

    **Idempotent is about the state, not the answer.** DELETE twice gives 204 and then 404. The second answer differs, but in both cases the card is gone. So a client may repeat it when no answer came.

    **Counterexample.** A server that offers `GET /cards/7/delete` breaks the promise. A program that loads links in advance would delete the library. GET must not change anything the user cares about.

    **Cost.** A page of 200 KB that is asked for 50 times a day and changes once costs 10 MB without marks. With marks it is about 200 KB plus 49 tiny answers. If the server also says `Cache-Control: max-age=60`, the client does not even ask within that minute, but it may show something that is up to a minute old.

    **Limits.** These are promises in a standard. A server can break them, so read its documentation. And the mark protects one page, not two pages that belong together.

    **Types.** Libraries in Rust and C++ often have an enumeration for the status. In Python it is a number. In every language, handle *any* 4xx and 5xx, not only the ones you have already met.
    """,
    code='''
    import zlib

    cards = {7: "Emma"}

    def mark(text):
        return f"{zlib.crc32(text.encode()):08x}"

    def handle(method, number, headers=None, body=""):
        headers = headers or {}
        if number not in cards:
            return 404, None, ""
        now = mark(cards[number])
        if method == "GET":
            if headers.get("If-None-Match") == now:
                return 304, now, ""
            return 200, now, cards[number]
        if method == "PUT":
            if headers.get("If-Match", now) != now:
                return 412, now, ""
            cards[number] = body
            return 200, mark(body), ""
        if method == "DELETE":
            del cards[number]
            return 204, None, ""
        return 405, None, ""

    status, seen, text = handle("GET", 7)
    print("both editors read:", status, text)
    print("ask again:", handle("GET", 7, {"If-None-Match": seen})[0])
    print("Ana saves:", handle("PUT", 7, {"If-Match": seen}, "Emma, signed")[0])
    print("Ben saves:", handle("PUT", 7, {"If-Match": seen}, "Emma, torn")[0])
    print("stored:", cards[7])
    print("delete twice:", handle("DELETE", 7)[0], handle("DELETE", 7)[0], cards)
    ''',
    lines={
        6: "A mark made from the content changes when the content changes. A version counter would do as well.",
        14: "The client asks: is my copy still good? 304 saves the body.",
        18: "Without the header the PUT is accepted always. That default is convenient and is how updates get lost.",
        19: "412: nothing was stored. The client has to look at the new version first.",
        25: "A method the server does not know gets its own answer. Silence would look like a network problem.",
        31: "Ben worked from the old version, so Ben's mark no longer fits.",
        33: "The answers differ, the state does not. DELETE is idempotent.",
    },
    predict=("Which status does Ben get, and what is stored afterwards?", "412, and *Emma, signed* stays stored."),
    blanks=[(14, "If-None-Match", "Which header asks “has it changed since my copy?”"), (18, "If-Match", "Which header says “write only if it is still this version”?")],
    mistake=('''
    cards = {7: "Emma"}

    def put(number, body):
        cards[number] = body
        return 200

    print("both editors read:", cards[7])
    print("Ana saves:", put(7, "Emma, signed"))
    print("Ben saves:", put(7, "Emma, torn"))
    print("stored:", cards[7])
    ''', "Both get 200, and Ana's change has vanished without a message.",
             "Send the mark of the version you read in `If-Match`, and handle 412 by reading again."),
    checks=[
        ("Which request is idempotent but not safe?", ["GET /cards/7", "PUT /cards/7", "POST /cards"], 1, "PUT changes something, so it is not safe. Repeating it gives the same state."),
        ("The answer to your request is 400. What now?", ["Repeat it after a pause", "Correct the request", "Repeat it at once"], 1, "The same request would get the same answer."),
        ("You send If-None-Match and get 304 with an empty body. What do you show?", ["An empty page", "Your stored copy", "An error"], 1, "304 means that your copy is still the current version."),
    ],
    exit="E07-X04", transfer="E07-X06",
    card=("What do `If-None-Match` and `If-Match` ask the server?", "If-None-Match: send it only if it has changed (else 304). If-Match: change it only if it is still my version (else 412)."),
    prereqs=("E07-L01",),
    glossary={"idempotent": "doing it twice leaves the same state as doing it once", "ETag": "a short mark for one version of a page", "status code": "the number that says how a request ended"},
)

lesson(
    id="E07-L03", title="Silence is not a no", skill="timeouts-and-retries", minutes=26,
    objective="Investigate a doubled effect after a timeout, and write a retry loop with one key, one deadline and an honest answer when the outcome is unknown.",
    retrieve=("Which HTTP methods may a client repeat without a second effect?", "GET, PUT and DELETE. POST may create something a second time."),
    first="""
    You order one pizza by message and get no answer for ten minutes. Three things can have happened. Your message was lost. Or the pizza is on its way and the answer was lost. Or the kitchen is slow. From your side all three look the same.

    If you order again, you may get two pizzas. If you give up, you may get one that you no longer expect. The way out is a detail in the message: "This is order 4711. If you already have it, ignore this." Now you can repeat it as often as you like.

    That number is an **idempotency key**. The time after which you stop waiting is a **timeout**. It says something about your patience, and nothing about the kitchen. The picture stops working at one point: the kitchen must really keep a list of the numbers. If it does not, your number is decoration.
    """,
    build="""
    **Report:** "Some orders exist twice. Always on days with a poor network."

    **Investigation:** put the times of the client and the server side by side.

    | Time | Client | Server |
    |---|---|---|
    | 0.0 | sends the order, key k1 | |
    | 0.1 | | stores order 1, answers |
    | 2.0 | timeout, the answer never came | |
    | 2.5 | sends again, key **k2** | |
    | 2.6 | | k2 is new, stores order 2 |

    The first wrong state is at 2.6. The cause is at 2.5: a new key for the same wish.

    **The loop:**

    1. Create one key for the wish, before the loop.
    2. Compute one deadline: now + budget.
    3. Send, and wait at most until the smaller of the attempt limit and the deadline.
    4. Success: return it. A clear refusal such as 400: stop.
    5. Silence or 503: pause, longer each time, and go on if the pause fits before the deadline.
    6. At the deadline: if there was ever silence, report *unknown*. If every answer was a refusal, report *not done*.

    **Invariant:** the server has stored at most one order for this key, and `maybe` is true as soon as any attempt ended in silence.
    """,
    reason="""
    **Correct:** all attempts carry the same key, and the server stores a key once. So the number of orders is 0 or 1. If an answer arrives, it is the answer to that one order, whichever attempt created it.

    **Bounded:** each wait and each pause ends at or before the deadline. Three attempts with a timeout of 10 seconds each are *not* a limit of 10 seconds.

    **Why pause longer each time?** If a server is overloaded, a thousand clients that return after one second keep it overloaded. Doubling the pause spreads them out, and a small random part keeps them from returning together.

    **Retries multiply.** If three layers each try 3 times, one click can become 27 requests. Let one layer do the retrying.

    **Counterexample.** A key made from the content, for example `student + meal`, looks neat. It turns two real orders for two soups into one. The key names the wish, not the content.

    **Limits.** The server forgets old keys at some time. A repetition after that may create a second effect. Then you have to ask what happened, instead of repeating.

    **Tests.** Pass in a clock. A test that really waits ten seconds will be switched off by the next developer.

    **Languages.** In Rust a timeout is a value of type `Err`, so the compiler reminds you to handle it. In Python it is an exception that you can forget.
    """,
    code='''
    class Kitchen:
        def __init__(self, plan):
            self.plan, self.orders, self.known = list(plan), [], {}

        def order(self, key, meal):
            event = self.plan.pop(0) if self.plan else "ok"
            if event == "request lost":
                raise TimeoutError
            if key not in self.known:
                self.orders.append(meal)
                self.known[key] = len(self.orders)
            if event == "answer lost":
                raise TimeoutError
            return self.known[key]

    def order_once(kitchen, key, meal, budget, attempt=2.0):
        now, pause, maybe = 0.0, 0.5, False
        while now < budget:
            try:
                return f"order {kitchen.order(key, meal)} at {now}"
            except TimeoutError:
                maybe = True
                now += min(attempt + pause, budget - now)
                pause *= 2
        return "unknown" if maybe else "not done"

    for plan in (["ok"], ["answer lost"], ["request lost", "answer lost"], ["answer lost"] * 9):
        kitchen = Kitchen(plan)
        result = order_once(kitchen, "k1", "pizza", budget=10)
        print(f"{result:16} stored: {len(kitchen.orders)}")
    ''',
    lines={
        9: "The kitchen keeps a list of keys. Without this line the key would be decoration.",
        12: "The order is stored and only the answer is lost. This is the case that creates duplicates.",
        16: "The key comes from outside the loop. A key made inside would be new for each attempt.",
        18: "One limit for everything: waiting and pausing. A limit on the number of attempts would say nothing about time.",
        22: "Remember the silence. A later clear answer about another attempt cannot remove this doubt.",
        23: "Waiting and pausing together get only the time that is left.",
        25: "Three possible endings, not two. *Unknown* is a fact the caller has to know.",
    },
    predict=("In the last case every answer is lost. How many pizzas are stored, and what does the client report?", "One is stored, and the client reports *unknown*. It cannot honestly say more."),
    blanks=[(9, "key not in self.known", "When may the kitchen store a new order?"), (22, "maybe = True", "What does silence tell the client?")],
    mistake=('''
    class Kitchen:
        def __init__(self, plan):
            self.plan, self.orders = list(plan), []

        def order(self, meal):
            event = self.plan.pop(0) if self.plan else "ok"
            if event == "request lost":
                raise TimeoutError
            self.orders.append(meal)
            if event == "answer lost":
                raise TimeoutError
            return len(self.orders)

    def order_once(kitchen, meal):
        for attempt in range(3):
            try:
                return f"order {kitchen.order(meal)}"
            except TimeoutError:
                continue
        return "not done"

    for plan in (["ok"], ["answer lost"], ["request lost", "answer lost"], ["answer lost"] * 9):
        kitchen = Kitchen(plan)
        print(f"{order_once(kitchen, 'pizza'):16} stored: {len(kitchen.orders)}")
    ''', "The second line stores 2 pizzas for one wish. The last line says “not done” while 3 pizzas are stored.",
             "Send one key with all attempts, and report *unknown* when any attempt ended in silence."),
    checks=[
        ("A request timed out. What do you know about its effect?", ["It did not happen", "It happened", "Nothing"], 2, "The request, the answer or the time can be lost. All three look the same to the client."),
        ("Where is the idempotency key created?", ["Before the first attempt", "In each attempt", "On the server"], 0, "It names the wish. All attempts belong to the same wish."),
        ("The promise is an answer within 10 seconds. Which rule keeps it?", ["3 attempts with 10 seconds each", "A deadline that every wait and pause respects", "A timeout of 10 seconds per attempt"], 1, "Only a common deadline limits the sum."),
    ],
    exit="E07-X03", transfer="E07-X06",
    card=("After a timeout, which three explanations are possible, and what makes a repetition safe?", "Request lost, answer lost, or still working. A key that is the same for all attempts and that the server remembers."),
    prereqs=("E07-L02",),
    glossary={"idempotency key": "a name for one wish, sent with every attempt", "timeout": "the moment a client stops waiting", "deadline": "one fixed end for all attempts together"},
)

lesson(
    id="E07-L04", title="The list moves while you turn the pages", skill="changing-data-reads", minutes=24,
    objective="Show how page numbers skip or repeat entries when data changes, continue from the last entry instead, and refuse answers that are older than what you already know.",
    retrieve=("You remove items from a list while you walk over it by index. What can happen?", "The items behind move forward, and the next index skips one. A page number is an index in the same sense."),
    first="""
    A notice board holds 6 notes, newest on top: F E D C B A. You read two at a time. First F and E. Then somebody pins G on top. The board is now G F E D C B A. You continue with "notes 3 and 4". That is E and D. You have read E twice.

    If somebody had removed F instead, "notes 3 and 4" would have been C and B. You would never have seen D.

    A position is only true for the moment you counted. "The notes below E" is always true. That is the difference between a **page number** and a **cursor**. The picture stops working at one point: you can see the whole board and notice the change. A program sees only the page it asked for.
    """,
    build="""
    **Input:** a list sorted by a fixed key, page size 2. **Output:** every entry that existed the whole time, exactly once.

    | Request | Page numbers | Cursor |
    |---|---|---|
    | 1 | F E | F E, remember E |
    | *F is removed* | E D C B A | E D C B A |
    | 2 | positions 3–4: C B | after E: D C |
    | 3 | position 5: A | after C: B A |
    | Result | **D is missing** | complete |

    **Rules for a cursor:**

    1. Sort by something that never changes for an entry and never repeats, such as an id. If you sort by time, add the id as a second key, because two entries can have the same time.
    2. Ask for entries *after* the last one you have stored.
    3. Store the page and the new cursor together.
    4. Stop when the server says that nothing follows.

    **Old answers.** Large services keep several copies, and a copy can be behind. Let each answer carry a version, and remember the highest one you have seen. If an answer has a lower version, its data is old and its "nothing follows" proves nothing.

    **Invariant:** everything up to the cursor is stored, and the highest seen version never goes down.
    """,
    reason="""
    **Why the cursor works:** each page begins right after the last stored entry, whatever was added or removed elsewhere. An entry that exists the whole time has a fixed place in the order. The cursor passes this place once, so the entry is read once.

    **What it does not promise.** The result is not a photograph of one moment. An entry that was added behind you is missing, and one that changed after you read it is old. If you need one moment, the server must offer it, for example with "as of version 40" in every request.

    **Changing entries.** If you sort by the time of the last change, a changed entry moves to the end, and you see it again. That is useful for keeping a copy up to date: you get each change, possibly twice, and never miss one. Then storing must be harmless when it is repeated.

    **Cost.** To find page 5,000 by number, a database counts through 100,000 rows. A cursor with an index jumps to the place in O(log n).

    **Counterexample.** "The last page was empty, so I am complete." An outdated copy also sends an empty page.

    **Limit.** You cannot jump to page 37 with a cursor, or show "page 3 of 12" without counting. For a person who browses, page numbers may be the better choice, and a repeated entry does little harm.

    **API versions.** A client in the field lives for years. Add fields, never change what one means, and let old clients ignore what they do not know. In Rust or C++ that means: do not fail on unknown fields.
    """,
    code='''
    class Board:
        def __init__(self):
            self.notes = [6, 5, 4, 3, 2, 1]

        def by_number(self, page, size=2):
            return self.notes[(page - 1) * size: page * size]

        def after(self, cursor, size=2):
            return [n for n in self.notes if cursor is None or n < cursor][:size]

    def read_by_number(board, between):
        got, page = [], 1
        while True:
            notes = board.by_number(page)
            if not notes:
                return got
            got += notes
            page += 1
            between(board)

    def read_by_cursor(board, between):
        got, cursor = [], None
        while True:
            notes = board.after(cursor)
            if not notes:
                return got
            got += notes
            cursor = notes[-1]
            between(board)

    def remove_six(board):
        board.notes = [n for n in board.notes if n != 6]

    def add_seven(board):
        if 7 not in board.notes:
            board.notes.insert(0, 7)

    for change in (remove_six, add_seven):
        print(change.__name__, "| numbers:", read_by_number(Board(), change), "| cursor:", read_by_cursor(Board(), change))
    ''',
    lines={
        6: "A page number is turned into a position. Positions shift when something in front of them appears or disappears.",
        9: "The question depends on an entry, not on a position. That stays true whatever happens at the top.",
        19: "The change happens between two pages. Without this call the test would show no difference.",
        28: "Remember the last entry of the page. In a real program this is stored together with the page.",
        31: "Removing a note that was already read moves all later notes up by one.",
        38: "Both kinds of change are tested. One makes page numbers skip a note, the other makes them repeat one.",
    },
    predict=("Note 6 is removed after the first page. Which note is missing when you read by page number?", "Note 4. After the removal, positions 3 and 4 hold notes 3 and 2."),
    blanks=[(9, "n < cursor", "Which notes come after the last one you have?"), (28, "notes[-1]", "What do you remember for the next request?")],
    mistake=('''
    entries = [(10, "a"), (10, "b"), (10, "c"), (11, "d")]   # (time, id)

    def after(time, size=2):
        return [e for e in entries if time is None or e[0] > time][:size]

    got, cursor = [], None
    while True:
        page = after(cursor)
        if not page:
            break
        got += page
        cursor = page[-1][0]
    print(got)
    ''', "Entry `c` is missing. It has the same time as the last entry of page one, and the cursor jumps over it.",
             "Make the order unique: use (time, id) as the cursor and compare both."),
    checks=[
        ("Somebody deletes an entry that you have already read. What happens with page numbers?", ["An entry is repeated", "An entry is skipped", "Nothing"], 1, "All later entries move forward by one, and the first one of the next page slips into the page you already read."),
        ("Which cursor is reliable?", ["The time of the last entry", "The time and id of the last entry", "The number of entries read"], 1, "Times can repeat. The pair is unique and fixed."),
        ("You have seen version 40. An answer with version 35 says that nothing follows. What do you conclude?", ["You are complete", "Only that this copy knows nothing newer", "Versions 36 to 40 were deleted"], 1, "The copy is behind. Ask again, or ask another copy."),
    ],
    exit="E07-X05", transfer="E07-X06",
    card=("Why does a cursor survive insertions and deletions while a page number does not?", "The cursor names an entry with a fixed place in the order. A page number is a position, and positions shift."),
    prereqs=("E07-L03",),
    glossary={"cursor": "the last entry you have, used as the starting point of the next request", "stale": "older than something already known"},
)
