"""An optional plan for 28 days. It builds working habits and promises no rating."""
plan = []


def day(n, title, solve="", build="", check="", items=()):
    plan.append(dict(id=f"plan-{n:02}", title=f"Day {n}. {title}", solve=solve, build=build, check=check, items=list(items)))


day(1, "Predict before you run", "Do the first two lessons and their exercises. Write each prediction down before you press Run.",
    "Make a program that shows the menu of a small café, one dish on each line.",
    "Move one line and predict the new order. If prediction and output agree three times in a row, you are done.",
    ["B00-L01", "B00-E01", "B00-L02", "B00-E02"])
day(2, "Values with names", "Read numbers from input and trace a swap with a table.",
    "Ask for hours and minutes on two lines and show how many minutes that is altogether.",
    "Explain why `a = b` followed by `b = a` does not swap. The table must show the moment the old value disappears.",
    ["B00-L03", "B00-E03", "B00-L04", "B00-E04"])
day(3, "Decide and repeat", "Learn conditions and the counting loop, then solve the water mark and the lift doors.",
    "Combine both: count down from n, and show the word soon beside the last three numbers.",
    "Run it with n = 5, 3 and 0. Count the lines that say soon. Is 0 one of the last three? Decide, and write the decision as a comment.",
    ["B00-L05", "B00-E05", "B00-L06", "B00-E06"])
day(4, "Rest", check="Nothing is due. This day off belongs to the plan, so you are not behind.")
day(5, "Totals and rows", "Practise counters, running totals and positions in a list.",
    "Write a program that reads the steps you walked on several days and shows the total and the number of days above 8,000.",
    "Give it one day, then a day with exactly 8,000 steps. Say which of the two results a careless `>=` would change.",
    ["B00-L07", "B00-E07", "B00-L08", "B00-E08"])
day(6, "Functions and first errors", "Return values from a function, and find the first wrong state in a short program.",
    "Turn the step counter into a function that receives a list and returns both numbers.",
    "Call it with `[]`. If it crashes, find the first line whose state is not what you expected, and repair only that line.",
    ["B00-L09", "B00-E25", "B00-L10", "B00-E26"])
day(7, "Move a boundary", "Repair one program and break another. Both go wrong at a boundary.",
    "Pick your best program of the week. Write three `assert` lines for the function in it.",
    "Change one boundary in the function. At least one assert must stop the program. If none does, write the fourth test, the one that notices.",
    ["B00-E10", "B00-E11"])
day(8, "Read the contract", "Learn how to read input exactly as described and print nothing extra.",
    "Take an earlier program and remove every friendly message such as Enter a number. Compare its output with the expected output, character by character.",
    "Give it input with extra spaces at the end of a line. The answer must stay the same.",
    ["B01-L01", "B01-E02"])
day(9, "Groups and leftovers", "Practise quotient and remainder, and help the bus that leaves someone behind.",
    "Turn the program from day 2 around: read a number of minutes and show hours and minutes, with `//` and `%`.",
    "Test 59, 60 and 61. Then write down what `-1 // 60` gives in Python before you run it, and why.",
    ["B01-L02", "B01-E03", "B01-E09"])
day(10, "Repair a small parser", "Walk through text one character at a time.",
    "A colleague reads `name=value` pairs with `dict(p.split('=') for p in line.split(' '))` and reports a crash for the line `a=1  b=2`, which has two spaces in the middle. Reproduce the crash, then repair the line.",
    "Name the first wrong value: the list after `line.split(' ')` contains an empty text. Add a test for two spaces and one for an empty line, and keep both.",
    ["B01-L04", "B01-E05"])
day(11, "Rest", check="If you want to do something, tell someone what a loop does, without a computer. Otherwise do nothing with a clear conscience.")
day(12, "The best so far", "Keep a running best, and break the maximum finder with your own input.",
    "Extend the week of temperatures: show the largest drop from an earlier day to a later one.",
    "Try a week in which it only gets warmer. The answer should be 0, or the message you chose, but never a rise reported as a drop.",
    ["B01-L05", "B01-E06", "B01-E10"])
day(13, "Rules and tests", "Express a rule with and, or, not. Then learn how to choose tests that can fail.",
    "Write a function that says whether two bookings of the same room clash. One booking may start at the moment the other ends.",
    "Write one test for each way two bookings can lie: apart, touching, partly over each other, one inside the other. Four tests, four different reasons.",
    ["B01-L03", "B01-E04", "B01-L07", "B01-E08"])
day(14, "Look back, half a day", "Open Mistakes and choose one entry from the last two weeks. Solve that exercise again from an empty editor. If the list is empty, repair the program that takes every letter for a vowel.",
    "Write the regression test that would have caught the mistake on the first day.",
    "Say where the first wrong state was, in one sentence with a line number and a value. If you cannot, trace it once more. That is the skill of these seven days.",
    ["B01-E11"])
day(15, "Count without searching", "Replace a search by one box for each value.",
    "Write two versions of how many times does each number from 1 to 100 appear: one that calls `list.count` a hundred times, and one with a list of counters.",
    "Both must agree on a list you make with `random.seed(1)`. Then count how many elements each version touches for 1,000 numbers: about 100,000 against 1,000.",
    ["B02-L02", "B02-E02"])
day(16, "Estimate first", "Learn to count steps from the limits in a statement.",
    "Time both versions of yesterday with 1,000, 10,000 and 100,000 numbers. Use `time.perf_counter()` and take the best of three runs.",
    "Before you measure, write down the factor you expect between two sizes. If the measurement disagrees, find out why before you go on.",
    ["B02-L08", "B02-E08"])
day(17, "Remember what you saw", "Use a dictionary when the values are too large or too strange for boxes.",
    "Count the words of a text you paste into the program, and show the three most frequent.",
    "Run it on `a b a B`. Decide whether a and B belong together, and write a test for your decision.",
    ["B03-L01", "B03-E01"])
day(18, "Rest", check="No exercise today. Reviews that become due will wait, and none of them expires.")
day(19, "Slow and fast, side by side", "Answer many range totals with one subtraction each.",
    "Keep the slow version, which adds the numbers for every question. Run both on 200 small random lists and compare the answers.",
    "The first difference you find is the most valuable result of the day. If there is none, name one input that your random lists could never have produced.",
    ["B03-L05", "B03-E05"])
day(20, "Store it and find it again", "Learn how a table can refuse nonsense.",
    "Use the `sqlite3` module to store 10,000 made-up purchases in a file and find all purchases of one shop. Measure this with and without an index on the shop column.",
    "Close the program and start it again. The purchases must still be there. Write both times and the number of rows into your notebook.",
    ["E06-L01", "E04-L02"])
day(21, "When fast is not needed", "Learn what a set buys you, and what it costs.",
    "Take your two versions from day 19 and choose one for a list of 50 numbers that is asked about once a day.",
    "Defend the simple version in three sentences: how large the data is, how often it is used, and what would have to change before you switch.",
    ["B03-L02", "B03-E02"])
day(22, "Someone else's code", "Trace a sentence on the screen back to the line that produces it.",
    "Do the reading lab. Change nothing yet. Write down the path of one value through the files.",
    "Predict what one input will show, then compare. A wrong prediction names the file you have to read again.",
    ["E02-L01", "E02-X01"])
day(23, "A short mixed set", "In Learn, open First programs and choose Try three unseen problems. No topics are shown. Start with the one you understand best.",
    "Before each program, write one line with the smallest input and its answer.",
    "Note for each problem when you had the first idea that turned out to be right. Results are private, and an unsolved problem is material for tomorrow.")
day(24, "Study one miss", "Take one problem from yesterday that cost you most. Solve it again without looking at your old program.",
    "Reduce the input that broke your first version until removing anything more makes the failure go away.",
    "Explain what the missing idea was and how you could have noticed it. If all three went well, repeat one with a different method.",
    ["B01-L08"])
day(25, "Rest", check="Sleep on it. Three days are left, and none of them depends on today.")
day(26, "Ship one small change", "Learn how to predict what a change will touch before you make it.",
    "Do the lab in a codebase you have not seen. Make the smallest change that fulfils the request.",
    "The visible checks pass. Then name one behaviour that could have broken, and show how you made sure that it did not.",
    ["E02-L02", "E02-X02"])
day(27, "An old idea on new data", "Choose the lesson from the first ten days that you remember least. Close it, and write its main program from memory.",
    "Use that idea on data from your own life: receipts, bus times, a game score. Write a handover of five lines: what it does, how to run it, what it cannot do, how it was tested, what comes next.",
    "Give the five lines to another person or read them tomorrow. Whoever reads them must be able to run the program without asking you.")
day(28, "Take stock", "Try the second set of three in First programs, if you feel ready for it. If not, choose one review that is due.",
    "Write a page with three headings: what I have shown, what I have not tested, what is still due.",
    "Every line under the first heading needs evidence: a solved problem, a test or a date. Reviews from the last week are still open on purpose, because remembering after a week can only be shown after a week.")
