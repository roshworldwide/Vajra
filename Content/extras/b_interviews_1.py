"""Interviews 1 and 2: questions before code, and questions after a correct answer."""


def o(text, next, note):
    return {"text": text, "next": next, "note": note}


def n(id, say, *options):
    return {"id": id, "say": say, "options": list(options)}


interviews = [
    {
        "id": "int-clarify-streak", "title": "The longest streak", "kind": "Coding, questions first", "start": "start",
        "nodes": [
            n("start", "Here is your task: “Given the days on which somebody practised, return the longest streak.” That is all I have written down. How do you begin?",
              o("I ask how the days are given, whether they are sorted, and whether a day can appear twice.", "forms", "You asked about the three facts that can change the code. Each question has a consequence, and that makes it a good question."),
              o("I say what I understand, with an example: days 3, 4, 5 and 9 give 3.", "example", "An example is the shortest way to find out whether two people mean the same thing. It invites a correction."),
              o("I start to write. Sort the list, walk through it and compare neighbours.", "assumed", "The idea is sound. You also made two decisions silently, and nobody could correct them yet.")),
            n("forms", "The days are whole numbers, counted from some first day. They are not sorted. A day can appear twice, when somebody practises in the morning and in the evening. What else would change your code?",
              o("An empty list. I would return 0. Is that what you want?", "size", "You offered an answer together with the question. The other person only has to nod, and the decision is spoken aloud."),
              o("Nothing else. I sort the days and compare each one with the day before.", "double", "You heard that a day can appear twice, but the plan does not use it yet. Check each answer against the plan before you go on.")),
            n("example", "Yes, that is what I mean. Now take the list `[4, 3, 4, 5]`. What do you expect?",
              o("3. Day 4 is in the list twice, but it is one day.", "size", "You used the meaning of the word *day* and not the length of the list. This settles duplicates and order at the same time."),
              o("4, because there are four entries in a row.", "double", "A common slip: entries are not days. The example found it before any code existed, so it cost ten seconds.")),
            n("assumed", "Let me interrupt you. You wrote `if days[i] == days[i - 1] + 1`, and otherwise the count starts again. My list is `[3, 4, 4, 5]`. What does your code return?",
              o("2. The second 4 starts the count again. I should have asked whether a day can appear twice.", "ask", "You followed your own code honestly, found the fault and named where it came from. That is worth more than a clean first draft."),
              o("3. The list is sorted, so this case is covered.", "double", "Sorting puts equal days next to each other. It does not remove them. Trace the line with real values before you defend it.")),
            n("double", "Let us go through `[3, 4, 4, 5]` together. At the second 4 the difference to its neighbour is 0. What should happen there?",
              o("Neither count nor start again. A difference of 0 leaves the streak as it is.", "size", "You named the third case next to “plus one” and “gap”. Naming all cases is how such a loop becomes right."),
              o("I put the days into a set first. Then the case cannot occur.", "size", "You removed the case instead of handling it. That is often the simpler program, and it costs a second copy of the days."),
              o("I return an error, because such a list is wrong.", "ask", "Refusing bad input can be right. Here the list describes something normal, two sessions on one day, so the rule would punish real users.")),
            n("ask", "A day can appear twice, because people practise twice a day. That is easy to put right. What else do you want to know before you go on?",
              o("Can the list be empty, how long can it get, and can a day be negative?", "size", "You turned one surprise into a short list of things to check. That is a habit you can use in any task."),
              o("Nothing. I repair this case and go on.", "size", "The repair is fine. One hidden decision has just surprised you, so it is a good moment to look for a second one, such as the empty list.")),
            n("size", "Good. For an empty list the answer is 0. A day may appear twice and counts once. The list can have two million entries. Does your plan still work?",
              o("Yes. Sorting takes about 2,000,000 × 21, some 42 million comparisons. That is fine. A set avoids the sorting and needs more memory.", "test", "You gave a number, a conclusion and an alternative with its price. That is a complete answer in three sentences."),
              o("No. Sorting is too slow for two million, so I need another method.", "number", "It is right to think about size. The conclusion came before the calculation, though, and it is wrong here.")),
            n("number", "How did you decide that? Give me a number.",
              o("2,000,000 × 21 is about 42 million comparisons. That is not too slow. I take it back.", "test", "You changed your mind because of a number, in front of somebody. That is a strength, so say it as calmly as you did here."),
              o("I remember that O(n) is better than O(n log n).", "test", "For growing n that is true. It does not say whether this n is a problem. Multiply it out before you reject the simple way.")),
            n("test", "Imagine that your code is written. Which inputs do you run first?",
              o("The empty list, one single day, `[4, 3, 4, 5]`, and two streaks with a gap between them.", "end", "Each input can fail for its own reason. The last one catches a program that only returns the final streak."),
              o("Your example and a large random list.", "end", "The large list tests the time, but you do not know its right answer. Add small lists that you can check by hand, or compare with a slow, obvious version.")),
        ],
        "rubric": [
            "I asked or stated what the input can look like before I relied on it",
            "I used at least one concrete example with its expected answer",
            "I named every case in the comparison, including a difference of 0",
            "I supported my view on speed with a multiplication",
            "My tests contained a case that my first idea would have failed",
        ],
        "exercise": "B03-E02",
    },
    {
        "id": "int-followup-pairs", "title": "It works. What if?", "kind": "Follow-ups after a correct answer", "start": "start",
        "nodes": [
            n("start", "Your function says whether two prices in a list add up to `t`. It walks through the list, looks for the partner in a set, and then adds the current price to the set. It is correct. Why do you look first and add afterwards?",
              o("So that a price cannot be its own partner. For `[5]` and `t = 10` the answer must be no.", "memory", "You explained the order with the smallest input that needs it. Nobody has to take your word for it."),
              o("The order makes no difference.", "order", "It is easy to stop looking at a line once the tests are green. The next question gives you an input to try."),
              o("It is a little faster like this.", "order", "The speed is the same either way. When you are not sure of a reason, say so. A guessed reason is hard to take back.")),
            n("order", "Then let us add first and look afterwards. The list is `[5]`, and `t` is 10. What do we get?",
              o("Yes, although there is only one 5. So the order matters.", "memory", "You tested your own claim and corrected it. This is what the question was for."),
              o("I would add a rule that the partner must have a different value.", "twofives", "That removes this wrong answer. Check whether it also removes a right one.")),
            n("twofives", "Now the list is `[5, 5]`, and `t` is still 10. What does your new rule say?",
              o("No, but yes would be right. I go back to looking first.", "memory", "You saw that the rule was about the value while the problem is about the position. Then you chose the simpler program."),
              o("Yes, because there are two of them.", "memory", "Yes is the right answer to the problem. Your rule gives another one: 5 and 5 are equal, so it says no. Keep apart what should come out and what the code does.")),
            n("memory", "Next change. The list is sorted now, but it is so long that a second copy in a set does not fit into memory. What do you do?",
              o("I put one finger on the smallest price and one on the largest. If the sum is too small the left one moves, if it is too large the right one moves.", "why", "You used the new fact, the sorted order, and gave back the memory. New facts in a follow-up are usually there to be used."),
              o("For each price I search for its partner by halving the list.", "halving", "Correct, and it needs no extra memory. Be ready to say what it costs."),
              o("I keep the set in a file on the disk.", "file", "It would give right answers. You have not used the fact that the list is sorted, and that fact was the gift in this question.")),
            n("file", "Then each lookup may be a trip to the disk. The list has ten million prices. Is there something in the question that you have not used?",
              o("The list is sorted. I can work from both ends without any set.", "why", "You went back to the question and not to your first idea. Rereading it is allowed at any time."),
              o("I would measure the disk first.", "halving", "Measuring is a good reflex. Before you measure, one multiplication shows how far apart the two ideas are.")),
            n("halving", "What does that cost for ten million prices?",
              o("Ten million searches with about 24 steps each, so 240 million steps. Two fingers would need ten million.", "why", "You counted the outer loop too, and then compared with the alternative. The comparison is what makes a number useful."),
              o("About 24 steps, because halving is logarithmic.", "why", "24 steps are right for one search. There is one search for each price, so it is ten million times as much. Say aloud what is inside the loop.")),
            n("why", "With two fingers, on the smallest and the largest price: when the sum is too small, you drop the left price for good. Why is that allowed?",
              o("The right finger is on the largest price that is still possible. If even that is not enough, the left price has no partner at all.", "many", "This is a proof in two sentences. It names what is still possible and why nothing is lost."),
              o("It worked in all my examples.", "small", "Examples are a good start and an honest answer. They cannot show that the dropped price is never needed later.")),
            n("small", "Take `[1, 4, 6]` and `t = 10`. When do you drop the 1, and with whom could it have made a pair?",
              o("1 + 6 is 7, which is too small. 6 was the best partner left, so with 4 the sum is smaller still. The 1 is out for a reason.", "many", "You found the general reason inside a small case. Now replace 1 and 6 by “left” and “right”, and it is the proof."),
              o("I am not sure. I would compare it with a program that tries all pairs, on many small lists.", "many", "A useful step, and a fair thing to say. It can find a mistake. If it finds none, you have good evidence, and the reason is still missing.")),
            n("many", "Last question. The same sorted list, but now 1,000 different values of `t`. What do you do once, and what do you do 1,000 times?",
              o("The list stays sorted. For each `t` I walk through it once with two fingers.", "end", "You separated the work that can be shared from the work that cannot. For ten million prices that is ten billion steps, so ask whether this is fast enough."),
              o("I compute all sums once and look up each `t`.", "end", "The lookup would be fast. Ten million prices have about 50 trillion pairs, so the table is the problem. For 2,000 prices the same idea would be excellent."),
              o("First I ask how long the list is now, because that decides it.", "end", "Good. With 2,000 prices a table of all sums is possible, with ten million it is not. Name both cases while you wait for the answer.")),
        ],
        "rubric": [
            "I explained each line I was asked about with an input that needs it",
            "I used the new fact in each changed question",
            "I counted the whole loop when I stated a cost",
            "I gave a reason why a price can be dropped, or said clearly that I only had examples",
            "I said which size of the input would change my answer",
        ],
        "exercise": "B04-E01",
    },
]
