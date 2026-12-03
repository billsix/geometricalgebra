# A second external source outline: Illustrative Mathematics' Geometry course

**Status:** done 2026-12-01 (overnight batch, branch `overnight-2026-12-01`)

**Created:** 2026-11-27 (William Emerison Six <billsix@gmail.com>)

## What was done

`tasks/sources/im-geo.toml` holds the outline of Illustrative Mathematics' high-school
Geometry course, the newest edition (v.360), as the book's second external source beside
`pearson-geo`.

- **Read from the course itself** (2026-12-01):
  https://accessim.org/9-12-aga/geometry?a=teacher, titled "Illustrative Mathematics |
  v.360 Curriculum", and readable without a login. The page embeds the whole course
  outline as data; a one-shot script (`read_course.py`, in git history under
  `tasks/adhoc/external-source-outline-illustrative-mathematics-geometry/`) took the 8
  units and 127 lessons from it, with each lesson's URL and section, and fetched each
  lesson page one second apart. The course pages state CC BY-NC 4.0, as IM's terms page
  said for v.360.
- **The file:** a banner (edition, licence, attribution, the URL and date read, and the
  use the licence allows: cite and link, the project's own words, nothing quoted at
  length, as for the Pearson textbook), then one entry per unit and per lesson: `title`
  and `number` as the course gives them (`number` is "unit.lesson", since lessons are
  numbered within a unit), `url`, and the lesson's section as `note`. IDs are short
  names from the titles (`coordinate/weighted-averages`,
  `constructions/defining-reflections`); for a title like "Construction Techniques 1:
  Perpendicular Bisectors" the ID is the part after the colon. No decisions were
  entered: all 135 entries are `undecided`.
- **A `url` field** was added to the outline format first, since an online course has no
  page numbers: github.com/billsix/runClaudeInContainer
  `tasks/reference/external-source-outlines.md` and runCrushInContainer's copy.
- **Tags:** seven book pages that already cover a lesson, each checked against the
  page's text, carry `covers: im-geo/…` beside their `pearson-geo` tag: `reflection`
  (1.11 Defining Reflections), `vector-addition` (1.12 Defining Translations), `rotate`
  (1.14 Defining Rotations), `trigonometry` (4.4 Ratios in Right Triangles),
  `relative-graph-paper` (6.2 Transformations as Functions), `orthogonal` (6.11
  Perpendicular Lines in the Plane) and `geometry-from-vectors` (6.15 Weighted Averages,
  the book's `a + t * (b - a)`). `geometric-product` (4.9 Trigonometry Squared) was a
  candidate but not confirmed, so it is untagged. `/source-coverage im-geo` reports 7
  covered, 128 not addressed, no problem lines. `CLAUDE.md` names the second source.

**Not done: standards.** Each lesson page lists Common Core codes, but per lesson and
per activity under repeated "Building On / Addressing / Building Toward" headings;
reading the first "Addressing" list gave codes for only 59 of 127 lessons, some
incomplete, so none were entered and the plan's matching `pearson-geo` standards were
not added either. A later pass that reads the lesson-level list properly (it is the
first group of three headings on each page) can add them; the banner says so.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-11-27)

1. **Edition: the newest, v.360, whatever its licence** ("using the newest version
   regardless of license").
2. **Depth: units and lessons only** on the first pass.
3. **Key: `im-geo`.**
