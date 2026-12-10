- **`site_url` from the deployment.** The generated `mkdocs.yml` reads
  `site_url` from `SITE_URL`, and the generated Pages workflow fills it from a
  `pages-url` job that runs `actions/configure-pages` with only `pages: read`
  and no checkout, so each deployed page names its canonical URL and
  `sitemap.xml` lists the pages. A pull request's build, or a site whose Pages
  is not enabled yet, builds without one. An existing project gets it with two
  edits by hand: the line `site_url: !ENV [SITE_URL, ""]` in `mkdocs.yml`, and
  in its Pages workflow the `pages-url` job, the build job's `needs: pages-url`
  with `!failure() && !cancelled()` in its `if`, and `SITE_URL` from
  `needs.pages-url.outputs.base_url` on the MkDocs step (#636).
