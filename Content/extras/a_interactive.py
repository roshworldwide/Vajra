"""Six problems in which a program talks to a judge over standard input and output."""
interactive = []

# Shared by all judges. It is pasted in front of each one, so every interactor is a complete program.
BASE = r'''
import random
import sys

rng = random.Random(int(sys.argv[1]))


def stop(code, message):
    print(message, file=sys.stderr)
    sys.exit(code)


def say(*parts):
    try:
        print(*parts, flush=True)
    except OSError:
        stop(1, "Your program ended while the judge was still talking.")


def listen():
    line = sys.stdin.readline()
    if not line:
        stop(1, "Your program ended before it gave its answer.")
    words = line.split()
    if not words:
        stop(2, "An empty line is not a message.")
    return words


def whole(word, low, high):
    if not (word.isascii() and word.isdigit()) or len(word) > 9 or not low <= int(word) <= high:
        stop(2, f"Expected a whole number from {low} to {high}, got {word[:20]!r}.")
    return int(word)
'''


def talk(id, title, limit, statement, judge, starter, solution, wrong, hint):
    interactive.append(dict(id=id, title=title, limit=limit, statement=statement, hint=hint,
                            interactor=BASE.strip("\n") + "\n\n\n" + judge.strip("\n") + "\n",
                            starter=starter.strip("\n") + "\n", solution=solution.strip("\n") + "\n",
                            wrong=wrong.strip("\n") + "\n"))


talk("talk-guess", "Higher or lower", "At most 20 guesses", r'''
The judge has chosen a whole number from 1 to n. Find it with at most 20 guesses.

The conversation:

1. The judge sends one line with `n`, where 1 ≤ n ≤ 1,000,000.
2. You send a line with your guess.
3. The judge answers `higher` if its number is larger than your guess, `lower` if it is smaller, and `correct` if you have found it. After `correct`, end your program.

```text
judge: 10
you:   5
judge: higher
you:   8
judge: lower
you:   6
judge: correct
```

Send every line at once with `print(x, flush=True)`. Without that, your guess may wait inside your own program while the judge waits for you.
''', r'''
n = rng.choice([1, 2, 3, 1000, 999_999, 1_000_000, 1_000_000])
secret = rng.choice([1, n, rng.randint(1, n), rng.randint(1, n)])
say(n)
for turn in range(20):
    words = listen()
    if len(words) != 1:
        stop(2, "Send exactly one number in each line.")
    guess = whole(words[0], 1, n)
    if guess == secret:
        say("correct")
        stop(0, f"Found with {turn + 1} of 20 guesses.")
    say("higher" if secret > guess else "lower")
stop(1, f"20 guesses are used up. The number was {secret}.")
''', r'''
n = int(input())


def ask(guess):
    print(guess, flush=True)
    return input()


answer = ask(1)
# answer is now "higher", "lower" or "correct". How do you go on?
''', r'''
n = int(input())
low, high = 1, n
while True:
    guess = (low + high) // 2
    print(guess, flush=True)
    answer = input()
    if answer == "correct":
        break
    if answer == "higher":
        low = guess + 1
    else:
        high = guess - 1
''', r'''
n = int(input())
low, high = 1, n
while True:
    guess = (low + high) // 2
    print(guess, flush=True)
    answer = input()
    if answer == "correct":
        break
    if answer == "higher":
        low = guess
    else:
        high = guess
''', "Keep the two ends of the range that is still possible. After an answer, the guess itself is ruled out. Try n = 2 by hand, with the number 2.")

talk("talk-coins", "The heavy coin", "Fewest possible weighings", r'''
There are n coins that look the same. One of them is heavier than the others, which all weigh the same. You have a balance with two pans. Find the heavy coin.

The conversation:

1. The judge sends one line with `n` and `w`: the number of coins, 2 ≤ n ≤ 81, and the number of weighings you may use. This is the smallest number that is always enough.
2. To weigh, send `?` and an even number of different coins, such as `? 1 2 7 8`. The first half goes into the left pan, the second half into the right pan.
3. The judge answers `left` or `right` for the heavier pan, or `equal`.
4. Send `!` and the heavy coin, such as `! 7`. Then end your program.

```text
judge: 4 2
you:   ? 1 2
judge: equal
you:   ? 3 4
judge: right
you:   ! 4
```
''', r'''
n = rng.choice([2, 3, 4, 9, 10, 26, 27, 28, 50, 80, 81])
heavy = rng.randint(1, n)
allowed, reach = 0, 1
while reach < n:
    allowed, reach = allowed + 1, reach * 3
say(n, allowed)
used = 0
while True:
    words = listen()
    if words[0] == "!" and len(words) == 2:
        if whole(words[1], 1, n) == heavy:
            stop(0, f"Right, with {used} of {allowed} weighings.")
        stop(1, f"The heavy coin was {heavy}.")
    if words[0] != "?" or len(words) < 3 or len(words) % 2 == 0:
        stop(2, "Send ? with an even number of coins, or ! with one coin.")
    coins = [whole(w, 1, n) for w in words[1:]]
    if len(set(coins)) != len(coins):
        stop(2, "A coin can lie on the balance only once.")
    if used == allowed:
        stop(1, f"All {allowed} weighings are used up. The heavy coin was {heavy}.")
    used += 1
    half = len(coins) // 2
    say("left" if heavy in coins[:half] else "right" if heavy in coins[half:] else "equal")
''', r'''
n, w = map(int, input().split())


def weigh(left, right):
    print("?", *left, *right, flush=True)
    return input()          # "left", "right" or "equal"


result = weigh([1], [2])
print("!", 1, flush=True)   # only a guess so far
''', r'''
n, w = map(int, input().split())
coins = list(range(1, n + 1))
while len(coins) > 1:
    k = (len(coins) + 1) // 3
    left, right, rest = coins[:k], coins[k:2 * k], coins[2 * k:]
    print("?", *left, *right, flush=True)
    result = input()
    coins = left if result == "left" else right if result == "right" else rest
print("!", coins[0], flush=True)
''', r'''
n, w = map(int, input().split())
coins = list(range(1, n + 1))
while len(coins) > 1:
    k = len(coins) // 2
    left, right, rest = coins[:k], coins[k:2 * k], coins[2 * k:]
    print("?", *left, *right, flush=True)
    result = input()
    coins = left if result == "left" else right if result == "right" else rest
print("!", coins[0], flush=True)
''', "The balance has three different answers, not two. Leave some coins on the table. How large should the three groups be so that the largest of them is as small as possible?")

talk("talk-runner-up", "Second place", "n + ⌈log₂ n⌉ − 2 matches", r'''
In a table tennis club with n players, no two are equally strong, and the stronger one always wins. You may arrange matches one after another. Find the second strongest player.

The conversation:

1. The judge sends one line with `n` and `m`: the number of players, 2 ≤ n ≤ 64, and the number of matches you may arrange.
2. To arrange a match, send `? a b` with two different players. The judge answers with the number of the winner.
3. Send `! s` with the second strongest player and end your program.

```text
judge: 3 3
you:   ? 1 2
judge: 2
you:   ? 2 3
judge: 3
you:   ? 1 2
judge: 2
you:   ! 2
```

The third match in the example was a waste. The judge does not mind, but it counts.
''', r'''
n = rng.choice([2, 3, 5, 8, 16, 31, 32, 33, 64])
strength = list(range(n))
rng.shuffle(strength)
allowed = n - 2 + (n - 1).bit_length()
second = strength.index(n - 2) + 1
say(n, allowed)
used = 0
while True:
    words = listen()
    if words[0] == "!" and len(words) == 2:
        if whole(words[1], 1, n) == second:
            stop(0, f"Right, after {used} of {allowed} matches.")
        stop(1, f"The second strongest player was {second}.")
    if words[0] != "?" or len(words) != 3:
        stop(2, "Send ? with two players, or ! with one player.")
    a, b = whole(words[1], 1, n), whole(words[2], 1, n)
    if a == b:
        stop(2, "Nobody can play against themselves.")
    if used == allowed:
        stop(1, f"All {allowed} matches are used up.")
    used += 1
    say(a if strength[a - 1] > strength[b - 1] else b)
''', r'''
n, m = map(int, input().split())


def match(a, b):
    print("?", a, b, flush=True)
    return int(input())


best = 1
for player in range(2, n + 1):
    best = match(best, player)
# best is the strongest player. Who can be second?
print("!", best, flush=True)
''', r'''
n, m = map(int, input().split())


def match(a, b):
    print("?", a, b, flush=True)
    return int(input())


beaten = {p: [] for p in range(1, n + 1)}   # whom has each player beaten?
players = list(range(1, n + 1))
while len(players) > 1:
    winners = players[len(players) // 2 * 2:]   # an odd player out waits
    for a, b in zip(players[0::2], players[1::2]):
        w = match(a, b)
        beaten[w].append(a + b - w)
        winners.append(w)
    players = winners
rivals = beaten[players[0]]
second = rivals[0]
for r in rivals[1:]:
    second = match(second, r)
print("!", second, flush=True)
''', r'''
n, m = map(int, input().split())


def match(a, b):
    print("?", a, b, flush=True)
    return int(input())


players = list(range(1, n + 1))
loser = None
while len(players) > 1:
    winners = players[len(players) // 2 * 2:]
    for a, b in zip(players[0::2], players[1::2]):
        w = match(a, b)
        loser = a + b - w
        winners.append(w)
    players = winners
print("!", loser, flush=True)   # whoever lost the final
''', "The second strongest player loses to one person only. Which players have lost to the champion, and how do you keep that list short?")

talk("talk-moving-target", "The number that will not sit still", "Fewest possible questions", r'''
The judge claims that it has chosen a number from 1 to n. In truth it decides nothing in advance. Before each answer it looks at both possibilities and gives the answer that keeps more numbers open. It never contradicts itself. Pin it down anyway.

The conversation:

1. The judge sends one line with `n` and `q`: 1 ≤ n ≤ 64, and the number of questions you may ask. With q questions it can be done.
2. Send `?` and one or more different numbers, such as `? 2 3 5`. That asks whether the hidden number is one of these.
3. The judge answers `yes` or `no`.
4. Send `! x` when only one number fits all answers, and end your program. If another number still fits as well, the judge will say that it meant that one.

```text
judge: 4 2
you:   ? 1
judge: no
you:   ? 2 3
judge: yes
you:   ! 2
```

This example loses, because 3 also fits the answers.
''', r'''
n = rng.choice([1, 2, 3, 7, 8, 16, 21, 32, 40, 64, 64])
allowed = (n - 1).bit_length()
open_numbers = set(range(1, n + 1))
say(n, allowed)
used = 0
while True:
    words = listen()
    if words[0] == "!" and len(words) == 2:
        x = whole(words[1], 1, n)
        if open_numbers == {x}:
            stop(0, f"Nothing else was possible. You used {used} of {allowed} questions.")
        other = min(open_numbers - {x})
        stop(1, f"{other} also fits all my answers, so I say it was {other}.")
    if words[0] != "?" or len(words) < 2:
        stop(2, "Send ? with at least one number, or ! with one number.")
    asked = [whole(w, 1, n) for w in words[1:]]
    if len(set(asked)) != len(asked):
        stop(2, "Name each number only once.")
    if used == allowed:
        stop(1, f"All {allowed} questions are used up, and {len(open_numbers)} number(s) are still possible.")
    used += 1
    inside = open_numbers & set(asked)
    outside = open_numbers - inside
    if len(inside) != len(outside):
        yes = len(inside) > len(outside)
    else:
        yes = rng.random() < 0.5
    open_numbers = inside if yes else outside
    say("yes" if yes else "no")
''', r'''
n, q = map(int, input().split())


def among(numbers):
    print("?", *numbers, flush=True)
    return input() == "yes"


possible = list(range(1, n + 1))
# Ask questions until one number is left in possible.
print("!", possible[0], flush=True)
''', r'''
n, q = map(int, input().split())
possible = list(range(1, n + 1))
while len(possible) > 1:
    half = possible[:len(possible) // 2]
    print("?", *half, flush=True)
    if input() == "yes":
        possible = half
    else:
        possible = possible[len(half):]
print("!", possible[0], flush=True)
''', r'''
n, q = map(int, input().split())
x = 0
for bit in range(n.bit_length()):       # ask for each binary digit of the number
    group = [k for k in range(1, n + 1) if k >> bit & 1]
    print("?", *group, flush=True)
    if input() == "yes":
        x |= 1 << bit
print("!", x, flush=True)
''', "Luck does not exist against this judge. Whatever you ask, you get the answer that leaves more numbers. Which question makes both answers equally good for you?")

talk("talk-two-glasses", "Two glasses, one hundred floors", "At most 14 drops", r'''
A firm tests a new kind of glass in a building with 100 floors. There is a highest floor s from which a glass survives a fall. From every floor above s it breaks, and from every floor up to s it stays whole and can be used again. s may be 0, when it breaks even from floor 1, and it may be 100. You have two glasses.

The conversation:

1. The judge sends one line with `100 14`: the number of floors and the number of drops you may use.
2. Send `? f` to drop a glass from floor f. The judge answers `whole` or `broken`.
3. After the second `broken` you have no glass left and can only answer.
4. Send `! s` and end your program.

```text
judge: 100 14
you:   ? 50
judge: broken
you:   ? 1
judge: whole
you:   ? 2
judge: broken
you:   ! 1
```
''', r'''
floors, allowed, glasses = 100, 14, 2
safe = rng.choice([0, 13, 99, 100, 98, 89, 79, rng.randint(0, 100), rng.randint(50, 100), rng.randint(50, 100)])
say(floors, allowed)
used = 0
while True:
    words = listen()
    if len(words) != 2 or words[0] not in ("?", "!"):
        stop(2, "Send ? with a floor, or ! with your answer.")
    if words[0] == "!":
        if whole(words[1], 0, floors) == safe:
            stop(0, f"Right, after {used} of {allowed} drops.")
        stop(1, f"The highest safe floor was {safe}.")
    floor = whole(words[1], 1, floors)
    if glasses == 0:
        stop(1, "Both glasses are broken. You can only answer now.")
    if used == allowed:
        stop(1, f"All {allowed} drops are used up. The highest safe floor was {safe}.")
    used += 1
    if floor <= safe:
        say("whole")
    else:
        glasses -= 1
        say("broken")
''', r'''
floors, drops = map(int, input().split())


def survives(floor):
    print("?", floor, flush=True)
    return input() == "whole"


safe = 0
while safe < floors and survives(safe + 1):
    safe += 1
print("!", safe, flush=True)
''', r'''
floors, drops = map(int, input().split())


def survives(floor):
    print("?", floor, flush=True)
    return input() == "whole"


safe, step = 0, drops
limit = floors + 1                    # lowest floor known to break, or one above the roof
while safe < floors:
    floor = min(safe + step, floors)
    if survives(floor):
        safe = floor
        step -= 1                     # one drop is gone, so the next block must be shorter
    else:
        limit = floor
        break
while safe + 1 < limit and survives(safe + 1):
    safe += 1
print("!", safe, flush=True)
''', r'''
floors, drops = map(int, input().split())


def survives(floor):
    print("?", floor, flush=True)
    return input() == "whole"


safe = 0
while safe < floors and survives(safe + 10):   # steps of ten with the first glass
    safe += 10
limit = min(safe + 10, floors + 1)
while safe + 1 < limit and survives(safe + 1):
    safe += 1
print("!", safe, flush=True)
''', "After the first glass breaks, the second must go up floor by floor. If the first glass has already used many drops, that walk must be short. So should all blocks have the same length?")

talk("talk-turned-row", "Where does the row begin?", "At most 17 comparisons", r'''
A row of n different numbers was sorted from small to large. Then somebody cut it once and put the back part in front, so that 1 3 5 7 9 may have become 7 9 1 3 5. The cut may also have been at the very beginning, and then nothing changed. You cannot see the numbers. Find the position of the smallest one.

The conversation:

1. The judge sends one line with `n`, where 1 ≤ n ≤ 100,000.
2. Send `? i j` with two different positions from 1 to n. The judge answers `<` if the number at i is smaller than the number at j, and `>` if it is larger.
3. Send `! p` with the position of the smallest number and end your program.

```text
judge: 5
you:   ? 3 5
judge: <
you:   ? 2 3
judge: >
you:   ! 3
```
''', r'''
n = rng.choice([1, 2, 3, 10, 1000, 65_536, 99_999, 100_000])
first = 1 if rng.random() < 0.4 else rng.randint(1, n)
allowed = 17
say(n)
used = 0
while True:
    words = listen()
    if words[0] == "!" and len(words) == 2:
        if whole(words[1], 1, n) == first:
            stop(0, f"Right, after {used} of {allowed} comparisons.")
        stop(1, f"The smallest number was at position {first}.")
    if words[0] != "?" or len(words) != 3:
        stop(2, "Send ? with two positions, or ! with one position.")
    i, j = whole(words[1], 1, n), whole(words[2], 1, n)
    if i == j:
        stop(2, "Compare two different positions.")
    if used == allowed:
        stop(1, f"All {allowed} comparisons are used up. The answer was {first}.")
    used += 1
    say("<" if (i - first) % n < (j - first) % n else ">")
''', r'''
n = int(input())


def smaller(i, j):
    """Is the number at position i smaller than the one at position j?"""
    print("?", i, j, flush=True)
    return input() == "<"


# Compare the middle with another position. What does the answer rule out?
print("!", 1, flush=True)
''', r'''
n = int(input())


def smaller(i, j):
    print("?", i, j, flush=True)
    return input() == "<"


low, high = 1, n
while low < high:
    mid = (low + high) // 2
    if smaller(mid, high):
        high = mid            # mid to high rises, so the beginning is at mid or before it
    else:
        low = mid + 1         # there is a drop between mid and high
print("!", low, flush=True)
''', r'''
n = int(input())


def smaller(i, j):
    print("?", i, j, flush=True)
    return input() == "<"


low, high = 1, n
while low < high:
    mid = (low + high) // 2
    if mid != 1 and smaller(mid, 1):
        high = mid
    else:
        low = mid + 1         # mid still belongs to the front part
print("!", low, flush=True)
''', "Compare the middle with one end of the range that is still possible. One of the two ends gives a clear answer even when the row was not turned at all.")
