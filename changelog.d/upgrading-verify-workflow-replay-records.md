- **Verify workflow replay records.** A project set up before this release
  keeps replaying in full on pull requests. To skip what main's last full replay
  covers, replace `.github/workflows/autoform-verify.yml` and
  `.github/autoform_audit.py` together, as for the audit job: the new workflow
  passes the helper `--replay`, which an older helper refuses. The audit job
  now asks for `actions: read`, to find main's record (#PRNUM).
