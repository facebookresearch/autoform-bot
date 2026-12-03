- **A pull request's audit replays only what changed since main.** The verify
  workflow's audit job replayed every root-package declaration through the
  kernel on every run. On pull requests it now skips the root modules that
  main's record of its last full replay covers: a module whose `.olean` bytes,
  root imports and dependencies match the record, and whose root imports the
  record covers too. Main still replays in full, on each push and on a new
  weekly run, and its audit job uploads the record as the
  `autoform-replay-record` artifact. A project with a `lakefile.lean` replays
  in full and keeps no record. Every other check still runs on every module
  (#PRNUM).
