"""Records what a Python program really does, one JSON line per step, on fd 4.

Program output stays on ordinary stdout. Values are described only for exact
built-in types; user-defined objects are named, never asked to describe
themselves, so tracing cannot run a custom __repr__ or property.
"""
import json, os, sys, threading

MAX_EVENTS = int(sys.argv[2]) if len(sys.argv) > 2 else 4000
MAX_BYTES, MAX_ITEMS, MAX_TEXT, MAX_VARS, MAX_DEPTH = 6_000_000, 48, 160, 40, 60
path = sys.argv[1]
channel = os.fdopen(4, "w", encoding="utf-8", buffering=1 << 16)
with open(path, encoding="utf-8") as f:
    source = f.read()

count = written = step = 0
stopped = None
ids, printed = {}, []
real_stdout = sys.stdout
main_thread = threading.get_ident()
SCALARS = {int: "int", float: "float", bool: "bool", type(None): "None", complex: "complex"}


class Tee:
    encoding = "utf-8"
    errors = "replace"

    def write(self, s):
        if threading.get_ident() == main_thread and sum(map(len, printed)) < 4000:
            printed.append(s[:4000])
        return real_stdout.write(s)

    def flush(self): real_stdout.flush()
    def isatty(self): return False
    def fileno(self): return real_stdout.fileno()
    def writelines(self, lines):
        for l in lines: self.write(l)


def label(o):
    k = id(o)
    if k not in ids:
        ids[k] = (len(ids) + 1, o)      # keep a reference so an id is never reused
    return ids[k][0]


def text(o, depth=0):
    t = type(o)
    if t is int:
        return str(o) if o.bit_length() < 400 else f"int with {o.bit_length()} bits"
    if t in SCALARS:
        return repr(o)
    if t is str:
        return repr(o if len(o) <= MAX_TEXT else o[:MAX_TEXT] + "…")
    if t is bytes:
        return repr(o[:40]) + ("…" if len(o) > 40 else "")
    if t is range:
        return repr(o)
    if t in (list, tuple, set, frozenset, dict):
        if depth >= 2:
            return {list: "[…]", tuple: "(…)", dict: "{…}"}.get(t, "{…}")
        if t is dict:
            body = ", ".join(f"{text(k, depth + 1)}: {text(v, depth + 1)}" for k, v in list(o.items())[:MAX_ITEMS])
        else:
            body = ", ".join(text(x, depth + 1) for x in list(o)[:MAX_ITEMS])
        more = ", …" if len(o) > MAX_ITEMS else ""
        if t is list: return f"[{body}{more}]"
        if t is tuple: return f"({body}{',' if len(o) == 1 else ''}{more})"
        if t is dict: return "{" + body + more + "}"
        return "{" + body + more + "}" if o else f"{t.__name__}()"
    name = type.__getattribute__(t, "__name__")
    if name in ("function", "builtin_function_or_method", "type", "module"):
        return f"<{name}>"
    return f"<{name} #{label(o)}>"


def value(o):
    t = type(o)
    name = SCALARS.get(t) or type.__getattribute__(t, "__name__")
    v = {"t": name, "r": text(o)[:1200]}
    if t in (list, tuple, dict, set):
        v["i"] = label(o)
        if t in (list, tuple):
            v["c"] = [text(x, 1)[:40] for x in o[:100]]
            v["n"] = len(o)
        elif t is dict:
            v["k"] = [[text(k, 1)[:40], text(x, 1)[:40]] for k, x in list(o.items())[:MAX_ITEMS]]
            v["n"] = len(o)
    elif t not in SCALARS and t not in (str, bytes, range):
        v["i"] = label(o)
    return v


def visible(frame):
    out = {}
    for k, v in list(frame.f_locals.items()):
        if k.startswith("__") or type(v) in (type(sys), type(value), type) or type(v).__name__ == "builtin_function_or_method":
            continue
        out[k] = value(v)
        if len(out) >= MAX_VARS:
            break
    return out


def emit(kind, frame, extra=None):
    global count, written, step, stopped
    if stopped:
        return
    step += 1
    depth, f = 0, frame.f_back
    while f is not None and depth < 1000:
        depth += f.f_code.co_filename == path
        f = f.f_back
    e = {"s": step, "e": kind, "l": frame.f_lineno, "d": depth, "f": frame.f_code.co_name, "fr": label(frame), "v": visible(frame)}
    if printed:
        e["o"] = "".join(printed); printed.clear()
    if extra: e.update(extra)
    line = json.dumps(e, ensure_ascii=False)
    channel.write(line + "\n")
    count += 1; written += len(line)
    if count >= MAX_EVENTS: stopped = f"the first {MAX_EVENTS} steps"
    elif written > MAX_BYTES: stopped = "the trace memory limit"
    elif depth > MAX_DEPTH and depth > 900: stopped = "the call depth limit"
    if stopped:
        sys.settrace(None)


def tracer(frame, event, arg):
    if frame.f_code.co_filename != path or stopped:
        return None
    if event == "call":
        if frame.f_code.co_name != "<module>": emit("call", frame)
    elif event == "line": emit("line", frame)
    elif event == "return": emit("return", frame, {"r": value(arg)})
    elif event == "exception": emit("exception", frame, {"x": f"{arg[0].__name__}: {text(str(arg[1])) if type(arg[1].args) is tuple and arg[1].args else ''}"[:300]})
    return tracer


status = 0
sys.argv = [path]
sys.stdout = Tee()
try:
    code = compile(source, path, "exec")
except SyntaxError:
    import traceback
    traceback.print_exc(limit=0); channel.close(); sys.exit(1)
space = {"__name__": "__main__", "__file__": path, "__builtins__": __builtins__}
sys.settrace(tracer)
try:
    exec(code, space)
except SystemExit as e:
    status = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
except BaseException:
    sys.settrace(None)
    import traceback
    et, ev, tb = sys.exc_info()
    while tb is not None and tb.tb_frame.f_code.co_filename != path: tb = tb.tb_next
    traceback.print_exception(et, ev, tb); status = 1
finally:
    sys.settrace(None)
    sys.stdout = real_stdout
    channel.write(json.dumps({"s": step + 1, "e": "end", "l": 0, "d": 0, "f": "", "fr": 0, "v": {}, "o": "".join(printed), "cut": stopped}) + "\n")
    channel.close()
    sys.stdout.flush()
sys.exit(status)
