- **Site-reading warnings on rare link forms.** `check` and `audit` no longer
  warn about a change that doesn't happen for a destination written as a
  comment, one on the line below its `](` or `]:` where a block starts, a title
  the site can't close, an autolink right after `](`, or a link written `[](...)`,
  and a heading holding an entity, inline HTML or a mail address is named the
  same wherever it stands (#882's known limits, before 0.9.0 reads links as the
  site does).
