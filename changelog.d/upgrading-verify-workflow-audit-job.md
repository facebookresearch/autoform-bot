- **Verify workflow audit job.** A project set up before this release keeps its
  one-job `.github/workflows/autoform-verify.yml` and its
  `.github/autoform_audit.py`. To take the audit job, delete both, rerun
  `autoform init`, which writes only missing files, and carry over local edits
  such as `LEAN_NUM_THREADS` or the `.ilean` path. A larger runner chosen for
  the kernel replay's memory now belongs on the `audit` job, where the replay
  runs. Replace the two files together: the new workflow calls the helper's new
  `--refuse-symlinks`, `--remove-lake-state`, `--remove-root-sources`,
  `--dependencies` and `--unpack`, which an older helper refuses, though the old
  workflow still runs with the new helper. A ruleset that requires the `build`
  check needs no change, since the audit job reports under that name, as long as
  no other job does: the audit's check appears only once `compile` ends, and
  until then another `build` would meet the requirement alone. The Blueprint
  Pages job did, so add `name: build site` under `jobs.build` in
  `.github/workflows/blueprint-pages.yml`, as `autoform init` now writes it. So
  does the `build` job in the `.github/workflows/lean_action_ci.yml` that
  `lake new` and `lake init` write: give it a `name:` of its own. The new
  `compile` check can be required too. The audit refuses any symbolic link the
  commit tracks: commit the file it points to instead. It keeps the Lean files
  only of a path dependency that the root package's configuration requires, so
  one that only another dependency requires fails the audit if the root package
  imports it, directly or through that dependency: require it from the root
  package too. A project that commits no `lake-manifest.json` fails the audit
  when a direct dependency's `lean-toolchain` is newer than its own: the audit
  runs Lean without elan, so Lake cannot restart under the newer toolchain.
  Commit the `lake-manifest.json` and `lean-toolchain` that `lake update` writes
  (#888).
