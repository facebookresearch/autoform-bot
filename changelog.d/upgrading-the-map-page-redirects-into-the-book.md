- **The standalone map page redirects into the book.** `dependencies/map/` is
  now a bare stub to the book's root page, where the map shows beside the
  reading. Its script turns a `#result=<id>` or `#part=<id>` link into the
  book's `#node=<id>`; a group the map made inside a part opens that part, and
  a region or one of the map's own holders opens the root page. Old map links
  keep their meaning, not their exact view. The page's own address, history,
  keyboard shortcuts and result pane went with it; the book's map still reads
  `dependencies/map/data/` (#636).
