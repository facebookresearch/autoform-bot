- **The work loop checks merge-readiness, reviews and claims with drafts.**
  Each round of `autoform work run` does the first job that applies, of those
  `--only` and `--skip` leave it, one job per round: fix one of the
  loop's pull requests (never while it is in the merge queue; only required
  checks are repaired or waited for, and an approval's text asks for nothing),
  check one, review someone else's, or author a task. A profile, read from the
  base branch's tip unless `--profile` names one, opts in to each new job:
  `[merge] check` runs the project's read-only check from a clean checkout of
  the base branch and, for a fork's approved head that only a maintainer can
  queue, says so in one comment (the loop never queues); `[review] guide` has
  each worker slot claim, one at a time, the oldest pull request nobody but its
  author has engaged with, naming the worker, and review it until it closes
  with a Claude Code agent that has web search and fetch as its only tools,
  posting one review pinned to the head with its verdict line (a Comment review
  where CODEOWNERS names the account); `[pull_request] claim = "draft"` claims
  each task at once with a draft pull request; `[tasks] claim_issues` skips
  tasks that recent open claim issues name. Bare `autoform work`
  (`work dashboard`) shows what each job would do now, and `autoform work
  doctor` checks `gh`, Git, the agents, Lean, the profile and the fork, giving
  each fix. A finite pattern filter refuses outgoing text that looks like a token
  or a private key (#895).
