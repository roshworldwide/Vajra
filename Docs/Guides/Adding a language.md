# Adding a language

A language is a small JSON file. In **Languages, Add a language from a file…** the app checks it, shows the exact commands, and asks before using it. A file on disk is never active on its own.

```json
{
  "id": "awk", "name": "AWK", "extensions": ["awk"], "fileName": "practice.awk",
  "tools": [{"name": "awk"}],
  "run": ["{tool}", "-f", "{src}"],
  "template": "BEGIN { t = 0; for (n = 1; n <= 5; n++) t += n; print t }\n",
  "fixture": "{ t = 0; for (n = 1; n <= $1; n++) t += n; print t }\n",
  "fixtureInput": "5\n", "fixtureOutput": "15",
  "install": "AWK comes with macOS."
}
```

- `{tool}`, `{src}`, `{exe}` and `{dir}` are filled in by the app. Arguments go straight to the tool. There is no shell, so spaces and quotes in names are safe.
- Add `"build"` for a compiled language, for example `["{tool}", "{src}", "-o", "{exe}"]`, and set `"run"` to `["{exe}"]`.
- `fixture` is the test program. It gets `fixtureInput` and must print `fixtureOutput`. Until it has run on this Mac, the app says "Not tested on this Mac yet".
- Leave out what you do not need. These are required: `id`, `name`, `extensions`, `fileName`, `run`, `template` and `fixture`.
- Ids of built-in languages cannot be replaced.

To build a language into the app, add a line to `builtin` in `Sources/MasteryCore/Languages.swift`, its error format to `Diagnostics.swift` and its colors to `Highlighter.swift`, then run `Scripts/test A13`.
