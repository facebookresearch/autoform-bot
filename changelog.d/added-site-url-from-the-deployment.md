- **`site_url` from the deployment.** The generated `mkdocs.yml` reads
  `site_url` from `SITE_URL`, and the generated Pages workflow fills it from a
  `pages-url` job that runs `actions/configure-pages` with only `pages: read`
  and no checkout, so each deployed page names its canonical URL and
  `sitemap.xml` lists the pages. A pull request's build, or a site whose Pages
  is not enabled yet, builds without one. An existing project gets it by
  writing both files again with `autoform init --force` (#636).
