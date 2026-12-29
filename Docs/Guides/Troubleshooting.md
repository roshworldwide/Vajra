# When something goes wrong

| What you see | What to do |
|---|---|
| A language says its tool is missing | Open Languages and choose it. The page says which tool is needed. If you have it somewhere unusual, use **Choose another…** |
| A program never stops | Press **Stop** or ⌘. |
| The app does not start properly | Hold Option while opening it, or run it with `--safe`. Nothing runs live and added languages are switched off. Your work is not touched |
| Text you typed seems lost | Reopen the app. Unsaved text is kept within half a second and comes back as an unsaved tab |
| A file changed outside the app | The app asks: keep yours, load the other, or keep both |
| "Your record could not be opened" | The app opened an empty one beside it. Your old file is still in `~/Library/Application Support/CodeMastery`. Restore your last backup from Settings |
| macOS says the app is damaged or from an unknown developer | It was built on another Mac. Build it here with `Scripts/rebuild-and-open` |

**Go back to the previous version.** `Scripts/install` never deletes an older app. It moves it to `Previous Builds`. Quit Code Mastery, move the current app away, and move the older one back.

**Check the Mac itself.** `Scripts/doctor` lists what is installed and what is missing. It changes nothing.

**Remove the app.** Drag Code Mastery.app to the Trash. Your learning record stays in `~/Library/Application Support/CodeMastery` until you delete that folder too. Make a backup first if you might come back.
