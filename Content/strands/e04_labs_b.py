from authoring import lab
from strands.e01_kit import CHECK

# ------------------------------------------------------------ X04 judge a faster version
_COUNTING = '''
"""Numbers that count how often they are compared or hashed."""


class Counted:
    steps = 0    # shared by all Counted numbers

    def __init__(self, value):
        self.value = value

    def __eq__(self, other):
        Counted.steps += 1
        return isinstance(other, Counted) and self.value == other.value

    def __lt__(self, other):
        Counted.steps += 1
        return self.value < other.value

    def __gt__(self, other):
        Counted.steps += 1
        return self.value > other.value

    def __hash__(self):
        Counted.steps += 1
        return hash(self.value)

    def __repr__(self):
        return f"Counted({self.value})"


def steps_of(function, values):
    """Run function on the values, wrapped as Counted. Returns (result, steps)."""
    items = [Counted(v) for v in values]
    before = Counted.steps
    result = function(items)
    return result, Counted.steps - before
'''
_OLD_REPEAT = '''
def first_repeat(items):
    """The position of the first item that already occurred earlier, or -1.

    first_repeat([5, 3, 9, 3, 5]) is 3, because the 3 at position 3 is a repeat.
    The list is not changed.
    """
    for i in range(len(items)):
        for j in range(i):
            if items[i] == items[j]:
                return i
    return -1
'''
_X04_CANDIDATES = r'''
def with_a_set(items):
    seen = set()
    for i, x in enumerate(items):
        if x in seen:
            return i
        seen.add(x)
    return -1


def with_sorting(items):
    order = sorted(range(len(items)), key=lambda i: items[i])
    later = [b for a, b in zip(order, order[1:]) if items[a] == items[b]]
    return min(later, default=-1)


def still_a_scan(items):
    for i, x in enumerate(items):
        if x in items[:i]:
            return i
    return -1


def ten_drawers(items):
    drawers = [[] for _ in range(10)]
    for i, x in enumerate(items):
        drawer = drawers[hash(x) % 10]
        if x in drawer:
            return i
        drawer.append(x)
    return -1


def earlier_twin(items):
    where = {}
    for i, x in enumerate(items):
        if x in where:
            return where[x]
        where[x] = i
    return -1


def smallest_value_first(items):
    order = sorted(range(len(items)), key=lambda i: items[i])
    for a, b in zip(order, order[1:]):
        if items[a] == items[b]:
            return b
    return -1


def short_memory(items):
    recent = {}
    for i, x in enumerate(items):
        if x in recent and i - recent[x] <= 100:
            return i
        recent[x] = i
    return -1


def sorts_the_callers_list(items):
    where = {}
    answer = -1
    for i, x in enumerate(items):
        if x in where:
            answer = i
            break
        where[x] = i
    items.sort()
    return answer


def says_none(items):
    seen = set()
    for i, x in enumerate(items):
        if x in seen:
            return i
        seen.add(x)


def slow_when_sorted(items):
    """A sorting tree without balancing: fine for mixed values, a long chain for sorted ones."""
    root = None
    for i, x in enumerate(items):
        if root is None:
            root = [x, None, None]
            continue
        node = root
        while True:
            if x == node[0]:
                return i
            side = 1 if x < node[0] else 2
            if node[side] is None:
                node[side] = [x, None, None]
                break
            node = node[side]
    return -1
'''

lab(
    id="E04-X04", slot="testdesign", title="Is it really faster, and is it the same?", family="e04-speedup-judge",
    skill="measurement-limits", minutes=50,
    objective="Write a measurement that accepts every honest speed-up of a function and rejects versions that are wrong, still quadratic, or fast only on convenient input.",
    ticket="""
    An open-source project gets pull requests that claim to speed up `first_repeat`. Last month the maintainers merged two of them. One was fast and returned the wrong position. The other needed ten times fewer steps in the author's table, and was as hopeless as before on the big files of real users.

    The maintainers do not trust stopwatches on shared machines, so the project counts steps instead. `counting.py` gives you numbers that count every comparison and every hash. Write `judge(candidate)` in `measure.py`. It returns `"accept"` or `"reject"`.

    A candidate is accepted if it always gives the result of `old.py`, leaves the list alone, and if its steps grow by **at most a factor of 2.5 each time the input doubles**, from 200 to 400 to 800 items, whatever the values are. It will be tried on two good candidates and eight bad ones.
    """,
    files={
        "old.py": _OLD_REPEAT,
        "counting.py": _COUNTING,
        "measure.py": '''
from counting import steps_of
from old import first_repeat


def judge(candidate):
    """Return "accept" or "reject" for a function that claims to replace first_repeat."""
    values = [4, 8, 1, 8, 4]
    result, steps = steps_of(candidate, values)
    if result != first_repeat(values):
        return "reject"
    return "accept"
''',
        "demo.py": '''
"""Prints the growth of steps for the old version and for one candidate."""
from counting import steps_of
from old import first_repeat


def with_a_set(items):
    seen = set()
    for i, x in enumerate(items):
        if x in seen:
            return i
        seen.add(x)
    return -1


if __name__ == "__main__":
    for function in (first_repeat, with_a_set):
        counts = [steps_of(function, range(n))[1] for n in (200, 400, 800)]
        growth = [round(b / a, 2) for a, b in zip(counts, counts[1:])]
        print(f"{function.__name__:<13} steps {counts}, growth {growth}")
''',
    },
    editable=["measure.py"],
    visible=CHECK + _X04_CANDIDATES + r'''
def verdict(candidate, want):
    def run():
        from measure import judge
        return differs(judge(candidate), want, "the verdict")
    return run


def old_itself():
    from measure import judge
    from old import first_repeat
    return differs(judge(first_repeat), "reject", "the verdict on the old version itself")


check("a version with a set is accepted", verdict(with_a_set, "accept"))
check("the old version is not a speed-up", old_itself)
check("a version that returns the wrong position is rejected", verdict(earlier_twin, "reject"))
finish()
''',
    heldout=CHECK + _X04_CANDIDATES + r'''
def verdict(candidate, want):
    def run():
        from measure import judge
        first = judge(candidate)
        if first != want:
            return f"the verdict is {first!r}, expected {want!r}"
        return differs(judge(candidate), want, "the verdict when the same candidate is judged again")
    return run


check("accept: a set", verdict(with_a_set, "accept"))
check("accept: sorting positions, a little more than twice the steps", verdict(with_sorting, "accept"))
check("reject: a scan in other words", verdict(still_a_scan, "reject"))
check("reject: ten drawers, fewer steps but the same growth", verdict(ten_drawers, "reject"))
check("reject: finds the earlier twin", verdict(earlier_twin, "reject"))
check("reject: finds the repeat of the smallest value, not the first repeat", verdict(smallest_value_first, "reject"))
check("reject: forgets values after 100 items", verdict(short_memory, "reject"))
check("reject: changes the caller's list", verdict(sorts_the_callers_list, "reject"))
check("reject: returns None when nothing repeats", verdict(says_none, "reject"))
check("reject: slow when the values are already sorted", verdict(slow_when_sorted, "reject"))
finish()
''',
    solution={"measure.py": '''
import random

from counting import Counted, steps_of
from old import first_repeat

SIZES = (200, 400, 800)
LIMIT = 2.5


def same_result(candidate, values):
    items = [Counted(v) for v in values]
    kept = list(items)
    result = candidate(items)
    unchanged = len(items) == len(kept) and all(a is b for a, b in zip(items, kept))
    return unchanged and result is not None and result == first_repeat(values)


def outputs_to_compare():
    rng = random.Random(1)
    yield []
    yield [7]
    yield [7, 7]
    for n in range(2, 40):
        yield [rng.randint(0, n) for _ in range(n)]       # several repeats, mixed order
        yield rng.sample(range(100), n)                    # no repeat at all
    for gap in (50, 150, 299):
        values = rng.sample(range(1000), 300)
        values[-1] = values[-1 - gap]                      # one repeat, far away
        yield values


def shapes(n):
    """Inputs without a repeat, so that nothing can stop early."""
    mixed = list(range(n))
    random.Random(n).shuffle(mixed)
    return {"sorted": list(range(n)), "falling": list(range(n, 0, -1)), "mixed": mixed}


def judge(candidate):
    """Return "accept" or "reject" for a function that claims to replace first_repeat."""
    if not all(same_result(candidate, values) for values in outputs_to_compare()):
        return "reject"
    for shape in ("sorted", "falling", "mixed"):
        steps = [steps_of(candidate, shapes(n)[shape])[1] for n in SIZES]
        if any(bigger > LIMIT * smaller for smaller, bigger in zip(steps, steps[1:])):
            return "reject"
    return "accept"
'''},
    wrong=[
        ("compares the steps with the old version at one size", {"measure.py": '''
import random
from counting import steps_of
from old import first_repeat


def judge(candidate):
    rng = random.Random(3)
    for n in range(0, 60):
        values = [rng.randint(0, n + 3) for _ in range(n)]
        items = list(values)
        if candidate(items) != first_repeat(values) or items != values:
            return "reject"
    values = rng.sample(range(10000), 800)
    if steps_of(candidate, values)[1] * 5 > steps_of(first_repeat, values)[1]:
        return "reject"
    return "accept"
'''}),
        ("measures growth on lists that contain an early repeat", {"measure.py": '''
import random
from counting import steps_of
from old import first_repeat


def judge(candidate):
    rng = random.Random(3)
    for n in list(range(0, 60)) + [400]:
        values = [rng.randint(0, n + 3) for _ in range(n)]
        items = list(values)
        if candidate(items) != first_repeat(values) or items != values:
            return "reject"
    counts = []
    for n in (200, 400, 800):
        values = [rng.randint(0, n) for _ in range(n)]
        counts.append(steps_of(candidate, values)[1])
    if counts[1] > 2.5 * counts[0] or counts[2] > 2.5 * counts[1]:
        return "reject"
    return "accept"
'''}),
    ],
    hints=[
        "Two separate questions: is the result the same, and does the work grow slowly? Write one function for each.",
        "Run `demo.py`. Which numbers would a version with ten times fewer steps but the same growth show?",
        "A repeat near the front lets every version stop early. Which kind of list makes all of them walk to the end?",
        "Growth can depend on the order of the values. Try sorted, falling and mixed lists.",
        "For the results, use lists with several repeats, with none, and with one repeat whose twin is more than 100 places away. Keep a copy to see whether the list was changed.",
        "Fix the seed of your random numbers. The same candidate must get the same verdict tomorrow.",
    ],
    notes="""
    The eight bad candidates fall into three groups: wrong results (4), unwanted side effects (1), and growth (3). `ten_drawers` shows why comparing with the old version at one size proves little. It needs about a tenth of the steps at every size and still grows by 4.

    `slow_when_sorted` is the hardest. On mixed values it behaves like a good sorting method. Real data is often already sorted, so “whatever the values are” is not a theoretical demand.

    The limit of 2.5 lets n log n pass, with a growth of about 2.2 here. A limit of 2.0 would reject sorting for no good reason. Ask what the measurement still cannot see: memory use, and the cost of one step.
    """,
    dims=["testing", "performance"],
    questions=[("p1", "A version needs 2,000, 7,900 and 31,700 steps for 200, 400 and 800 items. The old one needs ten times as many at each size. Accept?", "No, it grows by 4 like the old one",
                "7,900 / 2,000 and 31,700 / 7,900 are both about 4. For large files the advantage of ten is used up after a few more doublings.",
                ["Yes, it is ten times faster", "No, it grows by 4 like the old one", "It depends on the computer"])],
    change_request="Someone offers a version that needs a table with one entry per possible value. What would you add to the measurement so that its price becomes visible?",
    recovery="Go back to the starter. First make it reject wrong results, then add the growth test for one shape of list, then the other shapes.",
)

# ------------------------------------------------------------ X05 quarter turn in C++
_MODEL = r'''
// Pictures that count trips to memory. Do not change.
#pragma once
#include <cstddef>
#include <list>
#include <unordered_map>
#include <vector>

// Keeps the most recently used lines, at most `room` of them.
class Cache {
public:
    Cache(std::size_t line_pixels, std::size_t room) : line_(line_pixels), room_(room) {}
    void touch(std::size_t address) {
        std::size_t line = address / line_;
        auto it = where_.find(line);
        if (it != where_.end()) { order_.splice(order_.begin(), order_, it->second); return; }
        ++trips;
        order_.push_front(line);
        where_[line] = order_.begin();
        if (order_.size() > room_) { where_.erase(order_.back()); order_.pop_back(); }
    }
    long trips = 0;

private:
    std::size_t line_, room_;
    std::list<std::size_t> order_;
    std::unordered_map<std::size_t, std::list<std::size_t>::iterator> where_;
};

// A picture stored row by row, starting at address `base`.
class TracedPicture {
public:
    TracedPicture(int rows, int columns, std::size_t base, Cache& cache)
        : rows_(rows), columns_(columns), base_(base), cache_(cache), data_(std::size_t(rows) * columns, -1) {}
    int rows() const { return rows_; }
    int columns() const { return columns_; }
    int get(int r, int c) const { return data_.at(at(r, c)); }
    void set(int r, int c, int v) { data_.at(at(r, c)) = v; }
    std::vector<int>& raw() { return data_; }

private:
    std::size_t at(int r, int c) const {
        if (r < 0 || r >= rows_ || c < 0 || c >= columns_) throw "outside the picture";
        std::size_t i = std::size_t(r) * columns_ + c;
        cache_.touch(base_ + i);
        return i;
    }
    int rows_, columns_;
    std::size_t base_;
    Cache& cache_;
    std::vector<int> data_;
};

// One running total per column.
class TracedTotals {
public:
    TracedTotals(int n, std::size_t base, Cache& cache) : base_(base), cache_(cache), data_(n, 0) {}
    void add(int i, long v) { cache_.touch(base_ + i); data_.at(i) += v; }
    const std::vector<long>& raw() const { return data_; }

private:
    std::size_t base_;
    Cache& cache_;
    std::vector<long> data_;
};
'''
_OPS = r'''
#pragma once

// A quarter turn clockwise: the pixel at row r, column c of `in` goes to
// row c, column in.rows() - 1 - r of `out`. `out` has the turned size already.
template <class In, class Out>
void quarter_turn(const In& in, Out& out) {
    for (int r = 0; r < in.rows(); ++r)
        for (int c = 0; c < in.columns(); ++c)
            out.set(c, in.rows() - 1 - r, in.get(r, c));
}

// Adds the pixels of each column c to totals.add(c, ...). All totals start at 0.
template <class In, class Totals>
void column_totals(const In& in, Totals& totals) {
    for (int c = 0; c < in.columns(); ++c)
        for (int r = 0; r < in.rows(); ++r)
            totals.add(c, in.get(r, c));
}
'''
_X05_HARNESS = r'''
import os
import shutil
import subprocess
import tempfile

HEAD = r"""
#include <cstdio>
#include <cstdlib>
#include <new>
#include <string>
static bool watching = false;
static std::size_t extra = 0;
static void* take(std::size_t n) { if (watching) extra += n; void* p = std::malloc(n ? n : 1); if (!p) std::abort(); return p; }
void* operator new(std::size_t n) { return take(n); }
void* operator new[](std::size_t n) { return take(n); }
void operator delete(void* p) noexcept { std::free(p); }
void operator delete[](void* p) noexcept { std::free(p); }
void operator delete(void* p, std::size_t) noexcept { std::free(p); }
void operator delete[](void* p, std::size_t) noexcept { std::free(p); }
#include "cache_model.h"
#include "picture_ops.h"
#define N(x) std::to_string(x)

static void say(const char* name, const std::string& why) { std::printf("%s|%s\n", name, why.c_str()); }
static int pixel(int r, int c) { return (r * 131 + c * 17 + r * c) % 251; }

// A picture without any counting, so that only the operation itself allocates memory.
struct Plain {
    int r_, c_;
    int* data;
    int rows() const { return r_; }
    int columns() const { return c_; }
    int get(int r, int c) const { return data[std::size_t(r) * c_ + c]; }
    void set(int r, int c, int v) { data[std::size_t(r) * c_ + c] = v; }
};
struct PlainTotals { long* data; void add(int i, long v) { data[i] += v; } };

// Trips per pixel for one picture, or -1 with a reason in `why`.
static double turn(int rows, int columns, int line, int room, std::string& why) {
    Cache cache(line, room);
    std::size_t gap = (std::size_t(rows) * columns / 1024 + 2) * 1024;
    TracedPicture in(rows, columns, 0, cache), out(columns, rows, gap, cache);
    for (int r = 0; r < rows; ++r) for (int c = 0; c < columns; ++c) in.raw()[std::size_t(r) * columns + c] = pixel(r, c);
    quarter_turn(in, out);
    for (int r = 0; r < rows; ++r) for (int c = 0; c < columns; ++c)
        if (out.raw()[std::size_t(c) * rows + (rows - 1 - r)] != pixel(r, c)) {
            why = "a " + N(rows) + " x " + N(columns) + " picture is turned wrongly at row " + N(r) + ", column " + N(c);
            return -1;
        }
    return rows && columns ? double(cache.trips) / rows / columns : 0;
}

static double totals(int rows, int columns, int line, int room, std::string& why) {
    Cache cache(line, room);
    std::size_t gap = (std::size_t(rows) * columns / 1024 + 2) * 1024;
    TracedPicture in(rows, columns, 0, cache);
    TracedTotals sums(columns, gap, cache);
    std::vector<long> want(columns, 0);
    for (int r = 0; r < rows; ++r) for (int c = 0; c < columns; ++c) {
        in.raw()[std::size_t(r) * columns + c] = pixel(r, c);
        want[c] += pixel(r, c);
    }
    column_totals(in, sums);
    if (sums.raw() != want) { why = "the totals of a " + N(rows) + " x " + N(columns) + " picture are wrong"; return -1; }
    return rows && columns ? double(cache.trips) / rows / columns : 0;
}

static std::string limit(double got, double most, const std::string& what, const std::string& why) {
    if (got < 0) return why;
    char text[200];
    std::snprintf(text, sizeof text, "%s needs %.3f trips per pixel, at most %.3f are allowed", what.c_str(), got, most);
    return got <= most ? "" : text;
}
"""


def run_cpp(body, names):
    folder = tempfile.mkdtemp(prefix="labcpp")
    try:
        with open(os.path.join(folder, "main.cpp"), "w") as f:
            f.write(HEAD + body)
        built = subprocess.run(["/usr/bin/clang++", "-std=c++20", "-O2", "-I", os.getcwd(), "main.cpp", "-o", "main"],
                               cwd=folder, capture_output=True, text=True)
        if built.returncode:
            errors = [x.split("/")[-1] for x in built.stderr.splitlines() if "error:" in x]
            for name in names:
                check(name, lambda: "the program does not compile: " + "; ".join(errors[:2] or [built.stderr[:200]]))
            return
        ran = subprocess.run([os.path.join(folder, "main")], capture_output=True, text=True, timeout=30)
        seen = dict(row.split("|", 1) for row in ran.stdout.splitlines() if "|" in row)
        for name in names:
            check(name, lambda: seen.get(name, f"the program stopped before this check (exit status {ran.returncode})"))
    finally:
        shutil.rmtree(folder, ignore_errors=True)
'''

lab(
    id="E04-X05", slot="unassisted", title="Turning the picture without walking to the cellar", family="e04-blocked-rotation",
    skill="cost-model", minutes=80,
    objective="Restructure two loops over a large picture so that they need few memory trips on machines with different caches, with identical results and almost no extra memory.",
    ticket="""
    A free photo app turns pictures by a quarter and shows a brightness total per column. Both functions are correct. On large pictures they are slow on every phone the team owns. The profile shows that the processor mostly waits for memory.

    The phones differ. One has lines of 16 pixels and room for 128 of them. Another has lines of 32 pixels and room for 64. The team wants **one** version of `picture_ops.h` that is good on both, without asking which phone it runs on. `README.txt` states the limits. Extra memory is limited to 4,096 bytes, because a second copy of a picture gets the app closed by the system.

    `trips.cpp` prints trips per pixel from a model that is the same on every computer. `bench.cpp` shows the real time on yours. Measure it with `-O2`, because that is what users get.
    """,
    files={
        "README.txt": """
Both functions keep their names, parameters and results. They only use
  in.rows()  in.columns()  in.get(row, column)
  out.set(row, column, value)      totals.add(column, value)

Limits in trips per pixel, for pictures with at least 200 rows and columns:

                          16-pixel lines, room 128   32-pixel lines, room 64
  quarter_turn            0.30                       0.20
  column_totals           0.15                       0.10

Today both functions need about 1 trip per pixel or more.
Pictures can have any size, also a single row, a single column or none at all.

Try it:
  clang++ -std=c++20 -O2 trips.cpp -o trips && ./trips
  clang++ -std=c++20 -O2 bench.cpp -o bench && ./bench
""",
        "cache_model.h": _MODEL,
        "picture_ops.h": _OPS,
        "trips.cpp": r'''
#include <cstdio>
#include "cache_model.h"
#include "picture_ops.h"

int main() {
    struct Phone { int line, room; };
    for (Phone phone : {Phone{16, 128}, Phone{32, 64}})
        for (int size : {32, 256, 700}) {
            double pixels = double(size) * size;
            Cache a(phone.line, phone.room), b(phone.line, phone.room);
            TracedPicture in(size, size, 0, a), out(size, size, 1 << 20, a), again(size, size, 0, b);
            TracedTotals totals(size, 1 << 20, b);
            quarter_turn(in, out);
            column_totals(again, totals);
            std::printf("lines of %d, room %3d, %3d x %3d: turn %.3f, totals %.3f trips per pixel\n",
                        phone.line, phone.room, size, size, a.trips / pixels, b.trips / pixels);
        }
}
''',
        "bench.cpp": r'''
// Real time on this computer. The numbers change from run to run.
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <vector>
#include "picture_ops.h"

struct Picture {
    int r, c;
    std::vector<int> data;
    Picture(int rows, int columns) : r(rows), c(columns), data(std::size_t(rows) * columns, 1) {}
    int rows() const { return r; }
    int columns() const { return c; }
    int get(int row, int column) const { return data[std::size_t(row) * c + column]; }
    void set(int row, int column, int v) { data[std::size_t(row) * c + column] = v; }
};
struct Totals {
    std::vector<long> data;
    void add(int i, long v) { data[i] += v; }
};

template <class F>
double best_of_9(F f) {
    double best = 1e9;
    for (int i = 0; i < 9; ++i) {
        auto start = std::chrono::steady_clock::now();
        f();
        best = std::min(best, std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - start).count());
    }
    return best;
}

int main() {
    for (int size : {512, 2048, 6000}) {
        Picture in(size, size), out(size, size);
        Totals totals{std::vector<long>(size)};
        double turn = best_of_9([&] { quarter_turn(in, out); });
        double sums = best_of_9([&] { column_totals(in, totals); });
        long used = out.data[size / 2] + totals.data[size / 3];   // so the work cannot be removed
        std::printf("%d x %d: turn %.2f ms, totals %.2f ms (check %ld)\n", size, size, turn, sums, used);
    }
}
''',
    },
    editable=["picture_ops.h"], timeout=60, tools=("clang++ (C++20)", "python3 standard library"),
    visible=CHECK + _X05_HARNESS + r'''
run_cpp(r"""
int main() {
    std::string why;
    double small = turn(3, 5, 16, 128, why);
    say("a small picture is turned correctly", small < 0 ? why : "");
    say("a quarter turn of 256 x 256", limit(turn(256, 256, 16, 128, why), 0.30, "the turn", why));
    say("column totals of 256 x 256", limit(totals(256, 256, 16, 128, why), 0.15, "the sum", why));
}
""", ["a small picture is turned correctly", "a quarter turn of 256 x 256", "column totals of 256 x 256"])
finish()
''',
    heldout=CHECK + _X05_HARNESS + r'''
run_cpp(r"""
int main() {
    std::string why, first;
    for (int rows = 0; rows <= 40 && first.empty(); ++rows)
        for (int columns = 0; columns <= 40 && first.empty(); ++columns)
            if (turn(rows, columns, 16, 128, why) < 0 || totals(rows, columns, 16, 128, why) < 0) first = why;
    for (auto [rows, columns] : {std::pair{1, 3000}, {3000, 1}, {97, 1021}, {1021, 97}, {7, 900}})
        if (first.empty() && (turn(rows, columns, 32, 64, why) < 0 || totals(rows, columns, 32, 64, why) < 0)) first = why;
    say("every size gives the same result as before", first);

    struct Case { int rows, columns; };
    for (auto [name, line, room, t, s] : {std::tuple{"16-pixel lines", 16, 128, 0.30, 0.15}, {"32-pixel lines", 32, 64, 0.20, 0.10}}) {
        std::string bad_turn, bad_sum;
        for (Case p : {Case{200, 200}, {256, 256}, {257, 511}, {700, 300}, {211, 1500}, {1500, 211}, {512, 1024}}) {
            std::string what = "a picture of " + N(p.rows) + " x " + N(p.columns);
            if (bad_turn.empty()) bad_turn = limit(turn(p.rows, p.columns, line, room, why), t, what, why);
            if (bad_sum.empty()) bad_sum = limit(totals(p.rows, p.columns, line, room, why), s, what, why);
        }
        say((std::string("turning on the phone with ") + name).c_str(), bad_turn);
        say((std::string("totals on the phone with ") + name).c_str(), bad_sum);
    }

    int rows = 600, columns = 900;
    Plain in{rows, columns, new int[rows * columns]}, out{columns, rows, new int[rows * columns]};
    PlainTotals sums{new long[columns]()};
    for (int i = 0; i < rows * columns; ++i) in.data[i] = i % 200;
    watching = true;
    quarter_turn(in, out);
    column_totals(in, sums);
    watching = false;
    say("no second copy of the picture", extra <= 4096 ? "" : N(extra) + " bytes were allocated, at most 4096 are allowed");
}
""", ["every size gives the same result as before", "turning on the phone with 16-pixel lines", "totals on the phone with 16-pixel lines",
      "turning on the phone with 32-pixel lines", "totals on the phone with 32-pixel lines", "no second copy of the picture"])
finish()
''',
    solution={"picture_ops.h": r'''
#pragma once

// Turns the part [r0, r1) x [c0, c1). The longer side is halved until the part
// is small. At some depth a part fits into the cache, whatever its size is.
template <class In, class Out>
void turn_part(const In& in, Out& out, int r0, int r1, int c0, int c1) {
    const int rows = r1 - r0, columns = c1 - c0;
    if (rows <= 8 && columns <= 8) {
        for (int r = r0; r < r1; ++r)
            for (int c = c0; c < c1; ++c)
                out.set(c, in.rows() - 1 - r, in.get(r, c));
    } else if (rows >= columns) {
        const int middle = r0 + rows / 2;
        turn_part(in, out, r0, middle, c0, c1);
        turn_part(in, out, middle, r1, c0, c1);
    } else {
        const int middle = c0 + columns / 2;
        turn_part(in, out, r0, r1, c0, middle);
        turn_part(in, out, r0, r1, middle, c1);
    }
}

// A quarter turn clockwise: the pixel at row r, column c of `in` goes to
// row c, column in.rows() - 1 - r of `out`. `out` has the turned size already.
template <class In, class Out>
void quarter_turn(const In& in, Out& out) {
    turn_part(in, out, 0, in.rows(), 0, in.columns());
}

// Adds the pixels of each column c to totals.add(c, ...). All totals start at 0.
// Row by row: the picture is read in storage order, and the totals stay in the cache.
template <class In, class Totals>
void column_totals(const In& in, Totals& totals) {
    for (int r = 0; r < in.rows(); ++r)
        for (int c = 0; c < in.columns(); ++c)
            totals.add(c, in.get(r, c));
}
'''},
    wrong=[
        ("swaps the two loops of the turn, which moves the trips from one picture to the other", {"picture_ops.h": r'''
#pragma once
template <class In, class Out>
void quarter_turn(const In& in, Out& out) {
    for (int c = 0; c < in.columns(); ++c)
        for (int r = in.rows() - 1; r >= 0; --r)
            out.set(c, in.rows() - 1 - r, in.get(r, c));
}
template <class In, class Totals>
void column_totals(const In& in, Totals& totals) {
    for (int r = 0; r < in.rows(); ++r)
        for (int c = 0; c < in.columns(); ++c)
            totals.add(c, in.get(r, c));
}
'''}),
        ("uses blocks of 64 x 64, which were tried on the first phone only", {"picture_ops.h": r'''
#pragma once
#include <algorithm>
template <class In, class Out>
void quarter_turn(const In& in, Out& out) {
    const int B = 64;
    for (int r0 = 0; r0 < in.rows(); r0 += B)
        for (int c0 = 0; c0 < in.columns(); c0 += B)
            for (int r = r0; r < std::min(r0 + B, in.rows()); ++r)
                for (int c = c0; c < std::min(c0 + B, in.columns()); ++c)
                    out.set(c, in.rows() - 1 - r, in.get(r, c));
}
template <class In, class Totals>
void column_totals(const In& in, Totals& totals) {
    for (int r = 0; r < in.rows(); ++r)
        for (int c = 0; c < in.columns(); ++c)
            totals.add(c, in.get(r, c));
}
'''}),
        ("copies the picture into a buffer that the model does not see", {"picture_ops.h": r'''
#pragma once
#include <vector>
template <class In, class Out>
void quarter_turn(const In& in, Out& out) {
    std::vector<int> copy;
    for (int r = 0; r < in.rows(); ++r)
        for (int c = 0; c < in.columns(); ++c)
            copy.push_back(in.get(r, c));
    for (int c = 0; c < in.columns(); ++c)
        for (int r = in.rows() - 1; r >= 0; --r)
            out.set(c, in.rows() - 1 - r, copy[std::size_t(r) * in.columns() + c]);
}
template <class In, class Totals>
void column_totals(const In& in, Totals& totals) {
    for (int r = 0; r < in.rows(); ++r)
        for (int c = 0; c < in.columns(); ++c)
            totals.add(c, in.get(r, c));
}
'''}),
    ],
    hints=[
        "Treat the two functions separately. In one of them a different loop order is enough. In the other it cannot be. Work out why with a 4 × 4 picture and lines of 4 pixels.",
        "In the turn, a row of `in` becomes a column of `out`. Whichever picture you walk along nicely, you cross the other one.",
        "Look at a square of 16 × 16 pixels. How many lines of `in` and how many of `out` does it touch? Do they all fit into the cache at once?",
        "Finish one small block completely before you start the next one. Then each line that was fetched is used up while it is still there.",
        "A block that is too large for the smaller cache brings all the trips back. A block that is too small wastes part of each line. You can choose one size that suits both phones, or keep halving the longer side so that every size occurs.",
        "The last block in each direction is usually smaller. Use `min(start + size, rows)`, and test 1 × n and 0 × n.",
    ],
    notes="""
    `column_totals` needs only the loops exchanged. `quarter_turn` crosses one of the two pictures in either order, and many learners exchange the loops there first and are surprised that nothing improves. That is the difference between interchange and blocking.

    Fixed blocks between 8 and 48 pass on both phones. With 64 × 64 the first phone is still fine and the second one is back at 1 trip per pixel, because one side of the block alone needs more lines than it has room for. The recursive version needs no size at all: at some depth the part fits, whatever the cache is.

    The model has one level of cache and no prefetching, so real gains depend on the size. One run of `bench.cpp` with `-O2` on a MacBook Air M3, for 6000 × 6000: the turn went from 78 to 27 ms, the totals from 69 to 4 ms. At 512 × 512 the turn gained less than half. Expect other numbers on another day, and ask the learner to explain the difference between the sizes.
    """,
    dims=["performance", "correctness", "design"],
    questions=[
        ("p1", "`quarter_turn` today, lines of 16 pixels, a 700 × 700 picture. About how many trips per pixel do you predict?", "1.06",
         "Reading along the rows costs 1/16 = 0.06 per pixel. Writing goes down a column, and 700 lines do not fit into room for 128, so every write is a trip: 1 + 0.06.",
         ["0.06", "0.13", "1.06", "2.00"]),
        ("p2", "You exchange the two loops of `quarter_turn`. What happens to the trips?", "They stay about the same",
         "Now writing follows the rows of `out` and reading jumps down the columns of `in`. The expensive side has only changed places.",
         ["They fall to about 0.13", "They stay about the same", "They double"]),
    ],
    change_request="The app should also turn a square picture without a second picture, in place. Which four pixels change places with each other, and how do you keep your block idea?",
    recovery="Restore `picture_ops.h`. Repair `column_totals` first, it takes one minute. Then try blocks on a 32 × 32 picture and compare with the original result.",
)

# ------------------------------------------------------------ X06 spreadsheet
_FORMULA = '''
"""Reads and calculates formulas such as "=A1*2+B1". Do not change this file."""
import re

runs = 0    # how many formulas have been calculated since the program started

TOKEN = re.compile(r"\\s*(?:(\\d+)|([A-Z]+\\d+)|([-+*/()]))")


class Formula:
    """needs: the cells that appear in the formula, each once, in order of appearance."""

    def __init__(self, text):
        self.text = text
        self.tokens = [m.groups() for m in TOKEN.finditer(text[1:])]
        self.needs = tuple(dict.fromkeys(name for _, name, _ in self.tokens if name))

    def run(self, values):
        """Calculate. values: a dictionary with the value of every cell in needs.

        If one of them is an error text such as "#DIV", the result is that text.
        """
        global runs
        runs += 1
        for name in self.needs:
            if isinstance(values[name], str):
                return values[name]
        self._left = list(self.tokens)
        try:
            return self._sum(values)
        except ZeroDivisionError:
            return "#DIV"

    def _sign(self):
        return self._left[0][2] if self._left else None

    def _sum(self, values):
        total = self._product(values)
        while self._sign() in ("+", "-"):
            sign = self._left.pop(0)[2]
            right = self._product(values)
            total = total + right if sign == "+" else total - right
        return total

    def _product(self, values):
        total = self._atom(values)
        while self._sign() in ("*", "/"):
            sign = self._left.pop(0)[2]
            right = self._atom(values)
            total = total * right if sign == "*" else total // right
        return total

    def _atom(self, values):
        number, name, sign = self._left.pop(0)
        if number:
            return int(number)
        if name:
            return values[name]
        if sign == "-":
            return -self._atom(values)
        inside = self._sum(values)
        self._left.pop(0)    # the closing bracket
        return inside
'''
_X06_REF = r'''
import formula
from formula import Formula


def full(cells):
    """All values, worked out from scratch with rounds instead of a search."""
    formulas = {n: Formula(s) for n, s in cells.items() if isinstance(s, str)}
    done = {n: s for n, s in cells.items() if not isinstance(s, str)}
    for f in formulas.values():
        for n in f.needs:
            if n not in cells:
                done[n] = 0
    waiting = dict(formulas)
    while True:
        ready = [n for n, f in waiting.items() if all(x in done for x in f.needs)]
        if not ready:
            break
        for n in ready:
            f = waiting.pop(n)
            done[n] = f.run({x: done[x] for x in f.needs})
    for n in waiting:
        done[n] = "#CYCLE"
    return done


def users_of(cells, changed):
    """Every formula cell that depends on `changed`, and the cell itself if it is a formula."""
    found, stack = {changed}, [changed]
    while stack:
        x = stack.pop()
        for n, s in cells.items():
            if isinstance(s, str) and n not in found and x in Formula(s).needs:
                found.add(n)
                stack.append(n)
    return {n for n in found if isinstance(cells.get(n), str)}


def counted(work):
    before = formula.runs
    result = work()
    return result, formula.runs - before


def sheet_with(cells):
    from sheet import Sheet
    s = Sheet()
    for n, x in cells.items():
        s.set(n, x)
    return s
'''

lab(
    id="E04-X06", slot="transfer", title="The spreadsheet that recalculates everything", family="e04-incremental-recalculation",
    skill="predict-then-measure", minutes=90,
    objective="Turn a spreadsheet that recalculates everything into one that calculates each affected formula once, with values identical to a full recalculation.",
    ticket="""
    A small spreadsheet for school budgets freezes for seconds after each typed number. One teacher's sheet has only 30 rows. Each row uses the row above it twice, once directly and once through a second column, and it never finishes. Another sheet has a running balance over 5,000 rows and crashes.

    `sheet.py` is correct for small sheets and recalculates everything for every value it shows. `formula.py` counts how many formulas are calculated. `README.txt` says what the values must be, including circular formulas, and how many calculations are allowed.

    Rewrite `sheet.py`. First predict the number of calculations for the teacher's sheet, then check your prediction with `count.py`. The values shown must stay identical in every case.
    """,
    files={
        "README.txt": """
Sheet().set(name, content)   content is a whole number, or a text such as
                             "=A1+2*B1". Replaces what was in the cell before.
Sheet().value(name)          a whole number or an error text.

Values
  A cell that was never set counts as 0.
  "#DIV" comes from a division by zero. Formula.run passes errors on.
  A cell whose formula leads back to itself has the value "#CYCLE", and so has
  every cell that depends on such a cell, even if it also uses a "#DIV".
  When the circle is broken by a new content, normal values return.

Number of calculations (calls of Formula.run)
  After a change, a formula may be calculated again only if it depends on the
  changed cell, directly or through other cells, or is the changed cell.
  Each such formula is calculated at most once, however many cells you ask for
  and however many of them use it. Several changes before the next question
  count as one. Asking again without a change calculates nothing.
  value(name) only calculates formulas that `name` depends on, or itself.
  Setting a cell calculates nothing.

Sheets have up to 5,000 cells, and a chain of formulas can be that long.
""",
        "formula.py": _FORMULA,
        "sheet.py": '''
from formula import Formula


class Sheet:
    def __init__(self):
        self.cells = {}     # name -> whole number or Formula

    def set(self, name, content):
        self.cells[name] = Formula(content) if isinstance(content, str) else content

    def value(self, name):
        return self._value(name, ())

    def _value(self, name, path):
        """path: the cells that are being calculated right now."""
        if name in path:
            return "#CYCLE"
        content = self.cells.get(name, 0)
        if not isinstance(content, Formula):
            return content
        values = {n: self._value(n, path + (name,)) for n in content.needs}
        if "#CYCLE" in values.values():
            return "#CYCLE"
        return content.run(values)
''',
        "count.py": '''
import formula
from sheet import Sheet

if __name__ == "__main__":
    for rows in (5, 10, 15):
        sheet = Sheet()
        sheet.set("A1", 1)
        for row in range(2, rows + 1):
            # Each cell uses the one above it, once directly and once through column B.
            sheet.set(f"B{row}", f"=A{row - 1}+1")
            sheet.set(f"A{row}", f"=A{row - 1}+B{row}")
        before = formula.runs
        result = sheet.value(f"A{rows}")
        print(f"{rows} rows, {2 * rows - 2} formulas: value {result}, {formula.runs - before} calculations")
''',
    },
    editable=["sheet.py"], timeout=30,
    visible=CHECK + _X06_REF + r'''
def teacher():
    cells = {"A1": 1}
    for r in range(2, 13):
        cells[f"B{r}"] = f"=A{r - 1}+1"
        cells[f"A{r}"] = f"=A{r - 1}+B{r}"
    s = sheet_with(cells)
    got, runs = counted(lambda: s.value("A12"))
    return differs(got, full(cells)["A12"], "A12") or (f"{runs} calculations for {len(cells) - 1} formulas" if runs > len(cells) - 1 else None)


def one_change():
    s = sheet_with({"A1": 2, "A2": "=A1*10", "B1": 3, "B2": "=B1+1"})
    first = [s.value(n) for n in ("A2", "B2")]
    s.set("A1", 5)
    second, runs = counted(lambda: [s.value(n) for n in ("A2", "B2")])
    return differs((first, second), ([20, 4], [50, 4]), "the values before and after") or (f"{runs} calculations, but only A2 depends on A1" if runs != 1 else None)


def circle():
    s = sheet_with({"A1": "=B1+1", "B1": "=A1+1", "C1": "=B1", "D1": 4})
    return differs([s.value(n) for n in ("A1", "B1", "C1", "D1")], ["#CYCLE"] * 3 + [4], "a circle and its neighbours")


check("the teacher's sheet: each formula once", teacher)
check("one change recalculates one formula", one_change)
check("circular formulas", circle)
finish()
''',
    heldout=CHECK + _X06_REF + r'''
def quiet():
    s = sheet_with({"A1": 1, "A2": "=A1+1", "A3": "=A2+A1"})
    _, setting = counted(lambda: s.set("A4", "=A3*2"))
    s.value("A4")
    _, again = counted(lambda: [s.value(n) for n in ("A4", "A3", "A2", "A1", "Z9")])
    return differs((setting, again), (0, 0), "calculations while setting and while asking again")


def several_changes():
    s = sheet_with({"A1": 1, "A2": 1, "S1": "=A1+A2", "S2": "=S1*2", "S3": "=S1+S2"})
    s.value("S3")
    for v in range(5):
        s.set("A1", v)
        s.set("A2", v * 2)
    got, runs = counted(lambda: (s.value("S3"), s.value("S2"), s.value("S1")))
    return differs(got, (36, 24, 12), "S3, S2 and S1") or differs(runs, 3, "calculations after ten changes")


def old_links():
    s = sheet_with({"A1": 1, "B1": 2, "C1": "=A1*100", "D1": "=C1+1"})
    s.value("D1")
    s.set("C1", "=B1*100")
    first = s.value("D1")
    s.set("A1", 9)
    second, runs = counted(lambda: s.value("D1"))
    return differs((first, second), (201, 201), "D1") or differs(runs, 0, "calculations after a change of A1, which nobody uses any more")


def only_needed():
    s = sheet_with({"A1": 1, "B1": "=A1+1", "C1": "=A1+2", "D1": "=B1*2"})
    _, runs = counted(lambda: s.value("D1"))
    _, rest = counted(lambda: s.value("C1"))
    return differs((runs, rest), (2, 1), "calculations for D1 and then for C1")


def circles():
    s = sheet_with({"A1": "=B1+1", "B1": "=C1+1", "C1": "=A1+1", "D1": "=C1+E1", "E1": "=1/0", "F1": "=E1+1", "G1": "=G1"})
    before = [s.value(n) for n in ("D1", "A1", "F1", "G1", "E1")]
    s.set("B1", 10)
    after = [s.value(n) for n in ("A1", "C1", "D1", "F1")]
    s.set("B1", "=D1")
    closed = [s.value(n) for n in ("A1", "B1", "C1", "D1", "E1")]
    s.set("G1", 7)
    return (differs(before, ["#CYCLE", "#CYCLE", "#DIV", "#CYCLE", "#DIV"], "D1, A1, F1, G1 and E1 with a circle")
            or differs(after, [11, 12, "#DIV", "#DIV"], "A1, C1, D1 and F1 after the circle is broken")
            or differs(closed, ["#CYCLE"] * 4 + ["#DIV"], "A1 to E1 after a new circle through D1") or differs(s.value("G1"), 7, "G1"))


def replaced():
    s = sheet_with({"A1": "=B1", "C1": "=A1+1"})
    first = s.value("C1")
    s.set("B1", 5)
    second = s.value("C1")
    s.set("A1", 3)
    return differs((first, second, s.value("C1")), (1, 6, 4), "C1 over time")


def long_chain():
    s = sheet_with({"A1": 1, **{f"A{r}": f"=A{r - 1}+1" for r in range(2, 5001)}})
    first, runs = counted(lambda: s.value("A5000"))
    s.set("A4990", 0)
    second, again = counted(lambda: s.value("A5000"))
    return differs((first, runs, second, again), (5000, 4999, 10, 10), "value and calculations, before and after a change near the end")


def random_edits():
    import random
    rng = random.Random(2024)
    names = [f"{c}{r}" for c in "ABC" for r in range(1, 5)]
    from sheet import Sheet
    for round_ in range(120):
        s, cells, stale = Sheet(), {}, set()
        for step in range(40):
            for _ in range(rng.choice([1, 1, 2, 4])):
                name = rng.choice(names)
                if rng.random() < 0.4:
                    content = rng.randint(0, 4)
                else:
                    pick = lambda: rng.choice(names) if rng.random() < 0.8 else str(rng.randint(0, 3))
                    content = f"={pick()}{rng.choice('+-*/')}{pick()}" + (f"+{pick()}" if rng.random() < 0.3 else "")
                stale |= users_of(cells, name)
                cells[name] = content
                stale |= users_of(cells, name)
                s.set(name, content)
            stale = {n for n in stale if isinstance(cells[n], str)}
            want = full(cells)
            ask = rng.sample(names, rng.randint(1, len(names)))
            got, runs = counted(lambda: {n: s.value(n) for n in ask})
            for n in ask:
                if got[n] != want.get(n, 0) or type(got[n]) is not type(want.get(n, 0)):
                    return f"round {round_}, step {step}: {n} is {got[n]!r}, a full recalculation gives {want.get(n, 0)!r}. Cells: {cells}"
            if runs > len(stale):
                return f"round {round_}, step {step}: {runs} calculations, but only {len(stale)} formulas could have changed. Cells: {cells}"
            if set(ask) == set(names):
                stale = set()


check("setting and asking again calculate nothing", quiet)
check("ten changes before the next question count as one", several_changes)
check("a replaced formula no longer reacts to its old cells", old_links)
check("only what is needed is calculated", only_needed)
check("circles appear, spread and disappear", circles)
check("a cell that is set later, a formula replaced by a number", replaced)
check("5,000 formulas in a chain", long_chain)
check("4,800 random edits agree with a full recalculation", random_edits)
finish()
''',
    solution={"sheet.py": '''
from formula import Formula


class Sheet:
    """Keeps every calculated value until something it depends on changes.

    known   name -> value, only for formulas whose value is up to date
    users   name -> formulas that use this cell directly
    Invariant: if a formula is not in `known`, none of the formulas that
    depend on it are in `known` either.
    """

    def __init__(self):
        self.cells = {}
        self.known = {}
        self.users = {}

    def set(self, name, content):
        old = self.cells.get(name)
        if isinstance(old, Formula):
            for n in old.needs:
                self.users[n].discard(name)
        new = Formula(content) if isinstance(content, str) else content
        self.cells[name] = new
        if isinstance(new, Formula):
            for n in new.needs:
                self.users.setdefault(n, set()).add(name)
        self._forget(name)

    def _forget(self, name):
        """Drop the values of this cell and of everything that depends on it."""
        self.known.pop(name, None)
        stack = [name]
        while stack:
            for user in self.users.get(stack.pop(), ()):
                if user in self.known:          # otherwise its users are forgotten already
                    del self.known[user]
                    stack.append(user)

    def _ready(self, name):
        """(True, value) if the value is available without calculating."""
        content = self.cells.get(name, 0)
        if not isinstance(content, Formula):
            return True, content
        return name in self.known, self.known.get(name)

    def value(self, name):
        ready, value = self._ready(name)
        if ready:
            return value
        # Depth first without recursion. `path` holds the cells being calculated,
        # each with the needed cells that still have to be looked at.
        path = [(name, iter(self.cells[name].needs))]
        on_path = {name}
        circular = set()
        while path:
            current, remaining = path[-1]
            for need in remaining:
                if need in on_path:
                    circular.update(on_path)    # everything on the path leads into the circle
                elif not self._ready(need)[0]:
                    path.append((need, iter(self.cells[need].needs)))
                    on_path.add(need)
                    break
            else:
                path.pop()
                on_path.discard(current)
                formula = self.cells[current]
                if current in circular:
                    self.known[current] = "#CYCLE"
                    continue
                values = {n: self._ready(n)[1] for n in formula.needs}
                self.known[current] = "#CYCLE" if "#CYCLE" in values.values() else formula.run(values)
        return self.known[name]
'''},
    wrong=[
        ("remembers values and forgets all of them after each change", {"sheet.py": '''
from formula import Formula


class Sheet:
    def __init__(self):
        self.cells = {}
        self.known = {}

    def set(self, name, content):
        self.cells[name] = Formula(content) if isinstance(content, str) else content
        self.known = {}

    def value(self, name, path=()):
        if name in path:
            return "#CYCLE"
        content = self.cells.get(name, 0)
        if not isinstance(content, Formula):
            return content
        if name not in self.known:
            values = {n: self.value(n, path + (name,)) for n in content.needs}
            self.known[name] = "#CYCLE" if "#CYCLE" in values.values() else content.run(values)
        return self.known[name]
'''}),
        ("forgets dependents correctly, but keeps the links of replaced formulas and recurses", {"sheet.py": '''
from formula import Formula


class Sheet:
    def __init__(self):
        self.cells, self.known, self.users = {}, {}, {}

    def set(self, name, content):
        self.cells[name] = Formula(content) if isinstance(content, str) else content
        if isinstance(content, str):
            for n in self.cells[name].needs:
                self.users.setdefault(n, set()).add(name)
        self.forget(name, set())

    def forget(self, name, seen):
        seen.add(name)
        self.known.pop(name, None)
        for user in self.users.get(name, ()):
            if user not in seen:
                self.forget(user, seen)

    def value(self, name, path=()):
        if name in path:
            return "#CYCLE"
        content = self.cells.get(name, 0)
        if not isinstance(content, Formula):
            return content
        if name not in self.known:
            values = {n: self.value(n, path + (name,)) for n in content.needs}
            self.known[name] = "#CYCLE" if "#CYCLE" in values.values() else content.run(values)
        return self.known[name]
'''}),
    ],
    hints=[
        "Run `count.py` and write the growth next to the numbers. By which factor do the calculations grow for one more row? What does that predict for 30 rows?",
        "Two questions need two directions. To calculate a cell you ask what it uses. To react to a change you ask who uses it. Store the second one as well.",
        "Keep a value until something below it changes. When a cell is set, drop its value and the values of everything that depends on it. Do not calculate anything yet.",
        "When a formula is replaced, its old links must go. Otherwise it reacts to cells it no longer uses.",
        "A chain of 5,000 formulas is too deep for recursion. Keep your own list of cells that are being calculated, each with the needed cells that are left.",
        "If you meet a cell that is already being calculated, there is a circle. Every cell on your list leads into it, so all of them get `#CYCLE`. A finished cell that needs a `#CYCLE` cell gets it too, before you run its formula.",
    ],
    notes="""
    In `count.py` the calculations grow by a factor of about 2 per row, not per doubling. For n rows there are 2ⁿ − 2 of them, so 30 rows need about a billion calculations for 58 formulas. Writing down this prediction is part of the task. Remembering values within one question already brings it to 58.

    The rest is about change. The invariant in the solution makes `_forget` cheap: if a formula is already unknown, everything above it is unknown too, so the walk can stop there. Keep an eye on whether the learner can state such an invariant.

    Circles are where fast versions become wrong. A cell that is finished while the circle is still open may be stored with a value that depends on where the question started. The random check asks for cells in random order for this reason. Alternatives: sort the affected formulas topologically and calculate them in order, with the leftovers being the circles.
    """,
    dims=["performance", "correctness", "design", "reliability"],
    questions=[
        ("p1", "`count.py` with today's `sheet.py`: how do the calculations grow when one row is added?", "They about double",
         "A row needs the cell above twice, once directly and once through column B. Each of these starts the whole calculation again.",
         ["By 2 calculations", "They about double", "They grow by a quarter"]),
        ("p2", "A new version calculates each formula once. How many calculations does `count.py` then show for 15 rows?", "28",
         "2 · 15 − 2 = 28 formulas, each calculated once.", ["15", "28", "30", "56"]),
    ],
    change_request="If a recalculated cell gets the same value as before, the cells above it need no calculation at all. Where in your design would you notice that, and what would you have to store?",
    recovery="Keep the original as `slow` in a scratch file. It is correct for small sheets and tells you which of two values is right.",
    failure_injection="Circles are created and broken, formulas are replaced, and a chain of 5,000 formulas goes beyond Python's recursion limit.",
)
