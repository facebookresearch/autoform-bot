- **The verify workflow audits the build in a job of its own.** The audit ran in
  the build job, after `lake build` had run the project's build-time code on the
  same runner, and that code could rewrite the audit's own inputs: its helper,
  the toolchain and the dependencies' builds. The generated
  `autoform-verify.yml` now has two jobs. `compile` builds the project, checks
  the blueprint and statement reviews, and packs the root package's build with
  `lake pack`. The audit job reports as `build`, the check the one job had, and
  fails when `compile` fails; the generated Blueprint Pages job, which also
  reported as `build`, now reports as `build site`. On a fresh runner the audit
  job refuses a symbolic link the commit tracks outside a dependency inside the
  repository; deletes what the commit tracks under `.lake` directories and the
  packages directory `lake-manifest.json` names, where Lake would find a cached
  configuration, package overrides or a dependency's build, and the checkout's
  Lean files, except the top-level `lakefile.lean` and those of a dependency
  inside the repository, so no root module compiles there; installs the Lean
  release `lean-toolchain` names, refusing a path, and runs it without elan; has
  Lake build each module outside the root package that the root package imports;
  and takes from `compile` only the archive, refusing anything else its artifact
  holds, and from the archive only the root package's `.olean` files, which it
  scans and replays as before. A `lakefile.lean`, or a dependency inside the
  repository, still runs on the audit runner. Neither job uses setup-uv's cache.
  On a small Mathlib project the second runner adds about two minutes to a run,
  most of it fetching Mathlib and its build cache again; a dependency outside
  Mathlib's cache compiles on both runners (#888).
