- **The work loop queues, reviews and claims with drafts.** Each round of
  `autoform work run` does the first job that applies, of those `--only` and
  `--skip` leave it, and ends with its first write: fix one of the loop's pull
  requests (never while it is in the merge queue; only required checks are
  repaired or waited for, and an approval's text asks for nothing), queue one,
  review someone else's, or author a task. A profile opts in to each new job:
  `[merge] check` runs the project's read-only check from a clean checkout of
  the base branch, `[merge] command` queues only on its READY for a branch in
  the repository, and otherwise an approved head that only a maintainer can
  queue is handed off in one comment; `[review] guide` has each worker slot claim,
  one at a time, the oldest pull request nobody but its author has engaged with,
  naming the worker, and review it until it closes with
  a Claude Code agent that has web search and fetch as its only tools, posting
  one review pinned to the head with its verdict line (a Comment review where
  CODEOWNERS names the account); `[pull_request] claim = "draft"` claims each
  task at once with a draft pull request; `[tasks] claim_issues` skips tasks
  that open claim issues name. Bare `autoform work` (`work dashboard`) shows what
  each job would do now, and `autoform work doctor` checks `gh`, Git, the
  agents, Lean, the profile and the fork, giving each fix. Text that looks like
  a token or a private key is never posted (#870).
