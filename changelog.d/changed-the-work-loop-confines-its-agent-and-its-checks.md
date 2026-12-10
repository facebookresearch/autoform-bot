- **The work loop confines its agent and its checks.** `lake build`, the
  statement probe and the profile's commands run in Linux user and mount
  namespaces through `unshare` and `setpriv`, else in `bwrap` where namespaces
  cannot be made without it, and so does the agent: your home, the temporary
  directories and the session's runtime directory replaced by empty ones, every
  other mount read-only, no capability left, and only the worktree, the
  worker's own directory, Lean's toolchain, the checkout's Git directory and
  the agent's own install bound back. The checks get no network; the agent
  keeps one and a home holding a copy of its backend's login and a
  configuration written again for every run. Nothing is written back to your
  own files, so give the loop a scoped API key or a long-lived token of your
  own making, through its backend's variables or `--agent-env`; the loop
  creates none. `--agent-env NAME` and `--agent-path PATH` leave an agent what
  its own deployment needs. Beside that: a change touching what decides the
  build (a `lakefile`, `lake-manifest.json`, `lean-toolchain`, `scripts/`,
  `.lake/`) fails verification; every Git call of the loop and of its claim
  board refuses repository hooks and filesystem monitors, names a worktree's
  Git directories as recorded rather than reading its `.git` file, and puts
  back any setting a run changed; a pull request the loop opens has maintainer
  edits off; and a head this state directory has no record of pushing is
  parked for a person rather than built. The agent's directory is made again
  before every attempt and the checks' before every verification, a run that
  works in a directory under the agent's is never resumed, what only the loop
  writes lives where no sandbox may write, every read or write the loop makes
  under a path a sandbox could write follows no link, the copy into the
  worktree runs inside the checks' own sandbox, and the loop is a child
  subreaper, so a process a run leaves behind is killed, until none is left,
  before any of that (#904).
