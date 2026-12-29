#!/usr/bin/env python3
"""Validate and build the Code Mastery content pack.

  python3 build.py --only b04          validate one file group while authoring
  python3 build.py                     validate everything and write Resources/content
  python3 build.py --native            also compile and run every C++/Rust reference

Every coding task is executed: reference vs. independent oracle on the same
deterministic inputs, and each listed wrong solution must fail at least one test.
Exits nonzero on any error. Warnings never hide errors.
"""
import argparse, collections, contextlib, hashlib, io, json, multiprocessing as mp
import os, random, re, runpy, shutil, signal, subprocess, sys, tempfile, time, threading

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.setrecursionlimit(20000)
import authoring as A  # noqa: E402

OUT = os.path.join(HERE, "..", "Resources", "content")
BAND_QUOTA = {"guided": 8, "dbg": 4, "checkpoint": 6, "transfer": 3, "reserve": 3}
PLACEHOLDER = re.compile(r"\b(TODO|TBD|FIXME|lorem ipsum|placeholder|coming soon)\b", re.I)
SPOILER = ("two pointer", "sliding window", "binary search", "prefix sum", "dynamic programming", "greedy", "bfs",
           "dfs", "dijkstra", "segment tree", "fenwick", "union-find", "dsu", "knapsack", "bitmask", "trie",
           "monotonic stack", "topological", "convolution", "min-cost", "max flow", "matching", "centroid",
           "heavy-light", "slope trick", "convex hull", "suffix", "hashing", "meet in the middle", "lca")


class Timeout(Exception):
    pass


def _alarm(*_):
    raise Timeout()


def run_py(code, stdin, limit=6.0):
    """Run a stdin/stdout Python program in-process. Returns (status, stdout)."""
    out = io.StringIO()
    old = sys.stdin, sys.stdout
    signal.signal(signal.SIGALRM, _alarm)
    signal.setitimer(signal.ITIMER_REAL, limit)
    raw = io.BytesIO(stdin.encode())
    try:
        sys.stdin = io.TextIOWrapper(raw, encoding="utf-8")
        wrapped = io.TextIOWrapper(io.BytesIO(), encoding="utf-8", write_through=True)
        sys.stdout = wrapped
        try:
            exec(compile(code, "<solution>", "exec"), {"__name__": "__main__"})
            status = "ok"
        except SystemExit as e:
            status = "ok" if not e.code else "exit"
        except Timeout:
            status = "timeout"
        except RecursionError:
            status = "error: RecursionError"
        except BaseException as e:  # noqa: BLE001 - verdict, not control flow
            status = f"error: {type(e).__name__}: {e}"
        text = wrapped.buffer.getvalue().decode("utf-8", "replace")
        return status, text
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        sys.stdin, sys.stdout = old


def norm(s):
    return "\n".join(l.rstrip() for l in s.rstrip().split("\n"))


def same(a, b, tol):
    if tol is None:
        return norm(a) == norm(b)
    ta, tb = a.split(), b.split()
    if len(ta) != len(tb):
        return False
    for x, y in zip(ta, tb):
        try:
            fx, fy = float(x), float(y)
            if abs(fx - fy) > tol * max(1.0, abs(fy)):
                return False
        except ValueError:
            if x != y:
                return False
    return True


def run_checker(code, inp, out, exp):
    ns = {}
    exec(compile(code, "<checker>", "exec"), ns)
    return bool(ns["check"](inp, out, exp))


def words(s):
    return len(re.findall(r"\w+", s))


def check_exercise(e):
    errs, warns = [], []
    err = errs.append
    for k in ("title", "statement", "input", "output", "constraints", "proof", "complexity", "failure", "transfer_q", "family", "skill"):
        if not e[k]:
            err(f"missing {k}")
    if words(e["statement"]) < 20:
        err("statement under 20 words")
    if words(e["proof"]) < 20:
        err("proof under 20 words")
    if len(e["hints"]) < 6:
        err(f"needs 6 hints, has {len(e['hints'])}")
    if len(e["samples"]) < 1:
        err("needs a sample")
    if len(e["wrong"]) < 1:
        err("needs a wrong solution")
    blob = " ".join([e["statement"], e["title"], e["proof"], *e["hints"], e["failure"]])
    if PLACEHOLDER.search(blob):
        err("placeholder text")
    if e["slot"] in ("checkpoint", "transfer", "reserve"):
        low = (e["title"] + " " + e["statement"]).lower()
        for s in SPOILER:
            if re.search(r"\b" + re.escape(s) + r"\b", low):
                err(f"spoiler '{s}' in a sealed statement")
    if e["slot"] == "debug" and not e["starter"]:
        err("debug task needs starter")
    if e["slot"] == "contrast" and not (e["flawed"] and e["valid"]):
        err("contrast task needs flawed and valid")

    inputs = list(e["samples"]) + list(e["tests"])
    if e["gen"]:
        for i in range(e["n"]):
            inputs.append(e["gen"](random.Random(1000 * (i + 1) + 7), i))
    seen, uniq = set(), []
    for t in inputs:
        if t not in seen:
            seen.add(t); uniq.append(t)
    inputs = uniq
    if len(inputs) < 6:
        err(f"needs at least 6 distinct tests, has {len(inputs)}")
    size = sum(len(t) for t in inputs)
    if size > 160_000:
        err(f"tests too large: {size} bytes")
    cases, answers, slow = [], [], 0.0
    for i, t in enumerate(inputs):
        t0 = time.time()
        st, out = run_py(e["solution"], t)
        slow = max(slow, time.time() - t0)
        if st != "ok":
            err(f"reference {st} on test {i}: {t[:80]!r}"); break
        so, oo = run_py(e["oracle"], t, 10)
        if so == "timeout":
            warns.append(f"oracle timeout on test {i}; reference unverified there")
        elif so != "ok":
            err(f"oracle {so} on test {i}: {t[:80]!r}"); break
        else:
            good = (run_checker(e["checker"], t, out, oo) and run_checker(e["checker"], t, oo, out)) if e["checker"] else same(out, oo, e["float_tol"])
            if not good:
                err(f"reference and oracle disagree on test {i}: in={t[:120]!r} ref={out[:60]!r} oracle={oo[:60]!r}"); break
        if len(out) > 60_000:
            err(f"output too large on test {i}"); break
        cases.append(dict(i=t, o=out)); answers.append(out)
    if len({norm(a) for a in answers}) < 2 and not errs:
        err("all tests have the same answer")
    if norm(e["solution"]) == norm(e["oracle"]):
        err("oracle is a copy of the solution")
    if e["valid"] and not errs:
        for i, t in enumerate(inputs):
            st, out = run_py(e["valid"], t)
            if st != "ok" or out.strip() != "valid":
                err(f"validator rejects test {i}: {st} {out.strip()[:60]!r}"); break

    def fails(code):
        for c in cases:
            st, out = run_py(code, c["i"], 3)
            if st != "ok":
                return True
            ok = run_checker(e["checker"], c["i"], out, c["o"]) if e["checker"] else same(out, c["o"], e["float_tol"])
            if not ok:
                return True
        return False

    if not errs:
        for w in e["wrong"]:
            if not fails(w["code"]):
                err(f"wrong solution passes every test: {w['label']}")
        for k in ("starter", "flawed"):
            if e[k] and e["slot"] in ("debug", "contrast") and not fails(e[k]):
                err(f"{k} program passes every test, so there is nothing to find")
    return dict(errs=errs, warns=warns, cases=cases, slow=round(slow, 3),
                oracle_checked=not any("unverified" in w for w in warns))


def check_lesson(l):
    errs, warns = [], []
    err = errs.append
    for k, m in (("first", 60), ("build", 90), ("reason", 90), ("objective", 8)):
        if words(l[k]) < m:
            err(f"{k} has {words(l[k])} words, minimum {m}")
    if PLACEHOLDER.search(" ".join([l["first"], l["build"], l["reason"], l["objective"]])):
        err("placeholder text")
    n = l["code"].rstrip("\n").count("\n") + 1
    code_lines = l["code"].rstrip("\n").split("\n")
    if len(l["lines"]) < min(3, n):
        err("explain at least 3 lines")
    for x in l["lines"]:
        if not 1 <= x["line"] <= n:
            err(f"why-line {x['line']} is outside 1..{n}")
        elif not code_lines[x["line"] - 1].strip():
            err(f"why-line {x['line']} is blank")
    for b in l["blanks"]:
        if not 1 <= b["line"] <= n or b["hide"] not in code_lines[b["line"] - 1]:
            err(f"blank '{b['hide']}' not found on line {b['line']}")
    if not l["blanks"]:
        err("needs at least one blank")
    if len(l["checks"]) < 2:
        err("needs at least 2 checks")
    for c in l["checks"]:
        if not 0 <= c["answer"] < len(c["options"]) or len(c["options"]) < 2:
            err(f"bad check options: {c['q'][:40]}")
        if len(set(c["options"])) != len(c["options"]):
            err(f"duplicate options: {c['q'][:40]}")
    out = ""
    if l["lang"] == "python":
        d = tempfile.mkdtemp(prefix="cmlesson")
        try:
            for p, body in l["files"].items():
                os.makedirs(os.path.dirname(os.path.join(d, p)) or d, exist_ok=True)
                open(os.path.join(d, p), "w").write(body)
            open(os.path.join(d, "main.py"), "w").write(l["code"])
            r = subprocess.run([sys.executable, "main.py"], input=l["stdin"], capture_output=True, text=True, timeout=20, cwd=d)
            out = r.stdout
            if r.returncode:
                err(f"example exits {r.returncode}: {r.stderr[-200:]}")
            elif not out.strip():
                err("example prints nothing")
            m = subprocess.run([sys.executable, "-c", l["mistake"]["code"]], input=l["stdin"], capture_output=True, text=True, timeout=5, cwd=d)
            if m.returncode == 0 and norm(m.stdout) == norm(out):
                err("the mistake produces the same output as the correct example")
        except subprocess.TimeoutExpired as t:
            if "main.py" in str(t.cmd):
                err("example timed out")
        finally:
            shutil.rmtree(d, ignore_errors=True)
    return dict(errs=errs, warns=warns, output=out)


def write_tree(d, *maps):
    for m in maps:
        for p, body in m.items():
            f = os.path.join(d, p)
            if not os.path.realpath(f).startswith(os.path.realpath(d) + os.sep):
                raise ValueError(f"path escapes the lab: {p}")
            os.makedirs(os.path.dirname(f), exist_ok=True)
            open(f, "w").write(body)


def run_check(maps, script, limit):
    d = tempfile.mkdtemp(prefix="cmlab")
    try:
        write_tree(d, *maps)
        open(os.path.join(d, "_check.py"), "w").write(script)
        env = {"PATH": "/usr/bin:/bin:/opt/homebrew/bin:" + os.path.expanduser("~/.cargo/bin"), "HOME": os.path.expanduser("~"),
               "PYTHONDONTWRITEBYTECODE": "1", "LANG": "en_US.UTF-8"}
        try:
            r = subprocess.run([sys.executable, "_check.py"], cwd=d, capture_output=True, text=True, timeout=limit, env=env)
        except subprocess.TimeoutExpired:
            return False, "timed out"
        lines = [x for x in r.stdout.splitlines() if x.startswith(("PASS ", "FAIL "))]
        ok = r.returncode == 0 and lines and not any(x.startswith("FAIL") for x in lines)
        return ok, (r.stdout + r.stderr)[-500:]
    finally:
        shutil.rmtree(d, ignore_errors=True)


def check_lab(l):
    errs, warns = [], []
    err = errs.append
    if words(l["ticket"]) < 40:
        err("ticket under 40 words")
    if len(l["hints"]) < 4:
        err("needs 4 hints")
    if not l["notes"] or words(l["notes"]) < 20:
        err("instructor notes under 20 words")
    if PLACEHOLDER.search(l["ticket"] + l["notes"]):
        err("placeholder text")
    for d in l["dims"]:
        if d not in A.DIMS:
            err(f"unknown dimension {d}")
    if l["slot"] == "reading":
        if len(l["questions"]) < 4:
            err("reading labs need at least 4 questions")
        for q in l["questions"]:
            if q["options"] and q["answer"] not in q["options"]:
                err(f"answer not among options: {q['id']}")
        if l["visible"] is None and l["heldout"] is None:
            return dict(errs=errs, warns=warns)
    for p in l["editable"]:
        if p not in l["files"]:
            err(f"editable file missing: {p}")
    for p in l["solution"]:
        if p not in l["editable"]:
            err(f"solution touches a non-editable file: {p}")
    if errs:
        return dict(errs=errs, warns=warns)
    ok, log = run_check([l["files"], l["solution"]], l["visible"], l["timeout"])
    if not ok:
        err("solution fails visible check: " + log)
    ok, log = run_check([l["files"], l["solution"]], l["heldout"], l["timeout"])
    if not ok:
        err("solution fails held-out check: " + log)
    v, _ = run_check([l["files"]], l["visible"], l["timeout"])
    h, _ = run_check([l["files"]], l["heldout"], l["timeout"])
    if v and h:
        err("the starting state already passes")
    if l["slot"] != "reading" and not l["wrong"]:
        err("needs a plausible wrong patch")
    for w in l["wrong"]:
        h, _ = run_check([l["files"], w["files"]], l["heldout"], l["timeout"])
        if h:
            err(f"wrong patch passes held-out check: {w['label']}")
    return dict(errs=errs, warns=warns)


def check_project(p):
    errs, warns = [], []
    err = errs.append
    if words(p["story"]) < 40:
        err("story under 40 words")
    if len(p["milestones"]) < 4:
        err("needs at least 4 milestones")
    if set(p["rubric"]) != set(A.DIMS):
        err("rubric must cover all 7 dimensions")
    if p["kind"] == "capstone" and not p["maintenance"]:
        err("capstone needs a delayed maintenance ticket")
    if PLACEHOLDER.search(p["story"] + p["design_choices"]):
        err("placeholder text")
    first, _ = run_check([p["files"]], p["milestones"][0]["check"], p["timeout"])
    if first:
        err("the starter already passes milestone 1")
    for i, m in enumerate(p["milestones"]):
        ok, log = run_check([p["files"], p["solution"]], m["check"], p["timeout"])
        if not ok:
            err(f"solution fails milestone {i + 1}: {log}")
    if p["maintenance"]:
        ok, log = run_check([p["files"], p["solution"], p["maintenance"]["solution"]], p["maintenance"]["check"], p["timeout"])
        if not ok:
            err("maintenance solution fails: " + log)
        ok, _ = run_check([p["files"], p["solution"]], p["maintenance"]["check"], p["timeout"])
        if ok:
            err("maintenance ticket already passes before any change")
    for w in p["wrong"]:
        if all(run_check([p["files"], w["files"]], m["check"], p["timeout"])[0] for m in p["milestones"]):
            err(f"wrong version passes every milestone: {w['label']}")
    return dict(errs=errs, warns=warns)


def native(e):
    """Compile and run the C++/Rust references on the validated cases."""
    res = {}
    for lang in ("cpp", "rust"):
        if not e.get(lang):
            continue
        d = tempfile.mkdtemp(prefix="cmnative")
        try:
            src = os.path.join(d, "main.cpp" if lang == "cpp" else "main.rs")
            open(src, "w").write(e[lang]); exe = os.path.join(d, "a.out")
            cmd = ["/usr/bin/clang++", "-std=c++20", "-O1", "-Wall", src, "-o", exe] if lang == "cpp" else \
                  [os.path.expanduser("~/.cargo/bin/rustc"), "--edition=2021", "-O", src, "-o", exe]
            c = subprocess.run(cmd, capture_output=True, text=True, cwd=d)
            if c.returncode:
                res[lang] = "compile: " + c.stderr[:300]; continue
            res[lang] = "ok"
            for i, t in enumerate(e["cases"]):
                r = subprocess.run([exe], input=t["i"], capture_output=True, text=True, timeout=10)
                good = run_checker(e["checker"], t["i"], r.stdout, t["o"]) if e["checker"] else same(r.stdout, t["o"], e["float_tol"])
                if r.returncode or not good:
                    res[lang] = f"case {i} differs: {r.stdout[:60]!r}"; break
        finally:
            shutil.rmtree(d, ignore_errors=True)
    return res


def load(path):
    A.REGISTRY = {k: [] for k in A.REGISTRY}
    # Content files import the names directly, so rebind the registry they close over.
    for k in list(A.REGISTRY):
        A.REGISTRY[k] = []
    runpy.run_path(path)
    return A.REGISTRY


def work(args):
    path, want_native = args
    t0 = time.time()
    rep = dict(file=os.path.relpath(path, HERE), problems=[], warnings=[], items={"lessons": [], "exercises": [], "labs": [], "projects": []})
    try:
        reg = load(path)
    except BaseException as e:  # noqa: BLE001
        rep["problems"].append(f"{rep['file']}: failed to load: {type(e).__name__}: {e}")
        return rep
    for kind, fn in (("lessons", check_lesson), ("exercises", check_exercise), ("labs", check_lab), ("projects", check_project)):
        for item in reg[kind]:
            try:
                r = fn(item)
            except BaseException as e:  # noqa: BLE001
                r = dict(errs=[f"validator crashed: {type(e).__name__}: {e}"], warns=[])
            item.pop("src", None)
            if kind == "exercises":
                item["cases"] = r.get("cases", []); item["oracle_checked"] = r.get("oracle_checked", False)
                item["ref_seconds"] = r.get("slow", 0)
                if want_native and not r["errs"]:
                    nat = native(item); item["native"] = nat
                    r["errs"] += [f"{k} reference: {v}" for k, v in nat.items() if v != "ok"]
                item.pop("gen", None); item.pop("n", None); item.pop("tests", None)
                item["samples"] = len(item["samples"])
            if kind == "lessons":
                item["expected"] = r.get("output", "")
            rep["problems"] += [f"{item['id']}: {x}" for x in r["errs"]]
            rep["warnings"] += [f"{item['id']}: {x}" for x in r["warns"]]
            item["verified"] = not r["errs"]
            rep["items"][kind].append(item)
    rep["seconds"] = round(time.time() - t0, 1)
    return rep


def shingles(s):
    w = re.findall(r"[a-z0-9]+", s.lower())
    return {tuple(w[i:i + 4]) for i in range(max(0, len(w) - 3))}


def cross_checks(items, partial):
    problems, warnings = [], []
    ids = collections.Counter(x["id"] for k in items for x in items[k])
    problems += [f"duplicate id {i}" for i, c in ids.items() if c > 1]
    all_ids = set(ids)
    fams = collections.defaultdict(list)
    for x in items["exercises"] + items["labs"]:
        fams[x["family"]].append(x["id"])
    for f, m in fams.items():
        if len(m) > 3:
            warnings.append(f"family {f} is used {len(m)} times: {m}")
    pool = [(x["id"], shingles(x.get("statement") or x["ticket"])) for x in items["exercises"] + items["labs"]]
    for i in range(len(pool)):
        for j in range(i):
            a, b = pool[i][1], pool[j][1]
            if a and b and len(a & b) / len(a | b) > 0.45:
                problems.append(f"near-duplicate statements: {pool[i][0]} and {pool[j][0]}")
    sols = collections.defaultdict(list)
    for x in items["exercises"]:
        sols[hashlib.sha256(re.sub(r"\s+", "", x["solution"]).encode()).hexdigest()].append(x["id"])
    problems += [f"identical reference solutions: {v}" for v in sols.values() if len(v) > 1]
    for l in items["lessons"]:
        for ref in [l["exit"], l.get("transfer")]:
            if ref and ref not in all_ids and not partial:
                problems.append(f"{l['id']}: link to missing {ref}")
        for p in l["prereqs"]:
            if p not in all_ids and not partial:
                problems.append(f"{l['id']}: missing prerequisite {p}")
    graph = {l["id"]: l["prereqs"] for l in items["lessons"]}
    state = {}

    def visit(n, path):
        if state.get(n) == 2 or n not in graph:
            return
        if state.get(n) == 1:
            problems.append("prerequisite cycle: " + " > ".join(path + [n])); return
        state[n] = 1
        for m in graph[n]:
            visit(m, path + [n])
        state[n] = 2
    for n in graph:
        visit(n, [])
    taught = {l["skill"] for l in items["lessons"]}
    for x in items["exercises"] + items["labs"]:
        if x["skill"] not in taught:
            (warnings if partial else problems).append(f"{x['id']}: skill {x['skill']} is not taught by any loaded lesson")
    bands = sorted({x["id"][:3] for x in items["exercises"]})
    for b in bands:
        ex = [x for x in items["exercises"] if x["id"].startswith(b)]
        c = collections.Counter("dbg" if x["slot"] in ("debug", "contrast") else x["slot"] for x in ex)
        for k, q in BAND_QUOTA.items():
            if c[k] < q:
                problems.append(f"{b}: {k} has {c[k]} of {q}")
        nl = sum(l["id"].startswith(b) for l in items["lessons"])
        if nl < 8:
            problems.append(f"{b}: {nl} of 8 lessons")
        chk = {x["family"] for x in ex if x["slot"] == "checkpoint"}
        prac = {x["family"] for x in ex if x["slot"] in ("guided", "debug", "contrast")}
        if ex and len(chk) < 3:
            problems.append(f"{b}: checkpoint uses fewer than 3 families")
        if ex and not (chk - prac):
            problems.append(f"{b}: no checkpoint family is entirely unseen")
        tf = {x["family"] for x in ex if x["slot"] == "transfer"}
        if tf & prac:
            problems.append(f"{b}: transfer family already practised: {tf & prac}")
    for s in sorted({x["id"][:3] for x in items["labs"]}):
        c = collections.Counter(x["slot"] for x in items["labs"] if x["id"].startswith(s))
        for k in A.LAB_SLOTS:
            if c[k] != 1:
                problems.append(f"{s}: slot {k} has {c[k]} labs, expected 1")
        nl = sum(l["id"].startswith(s) for l in items["lessons"])
        if nl < 4:
            problems.append(f"{s}: {nl} of 4 lessons")
    return problems, warnings


SEALED_EX = ("solution", "oracle", "wrong", "proof", "failure", "complexity", "transfer_q", "hints", "cpp", "rust",
             "checker", "gen_src", "valid", "tags", "cases")
SEALED_LAB = ("heldout", "solution", "wrong", "notes", "hints", "change_request")


def emit(items, report):
    out = os.path.abspath(OUT)
    tmp = out + ".new"
    shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp + "/sealed")
    index = dict(version=report["version"], lessons=[], exercises=[], labs=[], projects=[])

    def dump(p, o):
        with open(os.path.join(tmp, p), "w") as f:
            json.dump(o, f, ensure_ascii=False, separators=(",", ":"))
    groups = sorted({x["id"][:3] for k in ("lessons", "exercises", "labs") for x in items[k]})
    for g in groups:
        ls = [x for x in items["lessons"] if x["id"].startswith(g)]
        ex = [x for x in items["exercises"] if x["id"].startswith(g)]
        lb = [x for x in items["labs"] if x["id"].startswith(g)]
        seal = {}
        for x in ex:
            nsample = x["samples"]
            seal[x["id"]] = {k: x.pop(k) for k in SEALED_EX if k in x}
            x["cases"] = seal[x["id"]]["cases"][:nsample]
            index["exercises"].append({k: x[k] for k in ("id", "slot", "title", "family", "skill", "level", "minutes", "verified", "oracle_checked", "prereqs")}
                                      | {"langs": ["python"] + [k for k in ("cpp", "rust") if seal[x["id"]].get(k)]})
        for x in lb:
            seal[x["id"]] = {k: x.pop(k) for k in SEALED_LAB if k in x}
            seal[x["id"]]["answers"] = [dict(id=q["id"], answer=q.pop("answer"), why=q.pop("why")) for q in x["questions"]]
            index["labs"].append({k: x[k] for k in ("id", "slot", "title", "family", "skill", "minutes", "verified", "dims", "prereqs")})
        for x in ls:
            index["lessons"].append({k: x[k] for k in ("id", "title", "skill", "minutes", "objective", "prereqs", "exit", "transfer", "verified")})
        dump(f"{g}.json", dict(lessons=ls, exercises=ex, labs=lb))
        dump(f"sealed/{g}.json", seal)
    pseal = {}
    for p in items["projects"]:
        pseal[p["id"]] = {k: p.pop(k) for k in ("solution", "wrong")}
        if p["maintenance"]:
            pseal[p["id"]]["maintenance_solution"] = p["maintenance"].pop("solution")
        index["projects"].append({k: p[k] for k in ("id", "kind", "title", "minutes", "verified", "prereqs")})
    dump("projects.json", items["projects"]); dump("sealed/projects.json", pseal)
    dump("index.json", index); dump("inventory.json", report)
    old = out + ".old"
    shutil.rmtree(old, ignore_errors=True)
    if os.path.isdir(out):
        os.rename(out, old)
    os.rename(tmp, out); shutil.rmtree(old, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="comma-separated file prefixes, e.g. b04,e02,p01")
    ap.add_argument("--native", action="store_true")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--allow-partial", action="store_true", help="emit even when quotas are not met yet")
    a = ap.parse_args()
    files = []
    for sub in ("bands", "strands", "projects"):
        d = os.path.join(HERE, sub)
        files += [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.endswith(".py")]
    if a.only:
        pre = tuple(x.strip().lower() for x in a.only.split(","))
        files = [f for f in files if os.path.basename(f).lower().startswith(pre)]
    with mp.get_context("spawn").Pool(min(a.jobs, max(1, len(files)))) as pool:
        reps = pool.map(work, [(f, a.native) for f in files], chunksize=1)
    items = {k: [x for r in reps for x in r["items"][k]] for k in ("lessons", "exercises", "labs", "projects")}
    problems = [p for r in reps for p in r["problems"]]
    warnings = [w for r in reps for w in r["warnings"]]
    cp, cw = cross_checks(items, bool(a.only))
    problems += cp; warnings += cw
    counts = {k: len(v) for k, v in items.items()}
    for w in warnings[:40]:
        print("warn ", w)
    for p in problems[:120]:
        print("ERROR", p)
    ver = sum(x["verified"] for k in items for x in items[k])
    print(f"{counts}  verified={ver}  errors={len(problems)}  warnings={len(warnings)}")
    if not a.only and (not problems or a.allow_partial):
        slots = collections.Counter((x["id"][:3], x["slot"]) for x in items["exercises"] + items["labs"])
        digest = hashlib.sha256(json.dumps(items, sort_keys=True, default=str).encode()).hexdigest()[:12]
        report = dict(version="3.0+" + digest, counts=counts, verified=ver, problems=problems, warnings=warnings,
                      slots={f"{a_}/{b}": n for (a_, b), n in sorted(slots.items())},
                      families=len({x["family"] for x in items["exercises"] + items["labs"]}),
                      trilingual=sorted(x["id"] for x in items["exercises"] if x.get("cpp") and x.get("rust")),
                      review="reference and separately written oracle compared by build.py; no human review recorded")
        emit(items, report)
        print("wrote", os.path.relpath(os.path.abspath(OUT)))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
