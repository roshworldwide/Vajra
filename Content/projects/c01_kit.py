"""Shared by the four capstones: the check harness and two small helpers. Registers nothing."""

# Every check script starts with KIT. It prints one PASS or FAIL line per named case and never a traceback.
KIT = r'''
import importlib, os, re, signal, sys
sys.path.insert(0, os.getcwd())

class Stuck(BaseException):
    pass

class Wrong(Exception):
    """An expectation that was not met. The text goes to the learner as it is."""

def _busy(*_):
    raise Stuck("used 6 seconds of computing time, so some loop probably never ends")

def _blocked(*_):
    limits["wait"] = 2                  # one blocked case is patient, the next ones are not
    raise Stuck("no result after a long wait, so some line probably waits for ever")

signal.signal(signal.SIGPROF, _busy)
signal.signal(signal.SIGALRM, _blocked)
limits = {"wait": 9}
failed = []

def say(verdict, text):
    print(verdict, " ".join(str(text).split())[:420], flush=True)

def use(name):
    try:
        return importlib.import_module(name)
    except BaseException as e:
        say("FAIL", f"import {name}: {type(e).__name__}: {e}")
        sys.exit(1)

def case(name):
    def run(fn):
        signal.setitimer(signal.ITIMER_PROF, 6)
        signal.alarm(limits["wait"])
        try:
            why = fn()
        except Wrong as e:
            why = str(e)
        except BaseException as e:
            why = f"your code stopped with {type(e).__name__}: {e}"
        finally:
            signal.setitimer(signal.ITIMER_PROF, 0)
            signal.alarm(0)
        if why is None:
            say("PASS", name)
        else:
            failed.append(name)
            say("FAIL", f"{name}: {why}")
        return fn
    return run

def done():
    sys.exit(1 if failed else 0)

def same(given, expected, got):
    if got != expected:
        raise Wrong(f"given {given}, expected {expected!r}, received {got!r}")

def refuses(given, kind, fn):
    """Call fn. It must raise `kind`. Return the error."""
    try:
        got = fn()
    except kind as e:
        return e
    except Exception as e:
        raise Wrong(f"given {given}, expected {kind.__name__}, received {type(e).__name__}: {e}")
    raise Wrong(f"given {given}, expected {kind.__name__}, received the result {got!r}")

def read(path):
    if not os.path.isfile(path):
        raise Wrong(f"expected a file {path}, received nothing with that name")
    with open(path, encoding="utf-8") as f:
        return f.read()

def tidy(text):
    text = re.sub(r"[*`\"]", "", text).replace("\u2013", "-").replace("\u2019", "'")
    return " ".join(text.lower().split()).strip(" .")

def facts(path):
    """Read the lines of the form `Name: value`. A name that occurs twice keeps both values."""
    found = {}
    for line in read(path).splitlines():
        m = re.match(r"\s*(?:[-*]\s+)?([^:|]{2,90}?)\s*:\s*(\S.*)$", line)
        if m:
            found.setdefault(tidy(m[1]), []).append(tidy(m[2]))
    return found

def fact(path, name):
    values = facts(path).get(tidy(name))
    if not values:
        raise Wrong(f"{path} has no line that starts with '{name}:' and goes on with a value")
    return values[0]

def items(value):
    """'a, b and c' -> {'a', 'b', 'c'}; 'none' -> an empty set."""
    parts = {tidy(x) for x in re.split(r",|;|\band\b", value)}
    return parts - {"", "none", "nobody", "nothing"}
'''


def swap(files, path, *changes):
    """A full copy of `files` in which some exact pieces of one file are replaced. Used for the wrong versions."""
    text = files[path]
    for old, new in changes:
        if text.count(old) != 1:
            raise ValueError(f"{path}: {old[:60]!r} occurs {text.count(old)} times, expected once")
        text = text.replace(old, new)
    return {**files, path: text}
