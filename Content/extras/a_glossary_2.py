"""Word list, part 2: algorithms and engineering."""
glossary = []


def word(term, plain, example=""):
    glossary.append(dict(term=term, plain=plain, example=example))


word("time complexity", "How the number of steps grows when the input grows. It says nothing about seconds until you add the size and the cost of one step.")
word("big O", "A way to write an upper limit for growth that ignores constant factors. Work that grows like n² becomes about four times as large when a large input doubles.",
     "Looking at each of n elements is O(n). Comparing each with every other is O(n²).")
word("brute force", "Trying every possibility. It is often too slow for large inputs, but it is the best judge of a faster method on small ones.")
word("oracle", "A slow program you trust, used to check the answers of a fast one. It should be built on a different idea, or it repeats the same mistake.")
word("invariant", "A statement that is true before a loop starts and stays true after every turn. When the loop ends, it tells you what you have.",
     "While searching for a maximum: `best` is the largest of the elements seen so far.")
word("induction", "A proof in two parts: the statement holds for the smallest case, and if it holds for one size, it holds for the next. Together they cover every size.")
word("counterexample", "One legal input for which a claim is false. A single one is enough to refute the claim, and a million successes do not prove it.")
word("greedy algorithm", "A method that takes the choice that looks best now and never takes it back. It needs a proof, because many such choices lead to a poor end.")
word("divide and conquer", "Split a problem into parts, solve each part, and combine the results. Merge sort is an example.")
word("recursion", "A function that solves a problem by calling itself on a smaller version of it.", """
     ```python
     def digits(n):
         return 1 if n < 10 else 1 + digits(n // 10)

     print(digits(4096))           # 4
     ```
     """)
word("base case", "The smallest version of a recursive problem, answered directly. Without one the calls never end.")
word("dynamic programming", "Solving each smaller question once, storing its answer, and building larger answers from the stored ones.")
word("memoization", "Storing the result of a function call under its arguments, so that the same call is answered from memory the next time.")
word("binary search", "Finding a border in an ordered range by checking the middle and throwing away half. A million candidates take about 20 checks.")
word("monotone", "Only going one way. A yes-or-no question is monotone if, once the answer becomes yes, it stays yes for all larger values. Binary search needs this.")
word("prefix sum", "The running total up to each position. The sum of any block is the difference of two of them.", """
     ```python
     from itertools import accumulate
     p = [0, *accumulate([4, 1, 7])]
     print(p)                      # [0, 4, 5, 12]
     print(p[3] - p[1])            # 8
     ```
     """)
word("sliding window", "A block of neighbouring elements whose ends move forward only. Each element enters once and leaves at most once.")
word("hash function", "A rule that turns a value into a number that looks random. Equal values must always get the same number.")
word("collision", "Two different values with the same hash. A hash table has to compare the values themselves to tell them apart.")
word("stack", "A pile where the last thing put on is the first to be taken off. An undo button works this way.", """
     ```python
     pages = ["home", "news"]
     pages.append("sport")
     print(pages.pop())            # sport
     ```
     """)
word("queue", "A line where the first to arrive is the first to leave. In Python use `collections.deque`, because `pop(0)` on a list moves every other element.")
word("priority queue", "A collection that always gives you the smallest (or largest) element next. It is usually stored as a heap.", """
     ```python
     import heapq
     waiting = [7, 2, 9]
     heapq.heapify(waiting)
     print(heapq.heappop(waiting))   # 2
     ```
     """)
word("graph", "Points, called nodes, and connections between them, called edges. Roads between towns and links between pages are graphs.")
word("tree", "A connected graph without any cycle. With n nodes it always has n − 1 edges, and exactly one path between any two nodes.")
word("degree", "The number of edges at a node. Added up over all nodes, the degrees give twice the number of edges.")
word("connected component", "A largest possible group of nodes in which every node can be reached from every other.")
word("breadth-first search", "Exploring a graph in rings: first everything one step away, then two steps. It finds the path with the fewest edges.")
word("depth-first search", "Exploring a graph by going as far as possible along one path before turning back to the last junction.")
word("topological order", "An order of tasks in which each comes after everything it depends on. It exists exactly when the dependencies contain no cycle.")
word("union-find", "A structure that keeps track of groups that only ever merge, and tells you whether two elements are in the same one. It is also called a disjoint-set union.")
word("Fenwick tree", "A list of partial sums arranged so that both changing one element and summing a beginning take about log n steps.")
word("segment tree", "A tree in which each node summarises a block of the data, so that any range can be answered from a few blocks. It works for any summary that can be computed from two halves.")
word("trie", "A tree of characters in which words with the same beginning share the same path from the root.")
word("modulo", "The remainder after division. Programmers often count modulo a fixed prime so that numbers stay small.", """
     ```python
     print(17 % 5)                 # 2
     print((9 + 5) % 12)           # 2, the hour five hours after nine
     ```
     """)
word("greatest common divisor", "The largest whole number that divides both of two numbers without a remainder.", """
     ```python
     import math
     print(math.gcd(18, 24))       # 6
     ```
     """)
word("permutation", "An arrangement of all elements in some order. There are 3 · 2 · 1 = 6 arrangements of three things.")
word("subarray", "A block of neighbouring elements. In `[4, 7, 1]` both `[4, 7]` and `[7, 1]` are subarrays, `[4, 1]` is not.")
word("subsequence", "What is left after you delete any elements and keep the order of the rest. `[4, 1]` is a subsequence of `[4, 7, 1]`, `[1, 4]` is not.")
word("bit mask", "A whole number whose bits are used as a row of yes-or-no switches. With n switches, the numbers from 0 to 2ⁿ − 1 are all possible sets.")
word("amortized cost", "The average cost of an operation over any long series, counting a rare expensive one together with the cheap ones that paid for it. It is a guarantee, not a matter of luck.")
word("expected value", "The average result over all outcomes, each weighted by its probability. For a fair die it is 3.5, a number no die ever shows.")
word("API", "The agreed way in which one piece of software uses another: the names, the inputs, the outputs and what happens on failure.")
word("refactoring", "Changing how code is built without changing what it does. Tests before and after show that the behaviour stayed the same.")
word("unit test", "A small automatic check of one piece of code on its own, with a fixed input and an expected result.")
word("regression test", "A test written for a fault that has been repaired, so that the same fault cannot return unnoticed.")
word("thread", "One line of execution inside a program. Threads of the same program share its memory, which makes them quick to talk to and easy to get wrong.")
word("race condition", "A fault that depends on which of two activities happens to be first. It can stay hidden for months, because most orders work.")
word("lock", "An object that only one thread can hold at a time. It protects data that must not be changed by two threads at once.")
word("deadlock", "Two or more activities that each hold something the other needs, so none can go on. Taking locks always in the same order prevents it.")
word("latency", "The time one request takes from start to finish. Slow outliers matter to people, so it is reported as a percentile and not only as an average.")
word("throughput", "How much work is finished per second. A system can have a high throughput and still make each single request wait.")
word("cache", "A nearby copy of something that is expensive to fetch or compute. The hard part is knowing when the copy is out of date.")
word("idempotent", "Having the same effect whether it is done once or several times. Setting a price to 5 is idempotent, raising it by 5 is not.")
word("transaction", "A group of database changes that takes effect completely or not at all.")
word("primary key", "The column, or group of columns, whose value identifies one row of a table. No two rows may share it.")
word("schema", "The description of a database: its tables, their columns and types, and the rules the data must obey.")
word("migration", "A planned change to the schema or to stored data. It has to work while old data, and often old programs, still exist.")
word("version control", "A tool that records the history of a set of files, who changed what and why, and lets several people work at once. Git is the most widely used one.")
word("commit", "One recorded step in the history of a project, with a message that explains it. A good one contains a single idea.")
word("merge conflict", "What you get when two branches changed the same lines and the tool cannot decide which version is meant. A person has to choose.")
word("dependency", "Code from elsewhere that your program needs. Every one brings features, and also updates, faults and a licence.")
word("timeout", "A limit on how long to wait for an answer. When it passes, you know only that no answer came, not whether the work was done.")
word("backpressure", "A way for a busy part of a system to tell the parts before it to slow down, instead of letting a queue grow without end.")
word("feature flag", "A switch that turns a new behaviour on or off without installing a new version. It makes a careful start and a quick way back possible.")
word("technical debt", "Work you postponed by choosing the quick way. It costs a little extra with every later change, until somebody pays it off.")
