"""Word list, part 1: first programs, Python, C++ and Rust."""
glossary = []


def word(term, plain, example=""):
    glossary.append(dict(term=term, plain=plain, example=example))


word("algorithm", "A finite list of clear steps that turns an input into the wanted output. The same algorithm can be written in any language.",
     "To find the largest number on a page: remember the first one, then compare each later number with the one you remember, and keep the larger.")
word("argument", "The actual value you hand over when you call a function. The name inside the function that receives it is the parameter.",
     "In `round(3.7)` the argument is 3.7.")
word("parameter", "A name in the first line of a function that stands for whatever value the caller will hand over.", """
     ```python
     def area(width, height):      # two parameters
         return width * height

     print(area(3, 4))             # 12
     ```
     """)
word("variable", "A name for a value, so that you can use the value again and give the name a new value later.",
     "`total = 0` creates the name total. After `total = total + 5` the same name stands for 5.")
word("expression", "A piece of code that has a value, such as `2 + 3` or `len(name)`. You can put an expression wherever a value is expected.")
word("statement", "A complete instruction that does something, such as an assignment or a loop. It need not have a value of its own.",
     "`x = 4` is a statement. The `4` inside it is an expression.")
word("string", "A piece of text, stored as a row of characters. Digits inside quotes are text as well.", """
     ```python
     print("4" + "4")              # 44
     ```
     """)
word("integer", "A whole number without a fraction. In Python it can be as large as memory allows, while C++ and Rust integers have a fixed number of bits.")
word("floating-point number", "A number stored with a limited count of binary digits, so most decimal fractions are only close to what you typed.", """
     ```python
     print(1.1 + 2.2)              # 3.3000000000000003
     ```
     """)
word("boolean", "A value that is either true or false. Comparisons produce booleans, and conditions use them.",
     "`age >= 18` is `True` for 18 and `False` for 17.")
word("list", "A row of values with positions that start at 0. You can change its elements and its length.", """
     ```python
     bag = ["key", "phone"]
     bag.append("ticket")
     print(bag[0], len(bag))       # key 3
     ```
     """)
word("tuple", "A fixed row of values that cannot be changed after it is made. That makes it usable as a dictionary key.",
     "A square on a board can be the tuple `(row, column)`.")
word("dictionary", "A collection that stores a value under a key and finds it again by that key. In C++ the counterpart is `std::unordered_map`, in Rust `HashMap`.", """
     ```python
     price = {"tea": 2, "soup": 5}
     print(price["soup"])          # 5
     ```
     """)
word("set", "A collection in which each value occurs at most once. It answers the question whether a value is present very quickly.", """
     ```python
     print(len(set([3, 3, 8])))    # 2
     ```
     """)
word("index", "The position of an element in a row. The first index is 0 in Python, C++ and Rust, so the last one is the length minus 1.")
word("slice", "A part of a row given by a start and an end, where the end is not included. In Python a slice of a list is a copy, in Rust it is a view of the original.", """
     ```python
     print("mountain"[0:5])        # mount
     ```
     """)
word("loop", "Code that is repeated, either once for each element or as long as a condition holds.")
word("iteration", "One pass through the body of a loop. A loop over 10 elements has 10 iterations.")
word("function", "A named piece of code that takes values and can give one back. It lets you say what is done in one place and use it in many.")
word("return value", "The value a function hands back to the line that called it. A Python function without `return` gives back `None`.")
word("scope", "The part of a program in which a name is known. A name created inside a Python function is not known outside of it.", """
     ```python
     def visit():
         guest = "Mina"            # known only in here
         return guest

     print(visit())                # Mina
     ```
     """)
word("exception", "An object that reports a problem and stops the normal flow until some code handles it. Unhandled, it ends the program with a traceback.", """
     ```python
     try:
         n = int("twelve")
     except ValueError:
         n = 0
     print(n)                      # 0
     ```
     """)
word("traceback", "The report Python prints when an exception is not handled. Read it from the bottom: first the kind of error, then the line where it happened, then who called that line.")
word("syntax error", "Code that breaks the grammar of the language, so the program cannot even start. A missing bracket or colon is the usual cause.")
word("module", "A file of code that other files can use. In Python `import math` makes the names of the module `math` available under that name.")
word("library", "Code written to be used by other programs, usually by somebody else. The library that comes with a language is called its standard library.")
word("comment", "Text in the source that the computer ignores. A good one says why the code is as it is, since the code already says what it does.")
word("standard input", "The stream of text a program can read from, normally the keyboard, but it can also be a file or the output of another program.",
     "`input()` reads one line from it. In C++ you use `std::cin`, in Rust `std::io::stdin()`.")
word("standard output", "The stream a program writes its normal results to. Problems belong to a second stream, standard error, so that the two do not mix.")
word("exit code", "A small number a program leaves behind when it ends. 0 means success, and anything else means that something went wrong.")
word("off-by-one error", "A result that is wrong because a loop, position or range starts or ends one step too early or too late.",
     "A fence of 10 metres with a post every metre needs 11 posts, not 10.")
word("edge case", "An input at the border of what is allowed: empty, one element, all equal, the largest size. Mistakes gather there.")
word("pseudocode", "Steps written halfway between English and code. It leaves out the grammar of a language so that you can check the idea first.")
word("mutable", "Able to be changed in place. Lists, dictionaries and sets are mutable in Python, while numbers, strings and tuples are not.")
word("alias", "A second name for the same object. A change made through one name is visible through the other.", """
     ```python
     a = [1, 2]
     b = a
     b.append(3)
     print(a)                      # [1, 2, 3]
     ```
     """)
word("shallow copy", "A new outer container that still shares the inner objects with the original. For a list of numbers that is enough. For a list of lists it often is not.", """
     ```python
     grid = [[0, 0], [0, 0]]
     copy = grid[:]
     copy[0][0] = 9
     print(grid)                   # [[9, 0], [0, 0]]
     ```
     """)
word("comprehension", "A short form that builds a list, set or dictionary from a loop in a single expression.", """
     ```python
     print([n * n for n in range(4)])   # [0, 1, 4, 9]
     ```
     """)
word("generator", "A function that hands out its values one at a time with `yield` and pauses in between. It never needs all values in memory at once.", """
     ```python
     def halves(n):
         while n:
             yield n
             n //= 2

     print(list(halves(20)))       # [20, 10, 5, 2, 1]
     ```
     """)
word("iterator", "An object that gives you the next element each time you ask, and says when there are none left. A `for` loop uses one behind the scenes.")
word("decorator", "A function that wraps another function and is written above it with `@`.",
     "`@functools.cache` above a function makes it remember its earlier answers.")
word("type hint", "A note in Python code about the expected type of a value. Python itself does not enforce it, but editors and checking tools can use it.",
     "`def area(w: float, h: float) -> float:`")
word("virtual environment", "A folder with its own set of installed Python packages, so that two projects can use different versions without disturbing each other.")
word("interpreter", "A program that carries out your source code directly, without producing a separate program file first. `python3` is one.")
word("garbage collection", "Automatic freeing of memory that nothing refers to any more. Python does it for you. C++ and Rust decide at compile time where most objects are released.")
word("compiler", "A program that translates source code into a form the machine can run, and reports many mistakes before the program ever starts.")
word("linker", "The tool that joins separately compiled pieces and libraries into one program. An undefined symbol message comes from here, not from the grammar of your code.")
word("static typing", "Checking the types of values before the program runs, as C++ and Rust do. Python checks types while the program runs.")
word("pointer", "A value that says where in memory another value is stored. Following a pointer to memory that has been released is a classic C++ fault.")
word("reference", "Another way to reach an existing value without copying it. In C++ it is written `int&`, in Rust `&i32` or `&mut i32`.", """
     ```cpp
     #include <iostream>

     void add_one(int& n) { n += 1; }

     int main() {
         int count = 4;
         add_one(count);
         std::cout << count << "\\n";   // 5
     }
     ```
     """)
word("call stack", "The pile of functions that have been called and have not finished yet, with their local values. Recursion that goes too deep runs out of it.")
word("heap memory", "The area of memory for values whose size or lifetime is not known in advance. It has nothing to do with the heap that sorts priorities.")
word("undefined behaviour", "An operation for which the C++ standard makes no promise at all, such as reading outside an array or signed overflow. The program may seem to work and break after the next change.")
word("integer overflow", "What happens when a result does not fit into the fixed number of bits. In a Rust debug build it stops the program. In C++ it wraps around for unsigned types and is undefined for signed ones.", """
     ```rust
     fn main() {
         let n: u8 = 250;
         println!("{:?}", n.checked_add(10));    // None
         println!("{}", n.wrapping_add(10));     // 4
     }
     ```
     """)
word("RAII", "A C++ habit in which an object takes a resource when it is created and releases it when it goes out of scope. The release then happens even if an exception is thrown.",
     "`std::lock_guard` locks a mutex in its constructor and unlocks it in its destructor.")
word("move", "Handing over the contents of an object instead of copying them. In Rust the old name can no longer be used. In C++ the old object stays valid, but you should not rely on what it contains.")
word("ownership", "The Rust rule that each value has exactly one owner, and is released when that owner goes out of scope.")
word("borrowing", "Using a Rust value through a reference without owning it. At any moment there may be many readers or one writer, never both.", """
     ```rust
     fn total(v: &[i32]) -> i32 {
         v.iter().sum()
     }

     fn main() {
         let prices = vec![3, 4, 5];
         println!("{}", total(&prices));    // 12
         println!("{}", prices.len());      // 3
     }
     ```
     """)
word("lifetime", "The part of a program during which a value or reference is valid. Rust checks that no reference outlives the value it points to.")
word("template", "C++ code with a placeholder for a type. The compiler writes a separate version for each type you use it with.", """
     ```cpp
     #include <iostream>

     template <typename T>
     T larger(T a, T b) { return a < b ? b : a; }

     int main() {
         std::cout << larger(3, 8) << "\\n";        // 8
         std::cout << larger(2.5, 1.5) << "\\n";    // 2.5
     }
     ```
     """)
word("trait", "A named set of abilities that a Rust type can provide. A function can ask for any type with a certain trait instead of one fixed type.",
     "`T: Ord` means that values of type T can be put in order.")
word("enum", "A type whose values are one of a few named variants. In Rust each variant can carry its own data, and `match` must deal with all of them.")
word("Option", "Rust's type for a value that may be missing: `Some(x)` or `None`. You cannot use the value without deciding what happens when it is absent.")
word("sanitizer", "Extra checks that the compiler builds into a C++ program to catch faults while it runs, such as reading outside an array.",
     "`clang++ -std=c++20 -g -fsanitize=address,undefined main.cpp`")
word("crate", "A Rust library or program that is compiled as one unit. Cargo is the tool that builds crates and fetches the ones you depend on.")
