"""Authoring API for the Code Mastery content pack.

Content files under bands/, strands/ and projects/ call the functions below.
Nothing here runs learner code. build.py collects REGISTRY, executes every
reference solution against an independent oracle, and emits the JSON pack.
"""
import inspect
import textwrap

REGISTRY = {"lessons": [], "exercises": [], "labs": [], "projects": []}

SLOTS = ("guided", "debug", "contrast", "checkpoint", "transfer", "reserve")
LAB_SLOTS = ("reading", "implement", "repair", "testdesign", "unassisted", "transfer")
DIMS = ("requirements", "correctness", "testing", "design", "reliability", "performance", "communication")


def _d(s):
    """Dedent and trim one block of text or code."""
    if s is None:
        return None
    return textwrap.dedent(s).strip("\n").rstrip() + ("\n" if "\n" in s else "")


def _md(s):
    return textwrap.dedent(s).strip() if s else ""


def lesson(id, title, skill, minutes, objective, retrieve, first, build, reason, code,
           lines, predict, blanks, mistake, checks, exit, card, prereqs=(), stdin="",
           cpp=None, rust=None, transfer=None, glossary=None, lang="python", files=None):
    REGISTRY["lessons"].append(dict(
        id=id, title=title, skill=skill, minutes=minutes, objective=_md(objective),
        retrieve=dict(q=_md(retrieve[0]), a=_md(retrieve[1])),
        first=_md(first), build=_md(build), reason=_md(reason),
        code=_d(code), stdin=stdin, lang=lang,
        lines=[dict(line=int(k), why=_md(v)) for k, v in sorted(lines.items())],
        predict=dict(q=_md(predict[0]), a=_md(predict[1])),
        blanks=[dict(line=int(l), hide=h, hint=_md(t)) for l, h, t in blanks],
        mistake=dict(code=_d(mistake[0]), symptom=_md(mistake[1]), repair=_md(mistake[2])),
        checks=[dict(q=_md(q), options=list(o), answer=int(a), why=_md(w)) for q, o, a, w in checks],
        exit=exit, transfer=transfer, card=dict(front=_md(card[0]), back=_md(card[1])),
        prereqs=list(prereqs), cpp=_d(cpp), rust=_d(rust),
        glossary=dict(glossary or {}), files=dict(files or {}),
        src=inspect.stack()[1].filename))


def exercise(id, slot, title, family, skill, statement, input, output, constraints, samples,
             solution, oracle, wrong, hints, proof, complexity, failure, transfer_q,
             tests=(), gen=None, n=10, level=0, minutes=15, checker=None, starter=None,
             flawed=None, valid=None, cpp=None, rust=None, tags=(), prereqs=(), float_tol=None):
    REGISTRY["exercises"].append(dict(
        id=id, slot=slot, title=title, family=family, skill=skill,
        statement=_md(statement), input=_md(input), output=_md(output), constraints=_md(constraints),
        samples=[_d(s) if "\n" in s else s for s in samples],
        solution=_d(solution), oracle=_d(oracle),
        wrong=[dict(label=a, code=_d(b)) for a, b in wrong],
        hints=[_md(h) for h in hints], proof=_md(proof), complexity=_md(complexity),
        failure=_md(failure), transfer_q=_md(transfer_q),
        tests=[_d(t) if "\n" in t else t for t in tests], gen=gen,
        gen_src=_d(inspect.getsource(gen)) if gen else None, n=n,
        level=level, minutes=minutes, checker=_d(checker), starter=_d(starter),
        flawed=_d(flawed), valid=_d(valid), cpp=_d(cpp), rust=_d(rust), tags=list(tags),
        prereqs=list(prereqs), float_tol=float_tol, src=inspect.stack()[1].filename))


def lab(id, slot, title, family, skill, minutes, ticket, files, editable, visible, heldout,
        solution, wrong, hints, notes, dims, objective, questions=(), history=(),
        change_request="", recovery="", tools=("python3 standard library",), seed=1,
        timeout=20, prereqs=(), failure_injection=""):
    clean = lambda m: {k: _d(v) for k, v in m.items()}
    REGISTRY["labs"].append(dict(
        id=id, slot=slot, title=title, family=family, skill=skill, minutes=minutes,
        ticket=_md(ticket), files=clean(files), editable=list(editable),
        visible=_d(visible), heldout=_d(heldout), solution=clean(solution),
        wrong=[dict(label=a, files=clean(b)) for a, b in wrong],
        hints=[_md(h) for h in hints], notes=_md(notes), dims=list(dims), objective=_md(objective),
        questions=[dict(id=q[0], q=_md(q[1]), answer=str(q[2]), why=_md(q[3]),
                        options=list(q[4]) if len(q) > 4 else []) for q in questions],
        history=[dict(message=m, files=clean(f)) for m, f in history],
        change_request=_md(change_request), recovery=_md(recovery), tools=list(tools), seed=seed,
        timeout=timeout, prereqs=list(prereqs), failure_injection=_md(failure_injection),
        src=inspect.stack()[1].filename))


def project(id, kind, title, minutes, story, constraints, files, milestones, solution,
            design_choices, debugging, refactor, extensions, rubric, prereqs=(),
            wrong=(), maintenance=None, timeout=30):
    clean = lambda m: {k: _d(v) for k, v in m.items()}
    REGISTRY["projects"].append(dict(
        id=id, kind=kind, title=title, minutes=minutes, story=_md(story), constraints=_md(constraints),
        files=clean(files),
        milestones=[dict(title=m["title"], kind=m.get("kind", "build"), brief=_md(m["brief"]),
                         check=_d(m["check"])) for m in milestones],
        solution=clean(solution), design_choices=_md(design_choices), debugging=_md(debugging),
        refactor=_md(refactor), extensions=[_md(e) for e in extensions],
        rubric={k: _md(v) for k, v in rubric.items()}, prereqs=list(prereqs),
        wrong=[dict(label=a, files=clean(b)) for a, b in wrong],
        maintenance=dict(brief=_md(maintenance["brief"]), check=_d(maintenance["check"]),
                         solution=clean(maintenance.get("solution", {}))) if maintenance else None,
        timeout=timeout, src=inspect.stack()[1].filename))
