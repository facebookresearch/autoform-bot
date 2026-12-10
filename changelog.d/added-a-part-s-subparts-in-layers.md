- **A part's subparts with their links, in layers.** The project map draws, at
  rest, the heaviest links between the subparts of an opened part: each
  subpart keeps the links from at most three subparts it uses, each weighing
  at least a quarter of its heaviest; cycles and links others imply are left
  out, and the links leaving one subpart share a trunk. Where links between
  subparts reach at least half of four or more subparts, the subparts are laid
  out as results are, each in a row below the subparts it keeps links from,
  unless that would draw their boxes, or the part's own result cards, much
  smaller than their size-ordered strips, which they otherwise keep. A picked
  or opened part's own arrows replace its links there, and a selected result
  hides them (#906).
