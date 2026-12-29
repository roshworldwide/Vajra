from authoring import lab
from strands.e01_kit import CHECK

lab(
    id="E03-X01", slot="reading", title="One vending slot, three languages", family="e03-three-languages-reading",
    skill="ownership-lifetimes", minutes=35,
    objective="Read the same small program in Python, C++ and Rust and say how each one treats a bad state, a held resource and an error.",
    ticket="""
    A snack machine opens one of 20 slots when somebody types a number. The team has the same routine three times: a Python prototype, the C++ version in today's machines, and a Rust version for the next model. Service technicians report that the prototype sometimes stops accepting numbers, and that today's machines once opened slot 7 for the input `7x`.

    The files are short and do the same job on purpose. Read them side by side. Each one takes hold of a motor, reads the number, and must let go of the motor. Answer the questions about what really happens. You can run the files: `python3 slot.py`, `clang++ -std=c++20 slot.cpp`, `rustc slot.rs`.
    """,
    files={
        "slot.py": '''
class Motor:
    def __init__(self):
        print("motor held")

    def release(self):
        print("motor released")


class Door:
    def __init__(self, is_open=False, opened_by=None):
        self.is_open = is_open
        self.opened_by = opened_by


def describe(door):
    return f"open for {door.opened_by}" if door.is_open else "closed"


def open_slot(text):
    motor = Motor()
    number = int(text)
    if number > 20:
        return None
    motor.release()
    return number


if __name__ == "__main__":
    for text in ("7", "99", "7x"):
        try:
            print(text, "->", open_slot(text))
        except ValueError as e:
            print(text, "-> error:", e)
    print(describe(Door(is_open=True)))
''',
        "slot.cpp": r'''
#include <iostream>
#include <optional>
#include <stdexcept>
#include <string>

struct Motor {
    Motor() { std::cout << "motor held\n"; }
    ~Motor() { std::cout << "motor released\n"; }
    Motor(const Motor&) = delete;
    Motor& operator=(const Motor&) = delete;
};

struct Door {
    bool is_open = false;
    std::string opened_by;
};

std::string describe(const Door& door) {
    return door.is_open ? "open for " + door.opened_by : "closed";
}

std::optional<int> open_slot(const std::string& text) {
    Motor motor;
    int number = std::stoi(text);
    if (number > 20) return std::nullopt;
    return number;
}

int main() {
    for (std::string text : {"7", "99", "x"}) {
        try {
            auto slot = open_slot(text);
            std::cout << text << " -> " << (slot ? std::to_string(*slot) : "nothing") << "\n";
        } catch (const std::invalid_argument&) {
            std::cout << text << " -> error\n";
        }
    }
    std::cout << describe(Door{}) << "\n";
}
''',
        "slot.rs": r'''
struct Motor;

impl Motor {
    fn hold() -> Motor {
        println!("motor held");
        Motor
    }
}

impl Drop for Motor {
    fn drop(&mut self) {
        println!("motor released");
    }
}

enum Door {
    Closed,
    Open { by: String },
}

fn describe(door: &Door) -> String {
    match door {
        Door::Closed => "closed".to_string(),
        Door::Open { by } => format!("open for {by}"),
    }
}

#[derive(Debug)]
enum SlotError {
    NotANumber,
    #[allow(dead_code)] // the number is only read when the error is printed
    NoSuchSlot(u32),
}

fn open_slot(text: &str) -> Result<u32, SlotError> {
    let _motor = Motor::hold();
    let number: u32 = text.parse().map_err(|_| SlotError::NotANumber)?;
    if number > 20 {
        return Err(SlotError::NoSuchSlot(number));
    }
    Ok(number)
}

fn main() {
    for text in ["7", "99", "7x"] {
        match open_slot(text) {
            Ok(slot) => println!("{text} -> {slot}"),
            Err(error) => println!("{text} -> {error:?}"),
        }
    }
    println!("{}", describe(&Door::Closed));
    println!("{}", describe(&Door::Open { by: "Ana".to_string() }));
}
''',
    },
    editable=[], visible=None, heldout=None, solution={}, wrong=[],
    tools=("python3 standard library", "clang++", "rustc (optional)"),
    questions=[
        ("q1", "Python: `open_slot` is called with \"7\", \"99\" and \"7x\". How many times is “motor released” printed in total?", "1",
         "Only the call with 7 reaches `motor.release()`. 99 leaves through `return None`, 7x through the error. This is why the prototype stops accepting numbers.",
         ["0", "1", "2", "3"]),
        ("q2", "C++: `open_slot(\"x\")` throws inside `std::stoi`, and `main` catches the exception. Is the motor released?", "Yes, before the catch block runs",
         "`motor` leaves its scope while the exception travels up, so its destructor runs.",
         ["No, the exception skips it", "Yes, before the catch block runs", "Only when the program ends"]),
        ("q3", "C++: what does `open_slot(\"7x\")` return?", "7",
         "`std::stoi` reads digits as long as it can and ignores the rest, unless you ask where it stopped. Python's `int(\"7x\")` and Rust's `parse` refuse the text.",
         ["7", "std::nullopt", "It throws", "0"]),
        ("q4", "The input is \"-1\". Which version reports it as an error?", "Only Rust",
         "`u32` cannot hold a negative number, so `parse` fails. In Python and C++ the number is −1, which is not greater than 20, so −1 is returned as if it were a slot.",
         ["Only Python", "Only C++", "Only Rust", "All three"]),
        ("q5", "In which versions can you create an open door without the name of the person?", "Python and C++",
         "`Door(is_open=True)` and `Door{true}` are both accepted. In Rust `Door::Open` needs the field `by`.",
         ["Only Python", "Python and C++", "All three", "None"]),
        ("q6", "Somebody adds a variant `Jammed` to the Rust `Door` and changes nothing else. What happens?", "`describe` no longer compiles",
         "The `match` has no arm for `Jammed` and no arm that catches everything, so the compiler stops there.",
         ["`describe` returns an empty text for it", "`describe` no longer compiles", "The program panics at the first jammed door"]),
    ],
    hints=[
        "Make a table with a row for each way out of `open_slot`: normal end, number too large, unreadable text. For each language, is the motor released?",
        "In C++ and Rust, look for code that runs when an object goes out of scope. It is not in `open_slot` itself.",
        "For q3 and q4, ask what the conversion function accepts, not what the programmer hoped for.",
        "For q5, try to write the line that creates the bad door. Which language refuses it?",
    ],
    notes="""
    The three programs differ in *when* a mistake is noticed. Python: when the line runs, or never. C++: the release is tied to the scope, but the state and the conversion are as loose as in Python. Rust: state, conversion and release are all covered, at the price of naming every error.

    q4 deserves a talk. Rust does not check for −1 because someone was careful. The type `u32` made the question come up. A C++ version with `std::from_chars` into an `unsigned` and a check of the end position would be equally strict.

    A fair counterpoint: `return Err(...)` in Rust can still be ignored with `let _ =`, and a Python version with `with` and a small validation is correct and four lines longer. The languages change the default, not what is possible.
    """,
    dims=["correctness", "reliability", "design"],
    change_request="Repair the C++ version so that `7x` and `-1` are refused with an error that names the text. Which of the two problems could a different type have prevented?",
    recovery="If you have no Rust compiler, answer from the text. Everything needed is in the file.",
)

# ------------------------------------------------------------ X02 export
lab(
    id="E03-X02", slot="implement", title="What does export(notes, True, False) mean?", family="e03-boolean-parameters",
    skill="compatible-api-change", minutes=30,
    objective="Add a clear interface with named options, and keep the old one alive as a thin adapter for callers you may not touch.",
    ticket="""
    A notes app has a function `export(notes, as_html, everything)`. Calls such as `export(notes, True, False)` are impossible to read. Twice this year somebody swapped the two values, and archived private notes ended up on a public page.

    The team wants `export_notes(notes, style="html", include_archived=True)`. The options must be written with their names, and an unknown style must be refused. `README.txt` has the details.

    `menu.py` and `backup.py` belong to two other teams. They will move to the new function next month and must keep working until then, with exactly the same output. Edit only `notes.py`.
    """,
    files={
        "README.txt": """
export_notes(notes, *, style="text", include_archived=False)

  notes             a list of dictionaries: {"title": ..., "archived": True/False}
  style             "text" or "html"
  include_archived  also export archived notes

  Returns one string, one line per note, in the given order.
  An unknown style raises ValueError, and the message names both allowed styles.
  style and include_archived can only be passed by name.

export(notes, as_html, everything=False)
  The old function. Any value that Python counts as true means yes.
""",
        "notes.py": '''
def export(notes, as_html, everything=False):
    """Old interface. See README.txt."""
    lines = []
    for note in notes:
        if note["archived"] and not everything:
            continue
        if as_html:
            lines.append("<li>" + note["title"] + "</li>")
        else:
            lines.append("- " + note["title"])
    return "\\n".join(lines)
''',
        "menu.py": '''
from notes import export


def share_page(notes):
    """The public page. Archived notes are private and must not appear."""
    return export(notes, True, False)


def clipboard(notes):
    return export(notes, False)
''',
        "backup.py": '''
from notes import export


def nightly(notes, html_flag):
    """html_flag comes from an old settings file: "" means no, "yes" means yes."""
    return export(notes, html_flag, 1)
''',
    },
    editable=["notes.py"],
    visible=CHECK + r'''
NOTES = [{"title": "Milk", "archived": False}, {"title": "Diary", "archived": True}, {"title": "Bike", "archived": False}]


def new(**options):
    from notes import export_notes
    return export_notes(NOTES, **options)


def menu():
    from menu import clipboard, share_page
    return (differs(share_page(NOTES), "<li>Milk</li>\n<li>Bike</li>", "the public page")
            or differs(clipboard(NOTES), "- Milk\n- Bike", "the clipboard text"))


check("the new function without options", lambda: differs(new(), "- Milk\n- Bike"))
check("html with archived notes", lambda: differs(new(style="html", include_archived=True), "<li>Milk</li>\n<li>Diary</li>\n<li>Bike</li>"))
check("the menu still works", menu)
finish()
''',
    heldout=CHECK + r'''
NOTES = [{"title": "Milk", "archived": False}, {"title": "Diary", "archived": True}, {"title": "Bike", "archived": False}]


def backup():
    from backup import nightly
    return (differs(nightly(NOTES, "yes"), "<li>Milk</li>\n<li>Diary</li>\n<li>Bike</li>", "the html backup")
            or differs(nightly(NOTES, ""), "- Milk\n- Diary\n- Bike", "the text backup"))


def unknown_style():
    from notes import export_notes
    for style in ("pdf", "HTML", "", None, True):
        try:
            got = export_notes(NOTES, style=style)
        except ValueError as e:
            if "text" not in str(e) or "html" not in str(e):
                return f"the message {str(e)!r} does not name the allowed styles"
        else:
            return f"style {style!r} was accepted and gave {got!r}"
    try:
        export_notes([], style="pdf")
    except ValueError:
        return None
    return "an unknown style is accepted when there are no notes"


def names_required():
    from notes import export_notes
    return raises(TypeError, lambda: export_notes(NOTES, "html"), "export_notes(NOTES, \"html\")")


def all_old_calls():
    from notes import export
    for as_html in (True, False, 1, 0, "yes", "", None):
        for everything in (True, False, 1, 0, None):
            want = "\n".join(("<li>%s</li>" if as_html else "- %s") % n["title"] for n in NOTES if everything or not n["archived"])
            got = export(NOTES, as_html, everything)
            if got != want:
                return f"export(notes, {as_html!r}, {everything!r}) gives {got!r}, before the change it gave {want!r}"
    return differs(export(notes=NOTES, as_html=False), "- Milk\n- Bike", "export with named arguments")


def one_implementation():
    """Old and new must be the same code: a change to the new one reaches the old one."""
    import notes
    original = notes.export_notes
    seen = []

    def spy(*args, **options):
        seen.append(options)
        return original(*args, **options)
    notes.export_notes = spy
    try:
        notes.export(NOTES, True, True)
    finally:
        notes.export_notes = original
    if not seen:
        return "export does not go through export_notes, so the two can drift apart"


def untouched():
    import copy
    from notes import export_notes
    mine = copy.deepcopy(NOTES)
    export_notes(mine, style="html")
    return differs(mine, NOTES, "the list of notes after exporting") or differs(export_notes([]), "", "the export of no notes")


check("the nightly backup with its old settings", backup)
check("an unknown style is refused", unknown_style)
check("options must be passed by name", names_required)
check("every kind of old call gives the old result", all_old_calls)
check("the old function delegates to the new one", one_implementation)
check("the notes are not changed, and no notes give an empty text", untouched)
finish()
''',
    solution={"notes.py": '''
LINES = {"text": "- {}", "html": "<li>{}</li>"}


def export_notes(notes, *, style="text", include_archived=False):
    """One line per note. See README.txt."""
    if style not in LINES:
        raise ValueError(f"unknown style {style!r}, use one of: {', '.join(LINES)}")
    chosen = [n for n in notes if include_archived or not n["archived"]]
    return "\\n".join(LINES[style].format(n["title"]) for n in chosen)


def export(notes, as_html, everything=False):
    """Old interface, kept for menu.py and backup.py. See README.txt."""
    return export_notes(notes, style="html" if as_html else "text", include_archived=bool(everything))
'''},
    wrong=[
        ("compares the old flag with True, so “yes” from the settings file means no", {"notes.py": '''
def export_notes(notes, *, style="text", include_archived=False):
    if style not in ("text", "html"):
        raise ValueError("style must be text or html")
    mark = ("<li>", "</li>") if style == "html" else ("- ", "")
    return "\\n".join(mark[0] + n["title"] + mark[1] for n in notes if include_archived or not n["archived"])


def export(notes, as_html, everything=False):
    return export_notes(notes, style="html" if as_html is True else "text", include_archived=everything)
'''}),
        ("treats every style that is not html as text", {"notes.py": '''
def export_notes(notes, *, style="text", include_archived=False):
    lines = []
    for n in notes:
        if n["archived"] and not include_archived:
            continue
        lines.append("<li>" + n["title"] + "</li>" if style == "html" else "- " + n["title"])
    return "\\n".join(lines)


def export(notes, as_html, everything=False):
    return export_notes(notes, style="html" if as_html else "text", include_archived=everything)
'''}),
    ],
    hints=[
        "Write down what each of the three old calls in `menu.py` and `backup.py` gives today. Those outputs may not change.",
        "Move the loop into the new function first. Let the old one contain nothing but a call to it.",
        "Look at the values that `backup.py` passes: `\"yes\"`, `\"\"` and `1`. Python counts them as true or false, but they are not True or False.",
        "Check the style before the loop. Otherwise an unknown style goes unnoticed when there are no notes.",
        "`def export_notes(notes, *, style=\"text\", include_archived=False):` makes both options keyword-only. In the adapter use `\"html\" if as_html else \"text\"`.",
    ],
    notes="""
    The new function is easy. The lab is about the adapter. The caller in `backup.py` passes a text from a settings file, and the old code accepted anything that counts as true. `as_html is True` or `as_html == True` breaks that quietly.

    A style of `"HTML"` must be refused, not guessed. Falling back to text for unknown styles hides typing mistakes, which is how the private notes got out in the first place.

    Alternatives: an `Enum` for the style is good in a larger program. A dictionary from style to format keeps the list of allowed styles and the behaviour in one place. Two separate functions, `export_text` and `export_html`, are also a fair design.
    """,
    dims=["correctness", "design"],
    questions=[("p1", "Today `backup.py` calls `export(notes, \"\", 1)`. What does it get?", "Text lines, archived notes included",
                "An empty text counts as false, so the style is text. 1 counts as true, so archived notes are included.",
                ["Text lines, archived notes included", "Text lines without archived notes", "html lines, archived notes included", "An error"])],
    change_request="Next month both teams have moved. What evidence do you want before you delete `export`, and where would you put a warning until then?",
    recovery="Restore `notes.py`, then add the new function below the old one without touching it. The menu check must stay green all the time.",
)

# ------------------------------------------------------------ X03 machine reservation
_HALL = '''
class HallError(Exception):
    pass


class Hall:
    """The machines of a workshop. The maker of the machines delivers this file."""

    def __init__(self, material):
        self.material = material   # how many cuts are left
        self.holder = {}           # machine -> person who reserved it
        self.log = []

    def reserve(self, machine, person):
        if machine in self.holder:
            raise HallError(f"{machine} is reserved by {self.holder[machine]}")
        self.holder[machine] = person
        self.log.append(f"{person} gets {machine}")

    def release(self, machine):
        """Frees the machine, no matter who holds it."""
        person = self.holder.pop(machine, "nobody")
        self.log.append(f"{machine} freed from {person}")

    def burn(self, machine, what):
        if machine not in self.holder:
            raise HallError(f"{machine} runs without a reservation")
        if self.material == 0:
            raise HallError("out of material")
        self.material -= 1
        self.log.append(f"{machine}: {what}")
'''

lab(
    id="E03-X03", slot="repair", title="The laser cutter that nobody is using", family="e03-reservation-ownership",
    skill="ownership-lifetimes", minutes=50,
    objective="Give one function clear ownership of a reservation, so that the machine is freed exactly once on every path and never taken from somebody else.",
    ticket="""
    A student workshop has one laser cutter. Two complaints came in this week. On Monday the cutter ran out of material during Omar's job, and after that it was “reserved by Omar” for the rest of the day. On Tuesday Noor got the cutter right after Ben's job, and a second later the new reservation had vanished. Then Ida started cutting on the same machine.

    `python3 replay.py` replays both days. The machine maker delivers `hall.py`, and you cannot change it. Repair `jobs.py` and, if you need to, `labels.py`.

    The next person is told by `when_done` as soon as a job has finished, and may reserve the machine inside that call. If a job fails, the error must reach the caller and nobody is told.
    """,
    files={
        "hall.py": _HALL,
        "jobs.py": '''
def engrave(hall, machine, text):
    """Burn a text into the piece that lies in the machine."""
    if len(text) > 20:
        raise ValueError("the text is too long to engrave")
    hall.burn(machine, f"engrave {text}")
    hall.release(machine)


def cut(hall, machine, person, shape, text="", when_done=None):
    """Cut a shape, engrave a text on it if there is one, then tell the next person."""
    hall.reserve(machine, person)
    hall.burn(machine, f"cut {shape}")
    if text:
        engrave(hall, machine, text)
    if when_done:
        when_done()
    hall.release(machine)
''',
        "labels.py": '''
from jobs import engrave


def name_tag(hall, machine, person):
    """A name tag is only engraved. engrave() hands the machine back."""
    hall.reserve(machine, person)
    engrave(hall, machine, person)
''',
        "replay.py": '''
from hall import Hall, HallError
from jobs import cut


def monday():
    hall = Hall(material=0)
    try:
        cut(hall, "laser", "Omar", "gear")
    except HallError as e:
        print("Omar's job failed:", e)
    print("reserved afterwards:", hall.holder)


def tuesday():
    hall = Hall(material=9)
    cut(hall, "laser", "Ben", "plate", text="B", when_done=lambda: hall.reserve("laser", "Noor"))
    print("reserved afterwards:", hall.holder)
    print("\\n".join("  " + line for line in hall.log))


if __name__ == "__main__":
    monday()
    tuesday()
''',
    },
    editable=["jobs.py", "labels.py"],
    visible=CHECK + r'''
from hall import Hall, HallError


def monday():
    from jobs import cut
    hall = Hall(material=0)
    bad = raises(HallError, lambda: cut(hall, "laser", "Omar", "gear"), "a job without material")
    return bad or differs(hall.holder, {}, "after the failed job, the reservation list")


def tuesday():
    from jobs import cut
    hall = Hall(material=9)
    cut(hall, "laser", "Ben", "plate", text="B", when_done=lambda: hall.reserve("laser", "Noor"))
    return differs(hall.holder, {"laser": "Noor"}, "after Ben's job, the reservation list")


check("Monday: a failed job frees the cutter", monday)
check("Tuesday: Noor keeps the reservation", tuesday)
finish()
''',
    heldout=CHECK + r'''
from hall import Hall, HallError


def freed(hall):
    return sum(1 for line in hall.log if "freed from" in line)


def no_text():
    from jobs import cut
    hall = Hall(9)
    told = []
    cut(hall, "laser", "Ben", "plate", when_done=lambda: (told.append(dict(hall.holder)), hall.reserve("laser", "Noor")))
    return (differs(told, [{}], "the reservations at the moment the next person is told")
            or differs(hall.holder, {"laser": "Noor"}, "the reservations after the job")
            or differs(hall.log, ["Ben gets laser", "laser: cut plate", "laser freed from Ben", "Noor gets laser"], "the log"))


def busy():
    from jobs import cut
    from labels import name_tag
    hall = Hall(9)
    hall.reserve("laser", "Ida")
    for job in (lambda: cut(hall, "laser", "Ben", "plate"), lambda: name_tag(hall, "laser", "Ben")):
        bad = raises(HallError, job, "a job on a busy machine") or differs(hall.holder, {"laser": "Ida"}, "after Ben was refused, the reservation list")
        if bad:
            return bad


def fails_in_engraving():
    from jobs import cut
    hall, told = Hall(9), []
    bad = raises(ValueError, lambda: cut(hall, "laser", "Ben", "plate", text="x" * 21, when_done=lambda: told.append(1)), "a text that is too long")
    if bad:
        return bad
    hall2 = Hall(1)
    bad = raises(HallError, lambda: cut(hall2, "laser", "Ben", "plate", text="B", when_done=lambda: told.append(1)), "material that ends before the engraving")
    if bad:
        return bad
    if told:
        return "the next person was told although the job failed"
    return differs((hall.holder, hall2.holder), ({}, {}), "the reservations after both failures") or differs((freed(hall), freed(hall2)), (1, 1), "the number of releases")


def tags():
    from labels import name_tag
    hall = Hall(9)
    name_tag(hall, "laser", "Ada")
    if hall.holder:
        return f"after a name tag the machine is still reserved: {hall.holder}"
    if freed(hall) != 1:
        return f"a name tag released the machine {freed(hall)} times"
    bad = raises(ValueError, lambda: name_tag(hall, "laser", "A" * 21), "a name that is too long")
    return bad or differs(hall.holder, {}, "after a failed name tag, the reservation list")


def two_machines():
    from jobs import cut
    hall = Hall(9)
    hall.reserve("mill", "Ida")
    cut(hall, "laser", "Ben", "plate", text="B")
    return differs(hall.holder, {"mill": "Ida"}, "the reservation of another machine") or differs(freed(hall), 1, "the number of releases")


def next_person_fails():
    from jobs import cut
    hall = Hall(9)

    def nobody_home():
        hall.reserve("laser", "Noor")
        raise RuntimeError("the message could not be shown")
    raises(RuntimeError, lambda: cut(hall, "laser", "Ben", "plate", when_done=nobody_home), "a failing message")
    return differs(hall.holder, {"laser": "Noor"}, "the reservations after the message failed")


check("without a text the machine is free before the next person is told", no_text)
check("a refused job does not free the machine of somebody else", busy)
check("a failure during engraving frees the machine once and tells nobody", fails_in_engraving)
check("name tags still hand the machine back, also when they fail", tags)
check("other machines are left alone", two_machines)
check("an error in the message does not take the machine from the next person", next_person_fails)
finish()
''',
    solution={
        "jobs.py": '''
from contextlib import contextmanager


@contextmanager
def reserved(hall, machine, person):
    """Owns the reservation: whoever opens this block gives the machine back, once."""
    hall.reserve(machine, person)
    try:
        yield
    finally:
        hall.release(machine)


def engrave(hall, machine, text):
    """Burn a text into the piece that lies in the machine. The caller holds the machine."""
    if len(text) > 20:
        raise ValueError("the text is too long to engrave")
    hall.burn(machine, f"engrave {text}")


def cut(hall, machine, person, shape, text="", when_done=None):
    """Cut a shape, engrave a text on it if there is one, then tell the next person."""
    with reserved(hall, machine, person):
        hall.burn(machine, f"cut {shape}")
        if text:
            engrave(hall, machine, text)
    if when_done:
        when_done()
''',
        "labels.py": '''
from jobs import engrave, reserved


def name_tag(hall, machine, person):
    """A name tag is only engraved."""
    with reserved(hall, machine, person):
        engrave(hall, machine, person)
'''},
    wrong=[
        ("releases only if the machine is still held, by whomever", {"jobs.py": '''
def engrave(hall, machine, text):
    if len(text) > 20:
        raise ValueError("the text is too long to engrave")
    hall.burn(machine, f"engrave {text}")


def cut(hall, machine, person, shape, text="", when_done=None):
    try:
        hall.reserve(machine, person)
        hall.burn(machine, f"cut {shape}")
        if text:
            engrave(hall, machine, text)
    finally:
        if machine in hall.holder:
            hall.release(machine)
    if when_done:
        when_done()
''', "labels.py": '''
from jobs import engrave


def name_tag(hall, machine, person):
    hall.reserve(machine, person)
    try:
        engrave(hall, machine, person)
    finally:
        hall.release(machine)
'''}),
        ("repairs cut and forgets that name tags relied on engrave", {"jobs.py": '''
def engrave(hall, machine, text):
    if len(text) > 20:
        raise ValueError("the text is too long to engrave")
    hall.burn(machine, f"engrave {text}")


def cut(hall, machine, person, shape, text="", when_done=None):
    hall.reserve(machine, person)
    try:
        hall.burn(machine, f"cut {shape}")
        if text:
            engrave(hall, machine, text)
    finally:
        hall.release(machine)
    if when_done:
        when_done()
'''}),
    ],
    hints=[
        "Run `replay.py` and read Tuesday's log. How many times is the cutter freed, and who holds it the second time?",
        "Ask of each function: did it take the reservation? Only that function may give it back. Which one has no right to release?",
        "Once `engrave` stops releasing, somebody else has to. Search for every caller of `engrave`.",
        "`reserve` can fail. If it does, the machine belongs to somebody else, so your release must not run. Take first, then protect.",
        "The order at the end is: free the machine, then tell the next person. If the job failed, tell nobody.",
        "A small `@contextmanager` with reserve, `try`, `yield`, `finally`, release can serve both files.",
    ],
    notes="""
    Two faults look like one. Monday is a leak: the error path skips the release. Tuesday is a double release: `engrave` and `cut` both feel responsible. The release by machine name, not by person, turns the second one into damage for a third party.

    The trap is `reserve` inside the `try`. It passes both visible checks. When the machine is busy, the `finally` frees the reservation of the person who is working. The condition `if machine in hall.holder` does not help, because it is true for the wrong person.

    A learner may instead check `hall.holder.get(machine) == person` before releasing. It passes most cases, but it reads another object's inner state and fails when the same person has two jobs. One owner is the clearer rule. In C++ or Rust the natural answer is a guard object whose destructor releases.
    """,
    dims=["reliability", "design", "correctness"],
    questions=[("p1", "On Tuesday the cutter is freed twice. From whom is it taken the second time?", "Noor",
                "`engrave` frees it from Ben. Noor reserves it inside `when_done`. Then `cut` frees it again.", ["Ben", "Noor", "Ida", "Omar"])],
    change_request="A long job may be paused for lunch: the piece stays in the machine, but nobody may cut. Who owns the reservation during the pause, and how does your design express that?",
    recovery="Restore both files. The replay must then show “reserved afterwards: {'laser': 'Omar'}” on Monday and “reserved afterwards: {}” on Tuesday.",
    failure_injection="The checks run out of material, use texts that are too long, and let another person reserve the machine at the worst moment.",
)
