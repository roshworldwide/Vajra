"""Reference shelf: C++20 with Apple Clang. Every cpp block is a complete program."""
reference = []


def page(id, shelf, title, body):
    reference.append(dict(id=id, shelf=shelf, title=title, body=body))


page("ref-cpp-syntax", "C++", "C++ on one page", r'''
C++20 with Apple Clang. Build and run a single file with warnings on:

```text
clang++ -std=c++20 -Wall -Wextra -O2 main.cpp -o main
./main
```

**The shape of a program**

```cpp
#include <iostream>
#include <string>
#include <vector>

int share(int total, int people) { return total / people; }

int main() {
    int count = 3;                       // a whole number, 32 bits here
    long long big = 5'000'000'000LL;     // 64 bits
    double price = 2.5;
    const std::string name = "Mina";     // const: cannot change
    auto twice = price * 2;              // auto: take the type of the value

    if (count > 2 && !name.empty()) {
        std::cout << name << " " << twice << "\n";    // Mina 5
    } else {
        std::cout << "none\n";
    }

    for (int i = 0; i < count; ++i) big += i;
    std::cout << big << "\n";                         // 5000000003

    std::vector<int> a = {4, 7, 1};
    for (int x : a) std::cout << x << " ";
    std::cout << share(17, 5) << "\n";
    std::cout << (count == 3 ? "yes" : "no") << "\n";
}
```

| Python | C++ |
|---|---|
| `and`, `or`, `not` | `&&`, `!` for not, and two vertical bars for or |
| `x // y` for positive numbers | `x / y` with whole numbers |
| `True`, `None` | `true`, no direct counterpart, see `std::optional` |
| `if a:` and indentation | `if (a) { ... }` |
| `for x in a:` | `for (int x : a)` |
| `len(a)` | `a.size()` |

**Three things to know first**

- Every name has a fixed type, and a statement ends with a semicolon.
- A local `int` without a starting value holds garbage. Always write `int x = 0;`.
- Passing a vector to a function copies it. Write `const std::vector<int>& a` to read without a copy and `std::vector<int>& a` to change the original.

`#include <bits/stdc++.h>` is not part of the standard and is missing with Apple Clang. Include the headers you use.
''')

page("ref-cpp-vector", "C++", "vector, string and array", r'''
C++20. `std::vector` is the container to reach for first: elements side by side in memory, with a length that can grow.

| Task | Code | Cost |
|---|---|---|
| n zeros | `std::vector<int> a(n);` | O(n) |
| n copies of 7 | `std::vector<int> a(n, 7);` | O(n) |
| rows and columns | `std::vector<std::vector<int>> g(r, std::vector<int>(c));` | O(r · c) |
| add, remove at the end | `a.push_back(x)`, `a.pop_back()` | O(1), amortized for adding |
| first, last | `a.front()`, `a.back()` | O(1) |
| insert or erase in the middle | `a.insert(it, x)`, `a.erase(it)` | O(n) |
| room in advance | `a.reserve(n)` | at most one move of everything |

```cpp
#include <iostream>
#include <string>
#include <vector>

int main() {
    std::vector<int> a = {5, 8, 2};
    a.push_back(9);
    std::cout << a.size() << " " << a.back() << "\n";       // 4 9
    a.erase(a.begin() + 1);                                  // removes the 8
    std::erase_if(a, [](int x) { return x % 2 == 0; });      // C++20
    std::cout << a.size() << " " << a[0] << "\n";           // 2 5

    std::string s = "harbour";
    std::cout << s.substr(0, 3) << " " << s.size() << "\n"; // har 7
    std::cout << s.find("bo") << "\n";                      // 3
    std::cout << (s.find("zz") == std::string::npos) << "\n"; // 1
    std::cout << s.starts_with("har") << "\n";              // 1
    std::cout << std::stoi("42") + 1 << std::to_string(7) << "\n"; // 437
}
```

`substr(start, count)` takes a count as its second value, not an end position.

**Size is unsigned.** For an empty vector, `a.size() - 1` is a huge number, not −1. Write loops as `for (std::size_t i = 0; i + 1 < a.size(); ++i)`, or convert once with `int n = static_cast<int>(a.size());`. C++20 also offers `std::ssize(a)`, which is signed.

**Positions are not checked.** `a[10]` on a short vector is undefined behaviour. `a.at(10)` throws `std::out_of_range`. Use `at` while you look for a fault.

**Growing invalidates.** After a `push_back`, older pointers, references and iterators into the vector may point to released memory.

**Fixed size.** `std::array<int, 8>` has its length in the type and lives without an extra allocation. A `std::string` holds bytes, so `size()` of a text with accents is larger than the number of letters.
''')

page("ref-cpp-maps", "C++", "Maps, sets, queues and heaps", r'''
C++20. The ordered containers keep their keys sorted and need O(log n) for each operation, always. The unordered ones use hashing: O(1) on average, O(n) in the worst case.

| Need | Container |
|---|---|
| keys in order, next larger key | `std::map`, `std::set` |
| only lookups | `std::unordered_map`, `std::unordered_set` |
| equal elements several times, in order | `std::multiset` |
| last in, first out | `std::stack`, or a `std::vector` |
| first in, first out | `std::queue`, `std::deque` |
| largest element next | `std::priority_queue` |

```cpp
#include <functional>
#include <iostream>
#include <map>
#include <queue>
#include <set>
#include <string>
#include <vector>

int main() {
    std::map<std::string, int> count;
    for (std::string w : {"tea", "rice", "tea"}) ++count[w];
    for (const auto& [word, n] : count) std::cout << word << n << " ";
    std::cout << count.contains("salt") << "\n";

    std::set<int> s = {10, 20, 30};
    auto it = s.lower_bound(15);                    // first element >= 15
    std::cout << (it == s.end() ? -1 : *it) << "\n";

    std::priority_queue<int> big;                   // largest on top
    std::priority_queue<int, std::vector<int>, std::greater<>> small;
    for (int x : {4, 9, 1}) { big.push(x); small.push(x); }
    std::cout << big.top() << " " << small.top() << "\n";
}
```

It prints `rice1 tea2 0`, then `20`, then `9 1`.

**Watch out**

- `count["salt"]` creates the entry with value 0 if it is missing. Ask with `contains` or `find`.
- `std::lower_bound(s.begin(), s.end(), x)` on a set takes O(n) steps. The member function `s.lower_bound(x)` takes O(log n).
- `erase(value)` on a `multiset` removes every equal element. Remove one with `ms.erase(ms.find(x))`, after checking that it is there.
- `pop()` returns nothing. Read `top()` or `front()` first, and never on an empty container.
- Somebody who knows the standard hash can choose keys that all collide. If inputs may be hostile, use `std::map` or a hash with a random part.
''')

page("ref-cpp-algorithms", "C++", "Sorting, searching and other algorithms", r'''
C++20. The algorithms work on ranges. `std::ranges::sort(a)` takes the whole container, `std::sort(a.begin(), a.end())` takes a begin and an end that is not included.

```cpp
#include <algorithm>
#include <iostream>
#include <numeric>
#include <string>
#include <utility>
#include <vector>

int main() {
    std::vector<int> a = {5, 2, 9, 2};
    std::ranges::sort(a);
    std::cout << a.front() << " " << a.back() << "\n";                 // 2 9

    auto lo = std::ranges::lower_bound(a, 2);        // first >= 2
    auto hi = std::ranges::upper_bound(a, 2);        // first > 2
    std::cout << hi - lo << "\n";                                      // 2

    a.erase(std::unique(a.begin(), a.end()), a.end());   // sorted: drops repeats
    std::cout << a.size() << "\n";                                     // 3

    long long total = std::accumulate(a.begin(), a.end(), 0LL);
    std::cout << total << " " << *std::ranges::max_element(a) << "\n"; // 16 9

    std::vector<std::pair<std::string, int>> p = {{"Bo", 7}, {"Ana", 9}, {"Al", 7}};
    std::ranges::sort(p, [](const auto& x, const auto& y) {
        if (x.second != y.second) return x.second > y.second;          // score falling
        return x.first < y.first;                                      // then name
    });
    std::cout << p[0].first << " " << p[1].first << "\n";              // Ana Al
}
```

| Task | Name | Cost |
|---|---|---|
| sort, keep equal ones in order | `std::stable_sort` | O(n log n), or O(n log² n) without spare memory |
| only the k smallest, in order | `std::partial_sort` | O(n log k) |
| the element at sorted position k | `std::nth_element` | O(n) on average |
| next arrangement | `std::next_permutation` | O(n) for one step |
| turn around, rotate | `std::reverse`, `std::rotate` | O(n) |
| fill with 0, 1, 2, … | `std::iota` | O(n) |
| count, find | `std::count_if`, `std::find_if` | O(n) |

**The rule for comparison functions.** `less(x, x)` must be false. A function that uses `<=` breaks this, and the sort then has undefined behaviour. It may work for years on data without equal elements.

**The type of the starting value decides.** `std::accumulate(..., 0)` adds in `int` and can overflow, even if the elements are `long long`. Write `0LL`.

**All arrangements.** Sort first, then use `do { ... } while (std::next_permutation(...));`. Starting unsorted skips the earlier ones.
''')

page("ref-cpp-ownership", "C++", "References, ownership and moves", r'''
C++20. The question behind most C++ faults is: who releases this object, and who may still be looking at it?

| You write | Meaning |
|---|---|
| `void f(Photo p)` | f gets its own copy |
| `void f(const Photo& p)` | f may look |
| `void f(Photo& p)` | f may change the caller's object |
| `std::unique_ptr<Photo>` | one owner, released when the owner goes |
| `std::shared_ptr<Photo>` | several owners, released with the last one |
| `Photo*` | may look, may be null, owns nothing (by convention) |

```cpp
#include <iostream>
#include <memory>
#include <string>
#include <utility>
#include <vector>

struct Door {
    std::string name;
    explicit Door(std::string n) : name(std::move(n)) { std::cout << "open " << name << "\n"; }
    ~Door() { std::cout << "close " << name << "\n"; }
    Door(const Door&) = delete;
    Door& operator=(const Door&) = delete;
};

int main() {
    auto front = std::make_unique<Door>("front");
    {
        Door cellar("cellar");
    }                                       // closed here, at the end of its block
    std::unique_ptr<Door> now = std::move(front);
    std::cout << (front == nullptr) << "\n";

    std::vector<int> a = {1, 2, 3};
    std::vector<int> b = std::move(a);      // takes over the memory, copies no elements
    std::cout << b.size() << "\n";
}
```

The output is open front, open cellar, close cellar, 1, 3, close front. Local objects are released in the opposite order of their creation, even when an exception is thrown.

**Rules that keep you safe**

- Let containers and smart pointers own memory. New code rarely needs `new` or `delete`.
- Never return a reference, a pointer or a `std::string_view` to a local variable. The variable is gone when the function ends.
- If a class needs its own destructor, it usually needs its own rules for copying and moving as well. Best is to have members that already do the right thing, so that you write none of them.
- After `std::move(x)`, give `x` a new value before you read it. `std::move` itself moves nothing. It only permits the next operation to do so.
''')

page("ref-cpp-traps", "C++", "Traps in C++", r'''
C++20 with Apple Clang. Most of these compile. Turn on `-Wall -Wextra`, and run your tests once with `-fsanitize=address,undefined`.

| You wrote | What happens | Write instead |
|---|---|---|
| `int s = a * b;` for large values | signed overflow, undefined | `long long s = 1LL * a * b;` |
| `for (unsigned i = n - 1; i >= 0; --i)` | an unsigned value is always at least 0, so the loop never ends | `for (int i = n - 1; i >= 0; --i)` |
| `if (x = 5)` | assigns, and is always true | `if (x == 5)` |
| `1 / 2 * 10.0` | 0, because 1 / 2 is whole | `1.0 / 2 * 10` |
| `x & 1 == 0` | read as `x & (1 == 0)` | `(x & 1) == 0` |
| `1 << 40` | too wide for `int`, undefined | `1LL << 40` |
| `std::vector<int> a(5, 1)` and `{5, 1}` | five ones, or the two values 5 and 1 | choose on purpose |
| erasing inside a loop over the same vector | invalid iterator | `std::erase_if` |

**Widths and signs, seen in a program**

```cpp
#include <cstdint>
#include <iostream>
#include <vector>

int main() {
    std::int32_t a = 100'000, b = 100'000;
    std::cout << 1LL * a * b << "\n";                   // 10000000000
    std::cout << static_cast<std::int64_t>(a) * b << "\n"; // 10000000000

    std::vector<int> empty;
    std::cout << (empty.size() - 1 > 1000) << "\n";     // 1, because size() is unsigned

    std::cout << -7 / 2 << " " << -7 % 2 << "\n";       // -3 -1
    std::vector<int> p(5, 1), q{5, 1};
    std::cout << p.size() << " " << q.size() << "\n";   // 5 2
}
```

The product must be widened before the multiplication. `long long s = a * b;` computes in 32 bits first and widens the damage.

**A negative remainder.** `-7 % 2` is −1. For a result from 0 to m − 1 use `((x % m) + m) % m`.

**Comparing signed with unsigned.** In `i < a.size()` a negative `i` turns into a huge number. With `-Wall -Wextra` the compiler points at such lines (`-Wsign-compare`). Do not silence it without thinking.

**Input and speed.** `std::endl` writes a line end and empties the buffer each time. With 200,000 lines that is slow. Use `"\n"`. Do not mix `scanf` with `std::cin` after `std::ios::sync_with_stdio(false)`.

**A result that changes when you add a print line** is a strong sign of undefined behaviour, usually an uninitialised value or a write outside an array. Reach for the sanitizers, not for more print lines.
''')
