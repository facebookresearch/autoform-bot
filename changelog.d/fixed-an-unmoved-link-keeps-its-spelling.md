- **An unmoved link keeps its spelling.** Render rewrote a relative link
  whose destination was percent-encoded even when its file had not moved,
  decoding it: `[doc](my%20doc.pdf)` became `[doc](<my doc.pdf>)`, which the
  raw HTML check reads as a tag, so the whole page was shown as typed, and
  `%23` in a file name became a fragment. A link or image whose file is where
  it names it now stays as written, and one render moves, as into the book
  under `wiki/`, is written percent-encoded, as a link to an article is.
  Render also reads each link it moves as the site does: brackets in its text
  nested to any depth, a space in a bare destination, a title with no space
  before it, and a definition in a list item's indented continuation (#636).
