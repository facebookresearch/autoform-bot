- **A picked part's arrows start and end on the edges of tiles the map
  draws.** Picking a part draws arrows to the parts it builds on and to those
  that use it. Between neighbouring parts, those arrows started and ended
  inside both parts, toward their middles, and an arrow to a part inside a
  closed tile ended at a point inside that tile. Each end now lies on the edge
  of a tile the map draws, clear of its rounded corners: a part inside a closed
  tile counts as that tile, arrows to several parts of one closed tile become
  one, and an arrow whose ends fall in the same tile is not drawn. Between
  neighbours close together on the screen, an arrow runs along the gap from
  one's edge to the other's and lands square. A part followed from the reading
  pane opens the parts around it, so it shows as a tile of its own (#884,
  #887).
