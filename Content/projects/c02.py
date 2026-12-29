"""C02 offline reading list. The starter, the solution and the checks are in the c02_* modules next to this file."""
import hashlib

from authoring import _d, project
from projects.c01_kit import KIT, swap
from projects.c02_checks import CHECKS
from projects.c02_solution import MAINTENANCE, SOLUTION
from projects.c02_starter import FILES

SERVICE_HASH = hashlib.sha256(_d(FILES["shelf/service.py"]).encode()).hexdigest()


def check(name, world=True, battery=False):
    parts = KIT + (CHECKS["world"] if world else "") + (CHECKS["battery"] if battery else "")
    return parts + CHECKS[name].replace("@SERVICE@", SERVICE_HASH)


project(
    id="C02", kind="capstone", title="Offline reading list", minutes=1020, timeout=30,
    prereqs=("E01-L03", "E07-L03", "E08-L02", "E08-L03", "E09-L02", "E09-L03"),
    story="""
    Shelf is a reading list for people who read on trains. A link that is saved on the phone appears on the laptop, sooner or later. The first version was written by somebody who always had a good network. Its users do not.

    Links vanish between two stations. Titles jump back to what they were last week. Henrik has deleted the same article three times. Tom's phone said "saved", and it was not true. Six letters are in `docs/complaints.md`, and every one of them describes a real fault.

    You take over the client. Noor's team owns the service, and it stays as it is. At the end two or three devices reach the same list, whatever the network and the batteries do, and a person who made a mistake can take it back. Everything runs as a simulation in your own process: **you** decide when a reply arrives, or that it never does.
    """,
    constraints="""
    - The screens call only `Device(name)` and its methods. Keep the names that the milestones give you.
    - `docs/service.md` is the contract with the service. `shelf/service.py` belongs to another team. You may read and call it, but not change it.
    - `docs/decisions.md` holds the rules of the product owner. If two rules seem to fight, the rule with the example in the milestone wins.
    - A change is a dict that survives being written as JSON, and it has an `id`. The rest of its form is your design.
    - No clocks, no threads, no waiting, no network, no random numbers without a seed. Python 3.9 or newer, standard library only.
    - All storage goes through `shelf/disk.py`. Its battery can die at any step.
    """,
    files=FILES,
    milestones=[
        dict(title="Decide the arguments on paper", kind="write", check=check("m1", world=False), brief="""
        Read `docs/complaints.md` and `docs/decisions.md`. Then work out five cases by hand. In each case both devices start with the same list, the link is called "Bread" and is unread, and the highest number that both have seen is 10. All actions happen without a network. Afterwards both devices sync until nothing is new.

        | Case | On the laptop | On the phone |
        |---|---|---|
        | A | marks the link as read | renames it to "Slow bread" |
        | B | renames it to "Rye", then to "Rye bread" | one hour later renames it to "Sourdough" |
        | C | renames it to "Rye" | renames it to "Sourdough" |
        | D | deletes it | renames it to "Rye", then to "Loaf" |

        Case E: a tablet with a clock from 2019 has made change number 11. The laptop, which knew 10, receives it and then renames a link.

        Write `docs/policy.md` with these lines. Around them you may explain whatever you like.

        - `Case A title:` and `Case A read:` (yes or no)
        - `Case B title:` and `Case C title:`
        - `Case D on the phone:` with `deleted` or `visible`, and `Case D after restoring:` with the title that the link shows if somebody restores it after the sync
        - `Case E number of the next change:`
        - `Deletion against a new title:` which one wins
        - `Who can lose:` one situation in which a person is unhappy although every device follows the rules
        """),
        dict(title="Nothing that was typed gets lost", kind="build", check=check("m2"), brief="""
        Run `demo.py`. "Tunnels" never reaches the laptop, and the new title is gone. These are letters 1 and 2. There are two separate reasons. Find both in `shelf/device.py` before you change anything.

        After this milestone:

        - A link that is saved while a reply is on its way is still sent the next time.
        - Two devices can change the same link without a network. If one changes the title and the other the read mark, both changes are kept.
        - One action of the user (`add`, `rename`, `mark`) makes exactly one change with its own `id`. Links from two devices never share an id.
        - `request()` returns `{"device": ..., "after": ..., "changes": [...]}` as in `docs/service.md`. `changes` holds every own change that has not come back in a reply yet. `waiting()` is their number. Calling `request()` twice does no harm.
        - `items()` returns dicts with `id`, `link`, `title` and `read`, sorted by title without regard to large and small letters, then by id.
        - `rename` and `mark` raise `Gone` for an id that does not exist.

        Think about what a change should say. The first version sends the whole record. What does that claim about the fields that nobody touched?
        """),
        dict(title="Late, twice, in the wrong order, or never", kind="build", check=check("m3"), brief="""
        A reply can arrive after a newer one, twice, or not at all. Now all devices must reach the same list anyway, and it must be the list that rules 1 to 3 in `docs/decisions.md` describe.

        - Every change carries its number: one more than the highest number that the device has **made or received**. 10 beats 9. Equal numbers go to the name that comes later in the alphabet.
        - An old reply that arrives late changes nothing. `after` in the next request never goes back.
        - Replies in any order, each one twice, lead to the same list and the same `after`.
        - If a reply is lost, the same changes are sent again with the same ids. The service keeps them once.

        Before you write code, answer this on paper: if the result must not depend on the order of arrival, what may the decision between two changes depend on?

        The check plays 150 seeded weeks with three devices. It counts the numbers itself and compares every title and every read mark. `shelf/service.py` has to be unchanged.
        """),
        dict(title="Deleted means deleted", kind="build", check=check("m4"), brief="""
        Henrik's letter 3. A deleted link comes back because a device that knows nothing about the deletion sends it again. Rules 4 to 6 decide what should happen.

        - `delete(item)` puts a link into the bin. `restore(item)` takes it out. `bin()` returns the deleted links in the form and order of `items()`. The search does not look into the bin.
        - A deletion beats new titles and read marks from other devices, whatever their numbers are. The link stays in the bin on every device, and it shows the newest title there.
        - After `restore` the link shows the title that wins by the numbers, even if this title arrived while the link was in the bin.
        - Between deleting and restoring the higher number wins.
        - Deleting twice, or restoring a link that is not in the bin, makes no new change.
        - Where the deletion is known, `rename` and `mark` raise `Gone`. So do `delete` and `restore` for an id that does not exist.
        - Old replies that arrive after the deletion do not bring the link back.

        Example: the laptop deletes "Bread" with number 11. The phone, which has no network, renames it to "Loaf" with number 12. After the sync no list shows the link, both bins show "Loaf", and a restore on either device brings back "Loaf".
        """),
        dict(title="A test that shuffles everything", kind="test", check=check("m5"), brief="""
        You cannot think of every order by yourself. Write a test that finds them. Create `tests/converge.py` with

        ```
        find_problem(Device, Service, seeds=...)
        ```

        `seeds` has a default of your choice. The function plays one week per seed: several devices, random actions, replies that are late, doubled or lost, and at the end enough rounds for everybody to hear everything. It returns `None` if all is well, or a text that describes the problem and names the seed, so that somebody can play it again. The same seeds always give the same answer. Stay under 3 seconds.

        Use only the public methods: `add`, `rename`, `mark`, `delete`, `restore`, `items`, `bin`, `request`, `receive`, and `Service().answer(request)`.

        The check gives your function a correct device that somebody else wrote. It must pass, and so must your own. Then it gives you devices with one fault each. Your function has to notice every one:

        - what arrives last wins
        - equal numbers are decided by the order of arrival
        - every reply empties the list of waiting changes
        - a late title takes a deleted link out of the bin, on all devices alike
        - all devices agree on an empty list, or on titles that were replaced long ago

        The last two are the reason why "all lists are equal" is only half of the test.
        """),
        dict(title="A letter from Strasbourg", kind="change", check=check("m6"), brief="""
        Shelf 1.0 is out, and letter 4 is the first request. Marie-Hélène types "ecole" and finds nothing. With the accent she finds two of four links. `data/titles.json` has real titles that show why: the same letter can be stored as one character, or as a letter followed by a mark.

        Change the search:

        - Texts that look the same find each other, however they are stored. This includes letters copied from a PDF, such as "ﬁ" in one character, and full-width letters such as "ＪＡＺＺ".
        - Large and small letters do not matter. "strasse" finds "Straße".
        - Accents on Latin letters do not matter, in the title and in what is typed. "angstrom" finds "Ångström".
        - In other scripts a mark makes a different letter. In Japanese "か" must not find "が". But the two ways to store "が" find each other.
        - If somebody types several words, all of them must be in the title, in any order. Parts of words count: "train shar" finds "Sharing bread on slow trains".
        - An empty search, or only spaces, shows the whole list in its usual order.

        The search works on a copy. The title stays exactly as the person saved it.
        """),
        dict(title="It said saved", kind="diagnose", check=check("m7", world=False), brief="""
        Letter 5. So far Shelf keeps its list only while the app is open, and asks the service for everything at each start. A test version of 1.1 writes every change to the storage of the phone. Tom used it for one morning, and two changes are gone. `logs/battery-day.log` shows everything that happened. Read it together with `shelf/disk.py`. Do not write code yet.

        Write `docs/incident.md` with these lines:

        - `Shown as saved before it was on the disk:` the time of the line on the screen that promised too much.
        - `Lost changes:` the two titles.
        - `Why the second one was lost:` this change was written completely. Say what was in line 42 before, and where the new text went.
        - `Right order:` what comes first, the disk or the screen?
        - `What must happen at the start:` what a device has to do with an unfinished last line, before it writes anything.
        - `Prevention:` one thing that keeps this from coming back, and the role that owns it.
        """),
        dict(title="Batteries die", kind="repair", check=check("m8", battery=True), brief="""
        Now give the device a memory. `Device(name, disk=None)` keeps everything on the disk that it gets. Without one it makes its own `Disk()`. A new `Device` with the same name and the same disk is the same device after a restart.

        - After a restart the list, the bin, `waiting()` and the next request are the same as before.
        - When `add`, `rename`, `mark`, `delete` or `restore` returns, the change is on the disk. If the battery dies during the call, `PowerCut` reaches the caller. After the restart the change is there completely or not at all.
        - An unfinished line at the end of a file never harms what comes after it. The battery can die several times in a row, also while the device starts.
        - A cut while a reply is taken in loses nothing. After the next rounds both devices have the same list.
        - Storage can come back from an old backup. Then a reply arrives whose `after` is higher than the place that this device knows. Something in between is missing, so the device must not take over the `cursor` of this reply.
        - Storage wears out. With 1,000 links on the list, one new title writes at most 2,000 characters.

        The check lets the battery die at every step, after nothing, a half, 90 percent, or all but the last character of a text.
        """),
        dict(title="You must have it somewhere", kind="change", check=check("m9"), brief="""
        Letter 6. A niece gave a link a new name, and nobody remembers the old one. Two new methods bring it back.

        `history(item)` lists every change of one link, also in the bin. The lowest number comes first, equal numbers by device name. Each entry is a dict:

        | Key | Content |
        |---|---|
        | `change` | the id of the change |
        | `by` | the name of the device |
        | `what` | `"added"`, `"title"`, `"read"` or `"deleted"` |
        | `value` | the title, or `True` or `False`. For `"added"` the first title. A restore is `"deleted"` with `False` |

        `undo(change_id)` gives the field the value that it had before that change: the value of the next lower change of the same field. It returns `True`.

        - An undo is itself an ordinary change. It travels to the other devices, stays in the history, and can be undone.
        - If another change has already replaced this one, there is nothing to undo. Then the result is `False` and no change is made. The same holds for `"added"`, for an unknown id, and for a title or read mark while the link is in the bin.
        - If two people undo the same mistake at the same moment, the list is right afterwards.
        """),
        dict(title="Release 1.1 and handoff", kind="release", check=check("m10"), brief="""
        Release 1.1 goes out, and somebody else will answer the next letters.

        **Tests.** `python3 -m unittest discover -s tests` runs from a clean folder and passes, with at least 8 tests. The suite calls your `find_problem`, and at least one test restarts a device. The check tries your tests on two copies: in one the service leaves out some changes, in the other the storage forgets everything. In both, at least one of your tests must fail.

        **Release note.** Write `docs/release-1.1.md`. Start with what users notice. For the people who look after Shelf, add these lines:

        - `Deletion against a new title:` and `Equal numbers:` the two rules that decide most arguments
        - `Undo a change:` the call
        - `Can version 1.0 read what 1.1 writes:` yes or no, and why. Version 1.0 is your state after milestone 6. Think of a laptop that still runs it and receives a change that somebody made with undo.
        - `Way back:` what has to be done with the data if 1.1 must be taken back
        - `Limit:` at least two such lines, each with something that Shelf does not do. You will find more than two if you look.
        """),
    ],
    solution=SOLUTION,
    design_choices="""
    **What travels: whole records, single changes, or the difference between two lists?**

    - *Whole records* are the easiest to write. Each one claims to know every field, so a read mark carries an old title along. You would need a number per field inside the record to repair that.
    - *Single changes* say only what somebody did. They can be repeated and shuffled, and they give you a history for nothing. The cost: the log grows with every action, and showing the list means putting the changes together.
    - *Differences* are small, but each one is only true for the list on which it was made. One lost message spoils all later ones.

    **Who wins?** The highest number is easy to explain and the same everywhere. The cost is that one of two people loses, and nobody asks them. Asking the user ("keep which title?") loses nothing, but it interrupts somebody who only wanted to read, and two devices may answer differently. Merging two texts letter by letter makes sense for documents. For a title it produces "SlRyeow bread".

    **Deletion against update.** *Deletion wins* respects the person who tidied up, and it needs a bin, because a title that was typed on another device would otherwise vanish. *The update wins* never loses text, but deleted links come back, which is exactly Henrik's letter. Rule 4 chooses the first and pays with the bin.

    **How to store it.** Rewriting one file for each change is safe if the exchange is one step, and it is slow for long lists. Adding a line is fast, and the price is that you must recognise a torn line at the start. A database does both for you and is a good choice in a real app. Here you see what it does.
    """,
    debugging="""
    - **Two devices disagree in seed 41.** Play only this seed. After the last round, print for the one link that differs all changes that each device knows, sorted by number. If the changes are the same, the decision between them depends on something else, usually the order. If they differ, a change got lost, and the question is where.
    - **All devices agree, but on the wrong title.** Write the numbers next to the actions by hand. The most frequent cause is a device that counts on from its own last number and ignores what it has received.
    - **`Mixed` from the service.** The same id was used for two different changes. Look at how an id is made after a restart.
    - **A search finds nothing although the text looks right.** Print `[hex(ord(c)) for c in title]` for both texts. Texts that look the same can have different lengths.
    - **A link is missing after a cut.** Print the file after every step. The first line that is not complete, and what was written after it, tell the story.
    """,
    refactor="""
    After milestone 9 `device.py` does four jobs: it decides which change wins, it talks to the service, it stores lines, and it answers the screens. Draw which of the four needs to know about the others. The decision needs nobody. It can be a small class or a handful of functions that are tested without a disk and without a service.

    Do not split only because the file is long. A split pays off if you can describe each part in one sentence, and if a new rule from Ilse then changes one part only.
    """,
    extensions=[
        "**The same link twice.** Two devices save the same address without a network. Show it once. Decide which title wins, and what deleting it means if a third device has seen only one of the two.",
        "**Tags.** A link can have several tags, and two people can add different tags at the same time. Both must survive. Why would a single field `tags` with a list be wrong under rule 2?",
        "**A shorter log for new devices.** A new device reads every change since the beginning. Let a device publish a summary up to a place in the log, and prove with your shuffling test that starting from it gives the same list.",
        "**A real window.** Build the list in SwiftUI with this model behind it, usable with the keyboard and with VoiceOver. The row of a link says whether it is still waiting for the service. An open title field keeps its text when a reply arrives.",
        "**A second language.** Write the function that decides between two changes in Swift, C++ or Rust, and run both versions on the same 1,000 seeded weeks.",
    ],
    rubric={
        "requirements": "The policy note gives the result of all five cases and names a person who loses under the rules. The learner can say which decision belongs to the product owner and which to the developer.",
        "correctness": "In every seed all devices show the same list, and it is the list that the numbers demand. Late, doubled and lost replies make no difference, and neither do restarts.",
        "testing": "`find_problem` rejects devices that agree on something wrong, not only devices that disagree. A failure names its seed. The battery tests cut at every step, not at one that was convenient.",
        "design": "One place decides which of two changes wins, and it looks only at the two changes. A change says what somebody did and nothing else.",
        "reliability": "Nothing is shown as saved before it is on the disk. A torn line is removed before the next one is written. The place in the log moves only together with the changes before it.",
        "performance": "One new title writes a few hundred characters, also with 1,000 links. The learner can say how the start of the app grows with the number of changes, and when that would need work.",
        "communication": "The incident note explains two losses with two different causes. The release note tells users what changed in words that they use themselves, and lists real limits.",
    },
    wrong=[
        ("counts on from its own last number and ignores the numbers it has received", swap(SOLUTION, "shelf/device.py", (
            '        self.highest = max(self.highest, change["number"])\n', '        if change["by"] == self.name:\n            self.highest = max(self.highest, change["number"])\n'))),
        ("compares the ids as text, so number 9 beats number 10", swap(SOLUTION, "shelf/device.py", (
            '    return change["number"], change["by"]\n', '    return change["id"]\n'))),
        ("empties the list of waiting changes with every reply", swap(SOLUTION, "shelf/device.py", (
            '            self.unconfirmed.pop(change["id"], None)\n        self.cursor = cursor\n', "        self.unconfirmed = {}\n        self.cursor = cursor\n"))),
        ("lets a later title take a link out of the bin", swap(SOLUTION, "shelf/device.py", (
            """            if field not in fields or rank(change) > rank(fields[field]):
                fields[field] = change
""", """            if field not in fields or rank(change) > rank(fields[field]):
                fields[field] = change
        if "deleted" in fields and "deleted" not in change["set"] and rank(change) > rank(fields["deleted"]):
            fields["deleted"] = {**change, "set": {"deleted": False}}
"""))),
        ("takes over the cursor of every reply, also of an old one", swap(SOLUTION, "shelf/device.py", (
            """        if reply["cursor"] > self.cursor:
            news = reply["changes"][self.cursor - reply["after"]:]
""", """        if reply["changes"]:
            news = reply["changes"]
"""))),
        ("skips unreadable lines at the start but leaves the torn one in the file", swap(SOLUTION, "shelf/device.py", (
            """        good = text[:text.rfind("\\n") + 1]
        if good != text:
            self.disk.replace(self.file, good)
        for line in good.splitlines():
            entry = json.loads(line)
""", """        for line in text.splitlines():
            try:
                entry = json.loads(line)
            except ValueError:
                continue
"""))),
        ("removes the marks of every script, so か finds が", swap(SOLUTION, "shelf/search.py", (
            "            if latin:\n                continue\n", "            continue\n"))),
    ],
    maintenance=dict(check=check("maint", battery=True), solution=MAINTENANCE, brief="""
    Half a year later Ilse writes: "People expect that emptying the bin really removes things. One user deleted the title of a surprise party, and it was still in the storage of the shared tablet."

    Add `Device.clean()`. It removes links from the bin for good and returns their ids. The rules:

    - Only links whose deletion has reached **every** device are removed. The others stay in the bin and are not in the result. `all_seen` in a reply tells you how far everybody is, see `docs/service.md`.
    - The removal reaches the other devices like any other change. When it arrives, the link disappears from their bin too. `restore`, `rename`, `mark` and `delete` raise `Gone` for it from then on.
    - If another device restores or renames the link before it hears of the removal, the removal wins, on all devices.
    - The text of the link is gone from the storage of a device: on this one when `clean()` returns, on the others when the removal has arrived.
    - Late and doubled replies do not bring the link back, also after a restart. A device that joins later never shows it.
    - Changes that still wait are not lost. The battery may die at every step. After a restart the device works, and a second `clean()` finishes the job.
    """),
)
