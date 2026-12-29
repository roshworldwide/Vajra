"""The small test harness that every E05-E08 check script starts with. Contains no content items."""

# Every check script starts with this harness. It reports import errors, crashes and endless loops as FAIL lines.
HARNESS = r'''
import importlib, signal, sys

class Stuck(BaseException):
    pass

def _busy(*_):
    raise Stuck("used 4 seconds of computing time, so some loop probably never ends")

def _blocked(*_):
    limits["wait"] = 2                  # one blocked check is patient, the next ones are not
    raise Stuck("no result after a long wait, so some line probably waits for ever")

# Computing time does not depend on what else the computer is doing. The long wait catches blocked code.
signal.signal(signal.SIGPROF, _busy)
signal.signal(signal.SIGALRM, _blocked)
limits = {"wait": 12}
failed = []

def say(verdict, text):
    print(verdict, " ".join(str(text).split())[:300], flush=True)

def use(name):
    try:
        return importlib.import_module(name)
    except BaseException as e:
        say("FAIL", f"import {name}: {type(e).__name__}: {e}")
        sys.exit(1)

def case(name):
    def run(fn):
        signal.setitimer(signal.ITIMER_PROF, 4)
        signal.alarm(limits["wait"])
        try:
            why = fn()
        except BaseException as e:
            why = f"{type(e).__name__}: {e}"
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
'''
