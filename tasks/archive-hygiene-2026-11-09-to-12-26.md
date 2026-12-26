# Archive hygiene for 2026-11-09 to 2026-12-26

**Completed:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §10 F25

## What was done

The archive's stale pointers, missing "Superseded" notes and plan-shaped records that
the review listed were corrected. The maintainer approved the task on 2026-12-26 with
"go with your recommendations".

- **Stale paths, by script** (`repoint.py`, 111 files): 97 pointers to a
  `tasks/<slug>.md` that has since been archived now give the archived path; 36 notebook
  paths under `book/docs/notebooks/` give `notebooks/`; 50 leftover `Priority` and
  `Difficulty` lines were removed from records archived since 2026-11-09. The script
  read every doc under `tasks/` but the review records, so the open tasks and the
  reference docs were repointed too.
- **Superseded notes (10 records, the six decisions of §10.2):** each has one line under
  its title naming the later record.
- **The two unreachable commits:** the work is one commit on `master` (`31017888`),
  which the record now cites; the removed scripts' last versions are in no reachable
  commit, and the record says so.
- **Records put in the past tense:** the four of 2026-11-30, the two "Owed" sections
  (each now says what is still open: no `v0.2.0` tag, and the graphers on a real
  display), and the headings of
  `tasks/archive/2026/11/09/generalize-sandwich-other-grades.md`.
- **Two stale claims:** the `sp*` figures were renamed `nb*`; the 151 `ty` diagnostics
  of 2026-12-14 were not caused by an unpinned `ty`, and the cause is not known.

## Not done

- The four smaller first-person sites the review mentions without a path were not looked
  for.
- The body of `generalize-sandwich-other-grades.md` under its new headings keeps its
  wording.

## Method and checks

`tasks/adhoc/archive-hygiene-2026-11-09-to-12-26/repoint.py` changed nothing on its
second run. A pointer was repointed only when exactly one archived record has that name.
The format gate passed; only Markdown changed.
