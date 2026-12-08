- **Render leaves out what `mkdocs.yml` excludes.** MkDocs builds and copies
  nothing the `exclude_docs` of the project's `mkdocs.yml` matches, yet render
  copied every such file into its output and listed it in `publication.json`, in
  `files`, `directories` and the inventory, as published at a URL the site never
  serves. Render now reads that setting, from the `mkdocs.yml` (or
  `mkdocs.yaml`) beside the blueprint, with the matcher MkDocs uses, and leaves
  such a file out with the inventory reason `mkdocs-excluded`; a folder the
  patterns leave out as a whole is one inventory key, as a top-level
  `templates/` is, so `publication.json` no longer grows with each file in it.
  An article's page stays, since the graph and other pages link to it, and
  `check` and `render` warn, in one warning for all such pages, that MkDocs
  leaves them out. A setting they cannot read or apply, such as one under
  `!ENV`, leaves nothing out, with a warning. With `INHERIT`, only the project's
  own `exclude_docs` applies, and they warn when the project sets none and the
  configuration it inherits sets one, inherits in turn, or cannot be read.
  Autoform now depends on `pathspec` and declares `pyyaml` (#658).
