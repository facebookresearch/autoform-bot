- **A part's subparts with their links, in layers.** The project map draws, at
  rest, the heaviest links between the subparts of an opened part: each
  subpart keeps at most three, each weighing at least a quarter of its
  heaviest; cycles and links others imply are left out, and the links leaving
  one subpart share a trunk. Where these links reach at least half of four or
  more subparts, the subparts are laid out as results are, each in a row below
  what it uses; otherwise they keep their size-ordered strips. A picked or
  opened part's own arrows replace its links there, and a selected result hides
  them (#906).
