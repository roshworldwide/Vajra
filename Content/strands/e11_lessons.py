"""E11 lessons: native UI and state."""
from authoring import lesson

lesson(
    id="E11-L01", title="A screen is a state and a list of events", skill="ui-state-machine", minutes=23,
    objective="Describe a control as states and events, find combinations that make no sense, and test the behaviour without a window.",
    retrieve=("A program has three separate true/false values. How many combinations can they have?", "2 × 2 × 2 = 8, whether they make sense or not."),
    first="""
    Look at a lift. It stands, goes up, goes down, or has its doors open. Exactly one of these is true at any time. Something happens, for example somebody presses a button or the lift reaches a floor, and then it is in the next state. What a button does depends on the state: while the lift moves, the button for the doors does nothing.

    A control on a screen works the same way. It has a **state**. Things happen, and they are called **events**: a tap, an answer from the network, a clock. A rule says which state comes next. The picture on the screen is only a drawing of the state.

    The comparison stops working at one point. A lift cannot be on two floors. A program can easily say *recording* and *playing* at the same time, if you store both as separate values.
    """,
    build="""
    **Input:** a state and an event. **Output:** the next state.

    A voice recorder has one button and a list of what may happen:

    | | tap | hold | full |
    |---|---|---|---|
    | idle | recording | – | – |
    | recording | paused | idle | idle |
    | paused | recording | idle | – |

    1. List the states. Each gets a name. If two look the same to the person, they are perhaps one.
    2. List the events. Include those that the person does not cause, here *the memory is full*.
    3. Fill in **every** cell. A dash means: nothing changes. The dashes are decisions too.
    4. Write one function that contains the table and does nothing else. No drawing, no network, no clock.
    5. Write a second function that turns a state into what is shown.

    **Follow one case.** The recording is paused. The message *full* arrives late, because the memory was checked a moment ago. The cell has a dash. The person keeps the pause and loses nothing.

    **Rule to check:** each state that can be reached has a way out that the person can take. Otherwise the app hangs, although no loop is running.
    """,
    reason="""
    **Why one state and not three flags?** With `recording`, `paused` and `full` there are eight combinations, and only three of them have a meaning. Each forgotten line `paused = False` leads to one of the other five. One value with three names cannot go wrong in this way.

    **Why a function without side effects?** The same state and the same event always give the same result. You can test all cells in a loop, without a window and without waiting. The computer can even walk through all states that are reachable and look for dead ends.

    **Counterexample.** `if button_title == "Stop"`. Here the drawing decides about the behaviour. As soon as somebody translates the title, the recorder is broken.

    **Edge cases.** Late events, double taps, an event in the very first state. All of them are cells of the table.

    **States can carry data.** *Loading, 40 percent* is a state with a number, and *failed* carries a reason. Data that belongs to one state only should not exist in the others.

    **Cost.** For a switch with *on* and *off* a table is too much. It pays off as soon as something can fail or take time.

    **Limit.** The model says what should be shown. It does not say whether the window shows it, whether the button is large enough, or whether people understand it.

    **Languages.** Swift has enums with attached values, and a `switch` must handle every case. Python has no such guard, so the test has to try every cell.
    """,
    code='''
    TABLE = {
        ("idle", "tap"): "recording",
        ("recording", "tap"): "paused",
        ("recording", "hold"): "idle",
        ("recording", "full"): "idle",
        ("paused", "tap"): "recording",
        ("paused", "hold"): "idle",
    }
    EVENTS = ["tap", "hold", "full"]
    FACE = {"idle": "Record", "recording": "Pause", "paused": "Go on"}

    def next_state(state, event):
        return TABLE.get((state, event), state)

    def reachable(start):
        """All states that some order of events can lead to."""
        found, waiting = {start}, [start]
        while waiting:
            state = waiting.pop()
            for event in EVENTS:
                after = next_state(state, event)
                if after not in found:
                    found.add(after)
                    waiting.append(after)
        return found

    state = "idle"
    for event in ["tap", "tap", "full", "tap", "hold", "full"]:
        after = next_state(state, event)
        print(f"{state:10} {event:5} -> {after:10} button: {FACE[after]}")
        state = after

    states = reachable("idle")
    print("reachable:", sorted(states))
    print("without a drawing:", sorted(states - set(FACE)))
    print("no way out by hand:", [s for s in sorted(states) if all(next_state(s, e) == s for e in ("tap", "hold"))])
    ''',
    lines={
        1: "Only cells with a change stand here. The keys are pairs of state and event.",
        10: "The drawing is a table of its own. No rule looks at these words, so they can be translated freely.",
        13: "A missing cell means: stay. Late and senseless events end here.",
        17: "The search begins at the start state and follows each event. It is the same search as in a maze.",
        22: "Each state is added once, so the search ends even though the table has circles.",
        36: "The computer looks for dead ends: states in which neither tap nor hold changes anything.",
    },
    predict=("The recorder is paused, and the late event *full* arrives. What does the button say?", "Go on. The table has no entry for this pair, so the state stays paused."),
    blanks=[(13, "TABLE.get((state, event), state)", "What happens if the pair is not in the table?"), (22, "after not in found", "When is a state new?")],
    mistake=('''
    recording = paused = False

    def handle(event):
        global recording, paused
        if event == "tap" and not recording:
            recording = True
        elif event == "tap":
            paused = True
        elif event == "full":
            recording = False

    for event in ["tap", "tap", "full", "tap"]:
        handle(event)
        print(f"{event:5} recording: {recording}  paused: {paused}")
    ''', "After the last tap the recorder is recording and paused at the same time.",
             "Store one state with a name. Then no line can forget to switch off another flag."),
    checks=[
        ("Which of these is an event?", ["The button is grey", "The network does not answer", "The recording is paused"], 1, "Something happens. The first is a drawing, and the third is a state."),
        ("The table has an empty cell, and nobody knows what should happen there. What do you do?", ["Leave it out, it will not happen", "Ask, or decide and write the decision down", "Raise an error in front of the person"], 1, "Sooner or later the cell is reached. A dash is a good answer if somebody has thought about it."),
        ("Why does the function for the next state not draw anything?", ["Drawing is slow", "So that all cells can be tested without a window", "Python cannot draw"], 1, "It only maps a pair to a state. A loop can try all pairs in a moment."),
    ],
    exit="E11-X02", transfer="E11-X06",
    card=("How do you keep a control out of impossible situations?", "Store one state with a name instead of several flags. Write a table of states and events, and decide about every cell, also for late events."),
    prereqs=("B01-L07",),
    glossary={"state": "everything that must be known to draw the screen and to react", "event": "something that happens and may change the state", "side effect": "anything a function does besides returning a result"},
)

lesson(
    id="E11-L02", title="Your words belong to you", skill="draft-preservation", minutes=24,
    objective="Change a form so that unsaved words survive refreshes, failures and late answers, by keeping draft, sent text and server text apart.",
    retrieve=("A program sends a text and the person types on. Which text has the server when the answer *saved* arrives?", "The one that was sent, not the one that is in the field now."),
    first="""
    You are writing on a sheet of paper. Somebody comes in, puts a fresh copy of the old version on top, and takes your sheet away. "This is the newest one from the archive." It is indeed the newest one *in the archive*. Yours was newer still.

    Many programs behave like this visitor. A text arrives from the server and is put into the field. For a page that is only read this is right. For a field in which somebody types, it destroys work. People forgive a slow program. They do not forgive lost words.

    The words that have not been saved are called a **draft**. The picture stops working at one point. The visitor sees your sheet. A program sees two texts and does not know which one is the draft, unless you have stored it separately.
    """,
    build="""
    **Before the change.** A museum has a form for the description of a painting. It has one variable, `text`. Refreshing sets it. Saving sends it. After a save the program writes *Saved*.

    **The three texts.** At any moment there are up to three, and they can all be different:

    | Name | Meaning | Changed by |
    |---|---|---|
    | draft | what stands in the field | only the person |
    | server | what we know about the server | answers |
    | sent | what is on its way | starting a save |

    **The change:**

    1. Give the server text a variable of its own. *Unsaved* is not stored. It is calculated: draft and server are different.
    2. **A refresh** sets the server text. It touches the field only if nothing was unsaved *before*.
    3. **A save** remembers what was sent. If it works, this text becomes the server text. The field is not touched.
    4. **A failure** changes no text at all. It stores the reason, and the button says *Try again*.
    5. If both sides have changed, show both and let the person choose.

    **Follow the numbers.** The person types A, saves, types on to AB, and the save works. The server has A and the field has AB, so *unsaved* is true. Correct, and nobody had to think of it.
    """,
    reason="""
    **Why calculate *unsaved*?** A flag `changed = True` must be set and cleared in many places. One forgotten place, and the program closes the window without a question. A comparison of two texts cannot be forgotten.

    **Why the order in step 2?** Whether there were unsaved words must be asked before the server text is replaced. Afterwards the comparison means something else. This is a typical fault: both lines are right, and their order is wrong.

    **Late answers.** Two refreshes are on the way, and the older one arrives last. It would bring back an older text. Give each request a number, and accept only the answer to the newest one.

    **Counterexample.** "Our network is fast, this never happens." A lift, a train or a laptop that wakes up is enough. Then the answers come seconds later, and in any order.

    **What if the program ends?** A draft in memory is lost in a crash. Write it to the disk of this computer from time to time, separate from the saved text, and offer it at the next start.

    **Testing.** Let a random order of typing, refreshing, saving, failing and answering run. Check one rule after each step: the field changes only if the person did it, or if there was nothing unsaved.

    **Limit.** This protects the words of *one* person. If two people write, somebody has to decide. A program can notice the conflict, for example with version numbers, but it cannot know who is right.
    """,
    code='''
    class Form:
        def __init__(self, text):
            self.draft = self.server = text
            self.sent = self.error = None

        @property
        def unsaved(self):
            return self.draft != self.server

        def refreshed(self, text):
            was_unsaved = self.unsaved
            self.server = text
            if not was_unsaved:
                self.draft = text

        def start_save(self):
            self.sent, self.error = self.draft, None

        def save_ok(self):
            self.server = self.sent

        def save_failed(self, reason):
            self.error = reason

    def show(what, form):
        button = "Try again" if form.error else "Save" if form.unsaved else "Saved"
        print(f"{what:26} field: {form.draft!r:24} button: {button}")

    form = Form("Oil on wood")
    form.refreshed("Oil on wood, 1641")
    show("refresh before typing", form)
    form.draft = "Oil on oak"
    form.refreshed("Oil on wood, 1641")
    show("refresh while typing", form)
    form.start_save()
    form.save_failed("no network")
    show("save failed", form)
    form.start_save()
    form.draft = "Oil on oak, signed"
    form.save_ok()
    show("typed on, then saved", form)
    ''',
    lines={
        8: "The comparison is made when it is needed. There is no flag that somebody could forget to set.",
        11: "The question comes first. After the next line the old server text is gone, and the answer would be wrong.",
        13: "Only a field without unsaved words follows the server.",
        17: "The text is remembered at the moment of sending. From here on the person may type on.",
        20: "The server has what was sent. The field is not mentioned here, on purpose.",
        23: "A failure stores a reason and nothing else.",
    },
    predict=("The person types while a save is running, and the save works. Is the button *Saved* or *Save*?", "Save. The server has the text that was sent, and the field contains more."),
    blanks=[(11, "was_unsaved = self.unsaved", "What must be known before the server text changes?"), (20, "self.sent", "Which text has the server now?")],
    mistake=('''
    class Form:
        def __init__(self, text):
            self.draft, self.changed = text, False

        def type(self, text):
            self.draft, self.changed = text, True

        def refreshed(self, text):
            if not self.changed:
                self.draft = text

        def save_ok(self):
            self.changed = False            # saved, so nothing is open

    form = Form("Oil on wood")
    form.type("Oil on oak")
    form.type("Oil on oak, signed")         # typed while "Oil on oak" was on its way
    form.save_ok()
    print("unsaved:", form.changed)
    form.refreshed("Oil on oak")
    print("field after the next refresh:", form.draft)
    ''', "The word *signed* is gone after the next refresh, although the program had protected drafts with a flag.",
             "Remember what was sent, and compare the texts. A flag says that something was saved, but not what."),
    checks=[
        ("A save has failed. What may the program change in the field?", ["It puts the old text back", "Nothing", "It empties the field"], 1, "The draft exists only there. The program shows the reason and offers another attempt."),
        ("Two refreshes are running. The older answer arrives last. What should happen with it?", ["It is ignored", "It is shown, because it came last", "Both are joined"], 0, "It describes an older moment. Numbers on the requests show which one is the newest."),
        ("Where does the information *there are unsaved words* come from in a sturdy design?", ["From a flag that is set when typing", "From comparing the field with the known server text", "From the clock"], 1, "A comparison is right at any time, also when somebody types the old text again."),
    ],
    exit="E11-X03", transfer="E11-X06",
    card=("Which three texts does an editor have to keep apart?", "The draft in the field, the text that was sent, and the newest known text of the server. Only the person takes away the draft."),
    prereqs=("E11-L01",),
    glossary={"draft": "words that have been typed but not saved", "conflict": "two people have changed the same thing, and the program cannot know which version is right"},
)

lesson(
    id="E11-L03", title="Lost in the list", skill="accessible-focus", minutes=24,
    objective="Find out why the keyboard focus is lost when a list changes, repair it by remembering the thing and not the position, and describe controls in words.",
    retrieve=("You delete item 3 of a list with five items. Which item has the number 3 afterwards?", "The one that was number 4. All later items have moved up by one."),
    first="""
    Read a long table in a book with your finger on the line. Somebody pulls the finger away. You have to begin at the top and search for the place. It costs a few seconds. Now imagine that you cannot see the page and that somebody reads it to you, line by line.

    On a screen this finger is the **focus**. It is the place that receives what you type. People who use the keyboard move it with Tab and the arrow keys. A **screen reader** is a program that speaks what has the focus. For the person who listens, the focus *is* the place where they are.

    The picture stops working at one point. Your finger stays where it is if the page is changed. A focus belongs to a control. If this control disappears, the focus is nowhere, and the program has to say where it goes.
    """,
    build="""
    **The report:** "I delete a song, and then the arrow keys do something strange. Sometimes the wrong song is deleted next."

    **Investigate.**

    | Step | Finding |
    |---|---|
    | Make it small | three songs, focus on the second, delete the *first* |
    | What do I expect? | the focus stays on the second song |
    | What happens? | the focus is on the third |
    | When does it not happen? | if the deleted song stands *below* the focus |
    | What is stored? | `focus = 1`, a position |

    The last line is the cause. After the deletion, position 1 means another song. Nothing has crashed. The number was not true any more.

    **Repair.**

    1. Store *which* song has the focus, not *where* it is. Calculate the position when you need it.
    2. If the focused song itself disappears, choose the next one. If there is none, the one before. If the list is empty, the place that makes sense, for example the button *Add*.
    3. Do the same for a new order, for new songs above, and for a refresh.

    **Then listen.** What does the screen reader say on each control? A button with a picture of a bin needs the words *Delete Blue Train*. The name says what it does and to which song. The picture itself does not matter.
    """,
    reason="""
    **Why the next one and not the top?** The person is working through the list. The next song takes the place of the deleted one, so the finger stays where it was. At the top they would have to listen to forty names again.

    **Why does this remain unnoticed?** Whoever uses a mouse brings a new place with each click. Try it once without the mouse: Tab, arrows, Enter, Escape. After five minutes you know more than from any report.

    **Focus order is data.** Write it as a list: search field, songs, delete, add. Then a test can compare it. The order should follow the reading order, and every control must be reachable *and* you must be able to leave it.

    **What must be spoken?** Changes that happen elsewhere on the screen, such as *Not saved*. A sighted person sees the red line, a listening person does not. But say little: a program that comments on everything is as useless as one that is silent.

    **Not only colour.** "The red songs are missing" helps nobody who does not see red. Add a word or a sign.

    **Counterexample.** A label "button" or "image 47" is a name, but it helps nobody. A label is good if you can operate the program with your eyes closed.

    **Limit.** A model proves that the right song has the focus and that the right words are there. Whether the system really speaks them, in which order and how it feels must be tried in the running app. And someone who uses a screen reader every day notices what you overlook.
    """,
    code='''
    class ByPosition:
        def __init__(self, songs, focus):
            self.songs, self.at = list(songs), songs.index(focus)

        def remove(self, song):
            self.songs.remove(song)

        def focus(self):
            return self.songs[self.at] if self.at < len(self.songs) else None

    class ByName:
        def __init__(self, songs, focus):
            self.songs, self.focused = list(songs), focus

        def remove(self, song):
            at = self.songs.index(song)
            self.songs.remove(song)
            if song == self.focused:
                self.focused = self.songs[min(at, len(self.songs) - 1)] if self.songs else None

        def focus(self):
            return self.focused

    SONGS = ["Blue Train", "Old Road", "Rain"]
    print(f"{'focus':11} {'removed':11} {'by position':12} by name")
    for focus in SONGS:
        for removed in SONGS:
            lists = [kind(SONGS, focus) for kind in (ByPosition, ByName)]
            for one in lists:
                one.remove(removed)
            old, new = [str(one.focus()) for one in lists]
            print(f"{focus:11} {removed:11} {old:12} {new:11} {'<- wrong song' if old != new else ''}")

    def label(song, position, count):
        return f"Delete {song}, {position} of {count}"

    print("spoken:", label("Old Road", 2, 3))
    ''',
    lines={
        3: "A position is stored. It is right until the list changes.",
        9: "At the end of the list the position points into nothing. That is the silence that the person hears.",
        18: "Only if the focused song itself goes, a new one has to be found. In all other cases nothing changes.",
        19: "The next song has moved to this position. `min` handles the end of the list, and `None` is for an empty one.",
        26: "All pairs of focused and removed. Three songs give nine cases, and that is enough to see the pattern.",
        35: "The label says what will happen, to which song, and where in the list it stands.",
    },
    predict=("The focus is on Rain, the last song, and Blue Train is removed. What has the focus if the position is stored?", "Nothing. The position is 2, and the list has only two songs left, at positions 0 and 1."),
    blanks=[(18, "song == self.focused", "When does the focus need a new place?"), (19, "min(at, len(self.songs) - 1)", "What if the last song was removed?")],
    mistake=('''
    songs = ["Blue Train", "Old Road", "Rain", "Slow Boat"]
    at = 2                                   # the focus is on Rain

    songs.insert(0, "New Song")              # a refresh brings a new song at the top
    print("the person hears: Rain")
    print("the person presses Delete")
    print("deleted:", songs.pop(at))
    ''', "The person hears *Rain* and deletes *Old Road*, because the list has moved under the stored position.",
             "Remember the song, and look up its position at the moment of deleting."),
    checks=[
        ("The focused item is deleted. It was the last of six. Where does the focus go?", ["To the first item", "To the new last item", "Nowhere"], 1, "There is no next one, so the one before is the nearest place that still exists."),
        ("A button shows a picture of a bin. Which label is best?", ["Bin", "Button 3", "Delete Old Road"], 2, "It says the action and the thing. The first describes the picture, and the second says nothing."),
        ("What can the model of a list *not* prove?", ["That the next item is chosen after a deletion", "That the spoken text in the real app is pleasant and complete", "That the order after sorting keeps the focus"], 1, "The model checks data. How it sounds and feels has to be tried by a person in the running app."),
    ],
    exit="E11-X04", transfer="E11-X06",
    card=("A list changes. How does the focus stay in the right place?", "Store which item has the focus, not its position. If it disappears, go to the next one, else to the one before, else to a sensible control."),
    prereqs=("E11-L01",),
    glossary={"focus": "the place on the screen that receives the keyboard", "screen reader": "a program that speaks what is on the screen", "label": "the words that a screen reader says for a control"},
)

lesson(
    id="E11-L04", title="The same sentence in other languages", skill="localized-text", minutes=25,
    objective="Prepare texts for other languages with plural forms, named places and room to grow, and say which faults no program can find.",
    retrieve=("What does `\"{a} of {b}\".format(b=9, a=3)` give?", "3 of 9. The names decide, and the order of the values does not matter."),
    first="""
    A cookbook is translated. The translator does not replace word by word. Some sentences get longer, the verb moves to the end, and "2 eggs" needs another form of the word than "5 eggs". If the publisher had printed the sentences with holes, "Take", a number, "egg", an s, then many languages would not fit into the holes.

    Programs often consist of exactly such holes. `str(n) + " file" + "s"` works in English. In Polish, 2, 5 and 22 files need different endings, and in Japanese the word does not change at all.

    Preparing a program for other languages is called **localisation**. A **locale** is a language, often together with a region, such as `de-CH`. The picture stops working at one point. A translator of a book reads the whole page. The translator of a program often gets a list of single lines and does not know where they stand.
    """,
    build="""
    **Input:** a key such as `trees`, a locale and values. **Output:** a finished sentence.

    1. **Whole sentences.** Each sentence is one text in a catalogue. Never join pieces.
    2. **Named places.** `{done} of {total}` lets a translator change the order.
    3. **Plural forms.** The catalogue has one text for each form. A function gives the name of the form for a number. English has *one* and *other*. Polish has *one*, *few* and *many* for whole numbers. Arabic has six.
    4. **Numbers and dates** are written by the rules of the locale. 1.234 is a big number in German and a small one in English.
    5. **Fallback.** If a text is missing, show the English one, with English rules. Never show an empty line.
    6. **Room.** German is often longer than English by a third or more, and short words can double. Let the text wrap. Do not fix the width of a button.

    **Follow one case.** 22 trees in Polish: the last digit is 2, and the last two are not 12, so the form is *few*: 22 drzewa. For 12 it is *many*: 12 drzew.

    **A trick before the translations exist:** a **pseudo-locale**. A small function turns every English text into a longer one with accents, such as `[Śávé ~~]`. Start the app with it. Texts without brackets were forgotten in the code. Texts without the closing bracket are cut off.
    """,
    reason="""
    **Why not `if n == 1`?** It is the rule of a few languages. The rules of all languages are collected in tables by experts, and every system brings them along. In a product, use these. Write your own only to understand them.

    **What can a program check?** All keys exist in every language. Every plural form that the language needs is there. The same names in braces appear in the translation. The longest text fits into the narrowest window. These checks are cheap, so run them on every change.

    **What can it not check?** Whether the sentence is right, polite, and means the same. Whether *Open* was meant as a verb or an adjective. Whether a symbol is an insult somewhere. Only people who live in the language can tell. Give them a picture of the screen and a note for each text.

    **Counterexample.** "We send it through a translation program, and all tests are green." Then the tests prove that there *is* a sentence. *Back* on a button may have become the back of a person.

    **Direction.** Arabic and Hebrew run from right to left. Then the whole window is mirrored, but not a clock and not a phone number. A Latin file name inside an Arabic sentence can mix up the order of the signs, so it needs invisible marks around it.

    **Cost.** A new text must be written, translated and checked in each language. Fewer and shorter texts are the best preparation.

    **Limit.** A model can tell you that the text has 41 letters. It cannot tell you how wide they are, because that depends on the font, and people can choose large type. Try the longest language with the largest type in the real window.
    """,
    code='''
    import re

    NEEDED = {"en": {"one", "other"}, "de": {"one", "other"}, "pl": {"one", "few", "many"}}
    TEXTS = {
        "en": {"trees": {"one": "{n} tree planted", "other": "{n} trees planted"}, "stop": "Stop watering", "left": "{done} of {total} beds"},
        "de": {"trees": {"one": "{n} Baum gepflanzt", "other": "{n} Bäume gepflanzt"}, "stop": "Bewässerung beenden", "left": "{done} von {gesamt} Beeten"},
        "pl": {"trees": {"one": "Posadzono {n} drzewo", "many": "Posadzono {n} drzew"}, "left": "{done} z {total} grządek"},
    }

    def forms(text):
        return text if isinstance(text, dict) else {"only": text}

    def names(text):
        return set(re.findall(r"{(\\w+)}", " ".join(forms(text).values())))

    def check(language, width):
        """What a program can find out about a translation. The meaning is not part of it."""
        for key, english in TEXTS["en"].items():
            text = TEXTS[language].get(key)
            if text is None:
                yield f"{key}: not translated"
                continue
            if isinstance(text, dict) and NEEDED[language] - set(text):
                yield f"{key}: no form for {sorted(NEEDED[language] - set(text))}"
            if names(text) != names(english):
                yield f"{key}: braces {sorted(names(text))} instead of {sorted(names(english))}"
            longest = max(forms(text).values(), key=len)
            if len(longest) > width:
                yield f"{key}: {len(longest)} letters, room for {width}"

    def pseudo(text):
        return "[" + text.translate(str.maketrans("aeiou", "áéíóú")) + " " + "~" * (len(text) // 3) + "]"

    for language in ("de", "pl"):
        for problem in check(language, 26):
            print(language, problem)
    print(len(TEXTS["de"]["stop"]), "letters instead of", len(TEXTS["en"]["stop"]))
    print(pseudo("Stop watering"))
    ''',
    lines={
        3: "Which forms a language needs for whole numbers. The code asks this table and does not assume two.",
        5: "Whole sentences with named places. The translator can move `{total}` to the front.",
        14: "All names in braces, over all forms of the text.",
        20: "A missing text must be found here and not by a person who sees an empty button.",
        23: "The set difference gives the forms that are needed and not there.",
        25: "A name that was translated by mistake would raise an error, but only when this sentence is shown.",
        32: "Longer by a third, with accents and brackets. Whatever is not in brackets on the screen was never in the catalogue.",
    },
    predict=("The German text for beds contains `{gesamt}` instead of `{total}`. When would people notice without this check?", "Only when exactly this sentence is shown in German. Then filling in the values fails."),
    blanks=[(23, "NEEDED[language] - set(text)", "Which plural forms are missing?"), (25, "names(text) != names(english)", "What must be the same in both languages?")],
    mistake=('''
    def planted(n, words):
        return str(n) + " " + words["tree"] + (words["s"] if n != 1 else "") + " " + words["planted"]

    ENGLISH = {"tree": "tree", "s": "s", "planted": "planted"}
    POLISH = {"tree": "drzewo", "s": "a", "planted": "posadzono"}
    for n in (1, 2, 5):
        print(planted(n, ENGLISH), "|", planted(n, POLISH))
    print("right in Polish: Posadzono 1 drzewo, Posadzono 2 drzewa, Posadzono 5 drzew")
    ''', "The Polish lines have wrong endings and a wrong order, and no choice of words can repair them.",
             "Put whole sentences into the catalogue, one for each plural form, with a named place for the number."),
    checks=[
        ("Which text in a catalogue is best?", ["\"{done} of {total} beds\"", "\" of \"", "\"{0} of {1} beds\""], 0, "It is a whole sentence, and the names tell the translator what stands there."),
        ("A text is missing in Polish and the English one is shown for 2 days. Which plural rule applies?", ["The Polish one", "The English one", "None"], 1, "The rule belongs to the language in which the text is written."),
        ("All checks of the catalogue pass. What is still open?", ["Whether all keys exist", "Whether the braces are right", "Whether the sentences mean the right thing"], 2, "Meaning needs a person who knows the language and sees the screen."),
    ],
    exit="E11-X05", transfer="E11-X06",
    card=("What does a text need so that it can be translated well?", "A whole sentence with named places, one text for each plural form of the language, room to grow, and a note where it stands."),
    prereqs=("E11-L01",),
    glossary={"locale": "a language, often with a region, that decides about texts, numbers and dates", "localisation": "adapting a program to languages and regions", "pseudo-locale": "an invented language that shows which texts were forgotten or cut off", "fallback": "what is used if the first choice is missing"},
)
