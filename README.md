# Code Mastery 3.0

A native Mac app for learning to solve hard problems and to build software that lasts. It runs your code as you type, explains what happened, and brings each idea back when you are about to forget it. Everything stays on this Mac.

## Open it
Double-click **Code Mastery.app** in the folder above this one. If you moved or deleted it, build it again from the source, in Terminal:

```bash
"/Users/rosh/Software Development/Code Mastery/Shastra/Scripts/rebuild-and-open"
```

## Your first program, in under a minute
1. Open the app and press **Try a loop**. A five-line program appears on the left.
2. Guess what it will print, then press **See the result**. It prints 15.
3. Change `limit = 5` to `limit = 10`. You do not have to press anything: the answer changes to 55.
4. Break it on purpose. Delete a letter from `print`. Open **Explain** to see what went wrong, then press ⌘Z.

## Reading the screen
- **A fine amber line** joins each result to the line of code that made it.
- **The strip at the bottom** is your program's run. Drag it to go back to any step and see what each value was. ⌥⌘← and ⌥⌘→ do the same from the keyboard.
- **Red** means a mistake, and its line leads to the place. Press **Why this happens** for an explanation.
- To see plain output, turn off **Settings, Tie results to their lines**.

## Your first review
Press **Review** in the sidebar. Finish one lesson first, so there is something to remember. One card appears, you answer from memory, then compare. The **1** beside Review means one card is due. Nothing piles up: at most a short list is shown each day.

## Where things are
| What | Where |
|---|---|
| The app | `Code Mastery/Code Mastery.app` |
| Files you save and lab folders | `Code Mastery/Workspace` |
| Your learning record | `~/Library/Application Support/CodeMastery` |
| This source code | `Code Mastery/Shastra` |
| Your older project, never changed | `Code Mastery/LiveCompiler` |

## More
- [What runs on my Mac](Docs/Guides/What%20runs%20on%20my%20Mac.md): what your programs can do, in plain words
- [Keyboard shortcuts](Docs/Guides/Shortcuts.md)
- [Your first week](Docs/Guides/First%20week.md)
- [Languages: what works here and how to add one](Docs/LanguageSupport.md)
- [Backup, restore and what is stored](Docs/DataAndRecovery.md)
- [When something goes wrong](Docs/Guides/Troubleshooting.md)
- [How the app is built](Docs/Architecture.md), [writing lessons](Content/AUTHORING.md), [adding a language](Docs/Guides/Adding%20a%20language.md)
- [Test results](Docs/TestMatrix.md), [status](Docs/Status.md), [changes](CHANGELOG.md), [licenses](LICENSES.md)
