- **The book moves to `/wiki/`.** Render publishes the vault's `roadmap/` under
  `wiki/`, so each book page's address changes from `roadmap/...` to
  `wiki/...`; the vault folder stays `blueprint/roadmap/`. Each old page address
  is a bare stub that redirects to its page, keeping the fragment when
  JavaScript runs and naming the page in a canonical link, and the old
  dependency pages and `structure.md` became stubs of the same form at
  `dependencies.html`, `dependencies/...html` and `structure.html`. A deep link
  to another file under `roadmap/`, such as a figure or a PDF, no longer
  resolves; link its `wiki/` address. A check or script that reads the built
  site's `roadmap/` folder should read `wiki/`, or `publication.json`'s
  `published` map. MkDocs matches `exclude_docs` against the path it builds,
  so a pattern in `mkdocs.yml` that names `roadmap/` now finds only the stubs
  and leaves the book's files in; write `wiki/` in its place (#636).
- **A vault's own `wiki/` folder stops render.** The book publishes there, so
  `render` refuses a top-level `blueprint/wiki/` in any case, and `check` names
  it as a stop; rename it (#636).
