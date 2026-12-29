"""Shared check-script prologues for the E01-E04 labs. Registers no content itself.

CHECK   one PASS/FAIL line per check, exceptions reported as FAIL, exit status at the end.
SWAP    run a learner's test file against several implementations of one module, in process.
"""

CHECK = r'''
import sys
sys.dont_write_bytecode = True
_failed = 0


def check(name, fn):
    """fn returns None when all is well, or a sentence that says what is wrong."""
    global _failed
    try:
        why = fn()
    except BaseException as e:
        why = f"{type(e).__name__}: {e}"
    if why:
        _failed += 1
        print(f"FAIL {name}: " + " ".join(str(why).split())[:400])
    else:
        print(f"PASS {name}")


def differs(got, want, what="the result"):
    if got != want:
        return f"{what} is {got!r}, expected {want!r}"


def raises(kind, fn, what):
    try:
        got = fn()
    except kind:
        return None
    except Exception as e:
        return f"{what} raised {type(e).__name__}: {e}, expected {kind.__name__}"
    return f"{what} returned {got!r}, expected {kind.__name__}"


def finish():
    sys.exit(1 if _failed else 0)

'''

SWAP = r'''
import types


def load_module(name, source):
    """Install source as module `name`, so that `import name` finds it."""
    m = types.ModuleType(name)
    sys.modules[name] = m
    exec(compile(source, name + ".py", "exec"), m.__dict__)
    return m


def run_tests(path, name, source):
    """Run every test_ function in `path` against one version of module `name`.

    Returns (how many tests ran, None or the first failure)."""
    saved = sys.modules.get(name)
    ran = 0
    try:
        load_module(name, source)
        space = {"__name__": "learner_tests"}
        with open(path) as f:
            exec(compile(f.read(), path, "exec"), space)
        tests = [(k, v) for k, v in list(space.items()) if k.startswith("test_") and callable(v)]
        for k, v in tests:
            ran += 1
            try:
                v()
            except BaseException as e:
                return len(tests), f"{k} failed with {type(e).__name__}: {e}"
        return len(tests), None
    except BaseException as e:
        return ran, f"{path} could not run: {type(e).__name__}: {e}"
    finally:
        sys.modules.pop(name, None)
        if saved is not None:
            sys.modules[name] = saved

'''

# Run a learner's test file inside a copy of the lab folder with some files replaced.
TREE = r'''
import os
import shutil
import subprocess
import tempfile

_RUNNER = """
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, '.')
space = {'__name__': 'learner_tests'}
tests = []
def say(text):
    print('\\nRESULT %d %s' % (len(tests), ' '.join(text.split())))
    sys.exit()
try:
    with open(sys.argv[1]) as f:
        exec(compile(f.read(), sys.argv[1], 'exec'), space)
    tests = [(k, v) for k, v in list(space.items()) if k.startswith('test_') and callable(v)]
except BaseException as e:
    say('could not run: %s: %s' % (type(e).__name__, e))
for k, v in tests:
    try:
        v()
    except BaseException as e:
        say('%s failed with %s: %s' % (k, type(e).__name__, e))
say('ok')
"""


def tests_in_copy(path, overrides):
    """Returns (how many test_ functions there are, None or the first failure)."""
    folder = tempfile.mkdtemp(prefix="labcopy")
    try:
        for name in os.listdir("."):
            if os.path.isfile(name) and name != "_check.py":
                shutil.copy(name, folder)
        for name, body in overrides.items():
            with open(os.path.join(folder, name), "w") as f:
                f.write(body)
        run = subprocess.run([sys.executable, "-c", _RUNNER, path], cwd=folder,
                             capture_output=True, text=True, timeout=10)
        last = [x for x in run.stdout.splitlines() if x.startswith("RESULT ")]
        if not last:
            return 0, "the tests ended without a result: " + run.stderr[-200:]
        count, text = last[-1][7:].split(" ", 1)
        return int(count), None if text == "ok" else text
    except subprocess.TimeoutExpired:
        return 0, "the tests did not finish"
    finally:
        shutil.rmtree(folder, ignore_errors=True)

'''


def folded(history):
    """The files as they stand after the last commit of a prepared history."""
    state = {}
    for _, changed in history:
        state.update(changed)
    return state
