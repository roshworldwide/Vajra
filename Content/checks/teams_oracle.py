#!/usr/bin/env python3
"""Compare the two "Do the teams still work?" references with direct simulation.

  python3 checks/teams_oracle.py                 1,500 histories for B10-E02 and for B10-E19
  python3 checks/teams_oracle.py --count 5000    more histories
  python3 checks/teams_oracle.py --native        also compile and run the C++ and Rust references of B10-E02

The reference and oracle programs are taken from the band files, so this always
checks the code that is shipped. The oracle keeps the set of active edges and
answers every query from nothing: B10-E02 by breadth-first colouring, B10-E19 by
trying all 2^n assignments for n <= 9 and by colouring each group for larger n.

Every history is checked for legality before it is used. The script prints how
many histories were compared and exits with status 1 on any difference.
"""
import argparse
import collections
import glob
import io
import os
import random
import runpy
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.dirname(HERE)
sys.path.insert(0, CONTENT)
import authoring  # noqa: E402

DECISION, COUNTING = "B10-E02", "B10-E19"


def load():
    for path in sorted(glob.glob(os.path.join(CONTENT, "bands", "b10*.py"))):
        runpy.run_path(path)
    found = {e["id"]: e for e in authoring.REGISTRY["exercises"] if e["id"] in (DECISION, COUNTING)}
    if len(found) != 2:
        sys.exit(f"expected {DECISION} and {COUNTING} in bands/b10*.py, found {sorted(found)}")
    return found


def run(code, text):
    """Run one stdin/stdout program in this process and return its output words."""
    old = sys.stdin, sys.stdout
    sys.stdin = io.TextIOWrapper(io.BytesIO(text.encode()), encoding="utf-8")
    sys.stdout = io.StringIO()
    try:
        exec(code, {"__name__": "__main__"})
        return sys.stdout.getvalue().split()
    except Exception as e:  # noqa: BLE001 - a crash is a wrong answer, not the end of the comparison
        return ["error", f"{type(e).__name__}: {e}"]
    finally:
        sys.stdin, sys.stdout = old


class History:
    """Builds a legal history. Edge ids are shuffled, so they say nothing about time."""

    def __init__(self, rng, n, room):
        self.rng, self.n = rng, n
        self.rows, self.active = [], []
        self.ids = list(range(1, room + 1))
        rng.shuffle(self.ids)
        self.side = [rng.randint(0, 1) for _ in range(n + 1)]

    def ask(self):
        self.rows.append(("?",))

    def add(self, a, b):
        name = self.ids.pop()
        self.active.append(name)
        self.rows.append(("+", name, a, b))

    def add_random(self, friendly=0.0):
        """With probability `friendly` the edge agrees with a hidden split."""
        rng, a, b = self.rng, self.rng.randint(1, self.n), self.rng.randint(1, self.n)
        if rng.random() < friendly:
            for _ in range(30):
                if self.side[a] != self.side[b]:
                    break
                a, b = rng.randint(1, self.n), rng.randint(1, self.n)
        self.add(a, b)

    def remove(self, position):
        self.rows.append(("-", self.active.pop(position)))

    def text(self):
        # ids must not exceed the number of operations: renumber them, keeping their order
        used = sorted(r[1] for r in self.rows if r[0] == "+")
        small = {name: k for k, name in enumerate(used, 1)}
        rows = [(r[0], small[r[1]], *r[2:]) if len(r) > 1 else r for r in self.rows]
        return f"{self.n} {len(rows)}\n" + "".join(" ".join(map(str, r)) + "\n" for r in rows)


def empty(rng):
    return History(rng, rng.randint(1, 9), 0)


def single_vertex(rng):
    h = History(rng, 1, 20)
    for _ in range(rng.randint(1, 12)):
        x = rng.random()
        if x < 0.45:
            h.ask()
        elif x < 0.7 and h.active:
            h.remove(rng.randrange(len(h.active)))
        else:
            h.add(1, 1)
    return h


def single_operation(rng):
    h = History(rng, rng.randint(1, 6), 1)
    if rng.random() < 0.7:
        h.ask()
    else:
        h.add_random()
    return h


def only_additions(rng):
    h = History(rng, rng.randint(2, 9), 40)
    for _ in range(rng.randint(1, 20)):
        if rng.random() < 0.5:
            h.ask()
        else:
            h.add_random(0.85)
    return h


def random_churn(rng):
    h = History(rng, rng.randint(1, 8), 60)
    friendly, removal = rng.choice([0.0, 0.6, 0.95]), rng.uniform(0.1, 0.5)
    for _ in range(rng.randint(1, 36)):
        x = rng.random()
        if x < 0.35:
            h.ask()
        elif x < 0.35 + 0.65 * removal and h.active:
            h.remove(rng.randrange(len(h.active)))
        else:
            h.add_random(friendly)
    return h


def deep_undo(rng):
    """Pile up many edges, then take them all down, newest first, asking on the way."""
    n = rng.randint(2, 9) if rng.random() < 0.6 else rng.randint(20, 60)
    h = History(rng, n, 400)
    for _ in range(rng.randint(1, 3)):
        for _ in range(rng.randint(10, 70)):
            h.add_random(0.97)
            if rng.random() < 0.15:
                h.ask()
        h.ask()
        stop = 0 if rng.random() < 0.7 else rng.randint(0, len(h.active))
        while len(h.active) > stop:
            h.remove(-1)
            if rng.random() < 0.4:
                h.ask()
        h.ask()
    return h


def oldest_first(rng):
    """Lifetimes overlap like tiles, so the edge to remove is never the newest one."""
    h = History(rng, rng.randint(2, 9), 120)
    for _ in range(rng.randint(5, 45)):
        h.add_random(0.9)
        if len(h.active) > rng.randint(1, 8):
            h.remove(0)
        if rng.random() < 0.6:
            h.ask()
    return h


def two_conflicts(rng):
    """Two contradictions that do not touch each other, removed one after the other."""
    n = rng.randint(4, 9)
    h = History(rng, n, 40)
    vertices = list(range(1, n + 1))
    rng.shuffle(vertices)
    blocks = [vertices[:n // 2], vertices[n // 2:]]
    causes = []
    for block in blocks:
        if len(block) >= 3 and rng.random() < 0.7:
            a, b, c = block[:3]
            for x, y in ((a, b), (b, c), (c, a)):
                h.add(x, y)
        else:
            h.add(block[0], block[0])
        causes.append(h.active[-1])
        h.ask()
    rng.shuffle(causes)
    for name in causes:
        h.remove(h.active.index(name))
        h.ask()
    for _ in range(rng.randint(0, 5)):
        h.add_random(0.5)
        h.ask()
    return h


def larger(rng):
    n = rng.randint(30, 80)
    h = History(rng, n, 400)
    for _ in range(rng.randint(100, 250)):
        x = rng.random()
        if x < 0.35:
            h.ask()
        elif x < 0.6 and h.active:
            h.remove(rng.randrange(len(h.active)))
        else:
            h.add_random(0.99)
    return h


# share of all histories per kind
KINDS = [(random_churn, 34), (deep_undo, 14), (oldest_first, 12), (only_additions, 10), (two_conflicts, 10),
         (single_vertex, 8), (single_operation, 5), (empty, 4), (larger, 3)]


def check_legal(text):
    """Raise if the text is not a legal history. Return the number of queries."""
    lines = text.splitlines()
    n, q = map(int, lines[0].split())
    assert n >= 1 and q == len(lines) - 1, "wrong header"
    used, active, asked = set(), set(), 0
    for line in lines[1:]:
        row = line.split()
        if row[0] == "?":
            asked += 1
        elif row[0] == "+":
            name, a, b = map(int, row[1:])
            assert name not in used and 1 <= name <= q and 1 <= a <= n and 1 <= b <= n, "illegal addition"
            used.add(name)
            active.add(name)
        else:
            active.remove(int(row[1]))
    return asked


def histories(count, seed):
    plan = [kind for kind, share in KINDS for _ in range(share)]
    for i in range(count):
        rng = random.Random(seed * 1_000_003 + i)
        kind = plan[i % len(plan)]
        yield kind.__name__, kind(rng).text()


def build_native(exercise, folder):
    programs = {}
    for lang, name, command in (("cpp", "main.cpp", ["/usr/bin/clang++", "-std=c++20", "-O2"]),
                                ("rust", "main.rs", [os.path.expanduser("~/.cargo/bin/rustc"), "--edition=2021", "-O"])):
        source, target = os.path.join(folder, name), os.path.join(folder, lang)
        with open(source, "w") as f:
            f.write(exercise[lang])
        subprocess.run(command + [source, "-o", target], check=True, cwd=folder)
        programs[lang] = target
    return programs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--count", type=int, default=1500, help="histories per exercise")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--native", action="store_true")
    a = ap.parse_args()
    found = load()
    code = {(i, part): compile(found[i][part], f"<{i} {part}>", "exec") for i in found for part in ("solution", "oracle")}
    kinds, answers, queries, failures = collections.Counter(), collections.Counter(), 0, 0
    with tempfile.TemporaryDirectory(prefix="teams") as folder:
        native = build_native(found[DECISION], folder) if a.native else {}
        for kind, text in histories(a.count, a.seed):
            asked = check_legal(text)
            kinds[kind] += 1
            queries += asked
            truth = {}
            for i in (DECISION, COUNTING):
                truth[i] = run(code[i, "oracle"], text)
                got = {"python": run(code[i, "solution"], text)}
                if i == DECISION:
                    for lang, program in native.items():
                        r = subprocess.run([program], input=text, capture_output=True, text=True, timeout=20)
                        got[lang] = r.stdout.split() if r.returncode == 0 else ["exit", str(r.returncode)]
                for lang, out in got.items():
                    if out != truth[i] or len(out) != asked:
                        failures += 1
                        if failures <= 5:
                            print(f"DIFFERENCE in {i} ({lang}), kind {kind}\n{text}expected {truth[i]}\ngot      {out}\n")
            # The two tasks must agree with each other: YES exactly where the count is not 0.
            if truth[DECISION] != ["NO" if x == "0" else "YES" for x in truth[COUNTING]]:
                failures += 1
                print(f"the two oracles contradict each other on\n{text}")
            answers.update(truth[DECISION])
    print("kinds:  ", ", ".join(f"{k} {v}" for k, v in sorted(kinds.items())))
    print(f"queries: {queries} ({answers['YES']} YES, {answers['NO']} NO)")
    languages = " + ".join(["python", *native])
    print(f"histories compared: {a.count} for {DECISION} ({languages}), {a.count} for {COUNTING} (python)")
    print(f"differences: {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
