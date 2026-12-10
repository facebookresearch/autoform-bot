- **The audit checks which declarations and modules are the root package's.**
  A declaration counts as the root package's when the first module, in import
  order, that declares it as a constant is a root module; a name a module
  declares only for the compiler does not count. Every module the audit loads
  must have a plain name, and every module it loads from the root package's
  build must be one it was given; otherwise it stops with `the build imports
  M, which is no plain module name` or `the build loads M from the root
  package's build, but the audit was not given that module`, both asking for
  a rebuild from a clean checkout (#909).
