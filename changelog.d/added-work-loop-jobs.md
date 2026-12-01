- **The work loop queues, reviews and claims with drafts.** Each round of
  `autoform work run` does the first job that applies, of those `--only` and
  `--skip` leave it: fix one of the loop's pull requests (now never while it is
  in the merge queue, and repairing a failure that took it out), queue one,
  review someone else's, or author a task. A profile opts in to each new job:
  `[merge] command` runs the project's own merge command on a merge-ready pull
  request from a clean checkout of the base branch and records what it reports;
  `[review] guide` has the loop claim the oldest free pull request with a
  comment, review its exact head with an agent that has no credentials, against
  the base branch's guide, and post one review pinned to that head, ending with
  its verdict (a Comment review where CODEOWNERS names the account); and
  `[pull_request] claim = "draft"` claims each task at once with a draft pull
  request, closed again if an older one claims the task. Bare `autoform work`
  (`work dashboard`) shows what each job would do now, and `autoform work
  doctor` checks `gh`, Git, the agents, Lean, the profile and the fork, giving
  each fix (#870).
