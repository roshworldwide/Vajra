# Your data: where it is, how to keep it, how to get it back

Everything stays on this Mac. The app has no account, no tracking and no network code of its own.

## Where things are

| What | Where | Can it be rebuilt? |
|---|---|---|
| Your learning record: attempts, reviews, notes, mistakes, open tabs, settings | `~/Library/Application Support/CodeMastery/Profiles/<name>/learner.sqlite` | No. Back this up |
| Files you save and lab folders | `Code Mastery/Workspace` | No. Back this up |
| Lists of what was brought in from other folders | `~/Library/Application Support/CodeMastery/Imports` | No |
| Built programs and run folders | `~/Library/Caches/CodeMastery` | Yes. Settings has a button that empties it |

A file you saved belongs to you as an ordinary file. For everything else, the record is the one true copy.

## Make a backup

**Settings, Backup, Back up…** makes a folder with a complete copy of the record, your notes as readable Markdown, and a list of checksums. The app reads the copy back before it says it worked. It never overwrites an older backup.

**Back up, locked…** puts the same thing in an encrypted disk image made by macOS. Nobody can open it without the password, including you.

A backup does not contain the `Workspace` folder. Copy that folder too, or let Time Machine do it.

## Restore

**Settings, Backup, Restore as a new learner…** checks names, sizes, checksums and the version first. Then it creates a new learner beside the current one. Nothing you have is replaced. Look at the restored learner, and switch to it when you are happy.

## What protects your work

- **Unsaved text** is kept as you type. After a crash or a forced quit it comes back as an unsaved tab.
- **Saving** replaces a file in one step, so a power cut cannot leave half a file.
- **A file changed by another program** is not overwritten. You choose: keep yours, load the other, or keep both.
- **A new version of the app** copies the record before it changes its layout. If the change fails, everything is undone and the copy stays, named `before-migration-…`.
- **A record from a newer version** is left alone, and the app says so.
- **Deleting** learning history, notes or programs asks first. Then the app makes a checked backup in `~/Library/Application Support/CodeMastery/Safety copies`, and only after that does it delete.

## Go back to an earlier version of the app

`Scripts/install` moves the old app to `Previous Builds` and never deletes it. Quit the app, move the current one away and move the older one back. The Thread interface did not change the layout of the record (it is still version 3), so an earlier build that uses version 3 can open it.

## What a problem report contains

Settings shows the full text before you copy it. Your programs, input, notes and name are left out. It goes nowhere unless you send it.

## What was checked, and where

Backup, restore, upgrade and recovery are acceptance groups A11, A31, A41 and A51. See [the test results](TestMatrix.md) for what ran on which machine.
