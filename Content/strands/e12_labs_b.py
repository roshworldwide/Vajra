"""E12-X03: the same files must give the same bytes."""
from authoring import lab
from strands.e05_harness import HARNESS

PACK_DOC = r'''
"""Packs a folder with star charts into one zip file. Usage: python3 pack.py folder target.zip version

pack(folder, target, version)
    The same files and the same version give the same bytes: on every computer, on every day, in every folder.

    What is inside
      - first "MANIFEST.json", then all files of the folder and its subfolders.
        The names are relative to the folder, with "/" between the parts, and sorted as plain texts.
      - Files and folders whose name begins with "." are left out. So is the target, if it lies in the folder.
      - The content of a file is copied byte for byte.
      - All entries are stored without compression, because different versions of the compression library
        may give different bytes. All have the date 1980-01-01 00:00:00 and the permissions 0o644.

    MANIFEST.json is json.dumps(manifest, indent=1, sort_keys=True) in UTF-8. The manifest has exactly:
        "version"     the text that was given
        "languages"   the sorted languages of all files named like "chart.de.txt" (the part before the last one,
                      if it has two letters). Each language stands there once.
        "files"       {name: SHA-256 of the content as a hexadecimal text}
"""
import datetime
import hashlib
import json
import pathlib
import sys
import zipfile

'''

PACK_1 = r'''
def languages(names):
    found = set()
    for name in names:
        parts = name.split("/")[-1].split(".")
        if len(parts) > 2 and len(parts[-2]) == 2:
            found.add(parts[-2])
    return list(found)


def pack(folder, target, version):
    folder = pathlib.Path(folder)
    files = [p for p in folder.rglob("*") if p.is_file()]
    names = [p.relative_to(folder).as_posix() for p in files]
    manifest = {
        "version": version,
        "languages": languages(names),
        "files": {name: hashlib.sha256(p.read_bytes()).hexdigest() for name, p in zip(names, files)},
    }
    with zipfile.ZipFile(target, "w") as archive:
        archive.writestr("MANIFEST.json", json.dumps(manifest, indent=1, sort_keys=True))
        for name, path in zip(names, files):
            archive.write(path, name)


if __name__ == "__main__":
    pack(*sys.argv[1:4])
    print(hashlib.sha256(pathlib.Path(sys.argv[2]).read_bytes()).hexdigest())
'''

PACK_2 = PACK_1.replace('''        "version": version,
''', '''        "version": version,
        "built": datetime.datetime.now().isoformat(),
        "folder": str(folder.resolve()),
''')

PACK_SOL = PACK_DOC.replace("import datetime\n", "") + r'''
def languages(names):
    found = set()
    for name in names:
        parts = name.split("/")[-1].split(".")
        if len(parts) > 2 and len(parts[-2]) == 2:
            found.add(parts[-2])
    return sorted(found)


def wanted(folder, target):
    """All files that belong into the package, as {name: path}."""
    result = {}
    for path in folder.rglob("*"):
        parts = path.relative_to(folder).parts
        if path.is_file() and not any(part.startswith(".") for part in parts) and path.resolve() != target.resolve():
            result["/".join(parts)] = path
    return result


def add(archive, name, content):
    entry = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
    entry.compress_type = zipfile.ZIP_STORED
    entry.create_system = 3                 # the number for Unix, also if another system builds the package
    entry.external_attr = 0o644 << 16
    archive.writestr(entry, content)


def pack(folder, target, version):
    folder, target = pathlib.Path(folder), pathlib.Path(target)
    content = {name: path.read_bytes() for name, path in sorted(wanted(folder, target).items())}
    manifest = {
        "version": version,
        "languages": languages(content),
        "files": {name: hashlib.sha256(data).hexdigest() for name, data in content.items()},
    }
    with zipfile.ZipFile(target, "w") as archive:
        add(archive, "MANIFEST.json", json.dumps(manifest, indent=1, sort_keys=True).encode("utf-8"))
        for name, data in content.items():
            add(archive, name, data)


if __name__ == "__main__":
    pack(*sys.argv[1:4])
    print(hashlib.sha256(pathlib.Path(sys.argv[2]).read_bytes()).hexdigest())
'''

DEMO = r'''
"""Packs the same charts twice, as two people would do it. Run: python3 demo.py"""
import hashlib
import os
import pathlib
import tempfile
import zipfile

from pack import pack

CHARTS = {"spring.de.txt": "Löwe, Jungfrau", "spring.en.txt": "Lion, Virgin", "winter/orion.en.txt": "Orion"}
with tempfile.TemporaryDirectory() as place:
    for number, person in enumerate(("anna", "ben")):
        folder = pathlib.Path(place, person, "charts")
        for name, text in CHARTS.items():
            path = folder / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            os.utime(path, (1_700_000_000 + 90_000 * number,) * 2)
        target = pathlib.Path(place, person + ".zip")
        pack(folder, target, "3.1")
        print(person, hashlib.sha256(target.read_bytes()).hexdigest()[:16])
        with zipfile.ZipFile(target) as archive:
            for entry in archive.infolist():
                print("   ", entry.filename, entry.date_time, entry.file_size)
'''

HELP = r'''
import hashlib, json, os, pathlib, subprocess, tempfile, zipfile
pack = use("pack")
CHARTS = {"spring.de.txt": "Löwe".encode(), "a.txt": b"1\r\n2\n", "a/z.en.txt": b"", "B.txt": bytes(range(256)), "a/b/orion.fr.txt": b"o", "note.abc.txt": b"n", "x.de.svg": b"s"}

def folder_with(files, place, when=1_600_000_000):
    folder = pathlib.Path(place)
    for i, (name, data) in enumerate(files.items()):
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        os.utime(path, (when + 977 * i,) * 2)
    return folder

def packed(files, version="3.1", when=1_600_000_000, sub="charts"):
    with tempfile.TemporaryDirectory() as d:
        target = pathlib.Path(d, "out.zip")
        pack.pack(folder_with(files, pathlib.Path(d, sub), when), target, version)
        return target.read_bytes()

def entries(data):
    with tempfile.TemporaryDirectory() as d:
        path = pathlib.Path(d, "x.zip")
        path.write_bytes(data)
        with zipfile.ZipFile(path) as z:
            return [(e, z.read(e)) for e in z.infolist()]
'''

lab(
    id="E12-X03", slot="repair", title="Two packages, two checksums", family="e12-same-bytes", skill="reproducible-build", minutes=40,
    objective="Remove time, place and chance from a build, so that the same files always give the same bytes.",
    ticket="""
    A planetarium sends star charts to sixty schools as one zip file. The website shows the checksum of the file, so that a school can test its copy. In May somebody asked: "Can you prove that this package was made from the charts that you have published?" Two people built the package again from the same files. They got two different checksums, and both differed from the one on the website. So the answer was no.

    `python3 demo.py` shows it: the same three charts, packed by two people, give two results. There are several reasons, and the program hides some of them until you remove the first ones. The history shows that a few came with changes that somebody found useful.

    Repair `pack.py`. The contract at its top says exactly what belongs into the package. Two builds must be equal, bit by bit, whatever the date, the folder and the computer are.
    """,
    files={"pack.py": PACK_DOC + PACK_2, "demo.py": DEMO}, editable=["pack.py"],
    history=[
        ("Pack the charts into one file", {"pack.py": PACK_DOC + PACK_1}),
        ("Show two builds side by side", {"demo.py": DEMO}),
        ("Note in the manifest when and where a package was built", {"pack.py": PACK_DOC + PACK_2}),
    ],
    visible=HARNESS + HELP + r'''
@case("two builds of the same charts are equal")
def _():
    one, two = packed(CHARTS, sub="anna/charts"), packed(CHARTS, when=1_700_000_000, sub="ben")
    if one != two:
        for (a, x), (b, y) in zip(entries(one), entries(two)):
            if (a.filename, a.date_time, x) != (b.filename, b.date_time, y):
                return f"first difference: {a.filename} {a.date_time} and {b.filename} {b.date_time}, content equal: {x == y}"
        return "the entries look equal, but the bytes differ"

@case("the manifest names the version and every file")
def _():
    first, text = entries(packed(CHARTS))[0]
    manifest = json.loads(text)
    if first.filename != "MANIFEST.json" or manifest.get("version") != "3.1" or set(manifest.get("files", {})) != set(CHARTS):
        return f"the first entry is {first.filename} with {manifest}"

done()
''',
    heldout=HARNESS + HELP + r'''
@case("the manifest is exactly the agreed one")
def _():
    want = {"version": "4 ß", "languages": ["de", "en", "fr"], "files": {n: hashlib.sha256(d).hexdigest() for n, d in CHARTS.items()}}
    got = entries(packed(CHARTS, "4 ß"))[0][1]
    if got != json.dumps(want, indent=1, sort_keys=True).encode():
        return f"got {got.decode('utf-8', 'replace')}"

@case("the names are complete, relative and sorted as texts")
def _():
    names = [e.filename for e, _d in entries(packed(CHARTS))]
    if names != ["MANIFEST.json"] + sorted(CHARTS):
        return f"got {names}, expected MANIFEST.json and then {sorted(CHARTS)}"

@case("every file is copied byte for byte")
def _():
    got = {e.filename: d for e, d in entries(packed(CHARTS))[1:]}
    if got != CHARTS:
        return f"these files differ: {[n for n in CHARTS if got.get(n) != CHARTS[n]]}"

@case("date, permissions and storage are the agreed ones")
def _():
    for e, _d in entries(packed(CHARTS)):
        if e.date_time != (1980, 1, 1, 0, 0, 0) or (e.external_attr >> 16) & 0o7777 != 0o644 or e.compress_type != zipfile.ZIP_STORED:
            return f"{e.filename}: date {e.date_time}, permissions {oct((e.external_attr >> 16) & 0o7777)}, compression {e.compress_type}"

@case("permissions of the files on the disk do not matter")
def _():
    results = []
    for mode in (0o600, 0o755):
        with tempfile.TemporaryDirectory() as d:
            folder = folder_with(CHARTS, pathlib.Path(d, "charts"))
            for name in CHARTS:
                os.chmod(folder / name, mode)
            pack.pack(folder, pathlib.Path(d, "o.zip"), "1")
            results.append(pathlib.Path(d, "o.zip").read_bytes())
    if results[0] != results[1]:
        return "private files and executable files gave different packages"

@case("hidden files stay out")
def _():
    extra = {".DS_Store": b"x", "a/.DS_Store": b"y", ".git/config.de.txt": b"z", ".git/objects/12": b"q"}
    if packed({**CHARTS, **extra}) != packed(CHARTS):
        return f"entries: {[e.filename for e, _d in entries(packed({**CHARTS, **extra}))]}"

@case("the target can lie in the folder, also for the second build")
def _():
    with tempfile.TemporaryDirectory() as d:
        folder = folder_with(CHARTS, pathlib.Path(d, "charts"))
        results = []
        for _i in range(3):
            pack.pack(str(folder), str(folder / "package.zip"), "3.1")
            results.append((folder / "package.zip").read_bytes())
    if set(results) != {packed(CHARTS)}:
        return f"three builds into the folder itself gave sizes {[len(r) for r in results]}, expected {len(packed(CHARTS))}"

@case("the start of the program and the way to the folder do not matter")
def _():
    charts = {f"c{i}.{a}{b}.txt": b"x" for i, (a, b) in enumerate((a, b) for a in "abcd" for b in "xyz")}
    results = set()
    with tempfile.TemporaryDirectory() as d:
        folder = folder_with(charts, pathlib.Path(d, "charts"))
        script = str(pathlib.Path(pack.__file__).resolve())
        for seed, given, cwd in (("1", "charts", d), ("2", str(folder), d), ("3", ".", str(folder))):
            target = pathlib.Path(d, f"out{seed}.zip")
            r = subprocess.run([sys.executable, script, given, str(target), "3.1"], cwd=cwd, env={**os.environ, "PYTHONHASHSEED": seed}, capture_output=True, text=True, timeout=10)
            if r.returncode or not target.exists():
                return f"pack.py ended with {r.returncode}: {r.stderr[-200:]}"
            results.add(target.read_bytes())
    if len(results) != 1:
        return "three starts of the program gave different packages"

@case("another content, name or version gives another package")
def _():
    base = packed(CHARTS)
    for what, other in (("one byte", packed({**CHARTS, "a.txt": b"1\r\n3\n"})), ("one name", packed({("A.md" if n == "a.txt" else n): d for n, d in CHARTS.items()})), ("the version", packed(CHARTS, "3.2"))):
        if other == base:
            return f"{what} changed, but the package is the same"
    if [e.filename for e, _d in entries(packed({}))] != ["MANIFEST.json"]:
        return "an empty folder gives a package with only the manifest"

done()
''',
    solution={"pack.py": PACK_SOL},
    wrong=[
        ("The date is taken from the files. Two copies of the same charts were saved at different times, so the packages still differ.", {
            "pack.py": PACK_SOL.replace("    archive.writestr(entry, content)", "    archive.writestr(entry, content)\n").replace(
                "        for name, data in content.items():\n            add(archive, name, data)", '''        for name, data in content.items():
            entry = zipfile.ZipInfo.from_file(wanted(folder, target)[name], name)
            entry.external_attr = 0o644 << 16
            archive.writestr(entry, data)''')}),
        ("The languages come out of a set in whatever order. The package is stable within one run of the program and changes from one start to the next.", {
            "pack.py": PACK_SOL.replace("return sorted(found)", "return list(found)")}),
        ("Paths are sorted instead of texts. The order of folders then differs from the agreed one, and another program that follows the contract gets another checksum.", {
            "pack.py": PACK_SOL.replace("sorted(wanted(folder, target).items())", "sorted(wanted(folder, target).items(), key=lambda pair: pathlib.PurePosixPath(pair[0]))")}),
        ("The hidden files of the system are packed too. A computer that puts such a file into each opened folder produces a different package.", {
            "pack.py": PACK_SOL.replace(' and not any(part.startswith(".") for part in parts)', '')}),
    ],
    questions=[("r1", "Somebody needs to know when a package was built. Where can this be written without harming the build?", "Beside the package, for example in the release log",
                "The time belongs to the event of building and not to the content. A note beside the package keeps both.",
                ["In the manifest, but without seconds", "Beside the package, for example in the release log", "Nowhere, it must be forgotten"])],
    hints=[
        "Run `demo.py` and compare the lists. Then print both manifests. Write down each difference, and where it comes from: time, place or chance.",
        "`archive.write` copies the date and permissions of the file. Look up `zipfile.ZipInfo`: you can build an entry yourself and use `writestr`.",
        "Which collection in the program has no order? It gives another order after each start. Try `PYTHONHASHSEED=1` and `PYTHONHASHSEED=2` before the command.",
        "Sort by the text of the name. `a.txt` stands before `a/z.txt`, because the dot comes before the slash. Paths are compared part by part.",
        "Read the list *What is inside* once more. It has two rules about files that must stay out. When does the second build find the first one?",
    ],
    notes="""
    There are four sources of difference: time (dates in the manifest and in the entries), place (the path of the folder), chance (the order of a set and of the disk) and the computer (permissions, hidden files, the compression library). The learner should name them, because the same four return in every build system.

    `PYTHONHASHSEED` is a good moment to stop. The fault is invisible as long as both builds run in the same process.

    An equal checksum proves that the package was made from these files by this program. It does not prove that the files are good. For that a person must look at them.

    Even now one input is not mentioned: the program `pack.py` itself, and the version of Python. The change request asks for it.
    """,
    dims=["correctness", "reliability", "design"], prereqs=("E12-L02",),
    failure_injection="Other dates, other folders, other permissions, hidden files, three hash seeds, and a target inside the folder.",
    change_request="A school wants to repeat the build in five years. List everything besides the charts that has an influence on the bytes, and say how you would keep each of them.",
)
