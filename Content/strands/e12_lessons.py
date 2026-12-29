"""E12 lessons: delivery."""
from authoring import lesson

lesson(
    id="E12-L01", title="Let a few people cross the bridge first", skill="staged-rollout", minutes=23,
    objective="Release a change to a small, stable share of people, compare them with the others, and write the rules for going on and going back before you begin.",
    retrieve=("You compare 1000 requests of today with 1000 requests of last week. What else has changed besides your program?", "The weekday, the people, the load, other systems. Any of them can cause a difference."),
    first="""
    A village has built a new bridge. Nobody lets forty cars drive over it at once on the first morning. First one car crosses, slowly, while people watch the pillars. Then ten. The old bridge stays open the whole time, so everybody can go back to it.

    A new version of a program can be treated in the same way. A **staged rollout** gives it to one percent of the people, then to ten, then to half, then to all. At each stage you look at the numbers. The people with the old version are the comparison.

    The picture stops working at one point. A bridge holds or it does not, and everybody sees it. A program can fail silently for one kind of phone, or only at the end of the month. A stage limits the damage. It does not prove that all is well.
    """,
    build="""
    **Before you begin, write down four things:**

    1. **The stages**, for example 1 → 10 → 50 → 100 percent.
    2. **What you measure**, for the old *and* the new version at the same time.
    3. **When you go on:** enough time, enough requests, and a small enough difference.
    4. **When you go back**, and how. Try the way back before you need it.

    **Who belongs to the first percent?** Calculate a number from 0 to 99 from the name of the person. Whoever is below the limit gets the new version.

    | Person | Number | 10 % | 50 % |
    |---|---|---|---|
    | Ada | 7 | new | new |
    | Ben | 31 | old | new |
    | Cem | 84 | old | old |

    The number never changes. So Ada does not jump between old and new, and nobody loses the new version when the limit rises.

    **Follow one stage.** At 10 percent there are 2000 requests with the new version, and 60 have failed: 3 percent. With the old version it is 1 percent of 18,000. All together it is 1.2 percent, which looks harmless. The comparison shows three times as many failures. The rule says: go back.
    """,
    reason="""
    **Why compare at the same time?** If the network is bad today, both versions suffer, and the difference stays small. If you compare with last week, you blame the new version for the weather.

    **Why write the rules first?** In the middle of a release everybody hopes. Then 3 percent becomes "probably a few old phones". A rule that was written on a calm day does not hope.

    **How many requests are enough?** With 50 requests and an expected failure rate of 1 percent you will probably see zero or one failure, whether the version is good or twice as bad. Small stages need patience.

    **Edge cases.** At 100 percent there is no comparison any more, so keep the last known rate. A stage of one hour at night has hardly any people. A person with two devices should get the same version on both, so calculate the number from the person and not from the device.

    **Counterexample.** "We go to 100 percent quickly, then we have more data." You also have more damage. The first stage exists to make mistakes cheap.

    **What cannot be taken back?** The program can go back to the old version. The data that the new version has written stays. So the old version must be able to read it. Plan this before the first percent.

    **Cost.** Two versions are alive at the same time, and both must work with the same data. For a change of one word on a page this is too much. For payments it is cheap.

    **Limit.** A rollout finds what you measure. If the program is slow, and you only count failures, all stages are green.
    """,
    code='''
    import hashlib

    def number(person, feature):
        code = hashlib.sha256(f"{feature}:{person}".encode()).hexdigest()
        return int(code[:8], 16) % 100

    def has_new(person, percent):
        return number(person, "forecast-2") < percent

    def rate(requests):
        return 100 * sum(failed for _person, failed in requests) / len(requests)

    people = [f"person-{n}" for n in range(20000)]

    def request(person, percent):
        """Invented behaviour: the new version fails for 3 of 100 people, the old one for 1 of 100."""
        return person, number(person, "luck") < (3 if has_new(person, percent) else 1)

    previous = set()
    for percent in (1, 10, 50):
        requests = [request(person, percent) for person in people]
        new = [r for r in requests if has_new(r[0], percent)]
        old = [r for r in requests if not has_new(r[0], percent)]
        now = {person for person, _failed in new}
        print(f"{percent:3} %  new: {len(new):6} requests {rate(new):5.2f} %   old: {rate(old):5.2f} %   all: {rate(requests):5.2f} %   lost it: {len(previous - now)}")
        previous = now
        if len(new) >= 500 and rate(new) - rate(old) > 1:
            print("difference above 1 point: back to the old version")
            break
    ''',
    lines={
        4: "The name of the feature is part of the text. So the next feature begins with other people.",
        8: "One comparison decides. If the percentage rises, everybody below the old limit is also below the new one.",
        22: "Both groups are measured at the same time, so the same weather falls on both.",
        25: "The rate of all together hides the fault as long as the new group is small.",
        27: "The rule stands in the code before the first number is known. It asks for enough requests as well.",
    },
    predict=("At 1 percent the difference is already large. Why does the program not stop there?", "The rule asks for at least 500 requests. About 200 people are not enough to exclude chance."),
    blanks=[(8, "< percent", "Who gets the new version?"), (27, "rate(new) - rate(old) > 1", "What is compared with the limit?")],
    mistake=('''
    import random
    rng = random.Random(4)

    def has_new(person, percent):
        return rng.randrange(100) < percent         # decided anew at each visit

    for person in ("Ada", "Ben", "Cem"):
        print(person, ["new" if has_new(person, 50) else "old" for _visit in range(6)])
    ''', "Each person jumps between the old and the new version from visit to visit.",
             "Calculate a fixed number from the person and the feature, and compare it with the percentage."),
    checks=[
        ("The failure rate of all requests has hardly moved after the first stage. What does this tell you?", ["The new version is good", "Little, because nearly all requests still use the old version", "The measurement is broken"], 1, "Look at both versions separately. One percent of the requests cannot move the total."),
        ("When should the rule for going back be written?", ["Before the first stage", "When the first failures appear", "After the release"], 0, "Later everybody has a reason to explain the numbers away."),
        ("The new version writes data in a new form. What must be true before the first stage?", ["The old version can read it too", "All people have updated", "The old data is deleted"], 0, "Otherwise the way back is closed as soon as the first record is written."),
    ],
    exit="E12-X02", transfer="E12-X06",
    card=("What do you decide before the first percent of a rollout?", "The stages, what is compared between old and new at the same time, when you go on, and when and how you go back."),
    prereqs=("E09-L01",),
    glossary={"staged rollout": "giving a new version to a growing share of people", "telemetry": "measurements that running programs send home", "percentage point": "the difference between two percentages: from 1 % to 3 % are 2 points"},
)

lesson(
    id="E12-L02", title="Same files in, same bytes out", skill="reproducible-build", minutes=24,
    objective="Find the hidden inputs of a build, remove them one by one, and prove with a checksum that two builds are the same.",
    retrieve=("A program prints a set of texts. Is the order the same in the next run?", "Not necessarily. Python arranges texts in sets differently from one start to the next."),
    first="""
    Two people bake with the same recipe, and the cakes differ. One oven is hotter, one used large eggs, and one kitchen is on a mountain. The recipe did not mention any of this. These things were **hidden inputs**.

    A **build** turns source files into something that can be delivered: a program, a package, a book. It should depend only on the source files. Often it also depends on the time, on the folder, on the name of the computer or on chance. Then two people get different results from the same files, and nobody can check whether a package was really made from the published source.

    A build is **reproducible** if the same inputs give the same bytes. The picture stops working at one point: two cakes can be equally good without being equal. For a build, *nearly the same* is worth nothing, because a checksum only knows *equal* and *different*.
    """,
    build="""
    **Before the change.** A chess club publishes a collection of puzzles as one text file. A script joins the puzzles and writes a heading. Two builds, two checksums.

    **Look for hidden inputs.** There are four families:

    | Family | Typical place | Remedy |
    |---|---|---|
    | time | "built on …", dates of files | leave it out, or take it from the source |
    | place | full paths, name of the computer, language settings | relative paths, a fixed encoding |
    | chance | order of sets, order in which the disk lists files, random numbers | sort, or use a fixed start value |
    | tools | version of the compiler or of a library | write the exact versions down |

    **The change, in small steps:**

    1. Build twice and compare the checksums. Different? Then compare the two files and find the *first* difference.
    2. Name its family and remove the cause.
    3. Go back to 1 until the checksums agree.
    4. Now make it harder on purpose: another folder, another day, another hash seed, another computer.

    **Rule to check:** the checksum changes if and only if an input changes. So test both directions. A build that always writes an empty file is perfectly reproducible and useless.
    """,
    reason="""
    **Why bother?** Three reasons. Somebody else can prove that the package belongs to the source. A tool can skip a build if the inputs have not changed. And if a fault appears in an old release, you can build exactly this release again and search in it.

    **Why sort?** The disk lists files in an order that nobody promises. On your computer it may be alphabetical for years. Sort by the name as a text, and say so, because "by path" and "by text" give different orders for `a.txt` and `a/b.txt`.

    **Do we lose the date?** No. Write it beside the package, in the release log. Or take the date of the last change of the source. Then it is an input, and it is the same for everybody.

    **Counterexample.** "Our builds are equal, I have tried it twice." In the same folder, on the same day, in the same process. Most hidden inputs were the same both times. Change them on purpose.

    **Compression.** Two versions of the same library may compress in different ways. Both files unpack correctly, but their bytes differ. Fix the version, or store without compression.

    **Cost.** The first time it takes hours, because each cause hides the next. Keeping it costs one test: build twice under different conditions and compare.

    **Limit.** Equal checksums prove the way from the source to the package. They do not prove that the source is good, nor that the tools are honest. If the same dishonest compiler is used by both, both get the same bad result.
    """,
    code='''
    import hashlib
    import json

    PUZZLES = {"b2.txt": "white moves", "a1.txt": "black moves", "c3.txt": "mate in two"}

    def old_build(files, clock, folder):
        tags = {word for text in files.values() for word in text.split()}
        head = {"built": clock, "from": folder, "tags": list(tags)}
        return json.dumps(head) + "".join(files.values())

    def build(files):
        """Depends on the files only: no clock, no folder, no order by chance."""
        names = sorted(files)
        tags = sorted({word for name in names for word in files[name].split()})
        head = {"files": {name: checksum(files[name]) for name in names}, "tags": tags}
        return json.dumps(head, sort_keys=True) + "\\n" + "\\n".join(files[name] for name in names)

    def checksum(text):
        return hashlib.sha256(text.encode("utf-8")).hexdigest()[:10]

    listed_by_disk_1 = dict(PUZZLES)
    listed_by_disk_2 = dict(reversed(list(PUZZLES.items())))

    one = old_build(listed_by_disk_1, "Mon 09:00", "/home/ada/chess")
    two = old_build(listed_by_disk_2, "Tue 14:30", "/home/ben/work/chess")
    print("old build equal:", checksum(one) == checksum(two))

    one, two = build(listed_by_disk_1), build(listed_by_disk_2)
    print("new build equal:", checksum(one) == checksum(two), checksum(one))

    changed = {**PUZZLES, "c3.txt": "mate in three"}
    renamed = {("c4.txt" if name == "c3.txt" else name): text for name, text in PUZZLES.items()}
    print("one word changed:", checksum(build(changed)) != checksum(one))
    print("one file renamed:", checksum(build(renamed)) != checksum(one))
    ''',
    lines={
        7: "A set has no fixed order. Within one run nobody notices.",
        8: "Two hidden inputs in one line: the clock and the folder of the person who builds.",
        11: "The parameters tell the whole truth now. What is not an argument cannot have an influence.",
        13: "The order comes from the names and not from the disk.",
        14: "The set may stay, because it removes duplicates. Sorting comes afterwards.",
        19: "The encoding is named, so the settings of the computer do not matter.",
        33: "The other direction of the rule: a changed input must change the result.",
    },
    predict=("Why does the new build put the names of the files into the heading?", "Otherwise renaming a file could give the same bytes, although an input has changed."),
    blanks=[(13, "sorted(files)", "Where does the order come from?"), (16, "sort_keys=True", "How is the order inside the heading fixed?")],
    mistake=('''
    import hashlib

    def build(files):
        return "".join(files[name] for name in sorted(files))

    def checksum(text):
        return hashlib.sha256(text.encode()).hexdigest()[:10]

    one = build({"a1.txt": "white moves", "b2.txt": " and wins"})
    two = build({"a1.txt": "white moves and", "b2.txt": " wins"})
    three = build({"x.txt": "white moves and wins"})
    print(checksum(one), checksum(two), checksum(three))
    ''', "Three different sets of files give the same checksum.",
             "Write the name and the border of each file into the result. Equal inputs must give equal bytes, and different inputs different ones."),
    checks=[
        ("Two builds on the same computer are equal. On another computer the result differs. What do you do first?", ["Compare the two files and find the first difference", "Build again until they agree", "Delete the checksum from the website"], 0, "The place of the first difference usually names the family: a date, a path, an order."),
        ("Where does the date of the build belong?", ["Into the package", "Into the release log beside the package", "Into the names of the source files"], 1, "It describes the event and not the content. In the package it would make every build different."),
        ("Two people get the same checksum. What is proved?", ["The program has no faults", "Both packages were made from the same inputs with the same result", "The source is trustworthy"], 1, "Equality is all that a checksum can show. The quality of the source needs other tests."),
    ],
    exit="E12-X03", transfer="E12-X06",
    card=("Which four families of hidden inputs make builds differ?", "Time, place, chance and tools. Remove them, sort, fix the versions, and test by building twice under different conditions."),
    prereqs=("E12-L01",),
    glossary={"build": "making something that can be delivered out of source files", "hidden input": "something that influences the result although nobody has mentioned it", "reproducible": "the same inputs always give exactly the same bytes"},
)

lesson(
    id="E12-L03", title="First stop the water, then look for the hole", skill="incident-diagnosis", minutes=26,
    objective="Handle a fault in a running service in the right order, find its cause by comparing groups and times, and write a review that prevents the next one.",
    retrieve=("Failures began at 14:05. A release went out at 14:00, and a settings file changed at 14:03. Which one is the cause?", "Not known yet. Both came shortly before. You need a comparison that separates them."),
    first="""
    Water runs through the ceiling. What do you do first? You close the main tap. Then you put a bucket under the hole and tell the people downstairs. Only then do you search for the broken pipe. Somebody who begins with the search stands in the water while it rises.

    A fault in a running service that hurts people is called an **incident**. The same order helps: stop the damage, tell people, find the cause, repair what was damaged, and learn from it.

    The picture stops working at one point. You see water. In a program the damage can be invisible: wrong amounts, lost records, a night without backups. So after stopping there is one more question that the plumber does not have: *what has become wrong in the meantime, and how do we know?*
    """,
    build="""
    **The report:** "Since this morning the heating app shows wrong temperatures for some people."

    **1. Stop the damage.** Is there something recent that can be taken back quickly? Version 7 went to half of the homes at 08:00. Going back takes five minutes. Do it, even if you are not sure. Keep the logs.

    **2. Compare groups.** Split the failures by one property at a time:

    | Split by | Result | Meaning |
    |---|---|---|
    | hour | begins at 08:00 | fits the release |
    | version | 7: 9 %, 6: 0.5 % | the version matters |
    | type of sensor | old: 9 %, new: 0.6 % | this matters too |
    | version *and* sensor | only 7 with old sensors: 33 % | the cause is where both meet |

    **3. Explain it.** Your explanation must fit *all* cells, also the good ones. "Version 7 is broken" does not explain why new sensors work. "Version 7 reads old sensors wrongly" does.

    **4. Repair the program and the data.** Find all records that were written by version 7 for old sensors. Calculate them again from the raw values. Keep what people have entered since.

    **5. Review.** Write down when it began, when it was noticed, when it stopped, who was affected, why it could happen and why nobody saw it. Then add **one test that would have failed** before the release.
    """,
    reason="""
    **Why stop before you understand?** Going back is cheap, and the damage grows with each minute. If the numbers do not improve after going back, you have learned something as well: it was not the release.

    **Why split by more than one property?** An average mixes groups. 9 percent for version 7 sounds like a general weakness. In truth it is below one percent for most and 33 percent for some. The more a group stands out, the closer you are.

    **Coincidence in time is a hint and not a proof.** Many things happen at 08:00: people get up, a certificate changes, a report runs. A cause must also explain why the others are fine.

    **Counterexample.** "We have repaired the program, so the incident is over." The wrong temperatures are still in the database. Next month a bill is calculated from them.

    **No blame.** If the review asks *who*, people will hide things next time. Ask what made the mistake possible. A person typed the wrong thing, and nothing stopped it: which test, which rule, which second look was missing?

    **A good measure can be checked.** "More care" cannot. "A test with each type of sensor runs before every release" can.

    **Cost.** A review takes an hour or two. Write it while the memory is fresh, and keep it to one page. Ten measures are none. Choose one or two and do them.

    **Limit.** The cause is seldom a single one. The release had a fault, *and* the test was missing, *and* the first stage had only new sensors. Any of the three would have been enough to prevent it.
    """,
    code='''
    from itertools import combinations

    # hour, version, sensor, city: (readings, wrong ones). Invented numbers.
    ROWS = [
        (7, 6, "old", "north", 400, 2), (7, 6, "new", "north", 500, 3), (7, 6, "old", "south", 300, 1), (7, 6, "new", "south", 300, 2),
        (8, 6, "old", "north", 210, 1), (8, 6, "new", "north", 240, 1), (8, 6, "old", "south", 140, 1), (8, 6, "new", "south", 160, 1),
        (8, 7, "old", "north", 60, 20), (8, 7, "new", "north", 250, 1), (8, 7, "old", "south", 60, 19), (8, 7, "new", "south", 80, 1),
    ]
    PROPERTIES = {"hour": 0, "version": 1, "sensor": 2, "city": 3}

    def split(rows, names):
        """Share of wrong readings for each group with the same values of these properties."""
        groups = {}
        for row in rows:
            key = tuple(row[PROPERTIES[name]] for name in names)
            readings, wrong = groups.get(key, (0, 0))
            groups[key] = readings + row[4], wrong + row[5]
        return {key: 100 * wrong / readings for key, (readings, wrong) in groups.items()}

    total = split(ROWS, [])[()]
    print(f"all together: {total:.1f} % wrong")
    for size in (1, 2):
        for names in combinations(PROPERTIES, size):
            shares = split(ROWS, names)
            worst = max(shares, key=shares.get)
            others = max(share for key, share in shares.items() if key != worst)
            print(f"{' and '.join(names):20} worst {str(worst):16} {shares[worst]:5.1f} %   next {others:5.1f} %")

    bad = [row for row in ROWS if row[1] == 7 and row[2] == "old"]
    print("readings to calculate again:", sum(row[4] for row in bad))
    ''',
    lines={
        4: "Each row is a group and not a single reading. The program that collects them has to store the properties, otherwise nobody can split later.",
        15: "The key consists of the chosen properties only. Everything else is added up.",
        20: "No property at all: one group with everything. This is the number on the dashboard.",
        23: "First each property alone, then all pairs. That is enough to find causes that need two conditions.",
        26: "The next worst group tells whether the worst one really stands out.",
        29: "All readings of the affected group must be repaired, not only those that somebody has reported. The others may be wrong without looking wrong.",
    },
    predict=("Version 7 alone has 9 percent wrong readings. Is version 7 bad for everybody?", "No. Together with the sensor the picture splits: about 33 percent with old sensors and below 1 percent with new ones."),
    blanks=[(15, "for name in names", "Which properties form the key?"), (26, "if key != worst", "With which groups do you compare the worst one?")],
    mistake=('''
    before = {"readings": 1500, "wrong": 8}
    after = {"readings": 1200, "wrong": 45}
    events = ["07:55 new certificate", "08:00 version 7", "08:02 heating price changed"]

    print("wrong before:", round(100 * before["wrong"] / before["readings"], 1), "%")
    print("wrong after: ", round(100 * after["wrong"] / after["readings"], 1), "%")
    print("cause:", events[-1], "(the last thing that happened)")
    ''', "The report names the price change, and the team searches in the wrong place for two hours.",
             "Do not take the nearest event. Split the numbers by version, sensor and other properties, and ask which explanation fits all groups."),
    checks=[
        ("A release went out ten minutes ago, and failures are rising. The cause is unknown. What is the first step?", ["Read the code of the release", "Take the release back and watch the numbers", "Write the review"], 1, "It is quick, it probably ends the damage, and the result is a clue in itself."),
        ("Which sentence belongs into a good review?", ["Kim forgot to test old sensors", "No test covered old sensors, and the first stage had none", "Everybody has to be more careful"], 1, "It names two gaps that can be closed. The first sentence blames, and the third cannot be checked."),
        ("The program is repaired. What may still be wrong?", ["Nothing", "Records that were written in the meantime", "The clock"], 1, "The repaired program writes correct new records. The old ones have to be found and calculated again."),
    ],
    exit="E12-X05", transfer="E12-X06",
    card=("In which order do you handle an incident?", "Stop the damage, tell people, compare groups to find the cause, repair program and data, then review without blame and add the test that was missing."),
    prereqs=("E12-L01",),
    glossary={"incident": "a fault in a running service that hurts people", "review": "a short text about what happened, why it was possible and what will prevent it"},
)

lesson(
    id="E12-L04", title="How much failure is allowed?", skill="error-budget", minutes=25,
    objective="Turn an objective into an error budget, calculate how fast it is used up, and explain what such a number cannot tell you.",
    retrieve=("Of 40,000 requests 99.5 percent work. How many fail?", "0.5 percent of 40,000 = 200."),
    first="""
    A family has 200 euros a month for eating out. If there is money left on the 28th, they go out once more. If everything is gone on the 10th, they cook. Nobody has to argue about each evening, because the amount was agreed on before.

    No service works always. If you ask for 100 percent, every change is a risk that nobody may take, and the service never gets better. So agree on a number: 99.5 percent of all requests shall work. The remaining half percent is the **error budget**. It may be spent, on faults, on experiments, on moving to a new server.

    The picture stops working at one point. The family feels the empty purse. A service must measure and look, and the failures always hit people who have not agreed to anything.
    """,
    build="""
    **Input:** an objective, a period, and counts of good and bad requests. **Output:** what is left, and how fast it goes.

    1. Say what counts as *good*, from the view of the person: "the forecast appears within two seconds".
    2. Objective 99.5 percent over 30 days, with 40,000 requests a day: 1,200,000 requests, and 6000 of them may fail.
    3. **Burn rate** = present share of failures / allowed share. At 1, the budget lasts exactly 30 days.

    | Failing now | Burn rate | Budget lasts |
    |---|---|---|
    | 0.25 % | 0.5 | longer than the period |
    | 0.5 % | 1 | 30 days |
    | 5 % | 10 | 3 days |
    | 100 % | 200 | 3.6 hours |

    4. **Alert by burn rate.** At 200 somebody must get up now. At 10 it can wait until the morning, but not until next week. At 1 nobody is called.
    5. **Decide by what is left.** Much left: release, try things. Nothing left: only repairs until it recovers.

    **Follow one case.** Three hours with 5 percent failures: 40,000 / 24 × 3 = 5000 requests, and 250 failed. That is 4 percent of the budget. Unpleasant, but no reason to stop all work.
    """,
    reason="""
    **Why not an alarm at each failure?** Then it rings all the time and is switched off. A budget separates *something failed* from *we are failing the people*.

    **Two windows.** A short look back reacts quickly, but a single bad minute sets it off. A long one is calm, but slow, and it goes on ringing after the repair. Together they are good: bad for a while *and* still bad.

    **Small numbers.** At night there are five requests an hour. One failure is 20 percent. The burn rate says 40, and nothing is wrong. Ask for a minimum number of failures too, or send your own test requests.

    **Counterexample.** "99.9 percent, so everything is fine." If the 0.1 percent are always the same twelve people, the service does not work at all for them. An average over requests hides who suffers.

    **How high should the objective be?** Each additional nine costs roughly ten times as much effort. A person whose phone has reception 99 percent of the time does not notice the difference between 99.95 and 99.99. Ask what people need. For a pump in a hospital the answer is another one than for a joke of the day.

    **Measuring costs money.** Every log line is sent, stored and searched. Counting is cheap: a few numbers a minute. Whole requests are expensive, and they may contain private data. Count everything, and keep details only for failures and for a small sample.

    **Limits.** The budget says nothing about faults that you do not count, for example a wrong forecast that arrives quickly. And it cannot be saved up: a good year does not permit a day without service.
    """,
    code='''
    OBJECTIVE = 99.5
    DAYS = 30
    PER_DAY = 40_000

    allowed_share = (100 - OBJECTIVE) / 100
    budget = round(PER_DAY * DAYS * allowed_share)
    print("failures allowed in 30 days:", budget)

    def burn_rate(requests, failed):
        return failed / requests / allowed_share

    events = [("a slow server", 24 * 5, 0.004), ("a faulty release", 3, 0.05), ("no network", 0.5, 1.0)]
    left = budget
    for name, hours, share in events:
        requests = round(PER_DAY / 24 * hours)
        failed = round(requests * share)
        left -= failed
        burn = burn_rate(requests, failed)
        print(f"{name:17} {hours:5} h  {failed:4} failed  burn rate {burn:5.1f}  left {100 * left / budget:3.0f} %  full budget would last {DAYS / burn:5.2f} days")

    print("release something risky now?", "yes" if left > budget / 2 else "wait")

    print("one failure at night:", round(burn_rate(5, 1)), "times too fast, with", 1, "failure of", 5, "requests")

    people = {f"p{n}": 100 for n in range(1000)}            # requests of each person in a month
    failing = {"p1": 100, "p2": 100, "p3": 100}             # nothing works for these three
    total, bad = sum(people.values()), sum(failing.values())
    print(f"share that works: {100 * (total - bad) / total:.2f} %, objective reached: {100 * (total - bad) / total >= OBJECTIVE}")
    print("people for whom nothing works:", [p for p in failing if failing[p] == people[p]])
    ''',
    lines={
        5: "The budget is the rest up to 100 percent. It is an agreement and not a law of nature.",
        10: "A burn rate of 1 uses up exactly the budget in the period. 10 means: ten times too fast.",
        12: "Three faults of very different kinds: long and small, medium, short and complete.",
        17: "The budget adds them all up. The person at the screen does not care which kind of fault it was.",
        21: "The decision was agreed on before. Nobody has to argue on the day itself.",
        23: "Five requests are too few for a share. The number is correct and means nothing.",
        29: "The objective is reached, and for three people the service has not worked for a month.",
    },
    predict=("For half an hour nothing works. How much of the budget of 6000 does this cost?", "40,000 / 48 = 833 requests, all failed. That is about 14 percent of the budget."),
    blanks=[(10, "/ allowed_share", "With what is the present share compared?"), (21, "left > budget / 2", "What does the decision depend on?")],
    mistake=('''
    days = [(40000, 40), (40000, 60), (40000, 50), (200, 100)]          # requests and failures; the last day was a holiday
    shares = [100 * failed / requests for requests, failed in days]
    print("average of the days:", round(sum(shares) / len(shares), 2), "% failed")
    print("objective of 0.5 % missed:", sum(shares) / len(shares) > 0.5)

    requests, failed = (sum(column) for column in zip(*days))
    print("all requests together:", round(100 * failed / requests, 2), "% failed")
    ''', "The average of the four days says 12.6 percent, although 0.21 percent of the requests failed.",
             "Add up the requests and the failures first, and divide once at the end. A day with 200 requests must not weigh as much as one with 40,000."),
    checks=[
        ("The objective is 99 percent, and 3 percent fail now. How large is the burn rate?", ["0.3", "3", "97"], 1, "One percent is allowed, and three percent fail. The budget goes three times as fast as planned."),
        ("The budget is used up on day 12. What is a sensible agreement?", ["Lower the objective quietly", "Only repairs and safety until it recovers", "Stop measuring"], 1, "The rule makes room for the work that people need most. Changing the number afterwards makes it worthless."),
        ("The objective is reached every month, but the same few people complain. What do you do?", ["Nothing, the number is fine", "Split the failures by person or group", "Raise the objective to 100 percent"], 1, "The average hides them. A split shows whether the service fails completely for a small group."),
    ],
    exit="E12-X04", transfer="E12-X06",
    card=("What is an error budget, and what is the burn rate?", "The budget is the share of failures that the objective allows. The burn rate is the present share divided by the allowed one: at 1 it lasts exactly the whole period."),
    prereqs=("E12-L01",),
    glossary={"objective": "the share of requests that shall work, agreed on in advance", "error budget": "the share that may fail", "burn rate": "how many times faster than planned the budget is used up"},
)
