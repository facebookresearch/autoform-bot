- **The audit checks which declarations and modules are the root package's.**
  A declaration counts as the root package's when the first module, in import
  order, that declares it as a constant is a root module. Every module the
  audit loads must have a plain name, and every module it loads from the root
  package's build must be one it was given; otherwise it stops with `the build
  imports M, which is not a plain module name` or `M loads from the root
  package's build, but the audit was not given that module`, both asking for a
  rebuild from a clean checkout. A project set up before this keeps its
  `.github/autoform_audit.py`: delete that file and rerun `autoform init`,
  which writes only missing files, to get it (#909).
