- **A pull request's verify run starts from main's build.** On a pull request,
  the generated `autoform-verify.yml` takes the `lake pack` archive of main's
  push run for the commit it is tested against, or else of main's newest commit
  whose `compile` job passed, and Lake rebuilds only what changed. The modules the pull
  request deleted, renamed or stopped importing are removed before the audit,
  so it reads the modules a build from scratch has. Lake's traces miss some
  inputs, so the pull request builds from scratch when git tracks a file under
  `.lake`, when a file other than a Lean module, the blueprint, Markdown or
  `.github` differs from that commit's, or when its Lean sources use a name on
  a list of reads, such as `include_str` or `IO` (as an executable's
  `Main.lean` does); a read the list misses, or one made through a
  dependency's code, goes unnoticed. It also builds from scratch when the
  archive can't be reused as it is. A push still builds from scratch, and
  keeps its archive for pull requests 7 days in a public repository and 1 day
  in a private one. Finding main's run needs `actions: read`, which
  `blueprint-pages.yml` already has (#854).
