#!/usr/bin/env python3
"""Validates Content/extras/*.py and writes Resources/content/extras.json.

Each file in extras/ defines plain lists named after the kinds below. Several files may add to one kind.
Every program in the library is executed here. Nothing is written if a check fails (use --check to only test).
usage: python3 Content/extras_build.py [--check] [--only incidents,claims]
"""
import json, pathlib, re, runpy, subprocess, sys, tempfile, textwrap
from concurrent.futures import ThreadPoolExecutor
HERE = pathlib.Path(__file__).parent; OUT = HERE.parent / "Resources/content"
F = {  # field -> type, per kind
 "misconceptions": dict(id=str, skill=str, claim=str, truth=str, code=str, shows=str),
 "glossary": dict(term=str, plain=str, example=str),
 "reference": dict(id=str, shelf=str, title=str, body=str),
 "placement": dict(id=str, kind=str, band=str, q=str, code=str, options=list, answer=int, why=str),
 "incidents": dict(id=str, title=str, brief=str, clues=list, series=list, impact=list, moves=list, cause=list, verify=list, prevention=list, followup=str, test=str, model_summary=str),
 "briefs": dict(id=str, title=str, brief=str, people=float, per_day=float, peak=float, bytes=float, days=float, ask=list, simplest=str, twist=str, broke=list, review=list),
 "interviews": dict(id=str, title=str, kind=str, start=str, nodes=list, rubric=list, exercise=(str, type(None))),
 "patches": dict(id=str, title=str, request=str, claim=str, before=str, after=str, check=str, good=bool, kind=str, why=str, unseen=str),
 "bridges": dict(id=str, idea=str, task=str, question=str, exercise=str, lab=str, broken=str, repaired=str, check=str, left_out=str, reverse=str),
 "week": dict(id=str, title=str, solve=str, build=str, check=str, items=list), "plan": dict(id=str, title=str, solve=str, build=str, check=str, items=list),
 "interactive": dict(id=str, title=str, statement=str, interactor=str, starter=str, solution=str, wrong=str, limit=str, hint=str),
 "claims": dict(id=str, band=str, claim=str, holds=bool, input_help=str, candidate=str, reference=str, valid=str, counterexample=str, parts=list, argument=str, gap=str)}
errors = []
def err(i, m): errors.append(f"{i}: {m}")
def py(src, stdin="", extra=None, args=(), t=15):
    with tempfile.TemporaryDirectory() as d:
        for n, s in {**(extra or {}), "main.py": src}.items(): (pathlib.Path(d) / n).write_text(s)
        try: r = subprocess.run([sys.executable, "-B", "main.py", *args], input=stdin, capture_output=True, text=True, timeout=t, cwd=d)
        except subprocess.TimeoutExpired: return None, "", "timed out"
        return r.returncode, r.stdout, r.stderr
def norm(s): return [l.rstrip() for l in s.strip().splitlines()]
def dedent(v): return textwrap.dedent(v).strip("\n") + ("\n" if "\n" in v else "") if isinstance(v, str) else [dedent(x) for x in v] if isinstance(v, list) else {k: dedent(x) for k, x in v.items()} if isinstance(v, dict) else v
def exchange(judge, prog, seed):
    """Runs both sides over pipes. Judge exits 0 accepted, 1 wrong, 2 protocol error."""
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d); (p / "j.py").write_text(judge); (p / "s.py").write_text(prog)
        s = subprocess.Popen([sys.executable, "-B", "s.py"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, cwd=d)
        j = subprocess.Popen([sys.executable, "-B", "-u", "j.py", str(seed)], stdin=s.stdout, stdout=s.stdin, stderr=subprocess.PIPE, text=True, cwd=d); s.stdin.close(); s.stdout.close()
        try: _, e = j.communicate(timeout=10)
        except subprocess.TimeoutExpired: j.kill(); j.wait(); e = "idle"
        s.kill(); s.wait(); return j.returncode, (e or "").strip()
def choices(i, name, c, least=2):
    if len(c) < least: err(i, f"{name} needs {least} choices")
    for x in c:
        if set(x) != {"text", "right", "why"} or not isinstance(x["right"], bool): err(i, f"{name}: a choice needs text, right, why")
    if not any(x.get("right") for x in c) or all(x.get("right") for x in c): err(i, f"{name} needs both right and wrong choices")
def check(kind, x, ids):
    i = x.get("id") or x.get("term") or "?"
    for k, t in F[kind].items():
        if k not in x: err(i, f"missing {k}"); return
        if t is float and isinstance(x[k], int): x[k] = float(x[k])
        if not isinstance(x[k], t): err(i, f"{k} has the wrong type"); return
    if set(x) - set(F[kind]): err(i, f"unknown fields {set(x) - set(F[kind])}")
    for k in F[kind]:
        if isinstance(x[k], str) and not x[k].strip() and k not in ("code", "example", "exercise", "counterexample", "gap", "unseen", "check", "broken", "repaired", "candidate", "reference", "valid", "solve", "build"): err(i, f"{k} is empty")
    if kind == "misconceptions":
        c, o, e = py(x["code"]); (c is None or norm(o) != norm(x["shows"])) and err(i, f"code prints {o!r} {e[-160:]!r}, not {x['shows']!r}")
    if kind == "placement":
        if x["kind"] not in ("read", "write", "debug", "reason"): err(i, "kind")
        if not 0 <= x["answer"] < len(x["options"]) or len(set(x["options"])) != len(x["options"]): err(i, "options or answer")
        if x["kind"] == "read" and x["code"]:
            c, o, e = py(x["code"]); norm(o) != norm(x["options"][x["answer"]]) and err(i, f"code prints {o!r}, the key says {x['options'][x['answer']]!r}")
    if kind == "incidents":
        for n in ("impact", "cause", "verify", "prevention"): choices(i, n, x[n])
        if len(x["clues"]) < 8 or not any(c["noise"] for c in x["clues"]): err(i, "needs 8 clues, some of them noise")
        for c in x["clues"]: set(c) != {"id", "at", "kind", "text", "noise"} and err(i, f"clue {c.get('id')}")
        for m in x["moves"]: (set(m) != {"id", "title", "stage", "reversible", "good", "result"} or m["stage"] not in ("investigate", "mitigate")) and err(i, f"move {m.get('id')}")
        if not any(m["stage"] == "mitigate" and m["good"] and m["reversible"] for m in x["moves"]) or not any(m["stage"] == "mitigate" and not m["good"] for m in x["moves"]): err(i, "needs a good reversible mitigation and a tempting bad one")
        for s in x["series"]: (set(s) != {"name", "unit", "values"} or len(s["values"]) < 12) and err(i, "series need name, unit and 12 or more values"); s["values"] = [float(v) for v in s["values"]]
        c, o, e = py(x["test"]); (c != 0 or "caught" not in o) and err(i, f"test must run and print 'caught ...' for the original fault: {o!r} {e[-200:]!r}")
    if kind == "briefs": choices(i, "broke", x["broke"]); len(x["ask"]) < 3 and err(i, "ask at least 3 questions"); len(x["review"]) < 4 and err(i, "review needs 4 points")
    if kind == "interviews":
        n = {k["id"]: k for k in x["nodes"]}; seen, todo = set(), [x["start"]]
        while todo:
            k = todo.pop()
            if k == "end" or k in seen: continue
            if k not in n: err(i, f"missing node {k}"); continue
            seen.add(k); todo += [o["next"] for o in n[k]["options"]]
            for o in n[k]["options"]: set(o) != {"text", "next", "note"} and err(i, f"option in {k}")
        if set(n) - seen: err(i, f"unreachable {set(n) - seen}")
        if len(n) < 5 or not any(o["next"] == "end" for k in n.values() for o in k["options"]): err(i, "needs 5 or more nodes and an end")
    if kind == "patches":
        for w in ("before", "after"):
            c, o, e = py(x["check"], extra={"module.py": x[w]}); fine = c == 0 and "FAIL" not in o and "PASS" in o
            if w == "after" and fine != x["good"]: err(i, f"check says good={fine} for the patch: {o[-300:]!r} {e[-200:]!r}")
            if w == "before" and not o.strip(): err(i, f"check prints nothing for the old code {e[-200:]!r}")
    if kind == "bridges":
        if x["check"]:
            for w, want in (("broken", False), ("repaired", True)):
                c, o, e = py(x["check"], extra={"module.py": x[w]}); fine = c == 0 and "FAIL" not in o and "PASS" in o
                if fine != want: err(i, f"{w}: check passes={fine} {o[-300:]!r} {e[-200:]!r}")
        for k in ("exercise", "lab"): x[k] and ids and x[k] not in ids and err(i, f"{k} {x[k]} does not exist")
    if kind == "interactive":
        for s in range(1, 9):
            c, e = exchange(x["interactor"], x["solution"], s); c != 0 and err(i, f"solution, seed {s}: {c} {e}")
        r = [exchange(x["interactor"], x["wrong"], s)[0] for s in range(1, 9)]
        if all(k == 0 for k in r): err(i, "the wrong program is always accepted")
    if kind == "claims" and x["candidate"]:
        if x["holds"] == bool(x["counterexample"].strip()): err(i, "a false claim needs a counterexample; a true one must not have one")
        if not x["holds"]:
            v = py(x["valid"], x["counterexample"]); v[0] != 0 and err(i, f"counterexample is not legal input: {v}")
            a, b = py(x["candidate"], x["counterexample"]), py(x["reference"], x["counterexample"])
            if b[0] != 0: err(i, f"reference fails {b[2][-200:]}")
            if norm(a[1]) == norm(b[1]): err(i, "the counterexample does not separate the two programs")
        len(x["parts"]) < 3 and err(i, "parts needs 3 or more review points")
def main():
    only = next((set(a.split("=")[-1].split(",")) for a in sys.argv[1:] if a.startswith("--only=")), None)
    if "--only" in sys.argv: only = set(sys.argv[sys.argv.index("--only") + 1].split(","))
    lib = {k: [] for k in F}
    for f in sorted((HERE / "extras").glob("*.py")):
        for k, v in runpy.run_path(str(f)).items():
            if k in F and isinstance(v, list): lib[k] += [dedent(x) for x in v]
    ids = set()
    if (OUT / "index.json").exists(): ix = json.loads((OUT / "index.json").read_text()); ids = {x["id"] for k in ("lessons", "exercises", "labs", "projects") for x in ix[k]}
    jobs = [(k, x) for k in F if not only or k in only for x in lib[k]]
    for k in F:
        s = [x.get("id") or x.get("term") for x in lib[k]]; [err(k, f"duplicate {d}") for d in {a for a in s if s.count(a) > 1}]
    with ThreadPoolExecutor(6) as p: list(p.map(lambda j: check(*j, ids), jobs))
    for e in errors: print("ERROR", e)
    print({k: len(v) for k, v in lib.items()}, f"{len(errors)} errors")
    if not errors and "--check" not in sys.argv: OUT.mkdir(parents=True, exist_ok=True); (OUT / "extras.json").write_text(json.dumps(lib, ensure_ascii=False)); print("wrote extras.json")
    sys.exit(1 if errors else 0)
if __name__ == "__main__": main()
