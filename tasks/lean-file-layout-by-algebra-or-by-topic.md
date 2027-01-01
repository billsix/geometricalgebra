# Lean: why the proofs are spread over 45 files, and what the layout should be

**Status:** proposed — needs the maintainer's answers (the questions below are the task)

**Priority:** 6

**Difficulty:** 5

**Created:** 2027-01-01 (asked for by William Emerison Six <billsix@gmail.com>)

**Source:** the maintainer's question of 2027-01-01: could the cosine and `absSin` be in
`G2`, `G3` and `Gn`; is the file structure arbitrary; should all of `Gn` be in `Gn`, all
of `G1` in `G1.lean`, all of `G2` in `G2.lean`; or all of it in one file.

## BLUF

Decide how `proofs/GacalcProofs/` is divided into files, and then move the declarations
to match. The layout today is by topic, on purpose, and a reader who looks for "the
cosine of `G2`" has to know that it is in `Trig.lean`. Done means the maintainer has
chosen a layout from the alternatives below, the files are moved to it with no statement
changed, and `tasks/reference/lean-ga-proof-architecture.md` ("File organization &
naming") describes it.

## Context

Read first: `tasks/reference/lean-ga-proof-architecture.md`, "File organization &
naming" and "Build discipline for the corpus";
`tasks/reference/algebra-teaching-order.md` (the order of declarations inside `G1.lean`,
`G2.lean` and `G3.lean`); `tasks/reference/lean-python-operation-map.md` (which file
each operation is in).

**The layout is not arbitrary; it is by topic.** The architecture document says so: one
concept per file (projection, rotation, the sandwich, the cross product, the measures),
as the Python library is one concept per file, and not one file per algebra. `G2.lean`
and `G3.lean` hold each algebra's core (the structure, the product, the basis, the leaf
lemmas); a topic file builds on them and holds both dimensions when the topic is small.

**The state on 2027-01-01**, counted in `proofs/GacalcProofs/`:

- 45 files, 14,550 lines. The largest: `GnG2G3.lean` 1,429, `G3.lean` 1,178, `G2.lean`
  944, `GnOperationTies.lean` 868, `ReciprocalFrame3D.lean` 836. The smallest:
  `Lagrange.lean` 29.
- **`Gn` is in seven files** (4,327 lines), all named `Gn…`, all in the namespace
  `GacalcProofs.Gn`: `Gn.lean` (the algebra), `GnAngle.lean` (perpendicularity, and
  since 2027-01-01 `cosine` and `absSin`), `GnOperations.lean` (the inverse, the
  sandwich, projection and the rest), `GnWedgeList.lean`, `GnG2G3.lean` (the maps
  `toG1`, `toG2`, `toG3` and the ties of the algebra), `GnOperationTies.lean` (the ties
  of the operations), `GnMathlibBridge.lean`.
- **The namespace `G2` is opened in 24 files and `G3` in 23.** `G2.cosine` and
  `G3.cosine` are both in `Trig.lean`; `G2.project` is in `Projection2D.lean`;
  `G2.inverse` and `G3.inverse` are both in `Sandwich.lean`.
- **`Gn` has a cosine** (`Gn.cosine`, in `GnAngle.lean`). It had none until 2027-01-01,
  which is how the wrong formula in `G2` and `G3` went unnoticed; the audit of every
  definition is `tasks/review/2027/01/01/lean-g1-g2-g3-against-gn.md`.

**What the layout has to respect**, whichever is chosen:

- **A file can use only what it imports, and imports cannot form a cycle.** A tie
  (`toG2_cosine`) needs `Gn.cosine`, `G2.cosine` and `toG2`, so it sits above all three.
  If `G2.lean` held every `G2` definition and `Gn.lean` every `Gn` one, the ties would
  still be a third file (or `G2.lean` would import `Gn.lean` and hold its own ties).
- **Lean rebuilds a file and everything that imports it when the file changes.** With
  one file per algebra, an edit near the top of `G3.lean` rebuilds all of `G3`; with one
  file for everything, every edit rebuilds everything. A full build of the tree takes
  tens of minutes; a change to one topic file today rebuilds that file and the few above
  it.
- **The order inside a file is the order things are taught**
  (`tasks/reference/algebra-teaching-order.md`): a bigger file has a longer order to
  keep.
- **Some topics need both algebras at once:** `CrossNaturalBasis.lean` rotates a pair of
  `G3` coordinates with a `G2` rotation, and `GnG2G3.lean` needs all four.
- **The book and the documents cite files by name** (a proof page names the file its
  theorem is in; `book/docs/proof-dependencies.dot`; the `twin:` tags name theorems and
  are not affected). A move changes those citations.
- **The qualified names do not change in any alternative:** `G2.cosine` stays
  `GacalcProofs.G2.cosine` wherever its file is, so no proof that uses it changes.

## The alternatives

A. **Keep the layout by topic, and make it findable.** No file moves. Add to each of
`G1.lean`, `G2.lean`, `G3.lean` and `Gn.lean` a header that lists every definition of
that algebra and the file it is in, checked by a tool so that it cannot fall behind.
Cost: a day. It answers "where is the cosine of `G2`" and leaves the cosine in
`Trig.lean`.

B. **One file per algebra for the definitions, topic files for the theorems.**
`G1.lean`, `G2.lean`, `G3.lean` and `Gn.lean` each hold every definition of their
algebra, with the one or two laws a later definition needs; the theorems about each
topic stay in topic files. A reader finds every definition of `G2` in `G2.lean`. Cost:
113 of the 195 coordinate definitions are outside the three core files and move into
them, and a definition's first laws move with it where a later definition depends on
them.

C. **One file per algebra for everything:** `G1.lean`, `G2.lean`, `G3.lean`, `Gn.lean`,
and one file of ties. Five files; by an estimate from today's line counts, about 500,
4,000, 5,700, 2,000 and 2,300 lines. Every edit to `G3.lean` rebuilds all of it and the
ties. The topics that need both `G2` and `G3` (`CrossNaturalBasis`, the shared
real-number lemmas) need a home, and `G3.lean` would import `G2.lean`.

D. **One file per algebra and topic, named for both:** `G2Trig.lean`, `G3Trig.lean`,
`GnTrig.lean`, and so on, every file holding one algebra only. The file name says the
algebra and the topic, and each topic's three files read side by side. More files than
today (an estimate: about 70), each smaller; the build stays incremental.

E. **A directory per algebra:** `GacalcProofs/G2/Trig.lean`,
`GacalcProofs/G3/Trig.lean`, `GacalcProofs/Gn/Trig.lean`, `GacalcProofs/Ties/Trig.lean`.
D with directories in place of prefixes; the module names become `GacalcProofs.G2.Trig`,
which is also the namespace, so a file's path and its declarations' names agree.

F. **One file for everything.** 14,550 lines in one file. Every edit rebuilds the whole
tree, the editor's Lean server re-checks from the edit to the end of the file on each
keystroke, and a `git diff` of any change is in that one file. Lean allows it; no Lean
project of this size is kept that way.

The agent's recommendation (Claude's, 2027-01-01): E. It gives what the question asks
for, all of `G2` in one place and all of `Gn` in one place, keeps the build incremental,
and puts each topic's `Gn` file next to its `G2` and `G3` files, so a missing `Gn` form
shows as a missing file. B is the choice if the definitions alone in one file per
algebra is what is wanted; C and F cost build time on every edit from then on.

## Plan (after the answers)

1. Write the target layout as a table: every file of today, and where each of its
   declarations goes.
2. Move one topic first (the cosine and `absSin`: `Trig.lean`, `GnAngle.lean`), with the
   build and the gates, as the model.
3. Move the rest topic by topic, a commit each; no statement and no proof changes, so
   the check of each is the Lean gate, the chain count unchanged, and
   `tools/check_lean_arch_doc_names.py`.
4. Update the citations of file names in the book pages, the reference documents,
   `proofs/README.md` and `CLAUDE.md`.

Milestones are written once the layout is chosen.

## Open questions

1. Which layout: (A) by topic as now, with a checked index in each algebra's file; (B)
   every definition in its algebra's one file, theorems in topic files; (C) one file per
   algebra for everything, plus the ties; (D) a file per algebra and topic
   (`G2Trig.lean`); (E) a directory per algebra (`G2/Trig.lean`); or (F) one file? The
   recommendation is (E).
2. Where do the ties go: (a) in files of their own (`Ties/Trig.lean`), as now; or (b) in
   the coordinate file, so that `G2/Trig.lean` imports `Gn/Trig.lean` and each `G2`
   definition is followed at once by the theorem that ties it to `Gn`? The
   recommendation is (b): a definition with no tie is then visible where it is written.
3. Should a topic that has a `G2` or `G3` file be required to have a `Gn` file (checked
   by a tool), with a one-line file saying why where `Gn` has nothing to state (the
   natural-basis constructions)? The recommendation is yes.
4. Should this wait until the audit's repairs
   (`tasks/archive/2027/01/01/lean-audit-g1-g2-g3-against-gn.md`) are done, so that
   definitions are not moved and changed in the same weeks? The recommendation is yes.
5. Are `G1.lean`'s operations to be brought level with `G2` and `G3` as part of this
   (`G1` has the algebra and none of the later operations), or left as they are? The
   recommendation is to leave them: a projection in one dimension teaches nothing.
