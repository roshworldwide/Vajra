"""E11 labs X01-X02: reading a SwiftUI editor, and a download button as a table of states."""
from authoring import lab
from strands.e05_harness import HARNESS

lab(
    id="E11-X01", slot="reading", title="What does this screen do with my text?", family="e11-swiftui-reading", skill="ui-state-machine", minutes=25,
    objective="Read a small SwiftUI view and its model, and predict what the screen shows after typing, refreshing, saving and failing.",
    ticket="""
    A note app for the Mac has one small editor window. Three reports came in. Some people lose the last words that they typed, always when the app has just fetched the newest version. One person cannot find the button for saving, because the screen reader gives no useful name for it. And a tester asks whether the window can show *saving* and *failed* at the same time.

    Read `NoteEditor.swift`. You do not need Swift experience: `@Published` marks a value whose change redraws the window, and `$model.text` connects the text field with the value in both directions. The Swift file is only for reading in this lab. `model.py` repeats the rules of its model in Python, so that you can test a prediction with `python3 try_it.py`.
    """,
    files={
        "NoteEditor.swift": r'''
import SwiftUI

enum Phase: Equatable {
    case idle
    case saving
    case failed(String)
}

@MainActor
final class NoteModel: ObservableObject {
    @Published var text = ""                          // what the field shows
    @Published private(set) var saved = ""            // what the server has, as far as we know
    @Published private(set) var phase = Phase.idle

    var canSave: Bool { text != saved && phase != .saving }

    func refreshed(with serverText: String) {
        saved = serverText
        text = serverText
    }

    func saveStarted() { phase = .saving }

    func saveSucceeded(with sentText: String) {
        saved = sentText
        phase = .idle
    }

    func saveFailed(_ reason: String) { phase = .failed(reason) }
}

struct NoteEditor: View {
    @ObservedObject var model: NoteModel
    let save: () -> Void
    @FocusState private var fieldHasFocus: Bool

    var body: some View {
        VStack(alignment: .leading) {
            TextEditor(text: $model.text)
                .focused($fieldHasFocus)
                .accessibilityLabel("Note")
            HStack {
                if case .failed(let reason) = model.phase {
                    Text(reason).foregroundStyle(.red)
                    Button("Try again", action: save)
                }
                Spacer()
                Button(action: save) {
                    Image(systemName: "tray.and.arrow.down")
                }
                .disabled(!model.canSave)
                .keyboardShortcut("s", modifiers: .command)
            }
        }
        .onAppear { fieldHasFocus = true }
    }
}
''',
        "model.py": r'''
"""The rules of NoteModel once more, in Python. The window itself is not part of this file."""


class NoteModel:
    def __init__(self):
        self.text = ""
        self.saved = ""
        self.phase = ("idle",)

    @property
    def can_save(self):
        return self.text != self.saved and self.phase != ("saving",)

    def refreshed(self, server_text):
        self.saved = server_text
        self.text = server_text

    def save_started(self):
        self.phase = ("saving",)

    def save_succeeded(self, sent_text):
        self.saved = sent_text
        self.phase = ("idle",)

    def save_failed(self, reason):
        self.phase = ("failed", reason)
''',
        "try_it.py": r'''
"""A place to test a prediction."""
from model import NoteModel

m = NoteModel()
m.refreshed("milk")
m.text = "milk, eggs"
print("typed:", repr(m.text), "can save:", m.can_save, "phase:", m.phase)
''',
    },
    editable=[], visible=None, heldout=None, solution={}, wrong=[],
    questions=[
        ("q1", "The server has `milk`. Somebody types `milk, eggs` and does not save. Then a refresh brings `milk` again. What does the field show?", "milk",
         "`refreshed` sets `text` without asking whether there are unsaved words. This is the first report.", ["milk, eggs", "milk", "an empty field"]),
        ("q2", "A save has just failed, and the text is still different from the saved one. Can the person press the save button?", "Yes",
         "`canSave` needs a difference and a phase other than saving. The phase is failed, so both parts are true.", ["Yes", "No, only Try again works", "No, until something is typed"]),
        ("q3", "Somebody saves `A` and types on to `AB` while the save is running. Then the save succeeds. What is true now?", "The field shows AB, and it can be saved",
         "`saveSucceeded` receives the text that was *sent*. So `saved` is A, the field keeps AB, and the difference is visible.",
         ["The field shows A", "The field shows AB, and it can be saved", "The field shows AB, and the button is disabled"]),
        ("q4", "Can the window show *saving* and *failed* at the same time?", "No, because phase holds exactly one of three cases",
         "Two separate true/false values could both be true. One value with three cases cannot.", ["Yes, if two saves run", "No, because phase holds exactly one of three cases", "Yes, after a refresh"]),
        ("q5", "Which control has only a picture and no words from the authors that say what it does?", "The save button",
         "The text field has the label Note, and Try again has a title. The save button contains only an image. It needs a label such as Save, and so does everybody who does not know the symbol.", ["The text field", "The Try again button", "The save button"]),
        ("q6", "How can a person who does not see red notice that a save has failed?", "By the text of the reason and the new button",
         "The colour repeats what the words say. If the authors had only coloured the field, the message would be lost for many people.", ["Not at all", "By the text of the reason and the new button", "By a sound"]),
    ],
    hints=[
        "Write down three values as columns: `text`, `saved`, `phase`. Add one row for each event in the question.",
        "Search the file for every place that changes `text`. There are two, and one of them is the person who types.",
        "`canSave` is calculated anew whenever it is needed. Put the present values into its line.",
        "For the picture button, look at what stands between its braces, and compare it with the other button.",
    ],
    notes="""
    The view is short enough to read completely. The learner practises to separate the *state* from its *picture*. All answers except q5 and q6 can be found in the model alone.

    q1 is the defect that the next labs repair. q3 shows a detail that this code gets right: success carries the text that was sent. Many editors use the present text there and lose words.

    For q5, a learner may say that the system can read out some symbols by itself. It may, but the authors cannot rely on it, and the name would describe the picture and not the action.

    The Swift file is not run by this lab. Whoever has Xcode can paste it into a new project and try it with the keyboard and with VoiceOver.
    """,
    dims=["correctness", "communication"], prereqs=("E11-L01",),
)

BUTTON_DOC = r'''
"""The download button of a podcast app.

A state is a tuple:  ("absent",)   ("loading", percent)   ("ready",)   ("failed", reason)
An event is a tuple: ("tap",)   ("progress", percent)   ("done",)   ("error", reason)   ("delete",)

next_state(state, event) returns the new state:

                 absent          loading p                 ready      failed r
    tap          loading 0       absent (cancelled)        ready      loading 0
    progress q   -               loading, the larger of    -          -
                                 p and q, at most 100
    done         -               ready                     -          -
    error r      -               failed r                  -          -
    delete       -               -                         absent     absent

    "-" means that the state stays as it is. Such events arrive late, for example a "done" after
    the person has cancelled. They must not change the screen.

face(state) returns (title, spoken). The title stands on the button. The other text is for the screen reader:
    absent       ("Download", "Download episode")
    loading 40   ("40 %", "Cancel download, 40 percent done")
    ready        ("Play", "Play episode")
    failed r     ("Try again", "Download failed: r. Try again")
"""

'''

lab(
    id="E11-X02", slot="implement", title="The button that said Play too early", family="e11-download-button", skill="ui-state-machine", minutes=28,
    objective="Write the behaviour of a button as a function from state and event to the next state, including the events that arrive too late.",
    ticket="""
    A podcast app has one button for each episode. It says *Download*, then shows the progress, then *Play*. Some people tapped it to cancel a download on a train. A second later the button said *Play*, and a tap gave silence, because the file was not there. Others saw the progress jump from 60 back to 40 percent.

    The old code used four separate true/false values, and they contradicted each other. The team has written down the behaviour as a table. It stands at the top of `button.py`. Write `next_state` and `face`. Both are plain functions. They get everything they need as arguments and return the result, so they can be tested without a window. `python3 demo.py` plays the story of the train.
    """,
    files={
        "button.py": BUTTON_DOC + r'''
def next_state(state, event):
    raise NotImplementedError


def face(state):
    raise NotImplementedError
''',
        "demo.py": r'''
"""A download that is cancelled on the train. Two events arrive too late."""
from button import face, next_state

state = ("absent",)
print(f"{'start':18} {face(state)}")
events = [
    ("tap",), ("progress", 60), ("progress", 40), ("tap",),         # started and cancelled
    ("progress", 80), ("done",),                                    # these two are too late
    ("tap",), ("error", "no connection"), ("tap",), ("done",),
]
for event in events:
    state = next_state(state, event)
    print(f"{' '.join(map(str, event)):18} {face(state)}")
''',
    },
    editable=["button.py"],
    visible=HARNESS + r'''
button = use("button")

@case("a download from the first tap to the end")
def _():
    state, seen = ("absent",), []
    for event in (("tap",), ("progress", 40), ("done",)):
        state = button.next_state(state, event)
        seen.append(state)
    if seen != [("loading", 0), ("loading", 40), ("ready",)]:
        return f"the states were {seen}"

@case("a second tap cancels")
def _():
    got = button.next_state(("loading", 40), ("tap",))
    if got != ("absent",):
        return f"got {got}"

@case("the button shows and says the progress")
def _():
    got = button.face(("loading", 40))
    if got != ("40 %", "Cancel download, 40 percent done"):
        return f"got {got}"

done()
''',
    heldout=HARNESS + r'''
button = use("button")
STATES = [("absent",), ("loading", 0), ("loading", 60), ("loading", 100), ("ready",), ("failed", "disk full")]
EVENTS = [("tap",), ("progress", 0), ("progress", 40), ("progress", 80), ("progress", 130), ("done",), ("error", "no connection"), ("delete",)]

def table(state, event):
    """The table of the contract, cell by cell."""
    kind, what = state[0], event[0]
    if what == "tap":
        return {"absent": ("loading", 0), "loading": ("absent",), "ready": ("ready",), "failed": ("loading", 0)}[kind]
    if what == "delete":
        return ("absent",) if kind in ("ready", "failed") else state
    if kind != "loading":
        return state
    return {"progress": lambda: ("loading", min(100, max(state[1], event[1]))), "done": lambda: ("ready",), "error": lambda: ("failed", event[1])}[what]()

for event in EVENTS:
    @case(f"the event {' '.join(map(str, event))} in every state")
    def _():
        for state in STATES:
            got, want = button.next_state(state, event), table(state, event)
            if got != want:
                return f"in the state {state}: should become {want}, got {got}"

@case("late events after a cancelled download change nothing")
def _():
    state = ("absent",)
    for event in (("tap",), ("progress", 60), ("tap",), ("progress", 80), ("done",), ("error", "x")):
        state = button.next_state(state, event)
    if state != ("absent",):
        return f"after tap, 60, tap, 80, done and an error the state is {state}"

@case("the face of every state")
def _():
    want = {("absent",): ("Download", "Download episode"), ("ready",): ("Play", "Play episode"), ("loading", 0): ("0 %", "Cancel download, 0 percent done"),
            ("loading", 100): ("100 %", "Cancel download, 100 percent done"), ("failed", "disk full"): ("Try again", "Download failed: disk full. Try again")}
    for state, face in want.items():
        got = button.face(state)
        if tuple(got) != face:
            return f"{state} should show {face}, got {got}"

@case("the functions keep no memory of their own")
def _():
    one = [button.next_state(("loading", 10), ("progress", 20)) for _i in range(3)]
    button.next_state(("loading", 90), ("progress", 95))
    if one != [("loading", 20)] * 3 or button.next_state(("loading", 10), ("progress", 20)) != ("loading", 20):
        return "the same state and event gave different results"

done()
''',
    solution={"button.py": BUTTON_DOC + r'''
def next_state(state, event):
    kind, what = state[0], event[0]
    if what == "tap":
        if kind in ("absent", "failed"):
            return ("loading", 0)
        return ("absent",) if kind == "loading" else state
    if what == "delete":
        return ("absent",) if kind in ("ready", "failed") else state
    if kind != "loading":
        return state                # progress, done and error belong to a running download
    if what == "progress":
        return ("loading", min(100, max(state[1], event[1])))
    if what == "done":
        return ("ready",)
    return ("failed", event[1]) if what == "error" else state


def face(state):
    kind = state[0]
    if kind == "absent":
        return ("Download", "Download episode")
    if kind == "loading":
        return (f"{state[1]} %", f"Cancel download, {state[1]} percent done")
    if kind == "ready":
        return ("Play", "Play episode")
    return ("Try again", f"Download failed: {state[1]}. Try again")
'''},
    wrong=[
        ("The function looks only at the event. A “done” that arrives after the person has cancelled still turns the button into Play, although there is no file.", {"button.py": BUTTON_DOC + r'''
def next_state(state, event):
    kind, what = state[0], event[0]
    if what == "tap":
        return ("absent",) if kind == "loading" else state if kind == "ready" else ("loading", 0)
    if what == "progress":
        return ("loading", min(100, max(state[1] if kind == "loading" else 0, event[1])))
    if what == "done":
        return ("ready",)
    if what == "error":
        return ("failed", event[1])
    return ("absent",)


def face(state):
    texts = {"absent": ("Download", "Download episode"), "ready": ("Play", "Play episode")}
    if state[0] == "loading":
        return (f"{state[1]} %", f"Cancel download, {state[1]} percent done")
    return texts.get(state[0]) or ("Try again", f"Download failed: {state[1]}. Try again")
'''}),
        ("The progress takes the newest number and not the larger one. When two messages overtake each other, the button runs backwards.", {"button.py": BUTTON_DOC + r'''
def next_state(state, event):
    cells = {("absent", "tap"): ("loading", 0), ("failed", "tap"): ("loading", 0), ("loading", "tap"): ("absent",),
             ("loading", "done"): ("ready",), ("ready", "delete"): ("absent",), ("failed", "delete"): ("absent",)}
    if state[0] == "loading" and event[0] == "progress":
        return ("loading", min(100, event[1]))
    if state[0] == "loading" and event[0] == "error":
        return ("failed", event[1])
    return cells.get((state[0], event[0]), state)


def face(state):
    texts = {"absent": ("Download", "Download episode"), "ready": ("Play", "Play episode")}
    if state[0] == "loading":
        return (f"{state[1]} %", f"Cancel download, {state[1]} percent done")
    return texts.get(state[0]) or ("Try again", f"Download failed: {state[1]}. Try again")
'''}),
    ],
    questions=[("p1", "Four true/false values can be combined in how many ways, and how many kinds of state does the table have?", "16 and 4",
                "2 × 2 × 2 × 2 = 16. Twelve combinations have no meaning, but the old program could reach some of them.", ["8 and 4", "16 and 4", "16 and 16"])],
    hints=[
        "Begin with one row of the table, for example *tap*. Which four answers does it need?",
        "The first word of a state says which kind it is. `state[0]` and `event[0]` are all you need to find the right cell.",
        "All cells with a dash do the same: return the state unchanged. Make that your last line, and write only the other cells.",
        "Progress, done and error mean something only while the button is loading. One `if` before them handles all late events.",
        "For the progress you need the larger of two numbers, but never more than 100: `min(100, max(…, …))`.",
    ],
    notes="""
    The table is the design. The code only copies it. A chain of `if`, a dictionary of cells and a `match` statement are all fine.

    The important cells are the dashes. They describe events that arrive late, and real programs forget them. Ask the learner to tell a small story for each dash.

    One gap remains on purpose. If somebody cancels and starts again at once, a late *done* of the first download arrives during the second one. The state cannot tell them apart. The change request leads there: each download needs a number, and each event has to carry it.
    """,
    dims=["requirements", "correctness", "design"], prereqs=("E11-L01",),
    failure_injection="Every event in every kind of state, also those that arrive after the download was cancelled.",
    change_request="Somebody cancels and starts again within a second. The *done* of the first download arrives during the second one. Change states and events so that this is harmless.",
)
