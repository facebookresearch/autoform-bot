- **The work loop confines its agent and its checks.** `lake build`, the
  statement probe and the profile's commands run the change's own code, and the
  agent runs on a prompt carrying text anyone can write; both ran as the
  operator, with the home holding `~/.config/gh`, `~/.git-credentials`,
  `~/.ssh` and a coding agent's login. Both now run in `bwrap`, else in Linux
  user and mount namespaces with `setpriv`: that home, the temporary
  directories and the session's runtime directory replaced by empty ones, every
  other mount read-only, no capability left, and only the worktree, the
  worker's own directory, Lean's toolchain, the checkout's Git directory and
  the agent's own install bound back. The checks get no network; the agent
  keeps one and a home holding a copy of its backend's login and a
  configuration written again for every run; nothing is written back to the
  operator's own files, so give the loop a key or a long-lived token rather
  than a login that expires. On a machine
  with neither mechanism the loop refuses to start unless `--unconfined-checks`
  and `--unconfined-agent` say otherwise; `--agent-env NAME` and
  `--agent-path PATH` leave an agent what its own deployment needs. Beside
  that: a change touching what decides the build (a `lakefile`,
  `lake-manifest.json`, `lean-toolchain`, `scripts/`, `.lake/`) fails
  verification; every Git call of the loop and of its claim board refuses
  repository hooks and filesystem monitors, names a worktree's Git directories
  as recorded rather than reading its `.git` file, and puts back any setting a
  run changed; a pull request the loop opens has maintainer edits off; and a
  head this state directory has no record of pushing is parked for a person
  rather than built, unless `--allow-unrecorded-heads` says otherwise. The agent's directory is made again
  before every attempt and the checks' before every verification, what only the loop writes lives where no
  sandbox may write, every read or write the loop makes under a path a sandbox could write follows no link,
  the copy into the worktree runs inside the checks' own sandbox, and the loop is a child subreaper, so a
  process a run leaves behind is killed, until none is left, before any of that. A run that judges text
  rather than code works in a directory of its own under the agent's (#870).
