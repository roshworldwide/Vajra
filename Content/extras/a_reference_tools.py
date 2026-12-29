"""Reference shelf: reading messages, Git, SQL and debugging."""
reference = []


def page(id, shelf, title, body):
    reference.append(dict(id=id, shelf=shelf, title=title, body=body))


page("ref-tool-traceback", "Tools", "Reading a Python traceback", r'''
Python 3.14. A traceback answers three questions: what went wrong, where, and how the program got there. Start at the last line.

```text
Traceback (most recent call last):
  File "shop.py", line 10, in <module>
    report([("tea", 12, 4), ("rice", 9, 0)])
    ~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "shop.py", line 7, in report
    print(name, unit_price(total, count))
                ~~~~~~~~~~^^^^^^^^^^^^^^
  File "shop.py", line 2, in unit_price
    return total / count
           ~~~~~~^~~~~~~
ZeroDivisionError: division by zero
```

1. **Last line:** the kind of error and a short reason. Something was divided by 0.
2. **The entry above it:** line 2 in `unit_price`, and the marks point at the division.
3. **Further up:** `unit_price` was called from `report`, line 7, and that from line 10.

The error shows up in line 2. The cause is in line 10, where rice has the count 0. Go up the entries until you reach the first one where a value is already wrong. That is where you decide: is the data illegal, or must the function deal with it?

**If the top entries are not yours,** the error passed through a library. Look for the lowest entry with one of your own files. That call usually handed over the wrong thing.

**No program ran at all.** For a `SyntaxError` or `IndentationError` there is only one place, and no list of calls.

| Message | Look for |
|---|---|
| `SyntaxError: expected ':'` | a missing colon after `if`, `for`, `while`, `def` |
| `SyntaxError: '(' was never closed` | the bracket at the marked place |
| `SyntaxError: invalid syntax` at a line that looks fine | something unfinished in the line before |
| `IndentationError: expected an indented block` | the body of the line named in the message |
| `NameError: name 'totl' is not defined. Did you mean: 'total'?` | a spelling slip, or an assignment that never ran |
| `TypeError: can only concatenate str (not "int") to str` | a missing `int()` or `str()` |
| `TypeError: 'NoneType' object is not subscriptable` | a function without `return` |
| `KeyError: 'Tea'` | capitals and spaces in the key |

**Before you change anything,** repeat the failure with the smallest input that still shows it. Keep that input as a test.
''')

page("ref-tool-clang", "Tools", "Reading C++ compiler messages", r'''
C++20 with Apple Clang. Repair the first error, then compile again. Later messages are often echoes of it.

```text
main.cpp:5:35: error: expected ';' at end of declaration
    5 |     std::vector<int> a = {1, 2, 3}
      |                                   ^
      |                                   ;
main.cpp:7:18: error: use of undeclared identifier 'totl'
```

The form is always file, line, column, kind, text. The mark shows the column, and sometimes a suggested insertion below it.

| Message | Meaning and usual repair |
|---|---|
| `use of undeclared identifier 'x'` | a spelling slip, a missing `#include` or `std::`, or a name from an inner block |
| `no viable conversion from 'std::string' to 'int'` | the types do not fit; `std::stoi` turns text into a number |
| `cannot assign to variable 'k' with const-qualified type` | you promised not to change it |
| `reference to non-static member function must be called` | brackets are missing: `s.length()` |
| `no matching function for call to 'f'` | number or types of the arguments differ from every version of f; the notes below say how |
| `invalid operands to binary expression` | the type lacks this operator, such as `<` for your own struct in a sort |
| `Undefined symbols for architecture arm64` | the linker found a declaration without a body, or a file is missing from the command |

**A long message from inside a standard header.** Do not read it from the top. Search for the first line that names your own file. Sorting a `std::list` with `std::sort` produces more than a hundred lines, and all they say is that a list cannot jump to a position.

**Warnings worth treating as errors.** Compile with `-Wall -Wextra`.

- `variable 'total' is uninitialized when used here`: write `int total = 0;`.
- `using the result of an assignment as a condition`: you meant `==`.
- `non-void function does not return a value in all control paths`: one branch forgets its `return`, and the behaviour is undefined if it is taken.
- `comparison of integers of different signs`: decide which type is right.

**It compiles and then crashes.** Build with checks and run again:

```text
clang++ -std=c++20 -g -fsanitize=address,undefined main.cpp -o main
./main
==ERROR: AddressSanitizer: heap-buffer-overflow
READ of size 4
    #0 main main.cpp:7
... is located 0 bytes after 12-byte region
```

Read it like this: line 7 read one `int` directly behind an area of 12 bytes, so behind a vector of three. The loop runs one step too far.
''')

page("ref-tool-rustc", "Tools", "Reading Rust compiler messages", r'''
Rust, edition 2021. The messages are long because they contain the story: what happened, where it started, and often a repair.

```text
error[E0382]: borrow of moved value: `name`
 --> main.rs:4:23
  |
2 |     let name = String::from("Mina");
  |         ---- move occurs because `name` has type `String`, ...
3 |     let other = name;
  |                 ---- value moved here
4 |     println!("{} {}", name, other);
  |                       ^^^^ value borrowed here after move
help: consider cloning the value if the performance cost is acceptable
```

1. The code in brackets. `rustc --explain E0382` prints a page about it, without a network.
2. The arrow line: file, line, column.
3. The marks `^^^^` show the place of the error. The marks `----` show the places that led to it. Read those in the order of the line numbers.
4. `help` is a suggestion that would compile. It need not be what you want. Here a reference, `let other = &name;`, avoids the copy.

| Code | Meaning | First thing to try |
|---|---|---|
| E0308 | mismatched types | look at expected and found, then convert or repair the type |
| E0382 | used after it was moved | lend it with `&` |
| E0384 | assigned twice without `mut` | add `mut` if the change is intended |
| E0277 | a trait is missing, such as an index of type `i32` | use `usize` for positions |
| E0425 | the name is not known | spelling, or a missing `use` |
| E0432 | an import cannot be found | the path after `use` |
| E0499, E0502 | two borrows that exclude each other | end the first borrow earlier |
| E0599 | no such method for this type | a missing `use` for a trait, or a wrong type earlier |

**The program you wanted, repaired**

```rust
fn main() {
    let name = String::from("Mina");
    let other = &name;
    println!("{} {}", name, other); // Mina Mina

    let v = vec![1, 2, 3];
    let i: i32 = 1;
    println!("{}", v[i as usize]); // 2
}
```

**When it compiles and then panics,** the message names the line: `index out of bounds: the len is 3 but the index is 3`. Run it once more with `RUST_BACKTRACE=1` in front of the command to see the calls that led there.

**Warnings are findings.** An unused variable, an unused result or code that is never reached often points at the real mistake.
''')

page("ref-tool-git", "Tools", "Git for daily work", r'''
Git keeps snapshots of a folder. A change passes three places: your files, the staging area (what the next commit will contain), and the history.

| You want to | Command |
|---|---|
| see what has changed | `git status`, `git diff` |
| see what the next commit contains | `git diff --staged` |
| choose changes piece by piece | `git add -p` |
| record them | `git commit -m "Reject bookings that end before they start"` |
| read the history | `git log --oneline --graph` |
| see one commit | `git show <commit>` |
| find out who last changed each line, and in which commit | `git blame <file>` |
| start a branch and go there | `git switch -c shorter-receipt` |
| go back | `git switch main` |
| bring a branch in | `git merge shorter-receipt` |

**Undoing, from harmless to dangerous**

| Situation | Command | What is lost |
|---|---|---|
| staged by mistake | `git restore --staged <file>` | nothing |
| a wrong commit that others may already have | `git revert <commit>` | nothing, it adds a new commit that undoes the old one |
| a slip in the last commit, not shared yet | `git commit --amend` | the old version leaves the visible history |
| throw away changes in a file that were never committed | `git restore <file>` | that work, for good |

`git reflog` lists where your branch pointed before. It often brings back a commit that seems lost. It cannot bring back changes that were never committed.

**A merge conflict** marks both versions in the file:

```text
<<<<<<< HEAD
price = 5
=======
price = 6
>>>>>>> shorter-receipt
```

Understand why each side changed the line. Write the version that is right, which may be neither. Remove the three marker lines, run the tests, then `git add` the file and `git commit`.

**Finding the commit that broke something**

```text
git bisect start
git bisect bad
git bisect good <a commit that worked>
git bisect run python3 test_price.py
git bisect reset
```

Git halves the range each time. The test program must exit with 0 when all is well and with a code from 1 to 124 when not. Among 1,000 commits this takes about 10 tests.

**A useful commit** contains one idea, passes the tests, and says why. The first line is short. The reason goes below it, after an empty line.

**Never commit** passwords, keys or private data. Deleting them in a later commit does not remove them from the history. A key that has been shared must be replaced.
''')

page("ref-tool-sql", "Tools", "SQL basics", r'''
Checked with SQLite, which comes with Python 3.14 as the module `sqlite3`. Other databases differ in types and details.

```sql
CREATE TABLE shop (id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE);
CREATE TABLE purchase (
    id INTEGER PRIMARY KEY,
    shop_id INTEGER NOT NULL REFERENCES shop(id),
    cents INTEGER NOT NULL CHECK (cents > 0),
    note TEXT
);
INSERT INTO shop (id, name) VALUES (1, 'Bakery'), (2, 'Books'), (3, 'Bikes');
INSERT INTO purchase (shop_id, cents, note)
VALUES (1, 350, NULL), (1, 500, 'cake'), (2, 1200, NULL);

SELECT cents, note FROM purchase WHERE cents >= 500 ORDER BY cents DESC LIMIT 10;
-- => [(1200, None), (500, 'cake')]

SELECT s.name, COUNT(p.id), SUM(p.cents)
FROM shop AS s JOIN purchase AS p ON p.shop_id = s.id
GROUP BY s.id ORDER BY s.name;
-- => [('Bakery', 2, 850), ('Books', 1, 1200)]

SELECT s.name, COUNT(p.id)
FROM shop AS s LEFT JOIN purchase AS p ON p.shop_id = s.id
GROUP BY s.id HAVING COUNT(p.id) = 0;
-- => [('Bikes', 0)]

UPDATE purchase SET note = 'bread' WHERE id = 1;
SELECT note FROM purchase WHERE id = 1;
-- => [('bread',)]
```

**How a question is evaluated:** `FROM` and `JOIN`, then `WHERE`, `GROUP BY`, `HAVING`, `SELECT`, `ORDER BY`, `LIMIT`. That is why `WHERE` cannot use a count and `HAVING` can.

| Need | Write |
|---|---|
| only rows with a partner | `JOIN` |
| keep rows without a partner | `LEFT JOIN`, and count a column of the right table |
| missing value | `IS NULL`, never `= NULL` |
| different values | `SELECT DISTINCT name` |
| a fixed order | `ORDER BY`; without it any order is allowed |

**From Python: use placeholders.** Never build a statement by joining text from outside. A name with a quote in it breaks the statement, and a hostile one changes its meaning.

```python
import sqlite3
db = sqlite3.connect(":memory:")
db.execute("PRAGMA foreign_keys = ON")       # SQLite checks references only if asked
db.execute("CREATE TABLE guest (name TEXT NOT NULL)")
with db:                                     # commit at the end, undo everything on an error
    db.execute("INSERT INTO guest VALUES (?)", ("O'Neil",))
print(db.execute("SELECT name FROM guest WHERE name = ?", ("O'Neil",)).fetchall())   # [("O'Neil",)]
```

**Making it faster.** `EXPLAIN QUERY PLAN SELECT ...` shows whether SQLite scans the whole table or uses an index. `CREATE INDEX purchase_shop ON purchase(shop_id);` helps questions about one shop. Every index also costs space and slows down each change.

**Before an `UPDATE` or `DELETE`,** run a `SELECT` with the same `WHERE` and look at the rows.
''')

page("ref-tool-debug", "Tools", "Debugging checklists", r'''
Work through the list that fits what you see. Change one thing at a time and write down what you expect before each run.

**Always first**

1. Can you repeat it? Note the exact input and command.
2. Is the program you run the one you edited?
3. Make the input smaller while the failure stays.
4. Say what you expected and what you got, with values.
5. Find the first moment at which a value is wrong. Everything after that is a consequence.

**Wrong answer**

- Did you read the input correctly? Print it back.
- Smallest input, all equal, already sorted, sorted the other way, largest values.
- Is the boundary included or not? Check the first and the last turn of each loop.
- Does something keep its value from the previous case?
- C++ and Rust: could a product or sum exceed the type?
- Is the idea wrong, and not the code? Compare it with a slow and certain solution.

**Too slow**

- How often does the innermost line run for the largest input? Count, do not guess.
- Double the input. Twice the time means linear, four times means quadratic.
- Look for hidden loops: `in` on a list, slices, copies as arguments, `pop(0)`.
- Measure before you change. The slow line is often not the one you suspect.

**Works here, fails there**

- An uninitialised value, or a write outside an array (C++)?
- An order that is not promised: a set, a hash table, a query without `ORDER BY`?
- Another version, another working folder, another line end or encoding?
- Time, time zone or random numbers?

**Compare with a slow solution automatically**

```python
import random

def fast(a):                       # largest sum of a block, at least one element
    best = here = a[0]
    for x in a[1:]:
        here = max(x, here + x)
        best = max(best, here)
    return best

def slow(a):
    n = len(a)
    return max(sum(a[i:j]) for i in range(n) for j in range(i + 1, n + 1))

rng = random.Random(7)             # a fixed seed makes every failure repeatable
for case in range(2000):
    a = [rng.randint(-5, 5) for _ in range(rng.randint(1, 7))]
    if fast(a) != slow(a):
        print("differs:", a, fast(a), slow(a))
        break
else:
    print("2000 small cases agree")   # 2000 small cases agree
```

Small inputs with small values are the most useful, because ties and special cases happen often in them. Agreement is evidence, not proof.

**When you are stuck,** explain the program aloud, line by line, to somebody or to nobody. Say what each line does, not what it should do. Then take a break. The next idea is often a question you had not asked.

**When it is repaired,** add the small input as a test, and ask whether the same mistake lives in another place.
''')
