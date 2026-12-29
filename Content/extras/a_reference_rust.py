"""Reference shelf: Rust, edition 2021. Every rust block is a complete program."""
reference = []


def page(id, shelf, title, body):
    reference.append(dict(id=id, shelf=shelf, title=title, body=body))


page("ref-rs-syntax", "Rust", "Rust on one page", r'''
Rust, edition 2021. A single file is built with:

```text
rustc --edition 2021 -O main.rs
./main
```

For anything larger, `cargo new app` makes a project, `cargo run` builds and runs it, `cargo test` runs its tests.

```rust
fn share(total: u32, people: u32) -> u32 {
    total / people // no semicolon: this value is returned
}

fn main() {
    let name = "Mina"; // cannot be changed
    let mut count = 3; // can be changed
    count += 1;
    println!("{name} {count}"); // Mina 4

    let group = if count >= 4 { "big" } else { "small" };
    println!("{}", group); // big

    let mut total = 0;
    for i in 1..=4 {
        if i == 2 {
            continue;
        }
        total += i;
    }
    println!("{}", total); // 8

    let a = [4, 7, 1];
    for (i, x) in a.iter().enumerate() {
        if *x > 5 {
            println!("{} {}", i, x); // 1 7
        }
    }
    println!("{} {}", share(17, 5), a.len()); // 3 3
}
```

| Idea | Rust |
|---|---|
| 0 to n − 1, 0 to n | `0..n`, `0..=n` |
| repeat until `break` | `loop { ... }` |
| choose by value | `match x { 0 => "none", 1..=9 => "few", _ => "many" }` |
| convert between number types | `x as u64`, or `u64::try_from(x)` with a check |
| show a value for debugging | `{:?}` |
| two decimals, width 4 | `{:.2}`, `{:>4}` |

**Three things to know first**

- Names cannot be changed unless you write `mut`.
- `if`, `match` and blocks have a value: their last expression without a semicolon.
- Positions have the type `usize`. An `i32` must be converted before it can be used as a position.

`as` never fails. It cuts off what does not fit: `300 as u8` is 44 and `-1i32 as u32` is 4294967295. Where that would be a fault, use `try_from`.
''')

page("ref-rs-collections", "Rust", "Vec, maps, sets and heaps", r'''
Rust, edition 2021. `Vec` is the growing row, a slice `&[T]` is a view of a row that somebody else owns.

| Need | Type | Cost of the main operations |
|---|---|---|
| a row that grows | `Vec<T>` | `push`, `pop`, `v[i]`: O(1), amortized for push |
| two open ends | `VecDeque<T>` | both ends O(1) |
| lookups by key | `HashMap<K, V>`, `HashSet<T>` | O(1) on average |
| keys in order | `BTreeMap<K, V>`, `BTreeSet<T>` | O(log n) |
| largest next | `BinaryHeap<T>` | `push`, `pop`: O(log n), `peek`: O(1) |

```rust
use std::cmp::Reverse;
use std::collections::{BTreeMap, BinaryHeap, HashMap};

fn main() {
    let mut v = vec![5, 2, 9, 2];
    v.push(7);
    v.sort();
    println!("{:?}", v); // [2, 2, 5, 7, 9]
    v.dedup();
    println!("{:?} {:?}", v.binary_search(&5), v.first()); // Ok(1) Some(2)

    let table = vec![vec![0; 3]; 2];
    println!("{} rows, {} columns", table.len(), table[0].len()); // 2 rows, 3 columns

    let mut count: HashMap<&str, i32> = HashMap::new();
    for w in ["tea", "rice", "tea"] {
        *count.entry(w).or_insert(0) += 1;
    }
    println!("{} {}", count["tea"], count.get("salt").unwrap_or(&0)); // 2 0

    let ordered: BTreeMap<_, _> = count.into_iter().collect();
    println!("{:?}", ordered); // {"rice": 1, "tea": 2}

    let mut heap = BinaryHeap::new();
    for x in [4, 9, 1] {
        heap.push(Reverse(x)); // smallest first
    }
    if let Some(Reverse(x)) = heap.pop() {
        println!("{}", x); // 1
    }
}
```

**Sorting by a rule**

```rust
fn main() {
    let mut p = vec![("Bo", 7), ("Ana", 9), ("Al", 7)];
    p.sort_by(|a, b| b.1.cmp(&a.1).then(a.0.cmp(b.0)));
    println!("{:?}", p); // [("Ana", 9), ("Al", 7), ("Bo", 7)]

    let mut f: Vec<f64> = vec![2.5, 0.5, 1.5];
    f.sort_by(|a, b| a.total_cmp(b));
    println!("{:?}", f); // [0.5, 1.5, 2.5]
}
```

**Watch out**

- `dedup` removes equal neighbours only. Sort first.
- `v[10]` on a short vector stops the program. `v.get(10)` returns `None`.
- The order of a `HashMap` changes from run to run. Use a `BTreeMap` when output must be the same every time.
- `f64` has no `sort()`, because NaN cannot be compared. `total_cmp` gives a complete order.
''')

page("ref-rs-text", "Rust", "String and &str", r'''
Rust, edition 2021. A `String` owns its text and can grow. A `&str` is a view of text stored elsewhere. Take `&str` as a parameter and both kinds can be passed.

| From | To | Code |
|---|---|---|
| `&str` | `String` | `s.to_string()`, `String::from(s)` |
| `String` | `&str` | `&s`, `s.as_str()` |
| text | number | `s.trim().parse::<i32>()`, gives a `Result` |
| number | text | `n.to_string()` |
| text | characters | `s.chars()` |
| text | bytes | `s.bytes()`, `s.as_bytes()` |
| characters | `String` | `.collect::<String>()` |

```rust
fn shout(s: &str) -> String {
    let mut out = s.to_uppercase();
    out.push('!');
    out
}

fn main() {
    let word = String::from("café");
    println!("{} {}", word.len(), word.chars().count()); // 5 4
    println!("{}", shout(&word)); // CAFÉ!
    println!("{:?}", word.chars().nth(3)); // Some('é')

    let back: String = "tram".chars().rev().collect();
    println!("{}", back); // mart

    let numbers: Vec<i32> = "4  7 12".split_whitespace().map(|x| x.parse().unwrap()).collect();
    println!("{:?}", numbers); // [4, 7, 12]

    let line = "size=40";
    if let Some((key, value)) = line.split_once('=') {
        println!("{} {}", key, value); // size 40
    }
    println!("{}", ["a", "b", "c"].join("-")); // a-b-c
    println!("{}", (b'a' + 3) as char); // d
}
```

**No `s[0]`.** Text is stored as UTF-8, where a character takes 1 to 4 bytes, so a position in bytes is not a position in characters. The language refuses the index instead of guessing. `nth(k)` walks from the start and costs O(k). If you need many positions, make a `Vec<char>` once, or use `as_bytes()` when the text is known to be ASCII.

**Slicing by bytes.** `&word[0..3]` is allowed and counts bytes. It stops the program if a border falls inside a character: `&word[0..4]` cuts the é in half.

**Joining.** `a + &b` uses up `a`. `format!("{a}{b}")` leaves both usable. In a loop, use `push_str` on one `String`.
''')

page("ref-rs-results", "Rust", "Option, Result and the question mark", r'''
Rust, edition 2021. A value that may be missing is an `Option<T>`: `Some(x)` or `None`. An operation that may fail gives a `Result<T, E>`: `Ok(x)` or `Err(e)`. You cannot use the inside by accident, because the types differ.

```rust
use std::num::ParseIntError;

fn first_even(v: &[i32]) -> Option<i32> {
    v.iter().copied().find(|x| x % 2 == 0)
}

fn sum_line(line: &str) -> Result<i32, ParseIntError> {
    let mut total = 0;
    for part in line.split_whitespace() {
        total += part.parse::<i32>()?; // on Err: return it to the caller at once
    }
    Ok(total)
}

fn main() {
    match first_even(&[3, 8, 5]) {
        Some(x) => println!("found {}", x),
        None => println!("no even number"),
    }
    println!("{}", first_even(&[1]).unwrap_or(-1));
    println!("{:?}", sum_line("4 5 6"));
    println!("{}", sum_line("4 five").is_err());
    if let Err(e) = sum_line("4 five") {
        println!("{}", e);
    }
}
```

It prints `found 8`, `-1`, `Ok(15)`, `true` and `invalid digit found in string`.

| You want | Code |
|---|---|
| a default | `x.unwrap_or(0)`, `x.unwrap_or_default()` |
| change the inside | `x.map(add_one)`, with a function or a closure |
| a next step that may fail too | `x.and_then(f)` |
| an `Option` from a `Result` | `r.ok()` |
| a `Result` from an `Option` | `x.ok_or("missing")` |
| hand the failure upwards | `r?` |
| stop the program with a message | `r.expect("config must be readable")` |

**When to use `unwrap`.** In a small exercise with guaranteed input it is fine. In a program for other people it turns every surprise into a crash. `expect` with a sentence that says what you relied on is the better version of the same decision.

**The question mark needs a function that returns `Result` or `Option`.** `main` may return `Result<(), Box<dyn std::error::Error>>`, and then `?` works there as well.

**All cases.** `match` must cover every variant. When you add a variant to your own enum, the compiler lists all places that have to change. A catch-all `_` gives up that help.
''')

page("ref-rs-ownership", "Rust", "Ownership and borrowing", r'''
Rust, edition 2021. Three rules explain most messages of the borrow checker.

1. Each value has one owner. When the owner goes out of scope, the value is released.
2. Giving a value away moves it. The old name can no longer be used. Small values such as numbers, `bool` and `char` are copied instead.
3. At any time there may be many shared references `&T`, or one exclusive reference `&mut T`, never both.

```rust
fn length(s: &String) -> usize { s.len() } // looks
fn add_dot(s: &mut String) { s.push('.'); } // changes
fn eat(s: String) -> usize { s.len() } // takes over; released at the end

fn main() {
    let mut note = String::from("tea");
    println!("{}", length(&note)); // 3
    add_dot(&mut note);
    println!("{}", note); // tea.
    let copy = note.clone();
    println!("{}", eat(note)); // 4
    println!("{}", copy); // tea.
}
```

After `eat(note)` the name `note` is gone. Using it again gives error E0382.

| Message | Usual repair |
|---|---|
| E0382, use of moved value | pass `&x`, or `x.clone()` if you need two |
| E0502, cannot borrow as mutable because it is also borrowed as immutable | finish using the first reference before you change the value |
| E0499, cannot borrow as mutable more than once | shorten the first borrow, or use `split_at_mut` for two parts of a slice |
| E0505, cannot move out because it is borrowed | let the reference end first |
| E0597, borrowed value does not live long enough | keep the owner in the outer block, or return the value itself |

**A common case: reading and changing the same vector**

```rust
fn main() {
    let mut v = vec![3, 1, 2];
    let last = v[v.len() - 1]; // copy the number out; no reference is left
    v.push(last * 10);
    println!("{:?}", v); // [3, 1, 2, 20]

    for x in v.iter_mut() {
        *x += 1;
    }
    println!("{:?}", v); // [4, 2, 3, 21]
}
```

**Functions should ask for as little as possible.** `&str` instead of `&String`, and `&[i32]` instead of `&Vec<i32>`. More callers fit, and nothing is lost.

**Graphs and trees.** Links in several directions do not fit the rule of one owner. Store the nodes in a `Vec` and use positions as links. That is short, fast, and accepted at the first try.
''')

page("ref-rs-traps", "Rust", "Traps in Rust", r'''
Rust, edition 2021. The compiler stops many faults. These get through or cost beginners the most time.

**Overflow depends on the build.** With `cargo run` an overflow stops the program. With `--release` it wraps around by default. Say what you mean:

```rust
fn main() {
    let a: i32 = i32::MAX;
    println!("{:?}", a.checked_add(1)); // None
    println!("{}", a.saturating_add(1)); // 2147483647
    println!("{}", a.wrapping_add(1)); // -2147483648
    println!("{}", a as i64 + 1); // 2147483648
}
```

**Subtracting positions.** `usize` has no negative numbers, so `i - 1` at `i = 0` is an overflow, and `v.len() - 1` fails for an empty vector.

```rust
fn main() {
    let v: Vec<i32> = Vec::new();
    println!("{:?}", v.len().checked_sub(1)); // None
    println!("{:?}", v.last()); // None
    println!("{}", 3usize.abs_diff(5)); // 2
}
```

**Negative division** cuts towards zero, as in C++. `rem_euclid` gives the remainder that is never negative.

```rust
fn main() {
    println!("{} {}", -7 / 2, -7 % 2); // -3 -1
    println!("{} {}", (-7i32).div_euclid(2), (-7i32).rem_euclid(2)); // -4 1
}
```

**Iterators do nothing until they are asked.** `v.iter().map(f);` alone runs `f` not once, and the compiler warns about it. End the chain with `collect`, `sum`, `for_each` or a `for` loop.

**`read_line` appends.** It adds to the text already in the `String` and keeps the line end. Call `line.clear()` between lines and `trim()` before `parse`.

**Printing 200,000 lines.** Each `println!` locks the output and writes at every line end. Collect the output in one `String`, or write through a `BufWriter`.

**Shadowing hides a mistake.** `let total = total + x;` inside a loop makes a new `total` that disappears at the end of the turn. Write `total += x;`. A warning about an unused variable is often the only sign.

**Deep recursion.** The main thread has a limited stack, on macOS normally 8 MB. For a path of 10⁶ nodes, use your own stack in a `Vec`.
''')
