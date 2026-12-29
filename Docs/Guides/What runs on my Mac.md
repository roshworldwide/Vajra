# What runs on my Mac

**Your programs are real programs.** When you press Run, your code runs on this Mac as you. It can read and change the files you can read and change, and it can use the network. The app does not put it in a sealed box, and it does not claim to.

What the app does to keep accidents small:
- It never runs a program you did not open. Reopening the app shows your code and does not start it.
- A program runs in its own temporary folder, not in your home folder.
- **Stop** ends the program and the programs it started. A program that prints without end is cut off, and one that never finishes is stopped after a time limit.
- It passes only a short list of settings to your program. Passwords and keys in your Terminal setup are not passed on.
- Live running is off for Bash and Zsh, because a half-typed command could delete something.

**Folders from other people.** A folder can contain scripts that run when it is built. The app shows such a folder but runs nothing from it until you press Trust, and you can take the trust back in Settings.

**Languages you add.** An added language is a small file that says which tool to start. The app shows you the exact commands and does nothing with them until you approve.

**The network.** The app itself makes no network connections. It has no accounts, no tracking and no updates in the background. Build tools such as Cargo or npm can download things when a project asks for it. That happens only in folders you trust.

**A good habit:** read a program before you run it, most of all when it came from the internet.
