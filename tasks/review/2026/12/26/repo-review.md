# Repository review — 2026-12-26

**What this is.** A dated, read-only deep review of the whole repository across the ten
dimensions of the deep-review convention (the `repo-review-conventions.md` reference doc
in github.com/billsix/runClaudeInContainer). It checks the docs against each other,
against the code, against this repo's `CLAUDE.md`, and against the maintainer's
cross-project conventions. It records findings and open questions only. No fixes were
made while writing it.

**Requested by:** William Emerison Six <billsix@gmail.com>, 2026-12-26.

**Snapshot warning.** Every finding describes the tree at commit `7c61c5a6` on branch
`readable-equality-chains-and-2d-notebook` (nine commits ahead of `master`), on
2026-12-26. Findings go stale as they are fixed. Re-check a finding against the tree
before acting on it. **This record is never edited afterwards**: act on it through tasks
that cite its sections (for example `tasks/review/2026/12/26/repo-review.md` §4.1). The
next review reports what carried over.

**Baseline:** `tasks/review/2026/11/08/repo-review.md`. Two narrower records also exist
and were not re-done: `tasks/review/2026/10/04/lean-proof-corpus-review.md` and
`tasks/review/2026/11/22/lean-proofs-fit-review.md`.

**How it was produced.** The maintainer's assistant (Claude Fable 5.2) read all 47 book
pages in full (dimension 3), ran the shared annotation checker, compared the versions,
tags and PyPI, and re-checked the baseline's follow-ups. Thirteen fresh readers,
launched together, each read one corpus: reference docs a–g; reference docs h–z with the
top-level docs; the open tasks with the December archive, `tasks/adhoc/` and
`tasks/sources/`; the November archive since the baseline; the library core; transforms,
display, cayley and gl; the ePiX helpers and figures; the generator; the other tools
with the build layer; the tests; the Lean proofs; the book's companion notebooks; the
reference and exploration notebooks. Before recording, the main thread re-ran or re-read
the check behind every HIGH finding; the library and generator ones were reproduced in
the project's container (`make shell-exec`). The readers used about 3.3M subagent
tokens.

Each finding is labelled:

- **VERIFIED**: checked against the tree with `grep`/`ls`/`git`, by reading the cited
  lines, or by running the code;
- **LEAD**: plausible but not confirmed; check it before acting.

Book findings come from a direct read and are VERIFIED unless marked otherwise.

## Coverage

| # | Dimension | Corpus (lines) | How it was covered |
| -- | -- | -- | -- |
| 1 | Docs ↔ docs | `CLAUDE.md`, `README.md`, `CHANGELOG.md`, `notebooks/README.md`, `proofs/README.md` (2,487); `tasks/reference/` 48 files (12,494) | two readers, in full, except `openstax-math-pedagogy.md` lines 126-439 (survey body) |
| 2 | Docs ↔ code | the same docs against `src/`, `tools/`, `Makefile`, `proofs/` | the same two readers, plus each code reader |
| 3 | Product content | `book/docs/*.rst` 47 pages (4,997); `notebooks/` 68 files (24,304) | main thread read every page; two readers read 67 notebooks in full; `notebooks/everything-in-2d.py` lines 1504-4336 not re-read by a reader (the main thread read and extended that file earlier the same day) |
| 4 | Code quality | hand-written `src/gacalc` 34 files (17,051); `epixscene` helpers 8 files (2,458); figure modules 58 (7,794); `book/figures` 57 (4,379); `examples/` | three readers; core and transforms/display/cayley/gl in full; `nbplotutils.py` skimmed; 9 of 58 figure modules and 2 of 57 book figure scripts in full, the rest by AST and grep |
| 5 | Generators and tools | `tools/` 17 files (12,516) | two readers; `gen_specialized.py` code in full, its `CUSTOM_METHOD_DOCS` table (lines 1800-3600) checked mechanically against generated g1–g3 only; `bench.py`, `derive_lean_algebra.py`, `grapher3d_render_probe.py` not read |
| 6 | Tests | `tests/` 57 files (10,551), `conftest.py`, `pytest.ini` | one reader, in full; the suite was not run by the reader (this branch's `make test` passed 2,077 earlier the same day) |
| 7 | Proofs | `proofs/` 50 files (10,214) | one reader: 26 files in full, 12 statements and doc comments only, 9 by signature scan (`NaturalBasis`, `NaturalBasis2D`, `CrossNaturalBasis`, `ProjectionRotation2D`/`3D`, `Rotor`, `PlaneRotation3D`, `ReciprocalFrame2D`/`3D`); `make lean` not run |
| 8 | Build, CI, packaging | `Makefile`, `Dockerfile`, `entrypoint/`, workflows, `pyproject.toml`, configs (1,862) | one reader, in full; `constraints.txt` skimmed; versions compared with `git tag --sort=v:refname` and the PyPI JSON API |
| 9 | Open-task backlog | `tasks/*.md` 23 files (2,362); `tasks/adhoc/`; `tasks/sources/` | one reader, in full |
| 10 | Archive hygiene | `tasks/archive/` 492 files (31,116) | two readers: 2026-11-09 to 2026-12-26 in full (187 docs); June to 2026-11-08 **not covered** (the baseline covered it) |

The vendored `entrypoint/dotfiles/.emacs.d` tree was not read, by rule.

## 0. The findings that matter most

1. **Wrong answers from the library, reproduced.** A graded 𝒢₂ value combined with a
   higher-dimension operand silently drops blades (§5.1); `project` returns zero for a
   mixed-grade input (§4.1); the float predicates use an absolute tolerance, so a small
   vector is "orthogonal to itself" (§4.1); a long product displayed with
   `match_terms=True` prints a truncated left side (§4.1).
2. **The test gate's runner is unpinned, and `constraints.txt` was not written by
   `make update-pins`** (§8.1). CI's fresh image can get a different `pytest` from the
   local one, the failure the pinning rule exists to prevent.
3. **g4 and g5 ship in the wheel with no gate run over them** (§6.1): `make dist`
   generates them and builds; `make test-all-dims` is in no CI job and no release step.
4. **Statements in front of a reader that are false** (§3.3): seven in the notebooks,
   one on a book page.
5. **Two gates pass without looking**: `tools/check_epix_keywords.py` never scans the 58
   figure modules (§5.2), and the proof-graph check runs nowhere (§5.2; an open task
   covers it).
6. **Rules that changed and docs that still teach the old rule** (§1.1): the subtraction
   check, matplotlib in the explorations, `decrease_grade`.
7. **No `v0.2.0` tag**, though 0.2.0 is on PyPI and the changelog says versions match
   the tags (§8.3).

## 1. Docs ↔ docs

### 1.1 Contradictions between docs

- **The subtraction check is still taught.** VERIFIED.
  `tasks/reference/book-notebook-teaching-style.md:85-86, 177, 207-211, 287` say a check
  is "both sides, then a subtraction that shows 0". The same doc's rule 14 (`:109-112`),
  `CLAUDE.md` (the chain rule, 2026-12-26) and `tasks/reference/book-outline.md:219-223`
  say never a difference equal to 0.
- **Matplotlib in the explorations.** VERIFIED.
  `tasks/reference/demo-and-book-notebooks.md:18` and
  `book-notebook-teaching-style.md:15-17, 218, 316` say the explorations draw with
  matplotlib through `gacalc.nbplotutils`. `git grep -l nbplotutils -- notebooks` is
  empty, and `CLAUDE.md` says every figure is ePiX.
- **`show_equal` in reference notebooks.** VERIFIED.
  `demo-and-book-notebooks.md:107-109` tells a reference notebook to show equality with
  `show_equal`; `:96-98` and `CLAUDE.md` say none there.
- **How many kinds of notebook.** VERIFIED. `demo-and-book-notebooks.md:1` "two kinds",
  `:11` "Three kinds"; `book-notebook-teaching-style.md:10-11` "two";
  `notebooks/README.md:8` "three"; `CLAUDE.md` "Four kinds and one standalone
  reference".
- **`tasks/reference/lean-ga-proof-architecture.md` against itself.** VERIFIED. `:11-12`
  "35 modules" (there are 42; `lean-for-gacalc.md:324` says "32 (now 34)"); `:413` puts
  𝒢₂'s product split in `Projection2D.lean` (it is `G2.lean:404`; reported in the
  baseline §1.1 and not fixed); `:1115-1121` says frames and `gn` are not covered while
  its own table and `:1058-1062` say they are; `:1069` "30 HAS of 32" over rows that
  count 29 and 2 PARTIAL; `:1134, :1138` table cells cut by a `|` inside backticks.
- **Test counts.** VERIFIED. `CLAUDE.md:194` and `:505` "~1,600 tests";
  `lean-for-gacalc.md:24` "~800". `make test` passed 2,077 on this branch today.
- **Timings and sizes.** VERIFIED. `CLAUDE.md:505` and `README.md:343` "~27 min" against
  `CLAUDE.md:528-529` "about 32"; `README.md:342` "~1 minute" against "about 2 min";
  `CLAUDE.md:609` "a 7 GB image" against `:601` "17.1 GB"; "16 GB" at
  `lean-for-gacalc.md:306` and `lean-ga-proof-architecture.md:1259`.
- **`design-decisions.md` against itself and `CLAUDE.md`.** VERIFIED. `:716` "Dot is
  `scalar_product`" against the dot-product rule; `:635` `requires-python >=3.13`
  against `:338` and `pyproject.toml:13` (`>=3.15`); `:878-879` a shim "subclasses
  `gacalc.g2.Vector`" against `:127-130` (final types).
- **`tasks/reference/blade-dict-interchange.md:122-123`** says `__eq__` simplifies the
  difference; `design-decisions.md:682` and `frames-qr-and-reciprocal-frames.md:501` say
  `Gn.__eq__` is structural (it is, §4.2). LEAD on which class line 122 means.

### 1.2 Docs out of date or in the wrong place

- **`tasks/reference/galgebra-comparison.md` is stale as a whole.** VERIFIED. `:193-197`
  "no `exp` at all" against its own `:28`; `:128-134` and `:378, 380` mark reciprocal
  frames missing; `:187` no division; `:300` "Python 3.13 … ~246 tests"; struck-through
  DONE rows; first-person agent voice.
- **`tasks/reference/book-outline.md`.** VERIFIED. `:339, 357-358` say `proof-rotate` is
  prose only (`notebooks/proof-rotate.py` exists); `:368-373` "the rest are still stubs"
  (one `1 + 1` placeholder remains, in `notebooks/defining-g2.py`); `:56-61` omits
  `preview-moving-a-triangle`. The baseline reported this doc's drift (§1.2).
- **Status text that is no longer true.** VERIFIED.
  `tasks/reference/pseudoscalar-square-sign.md:201-206` ("as of Phase 1"; `base.py:715`
  already has the closed form); `scalar-vs-real-naming.md:57` ("slated for 0.1.0");
  `symbolic-equality.md:163` ("Blocked") beside "(done 2026-10-05)";
  `numeric-symbolic-mode.md:171`; `reduction-to-natural-basis.md:371-376` (a "Not yet
  done" list); `lean-for-gacalc.md:99-108, 135-138, 243` (the gate described as planned)
  and `:403` ("Add exact URLs after verifying…"); `unit-bivector-and-rotors.md:6` ("Last
  updated 2026-08-14" above October content), `:76-77` (an instruction), `:246-271`
  ("the original plan"). Headers "Last updated 2026-09-06" (`design-decisions.md`) and
  "2026-08-22" (`generated-product-typing.md`) sit above content dated to this week.
- **Work called open "as its own task" with no task.** VERIFIED.
  `lean-for-gacalc.md:318-319`, `lean-ga-proof-architecture.md:1056-1058`,
  `proofs/README.md:135-136` (frames landed 2026-12-10; the pipeline investigation is
  archived; no task exists for the general inverse in Python).
- **`CLAUDE.md` is 1,001 lines.** VERIFIED. `:983-987` keeps a resolved item under known
  issues; `:991-997` a "Future directions" bullet marked built; `:620-659` (ePiX),
  `:773-842` (notation) and `:894-937` (coordinates) repeat reference docs; `:682` has a
  malformed bold; `:966-968` "every `book/docs/proof-*.rst` has a companion notebook"
  has one exception, `proof-dependencies.rst`.
- **History narration and resolved-issue lists in present-state docs.** VERIFIED.
  `algebra-teaching-order.md:126-154`,
  `code-generator-architecture.md:69-71, 82-84, 175-183, 362, 371`,
  `generated-product-typing.md:227-296`, `book-notebook-teaching-style.md:303-317`,
  `frames-qr-and-reciprocal-frames.md:140-244`, `book-and-docs-pipeline.md:543-590`.
- **`[[slug]]` links with no path** (the baseline's §1.2, repeated). VERIFIED.
  `openstax-math-pedagogy.md` (ten places), `algebra-teaching-order.md:12, 31, 102`,
  `dot-wedge-projection-rejection.md:4, 8, 92`,
  `gn-multiplication-by-hand.md:8, 80, 152, 155`, `lean-ga-proof-architecture.md:618`.
- **Orphans.** VERIFIED. No file outside the archive and the reviews names
  `tasks/reference/emacs-lsp-setup.md` or `gn-product-structure-options.md`.
- **Decisions in force that no reference doc holds.** LEAD (phrase greps only). The
  four-part test for keeping a Lean theorem
  (`tasks/archive/2026/12/17/lean-proofs-that-teach-the-book.md:14-27`); "push the tag
  on its own" (`tasks/archive/2026/12/22/release-0.2.0.md:47-50`); "no widgets"
  (`port-explorations-to-epix.md:56`); "a label prints its constants' values"
  (`composition-captions-use-function-notation.md:59`); `rotate_around` and
  `is_clockwise` deliberately not restored
  (`tasks/archive/2026/11/10/g2-rotate-by-angle-restore.md:50-52`, VERIFIED absent); the
  book-wide colour rule (projections green, rejections blue, results purple).
- **mdformat-damaged text.** VERIFIED. `contraction-and-dot-definitions.md:19`,
  `book-outline.md:320`, `equality-chain-layout.md:30`,
  `book-and-docs-pipeline.md:549-553`, `galgebra-comparison.md:33`.

### 1.3 Checked clean

`notebooks/README.md` lists 68 of 68 notebooks; `proofs/README.md` counts 42 modules;
toolchain version; every backticked SHA in the docs read resolves; no bare first-name
stamp; no container-absolute or `../` path except the two in §2.3; `[Unreleased]` covers
the public changes since `v0.3.0`; the CI and make-target descriptions in `CLAUDE.md`.

## 2. Docs ↔ code

### 2.1 Names the docs cite that do not exist

- **`decrease_grade`.** VERIFIED. `git grep decrease_grade -- src tools tests` is empty;
  commit `24b114e0` (2026-12-04) replaced it with `BladeDictionaryEntry.reduce_grade`
  (`src/gacalc/gn.py:74`, five arms and a default). Still cited as live in
  `geometric-product-associativity.md:5, 15, 35, 91, 114` ("the four arms"),
  `gn-multiplication-by-hand.md:13, 21, 127, 129`, `gn-product-structure-options.md:4`,
  `conditional-refactoring-rules.md:200`, `design-decisions.md:181`,
  `book-notebook-teaching-style.md:88`, `galgebra-comparison.md:16`,
  `pseudoscalar-square-sign.md:35, 237`, and in a reader's notebook,
  `notebooks/displaymv.py:199`.
- **Lean theorems.** VERIFIED. `tasks/reference/reduction-to-natural-basis.md:321-328`
  cites `rotYZ_smul`, `rotYZ_sub`, `rotYZ_preserves_dot`, `rotXZ_sub`,
  `proj_rotYZ_equivariant`, `vecReject_rotXZ_equivariant`,
  `vecReject_rotYZ_equivariant`, `proj_reduced`, `vecReject_reduced`; none is declared
  in `proofs/GacalcProofs`. `lean-for-gacalc.md:183` cites `dot_symm` (it is
  `dot_comm`).
- **Generator names.** VERIFIED. `code-generator-architecture.md:167`
  `construct_type_self` and `odd3_extras` (it is `odd_extras`);
  `design-decisions.md:136` says `construct_type_self` "survives";
  `generated-product-typing.md:251` `spec.name.startswith("Vector")` (no such line);
  `ScalarN` as a live type in `generated-product-typing.md:11-13, 175-177`,
  `code-generator-architecture.md:58, 84, 115, 177`, `blade-dict-interchange.md:16`
  (repeat of the baseline).
- **Paths.** VERIFIED. `book-and-docs-pipeline.md:94, 100, 103, 111` (four archived
  figure tasks; one is really `tasks/archive/2026/11/18/live-epix-figure-background.md`,
  three have no file by that name); `demo-and-book-notebooks.md:228`;
  `generated-product-typing.md:152`; `gl-toolkit.md:9`
  (`tasks/reference/gl-and-imgui-gotchas.md`); `book-outline.md:121`
  (`proofs/definitions`); `tasks/push-delicate-coordinate-core-tier.md:90`
  (`Normalize.lean`).

### 2.2 Claims the code contradicts

- `code-generator-architecture.md:48, 51`: "~2300 lines" and "~470 lines" (8,190 and
  558); `:155` the dataclass flags (the generator emits
  `eq=False, slots=True, frozen=True, repr=False`); `:274-279` the registry omits `Odd`.
  VERIFIED.
- `generated-product-typing.md:170` and
  `graded-subspaces-vs-subalgebras.md:113, 120-121`: `Odd` gated on `n == 3` (the code
  is `n >= 3`). VERIFIED.
- `design-decisions.md:345-356`: generated-method parameters and `cse` temporaries
  "unannotated" (`tools/gen_specialized.py:4572-4575` annotates them). VERIFIED.
- `conditional-refactoring-rules.md:172-183` shows `match backend: case "sympy"` (the
  code uses the `MatrixBackend` enum). VERIFIED.
- `unit-bivector-and-rotors.md:62-63`: `i(a, b)` on parallel vectors raises
  `ZeroDivisionError` (it raises `ValueError`, `gn.py:298-342`). VERIFIED by reading.
- `high-school-geometry-objects.md:105`: `(a - b).reject(c - b)`; `reject` is a
  classmethod factory, the instance form is `rejected_away_from`. VERIFIED.
- `transform-and-composable-function-layer.md:46`: four factories go through
  `_unit_bivector_rotor_factory` (two do); its map omits the line-to-line functions.
  VERIFIED.
- `book-and-docs-pipeline.md:14`: `api.rst` lacks `naturalbasis` and `nbplotutils` (both
  are there; the doc was not updated after the baseline's fix); `:164-166` six scene
  helpers (seven); `:423` `TABLE_CELL_WIDTH` placed in `base.py` (it is
  `nbdisplay.py:185`). VERIFIED.
- `frames-qr-and-reciprocal-frames.md:230-236`: the 3D symbolic tests stay in the
  default suite (they are marked `slow`). VERIFIED.
- `generated-algebra-generation-cost.md:75-76` asks for
  `GACALC_DIMS=1,2,3,4,5 make test` (the gate is `make test-all-dims`); `:35` module
  sizes are half the present ones. VERIFIED.
- `gl-toolkit.md:22`: "Eleven GLSL shaders" (13). VERIFIED.
- `python-coding-standard-gacalc.md:45` and the comment at `Makefile:350`: the notebooks
  are not in the `ty` gate (`entrypoint/format.sh` runs `ty check notebooks`). VERIFIED.
- `pyright-sympy-coefficient-typing.md:3-4`: pyright pinned in
  `entrypoint/01-install-base.sh` (it is basedpyright, in
  `entrypoint/image-requirements.in:13`). VERIFIED.
- `type-annotation-exemptions.md:51`: floor "63 rows in 19 files"
  (`tools/check_annotations.py` prints 93 in 24); it and
  `conditional-refactoring-rules.md:3-5, 46` cite `CLAUDE.md` subsections that no longer
  exist; `README.md:375-377` calls `CLAUDE.md` the canonical coding standard. VERIFIED.
- `CLAUDE.md:735-737` and `entrypoint/install-lean.sh:23`: the base image has no git
  (`entrypoint/install-mdformat.sh:21` installs `git-core` in every image). VERIFIED.
- `CLAUDE.md` module layout omits `functions.MatrixBackend`, `function_label`,
  `ROTATION_NAME`, and `frame.py`'s `require_spanning_frame`, `kronecker_delta`,
  `all_wedged_except_the_kth`, `InverseMethod`. VERIFIED.
- `CLAUDE.md` says "float-in → float-out" for `magnitude` with no exception; `Gn`
  returns a sympy `Float` (§4.2). VERIFIED.

### 2.3 Source and build files citing paths that moved or are private

VERIFIED. `Makefile:125` (a runClaudeInContainer task now archived);
`tools/check_changelog.py:11` and `tools/gen_specialized.py:7259` (tasks now under
`tasks/archive/`); `proofs/check.sh:13` and `conditional-refactoring-rules.md:351` (a
`~/.claude/reference/…` path in committed text);
`frames-qr-and-reciprocal-frames.md:603` (a source URL on a private host);
`reduction-to-natural-basis.md:46, 91` and `osbook-latex-source-includes.md` (sibling
projects named without a URL).

## 3. Product content

### 3.1 The book's state

All 47 pages were read. Every Lean theorem a page names (63 checked by name, and the 33
`lean=` entries of `book/docs/proof-dependencies.dot`) is declared, every Lean file the
pages name exists, and every gacalc call a page names exists. The arithmetic checked by
hand (the reciprocal-frame example, the bisector versor, the dual's coordinates, the
plane-versus- normal reflection) is right. No broken `\\` row breaks.

- **Six placeholder pages.** `hook.rst` (the first page of the book),
  `multiplication.rst`, `trigonometry.rst`, `sets.rst`, `interactive-calculator.rst`,
  `three-dimensions.rst`. No open task tracks `hook`, `three-dimensions` or `frames-qr`
  (§9.2).
- **Sections that are figures only.** `TODO prose` comments in `vector-addition.rst`
  (five), `projection.rst`, `relative-graph-paper.rst`, `projection-rejection-3d.rst`,
  `frames-qr.rst`.
- **Draft notes.** 37 pages carry "agent-drafted; the maintainer's voice pass is
  pending". Known state; counted so the next review can compare.

### 3.2 Structure and teaching order

- **The dot product is used before it is introduced.** VERIFIED.
  `book/docs/plotting-a-table.rst:114` and `notebooks/plotting-a-table.py:274-277` say
  "the dot product … is 0"; the dot product arrives in `product-from-projection`, four
  pages later. `notebooks/proof-projection.py:131, 252` write `x · a / |a|` and
  `(x · a) * a^{-1}` in the construction's narrative.
- **`orthogonal.rst` credits the quarter turn to `plotting-a-table`** as its first
  example, which rests on the item above.
- **Steps 3 and 4 of the bootstrap call gacalc's product-based projection.** LEAD.
  `notebooks/bootstrap-product.py:122, 174, 181` and
  `bootstrap-rotation-from-projection.py:155` call `.projected_onto` /
  `.rejected_away_from`, which compute through the product (Step 5's subject), not Step
  2's rotation construction.
- **`proof-rotate.rst` says "The next chapter, geometric-product"**; the next page is
  `proof-rotate-from-a-to-b`.
- **Wrong chapter cited in notebooks.** VERIFIED. `notebooks/dual.py:254` and
  `defining-g2.py:345` say *Rotate* turned a vector by multiplying by the unit of area
  (only `geometric-product` and `plotting-a-table` do); `orthogonal.py:93` cites a page
  title that does not exist; `orthogonal.py:116` credits the projection split to the
  wrong page.
- **`tasks/everything-in-2d-and-the-book.md`, proposal 2, misstates the book.**
  VERIFIED. It says Part I never states that rotations add their angles;
  `book/docs/proof-rotate-from-a-to-b.rst` ("The collapse") derives it, unlabelled and
  with no node in the dependency graph. The proposal should read "label it and give it a
  node". (Written by this assistant earlier the same day.)

### 3.3 Errors in front of a reader

All VERIFIED by reading the cited cells; the sign in the second by algebra.

- `notebooks/canonical-form.py:153`: "It equals 5/6", two cells after "That decimal is
  not 5/6"; the cell prints a nonzero difference.
- `notebooks/levels-of-abstraction.py:237`: the signed sine written as the wedge dotted
  with the unit of area, over the lengths. That is minus the sine (a bivector `k * e_12`
  dotted with `e_12` is `-k`).
- `notebooks/levels-of-abstraction.py:220-225`: under "The fundamental identity", the
  check compares a versor with the sum of its own two grade parts, which cannot fail.
- `notebooks/displaymv.py:460`: the chain is labelled `B^{-1} * (B * a)` and equals 1;
  the value computed is `B_inverse * B_ab`. As labelled, the equation is false.
- `notebooks/reference-reciprocal-frame.py:98`: "That is `b * (a ∧ b)^{-1}`" sits under
  the second reciprocal vector; the formula is the first one's.
- `notebooks/reference-geometric-product.py:79`: "A basis vector times the unit of area
  is the other basis vector"; the next cell prints `-e_1`.
- **Mislabelled chains** (from `4a07aa52` on `master`, the conversion to `show_equal`):
  `notebooks/orthogonal.py:111` prints "the turn · x = 0" for `a.dot(a_turned)`;
  `product-from-projection.py:153, 171` print "a times x" and "a times y" where no x or
  y exists; `proof-reciprocal-frame.py:565, 586` print `v^1`, `v^3` for the reciprocals
  of the frame `b`.
- `book/docs/rotate.rst` says its companion runs the from-to rotation "as
  `versor_rotation(from_vector=a, to_vector=b)`"; `notebooks/rotate.py:48, 85, 141` call
  `naturalbasis.rotation_from_to(a, b)`, and the teaching-order rule makes
  `versor_rotation` unavailable there.
- `book/docs/defining-g2.rst`: a versor is defined as a scalar plus a bivector, and the
  page says that agrees with "a product of vectors" in the plane. One vector is a
  product of vectors and is not a scalar plus a bivector, so the two meanings agree only
  for an even number of factors.
- `notebooks/displayg2.py:58-60` and `displayg3.py:60-62`: "every value in this notebook
  is a G"; the vectors are graded `Vector`s and their product a `Versor`.
- `notebooks/reference-magnitude.py:177` and `reference-angle-area-volume.py:200`: "Each
  squared number is the area of its shadow" (it is the area squared).

### 3.4 Unstated conditions

VERIFIED unless marked.

- `notebooks/proof-projection-3d.py:38, 262` ("every nonzero a") and
  `proof-cross.py:39, 273` ("every a and b"): step 1 raises when `a` lies along `e_3`
  (its shadow is zero); `proof-cross` also needs `b` not parallel to `a`. The pages
  (`book/docs/proof-projection-3d.rst`, `proof-cross.rst`) do not state it either.
- `book/docs/proof-rotate.rst`: the formula divides by `|x|`, and the zero vector is not
  addressed there (the bootstrap page addresses it).
- `notebooks/dual-3d.py:322-335`: both angles are 90°, but for parallel `a` and `b` the
  dual is zero and the cosine raises.
- `notebooks/frame-qr-2d.py:301`: "Q … a rotation"; for a clockwise frame its
  determinant is −1 (the open task `tasks/frame-qr-2d-q-flips-for-a-clockwise-frame.md`
  covers it).
- `notebooks/reference-rotation.py:45-47, 236`: `R = b * a + |a| * |b|` is zero for
  opposite vectors; `reference-inverse.py:32` omits "nonzero".
- LEAD: `angle-in-any-dimension.py:114`, `projection-rejection-3d.py`,
  `reflection-3d.py:289`.

### 3.5 The chain rule and the reference-notebook rule

- **`left − right = 0` where the 2026-12-26 rule wants a chain.** VERIFIED. 31 cells in
  9 companion notebooks (`levels-of-abstraction.py` 149, 155, 188, 194, 206, 269, 275,
  287; `reflection-3d.py` 217, 223, 253, 286, 296, 304; `frame-qr-2d.py` 274, 286, 337,
  595, 607; `projection.py` 195, 211, 218; `rotation-from-vectors.py` 204, 210;
  `dual-3d.py` 135, 143; `frame-qr-3d.py` 394, 406; `proof-reciprocal-frame.py` 217,
  527; `bootstrap-product.py` 354) and 17 cells in 6 explorations (`displayg2.py:268`;
  `displayg2areas.py` 95, 134, 154, 182, 202, 255, 301; `displayg2transforms.py:155`;
  `displaygraded.py:242`; `displayg3.py` 184, 320, 388, 433; `displayg3measures.py` 114,
  158, 203). `vector-addition.py:38` says "Each check is a chain of equalities" and has
  none. `everything-in-2d.py:33` describes a check as "the two sides subtracted".
- **Reference notebooks that demonstrate by cancellation.** VERIFIED. Eight cells:
  `reference-rotation.py:162, 222, 230, 251`; `reference-dot-product.py:170`;
  `reference-wedge-product.py:101`; `reference-cross-product.py:137`;
  `reference-scalar-product-contractions.py:127`. The rule's grep (`show_equal`,
  `show_mult`) does not catch a bare subtraction.
- **"(proof: to be written)"** on six lines in five reference notebooks, with no task
  (§9.2).
- `book/docs/reference-card.rst:23` says each reference notebook ends with links to the
  pages that teach it; three have none (even-odd-parts, exponential,
  scalar-product-contractions). VERIFIED.

### 3.6 Notation rules

The rejected spellings quoted here are fenced so a re-sweep skips them.

<!-- notation-rule: begin -->

- **Function application without parentheses.** VERIFIED. `\cos\theta` / `\sin\theta` at
  `reference-geometric-product.py:153, 176`, `reference-dot-product.py:122`,
  `reference-wedge-product.py:127`, and in the figure helper
  `src/gacalc/epixscene/frame_scene.py:554, 561` (three reference pages draw it);
  `\cos^2 + \sin^2 = 1` with no angle at `displayrotations.py:288`.
- **Products by juxtaposition.** VERIFIED. `displayrotations.py:246, 268, 270`;
  `displaygraded.py:228-230`; `displayvectorcalc.py:75`; planes written as juxtaposed
  basis vectors at `displaymv.py:88, 368, 375, 382, 396`, `displaytransforms.py:64`,
  `displayg3.py:93, 100, 106`; `book/figures/epix/rotate_ab_step3.py:50`;
  `book/docs/geometry-from-vectors.rst` writes a side as two juxtaposed vectors (LEAD:
  it may be a segment's name).
- **The title "One Dimension: m·x + b"** (`book/docs/one-dimension.rst`) uses the middle
  dot for multiplication.

<!-- notation-rule: end -->

- **An argument that is not one name, and constants missing from a label.** VERIFIED.
  `notebooks/notation.py:122` (`f(x * e_1)`); `vector-addition.py:188, 197`; rotation
  labels `R(a)` at `rotate.py:123`, `proof-rotate-from-a-to-b.py:414`,
  `bootstrap-rotation-from-projection.py:401`; `proof-projection-3d.py:181, 199` write
  `x * e_1` for a coordinate times `e_1` where `x` is a vector.
- **Axis and plane names from school notation** in `proof-projection-3d.py:36-37` and
  the `R_xy`-style names there and in `proof-cross.py`. VERIFIED.
- **Unit vectors labelled with an arrow** at
  `src/gacalc/epixscene/figures/frame_qr_2d.py:91, 98, 296, 303`. VERIFIED.
- **The Unicode 𝒢₂ in running text** at `book/docs/rotation-from-vectors.rst` (twice)
  and `proof-dependencies.rst`, where other pages use LaTeX. LEAD on PDF glyphs.
- **Em dashes** are dense on the oldest pages: 18 on `proof-rotate-from-a-to-b.rst`, 16
  on `proof-projection.rst`, 13 on `blade-square-sign.rst`, 12 on `proof-cross.rst`, 11
  on `rotation-from-vectors.rst`, whose title also has one.
- `book/docs/proof-cross.rst`: "(for cos(θ)² + sin(θ)² = 1)" does not parse as a reason;
  the page's "no determinant" is the one use of that word the outline's rule avoids.
- `book/docs/reference-card.rst`: the reciprocal-frame row uses `a`, `b` where the proof
  page uses `a_1`, `a_2`.

### 3.7 Developer text on reader pages

VERIFIED. `tasks/reference/…` or `tests/…` pointers in student prose
(`defining-g2.py:279`, `frame-qr-3d.py:41`, `proof-reciprocal-frame.py:451`,
`displaymv.py:315`, `displayg2areas.py:222`, `displayg3.py:351`,
`displaygraded.py:209, 352`, `displayproofs.py:39`); `displayvectorcalc.py:54-56`
("sanctioned for this notebook (maintainer, 2026-08-31)"); `frame-qr-2d.py:394` ("the
frame from the reference text"); `displaygraded.py:349` (history); developer comments at
`displayrotations.py:58-64, 79`. `book/docs/frames-qr.rst` names a `tasks/reference/`
path inside an rst comment (not rendered). `book/docs/proof-cross.rst` credits the
author by name for the idea, which is attribution and stays.

### 3.8 Smaller notebook issues

- **Notebook against page.** VERIFIED. `product-from-projection.py:279` has a section
  "Angle, area and perpendicular" that computes no angle;
  `projection-rejection-3d.py:38-40` writes the split with `x` as the constant, the body
  with `a`; `rotation-from-vectors.py:143` calls `versor_rotation` "the sandwich
  `R * x * R^{-1}`" while `R` in that notebook is the full-angle rotor, for which the
  sandwich does not carry `a_hat` to `b_hat`; `dual-3d.py:311-314` has two Markdown
  cells with the code cell between them missing, and `:289` displays a value it never
  compares; `frame-qr-2d.py:365-380` names one frame three ways.
- **Stale cross-references.** VERIFIED. `displayg2transforms.py:95`, `displayg3.py:205`,
  `displaygraded.py:247`, `reference-projection-rejection.py:172, 239`,
  `reference-reflection.py:168`, `reference-rotation.py:279` (links a page with no space
  content).
- **Code rules.** VERIFIED. Hand-built trigonometric versors at
  `reference-rotation.py:122-124, 212-215`; symbolic coefficients not through
  `from_real` at `displayrotations.py:80, 282`, `displaygraded.py:337`,
  `displaymv.py:445, 699`; aliases outside the carve-outs at
  `displaytransforms.py:72-74`, `displayrotations.py:78, 281`, `displaygraded.py:224`,
  `plotting-a-table.py:138`; hand-built symbolic vectors the gate does not see at
  `displayvectorcalc.py:94-97` and ten sites in the companions (the gate counts a name
  in the plot-values list as a use); `displayrotations.py:259` checks with `==`.
- **Reflow-damaged Markdown.** `displaymv.py:167-170`, `displayrotations.py:35-36`.
  VERIFIED in source; LEAD on the rendering.
- `displayrotations.py` has three top-level titles (`:30, :174, :262`). VERIFIED.
- `displaymv.py:660-661`: `prefix="e"` prints coefficients `e_1` beside the basis vector
  of the same name. VERIFIED.
- `README.md`: the layout (`:22-37`) omits `functions.py`, `nbdisplay.py`,
  `nbplotutils.py` and `epixscene/`; `:101-103` three identical lines; about 250 lines
  of API tour with "new in 0.0.x" narration, against the commands-forward rule.
  VERIFIED.

## 4. Code quality (hand-written `src/gacalc`)

### 4.1 High

All four reproduced in the project's container.

- **Absolute float tolerance in the predicates.** `base.py:2521-2527`
  (`is_orthogonal_to`), `base.py:2599-2600` (`is_parallel_to`), `frame.py:107-111`
  (`are_linearly_independent`) compare against 0 with `atol=1e-5`.
  `(1e-3 * g2.e_1).is_orthogonal_to(1e-3 * g2.e_1)` is `True`;
  `(1e-3 * g2.e_1).is_parallel_to(1e-3 * g2.e_2)` is `True`;
  `frame.is_frame([0.003 * g3.e_1, 0.003 * g3.e_2])` is `False`, and `Frame` of two such
  vectors raises "dependent". Exact input is right. Fix: test relative to the operands'
  lengths, in one helper.
- **`project` on a mixed-grade value.** `base.py:3125-3126`.
  `Gn.project(onto=e_1)(2 + 1 * e_1)` and `Gn.project(onto=e_1)(1 * e_1 + (e_1 ^ e_2))`
  both return zero. The function is labelled `Linearity.LINEAR`, and
  `P(2) + P(e_1) != P(2 + e_1)`. This is the mixed-grade remainder of the baseline's
  §4.1. Fix: sum the per-grade branch over the value's grades.
- **`show_equal(match_terms=True)` prints a truncated side.** `nbdisplay.py:867-868`:
  `_uncombined_terms` returns early past `_MOST_TERMS`, dropping the remaining factors;
  `_matched_sides` (`:957`) does not check. For a product of six binomials it returns 32
  of 64 terms and the printed left side has no `k` or `l`. No notebook passes a product
  that long today.
- **A graded value mixed with a higher dimension** is in §5.1 (the generator emits it).

### 4.2 Medium

VERIFIED by running, unless marked.

- **`Gn == Gn` is structural.** `gn.py:144` has no `__eq__`.
  `Gn.from_real((x + 1)**2) * e_1 == Gn.from_real(x**2 + 2*x + 1) * e_1` is `False`; the
  same in 𝒢₂ is `True`. `is_scalar`, `is_vector` and the zero tests use `==`.
- **`project` does not validate `onto`.** `project(onto=zero)` returns zero where
  `reject` and `reflect` raise; `project(onto=Gn.from_real(5))` returns zero;
  `project(onto=[])` raises `TypeError`; a list holding a bivector is accepted
  (`outer_product_of_vectors`, `base.py:2154`, never calls `require_vectors`).
- **`ComposableFunction.__rmatmul__`** (`functions.py:217-221`) recurses forever:
  `3 @ identity()` raises `RecursionError`. No caller.
- **`project_nb` / `reject_nb` have no dimension guard** (`naturalbasis.py:206-256`):
  `project_nb(1*gn.e_1 + 1*gn.e_4, …)` of a vector onto itself returns `e_1`; a 𝒢₂ input
  dies with an unpacking error.
- **Hidden zero in the lazy classes** (`base.py:1576-1579`): `normalize` on a vector
  whose coefficient is a hidden zero returns `nan` after `simplified()`, against its
  docstring.
- **`measure.signed_content` on `Gn`** raises for a dependent pair where its docstring
  promises 0 (`measure.py:206-250`; the baseline's LEAD, now reproduced).
- **`Gn` and floats.** `(3.0*gn.e_1 + 4.0*gn.e_2).magnitude()` is a sympy `Float`;
  `gn.e_5.coefficient_of_blade = {…}` rebinds a shared constant (not frozen);
  `Gn({(2, 1): 1})` stores a non-canonical key.
- **`scale_non_uniform` puts a sympy `Float` into all-float input**
  (`transforms.py:1273, 1287`).
- **Rotation factories disagree on anti-parallel input.** `projection_rotation` raises
  `ValueError`; `versor_rotation` and `rotor_from_vectors` raise a bare
  `ZeroDivisionError`; `versor_from_vectors` returns the zero versor.
  `projection_rotation` with two unsigned symbols on one axis raises "opposite
  directions" though undecided.
- **`CayleyGraph` rejects only directed cycles** (`cayleygraph.py:269-294`): a diamond
  is accepted and `path(a, d)` returns the first route found; the docstring claims "the
  unique morphism".
- **`cayleyscene.ndc_tree`** shows only the first edge of a multi-edge inverse path
  (`:448-457`); a placement spanning two edges dies unpacking (`:254`).
- **`matrix_stack` mutators on a derived stack do nothing, silently**
  (`:247, 285, 323, 420, 449, 469, 543`), the case `_not_a_stack` exists for.
- **A plotted function that raises kills the grapher** (`grapher2d.py:170`;
  `grapher3d.py:283, 298` catch three exception types and let `AttributeError` and
  `OverflowError` through).
- **Zero framebuffer height** divides by zero (`cayley_gl.py:169`, `labels.py:278`).
  LEAD on whether GLFW reports it.
- **Dead display code.** `nbdisplay.py:505-694, 1233-1300` (`show_cancellation`,
  `show_difference` and four helpers) have no caller, implement the display the chain
  rule retired, and the module docstring still leads with them and omits `show_equal`.
- **Figure helpers divide by zero on degenerate plot values**, which notebooks invite
  readers to change: `frame_scene.right_angle:583` (84 calls), `angle_mark:381, 387`,
  `product_triangle:528`, `line_scene.slanted_number_line:458`. VERIFIED by reading.
- **Label colour left set, and dots drawn before it.** LEAD (needs a render). Seven
  `line_scene`/`paper_scene` helpers never reset the label colour; `plot_row:532` and
  nine book scripts draw a dot before setting it.
  `tasks/move-generic-figure-helpers-to-epix.md` and the pipeline doc disagree on
  whether the dot takes the label colour.
- **`book/figures/epix/rotate_goal.py` re-implements `scene2d` inline** and missed three
  helper sweeps (wedge radius, arrowhead, relative sheet). The background colour is
  spelled in four places.
- **Plot values hardcoded** where `values` should rule: `one_dimension.habit`,
  `relative`; `everything_in_2d.stretched:296-298`. `everything_in_2d.py:1473` ends with
  a font size smaller than the scene's.

### 4.3 Low

- **The shared annotation checker** (`check_local_annotations.py` of
  github.com/billsix/runClaudeInContainer) reports 62 sites:
  `tests/test_graded.py:218, 235`, and 12 in each generated module (`rhs`, `plane`,
  `d`), which belong to the generator (§5.3). `notebooks/` and `book/figures/` are
  clean. `tools/check_annotations.py` reports 93 rows repo-wide, 40 in `tools/`.
- **Dead code.** `MultiVectorBase.identity` (repeat), `gn.sym_vec_plane`,
  `_project_via_natural_basis`; gl builders with no in-repo caller (LEAD: another
  project may use them). VERIFIED by `git grep`.
- **`grades()`** returns an unordered list (`base.py:2650`); docstrings show sorted
  ones.
- **Docstrings that misstate the code.** `frame.py:865-874, 936-938`; `base.py:3873`
  (`angle`), `:3194`, `:1608`; `_pipeline.py:724`; `cayley_gl.py:429`;
  `matrix_stack.py:431, 480-518`; `transforms.py:29`; the `versor_rotation` label claim;
  `line_scene.number_line:190`; `paper_scene.carried_paper:129`;
  `scene2d.grid:265, 275`; `_bootstrap_scene.py` (cites figures renamed today);
  `render_epix_figures.py:7`.
- **History in comments.** `base.py:161, 3743, 3746, 4279`; `frame.py:945`;
  `functions.py:416-419`; `gn.py:35, 409`; six sites in cayley and gl; "the hand-drawn
  SVGs these replace" in six figure docstrings.
- **Doctests against the project's rules.** 37 lines in `base.py` and one in `gn.py`
  write a bare symbolic coefficient and hand-assemble the vector; the gate misses them
  because the symbols are imported. `transforms.py:236-237, 1205-1206` likewise.
- **Guards.** `_require_plane(plane, caller)` (`transforms.py:639`) takes a context
  string and is not `@validation_guard`; bare `assert` for narrowing at
  `transforms.py:1732`, `base.py:3200`, `cayleygraph.py:344`, eight sites in
  `cayley_gl.py`.
- **The standard in cayley and gl.** 54 `typing.List/Dict/Tuple/Optional`, 19 bare
  generic annotations, a string option (`realization: str = "cpu"`), `isinstance … else`
  chains with no default, `matrix_stack.py` with no module docstring.
- **Duplication.** The wedge of a list written four ways (`base.py`,
  `frame.py:556, 638`); VAO construction three ways and the two graphers' loops, menus
  and aliases; four right-angle implementations across 15 book scripts;
  `_bootstrap_scene` helpers that copy `frame_scene`/`scene2d`; four copies of the scene
  body.
- **`nbplotutils` is deprecated in its docstring only**: importing it under
  `-W error::DeprecationWarning` passes.
- Juxtaposed products remain in docstrings at `base.py:3142, 3156, 3789`,
  `frame.py:385, 428` (repeat class).

## 5. Generators and tools

### 5.1 High

- **A graded type mixed with a higher-dimension operand drops blades.** Reproduced in
  the container. `tools/gen_specialized.py:4726-4751` (the `case _` arm of
  `dispatch_method`) with `:4339-4371`.
  - `(1 * g2.Vector.e_1) * Gn(e_3)` is the zero `g2.G`; the reversed order is `Gn`
    holding `-e_13`.
  - `(1 * g2.Vector.e_1) + Gn(e_3)` is `g2.G(coeff_e_1=1)`; `g2.G.e_1 + Gn(e_3)` is
    right.
  - `g2.Scalar.from_real(2) * (1 * g3.Vector.e_3)` is zero.
  - Cause: the arm coerces to `G`, and `G.from_blade_dict({(3,): 9})` returns zero
    without raising. The full class's own fallback goes through `Gn`.
  - No test covers it.

### 5.2 Gates that pass without looking

VERIFIED by running or reading.

- **`tools/check_epix_keywords.py:176`** scans `src/gacalc/epixscene/*.py` with a
  non-recursive glob, so the 58 modules of `epixscene/figures/` are never checked.
  Pointed at them it reports 38 positional arguments (all `with_basis_names(r"…")`) and
  70 unknown callees. It also skips any callee deeper than `name.attr(...)`
  (`:133-135`), which hides `epix.camera.at(camera)` at `frame_scene.py:220` and
  `scene3d.py:86`; drops unknown callees in notebooks; crashes on a relative path
  argument with findings (`:208`); and its `KNOWN` table is short for two helpers, so
  `--fix` could write a syntax error.
- **`tools/check_proof_graph.py`'s check mode runs in no gate**: `entrypoint/docs.sh:43`
  runs only `--write-views`. The open task
  `tasks/wire-proof-graph-check-into-make-docs.md` covers it.
- **`tools/check_math_overflow.py`** does not match overfull lines reported "in
  alignment" or "while \\output is active" (`:50-54`), and nothing classed as text; it
  misses overflow inside a `longtable` (recorded in an archived task, tracked nowhere).
  No CI job builds the book.
- **`tools/find_hand_built_symbolic.py`** scans nothing and exits 0 when run from
  another directory (cwd-relative roots), skips a file with a syntax error (`:241`), and
  does not see symbols imported from `gacalc.gn` or a sum written with aliases (§3.8,
  §4.3).
- **`tools/check_doc_regions.py`** checks `src/gacalc/*.py` at the top level only and
  never that an including page names a region that exists. The shared
  `check_sphinx_regions.py` is not vendored. No book page includes a region today.
- **`proofs/check.sh`** does not gate `set_option`: nothing stops a linter being
  switched off in a proof file. `ReciprocalFrame3D.lean:364-365` raises two limits,
  which is fine; an allowlist would keep it to those.
- **`tools/render_epix_figures.py`**: a misspelled figure name renders nothing and exits
  0; a failed figure leaves its old output in place. LEAD.
- `tools/check_annotations.py` and `tools/check_lean_arch_doc_names.py` are reports that
  always exit 0, as documented; the second is named `check_`.

### 5.3 Medium

VERIFIED by running or reading, unless marked.

- **`Scalar.from_blade_dict` skips the canonical-key check** (`:4970-4995`):
  `g2.Scalar.from_blade_dict({(2, 1): 5})` returns `Scalar(0)` where `Vector` raises.
  Reproduced. `generate_scalar` hand-builds three methods the shared builders already
  make (repeat of the baseline's §5.2).
- **`Versor.sandwich`'s fallback returns `G`**, not the operand's type it is annotated
  with (`:4744-4748`); `Versor.zero().sandwich(v)` raises a bare `ZeroDivisionError`.
- **The `__rmul__` fallback computes `self * lhs`** (`:5059-5061, 6905-6907`; repeat,
  dormant).
- **The generator discards ruff's result**: `ruff check --fix` runs with `check=False`
  and its output dropped, and a missing ruff only warns. (A reader saw `import numpy`
  unused in a host copy of `g2.py`; the container's regenerated file has no such import,
  so that part is not reproduced.)
- **Unannotated locals in the generated modules** (12 per module, §4.3) come from the
  generator's templates.
- **Generated docstring examples break the project's rules**: a bare blade as a value
  (`:720, 779, 2145, 3762, 3772`), a symbolic coefficient not through `from_real`
  (`:698, 731-733, 791, 879, 1283, 2151, 2181`); three nested functions in 𝒢₂'s
  `rotate_90_degrees` have no docstring; `Odd`'s class docstring names 𝒢₃ in every
  dimension.
- **Function size and reach.** `generate_graded_type` is 1,625 lines; `main()` nests
  `generate_constants`, `generate_quarter_turn` and `inject_method_docstrings`, so no
  test can import them, and three docs describe them as module-level.
- **`tests/test_generator.py` covers the naming helpers and a few cases.** Untested:
  `dispatch_method` (with the arm of §5.1), `product_overload_stubs`, `eq_method`,
  `class_header_stmts`, `inject_region_markers`, `inject_method_docstrings`,
  `selected_dims`, and nine more.
- **`tools/ci_local.py` differs from the canonical copy** in three trailing-comma
  rewraps, though `pyproject.toml:90-91` says byte-identical; it calls `sys.exit` at
  import when PyYAML is missing (`:60-63`), which `--doctest-modules` would hit.

### 5.4 Low

- `term_grade_key` (`:300-333`) depends on the hash seed for a term with two symbols of
  one operand; the output was byte-identical across the seeds tried. VERIFIED.
- A numpy integer widens a product's type: `v * np.int64(2)` is a `G` (`:6866`).
  VERIFIED.
- Dead code: `ROTATE_90_METHOD_DOC` and `ROTATE_METHOD_DOC` text, the always-identity
  `cast` parameters, `linear`'s `gn_op_cls`, `astbuild.return_construct`'s cast branch
  (repeat). VERIFIED.
- "There is no string-template layer" (`astbuild.py:27`, `gen_specialized.py:102`) while
  `line_map_method_def` (`:6329-6369`) parses f-string source. VERIFIED.
- Stale or history comments at
  `:458, 3781-3785, 3991, 4076, 4098, 4601, 5355, 6583, 6853, 8161`; a parameter named
  `cast` shadows `typing.cast` in four functions; 54 functions have no docstring.
  VERIFIED.
- Nine tools and `entrypoint/pyproject_requirements.py` lack the licence header
  `CLAUDE.md` requires on every `.py` (`check_annotations`, `check_changelog`,
  `check_epix_keywords`, `check_lean_arch_doc_names`, `check_notebook_prose_width`,
  `ci_local` (vendored), `derive_lean_algebra`, `grapher3d_render_probe`,
  `render_epix_figures`). VERIFIED.

## 6. Tests

### 6.1 High

VERIFIED.

- **The g4 and g5 tests run in no gate, and `make dist` ships g4 and g5.**
  `tests/test_sandwich_grades.py:187-243`, `test_conformance.py:43-49` and
  `test_odd.py:135-141` build their higher-dimension cases only when the modules import,
  so CI (g1–g3) skips them silently. `make test-all-dims` appears only at
  `Makefile:311-319`: no workflow and no release target runs it. `dist`
  (`Makefile:517-527`) generates all five and builds with no test. A host tree holding
  gitignored `g4.py`/`g5.py` shows those tests passing.
- **`tests/test_reference_notebook_identities.py` does not cover what `CLAUDE.md`
  says.** 18 reference notebooks, 13 test functions: none for angle-area-volume,
  even-odd-parts, grade-projection, inverse, scaling-translation. In the tested pages
  many stated forms have no assertion (reverse, magnitude, rotation, reflection,
  projection-rejection, dual, exponential; only the first reciprocal vector; one of five
  contraction forms). `scalar_product` has no call site in `tests/`.

### 6.2 Medium

- **Tests that cannot fail for the property they name.** VERIFIED.
  `test_bivector_rotation.py:104-117` (uses `positive=True` and a simplifying `==` for a
  guard against `sqrt(theta**2)`); `test_isclose.py:28-33` (`test_symmetric` passes
  under the asymmetric formula too); `test_focus_to_matrix.py:58-61` (no assert).
- **A forward oracle built with the operation under test.** VERIFIED.
  `test_line_to_line_projection.py:65`, `test_line_to_line_rejection.py:65`,
  `test_line_and_plane.py:118`; weaker cases at `test_unit_bivector_i.py:68-85`,
  `test_measure.py:222-233`, `test_frame.py:341-351`.
- **Edge behaviour no test pins.** VERIFIED. The anti-parallel and zero-operand cases of
  §4.2; `cosine` and `abs_sin` with a zero vector.
- **"Symbolic proof" over the positive orthant only** (repeat of the baseline's §6.2).
  `test_graded.py:379-390`, `test_rotor_from_vectors.py:56, 92, 112`. VERIFIED.
- **Unmarked heavy cases.** LEAD for the container. On the host,
  `test_frame.py::test_reciprocal_frame_is_the_kronecker_delta[gn-3d-symbolic]` took 9.4
  s and three more took 2 to 6 s; `test_frame.py:378, 397` use the list without the slow
  marks.
- **Coverage gaps** (public names never named in `tests/` and with no doctest).
  `epixscene`: nothing beyond the import boundary, and the lean CI image drops its
  doctests; `nbdisplay.show_equal` (41 notebooks) and two `at_values` overloads;
  `nbplotutils` 12 of 22 (repeat); `gl.cayley_gl` 23 of 28 and `_pipeline` 17 of 18;
  `base.validation_guard`, `describe_caller`. Conformance has no row for `normalize`,
  `magnitude`, `cosine`, `abs_sin`, `sandwich`, `scalar_product`.

### 6.3 Low

VERIFIED unless marked.

- Lean names cited in prose with no `twin:` line:
  `test_frame.py:384-386, 416-417, 435-436`, `test_frame_class.py:329-331, 425-426`,
  `test_plane_rotation.py:218`, `test_rotor_from_vectors.py:108`,
  `test_sandwich_grades.py:27-28` (which also cites `sandwich_preserves_dot`, asserted
  by no test).
- `tools/check_annotations.py --path tests`: 10 rows in 5 files; it skips `_`-prefixed
  names, so it misses `test_measure.py:102-103`, `test_generator.py:30`,
  `test_matrix_template.py:66`.
- Helpers duplicated across files: `is_zero` (4), `assert_same` (5, three bodies),
  `tolerant` (3), and the cayley tests' rotations and samples.
- History comments (13), an empty section header at `test_generator.py:85-87`, and
  `test_matrix_template.py:407` named for two cases and testing one.
- Doctest candidates (plain value asserts): 14 sites in `test_exp.py`,
  `test_transforms.py`, `test_multivector.py`, `test_rotate_90_degrees.py`,
  `test_pseudoscalar_square_sign.py`. LEAD.

### 6.4 Checked clean

All 40 `twin:` names in `tests/` resolve; the four files with `slow` marks are in
`CI_LOCAL_SLOW_PATHS`; every test file carries the right licence header; the baseline's
§6.1 tests that could not fail are fixed.

## 7. Proofs

No HIGH finding. All 42 files are imported by `GacalcProofs.lean`; the axioms gate walks
every project constant and allows only the three standard axioms; no `sorry`, `admit`,
`axiom`, `native_decide`, `unsafe` or `implemented_by`; all 33 `lean=` names in the
dependency graph, all 81 distinct `twin:` names in tests and notebooks, and every
theorem a book page names are declared.

### 7.1 Medium

VERIFIED by `git grep` or by signature, unless marked.

- **Twelve Lean `twin:` tags have no Python twin.** `Cross.lean:33`;
  `Exp.lean:44, 100, 105`; `G2.lean:275, 279`; `G3.lean:294`;
  `Reflect.lean:38, 70, 121`; `Rotation2D.lean:137`; `Sandwich.lean:111`.
- **Comments citing names that do not exist.** `G2.lean:36` (`dot_eq_coord_sum`);
  `TrigEquiv.lean:20` (`G2.vec_mul`); `Rotation2D.lean:249` (`rotor_unit'`).
- **Doc comments that say more than the statement.** `Sandwich.lean`
  `sandwich_preserves_wedge` (a nonzero condition the statement lacks);
  `Measures.lean:10-12` against `:41-43`; `G1.lean:93-95`; `proofs/README.md:92` credits
  `Measures.lean` with a form it no longer has.
- **Scalars in, object built inside** (the house rule).
  `Sandwich.lean:571, 584, 618, 632, 638`; `Exp.lean:75-98`; `TrigEquiv.lean:50` and
  `NaturalBasis2D.lean:252` (the two `_coord` leaves left); `Rotation2D.lean:218`;
  `PlaneRotation3D.lean:168` (builds a vector where `dual i` is meant). The `Sandwich`
  and `Exp` items carry over from the 2026-11-22 record.
- **Dead declarations.** `Sandwich.sandwich_fixes_orthogonal`,
  `sandwich_plane_invariant`, `Rotation2D.rot_from_to`, `Exp.isRotor_expBivectorGeneral`
  (all carried over); `G2.e_1_mul_e_12`, `e_2_mul_e_12` and `NaturalBasis2D.e2_mul_e12`
  (two names for one fact); `G2.vec_eq_smul`. About 30 more are a LEAD from a script.
- **Unused hypotheses kept.** `Bootstrap2D.lean:48`, `NaturalBasis.lean:125`;
  `StudentTrigForms.lean:50, 84, 90, 102, 118, 124` (carried over). LEAD:
  `RightTriangle.proj_eq_magnitude_mul_cos` may not need `normSq b ≠ 0`.

### 7.2 Low

- **Notation in doc comments.** 75 spaced stars (29 in `GeneralInverse.lean`, 11 in
  `Gn.lean`, 10 in `Reflect.lean`, 9 in `VolumeChange2D.lean`); juxtaposed products in
  `G1.lean:162`, `G2.lean:401, 425, 433`, `Sandwich.lean:72, 182, 700`,
  `Projection3D.lean`, `Lagrange.lean:5`, `Rotation2D.lean:22, 180`; the middle dot as
  multiplication in the `smul_smul` docs and `Projection2D.lean:14`. New for the files
  added since 2026-11-22, otherwise carried over. VERIFIED.
- **History or plans in comments.** `Rotation3D.lean`'s module doc,
  `Rotation2D.lean:38, 46, 149`, `TrigEquiv.lean:19`, `MathlibBridge.lean:10, 23`,
  `GeneralInverse.lean:22-24`.
- **Stale pointers and leftovers.** `Predicates3D.lean:94`, `Predicates2D.lean:7`,
  `G2.lean:72`; empty section headers at `G3.lean:414` and `Sandwich.lean:709`;
  `G1.lean`'s law order against `algebra-teaching-order.md` (carried over).
- `GnG2G3.lean:122, 260`: `ofG2` and `ofG3` are `if … else if` chains on the blade.
  LEAD: a `match` may not be available there; a comment saying so would answer the
  total-dispatch rule.
- `lean.yml` runs on `v*` tags only, so a proof broken on `master` shows at a release or
  in `make ci-local` when `proofs/` changed. By decision; noted because the unprefixed
  `0.1.1` tag never triggered it (§8.3).

## 8. Build, container, CI, packaging

### 8.1 High

VERIFIED.

- **`pytest` is unpinned and comes from dnf.** `entrypoint/01-install-base.sh:31`
  installs `python3-pytest`; it is in no extra and not in `constraints.txt`; there is no
  `/venv/bin/pytest`. `CLAUDE.md:569-572` gives the reason gate tools are pinned ("a dnf
  package cannot be pinned, and CI's fresh image would get a newer gate than a local
  one"). Fix: add it to the `dev` extra or `entrypoint/image-requirements.in`, run
  `make update-pins`, and drop the dnf line.
- **`constraints.txt` was not written by `make update-pins`.** Its first lines read
  "This file was autogenerated by uv … uv pip compile …"; the target
  (`Makefile:379-380`) writes a `pip freeze` with its own header, and moved to pip on
  2026-12-01. The file last changed in `e4108196` (2026-12-03). `CLAUDE.md:563-566`
  calls it "a `pip freeze` of a clean venv". LEAD on how the 2026-12-03 edit was made.

### 8.2 Medium

- **`.dockerignore` omits** `proofs/.lake` (7.6 GB here), `output/`, `book/docs/_build/`
  and the `gacalc-*.tar` that `make image-export` writes. Nothing is baked (each `COPY`
  names a path), so the cost is context transfer. VERIFIED gap; LEAD on the cost. The
  baseline listed this file as clean.
- **Fetch scripts can ask for credentials.** `entrypoint/install-epix.sh:35-38` and
  `install-texexp.sh:19-22` run `git fetch` without `GIT_TERMINAL_PROMPT=0`, an empty
  `GIT_ASKPASS` or a cleared `credential.helper`. VERIFIED.
- **`make upload`, `upload-test` and `release` mount `~/.pypirc` and pass
  `TWINE_PASSWORD` into the container** (`Makefile:53, 531-566`). The project documents
  this on purpose; the shared rule of 2026-12-14 says no publish credential enters a
  container. A decision for the maintainer (question 2).
- **`shell-exec` publishes port 8888** (through `SHELL_RUN_FLAGS`), so a second one
  beside a running `make shell` should fail to bind. LEAD (this session passed
  `EXPOSE_PORT=` each time).
- **`make docs` is in no CI job**, so the overflow check and the book build run only
  when someone runs them. An archived record
  (`tasks/archive/2026/12/26/named-basis-vectors-step-2-epix-figures.md:9`) says the
  book build "was left to `make ci-local`", which never runs it.

### 8.3 Versions, changelog, tags

VERIFIED with a version sort and the PyPI JSON API.

- `pyproject.toml` 0.3.0, `CHANGELOG.md` `[0.3.0] — 2026-12-25`, newest tag `v0.3.0`,
  PyPI newest 0.3.0: consistent. `[Unreleased]` holds two Breaking entries.
- **There is no `v0.2.0` tag** (PyPI has 0.2.0; the changelog has
  `[0.2.0] — 2026-12-22`), and none for 0.1.0. **The 0.1.1 tag is `0.1.1`, without the
  `v`**, so `lean.yml` never ran for it. `CHANGELOG.md:7-8` says "versions match the
  `git` tags and PyPI releases".
- `[0.3.0]` is dated 2026-12-25; tag `v0.3.0` (`c8e78e77`) is dated 2026-12-24.

### 8.4 Low and checked clean

- Low, VERIFIED: the comment at `Makefile:349-362` sits above the wrong target;
  `Dockerfile:175-176` and `entrypoint/docs.sh:63` say ePiX coexists with matplotlib;
  `Dockerfile:26-32` says the Lean block "sits FIRST" below the mdformat step;
  `entrypoint/format.sh:18` passes `--line-length=88` on the command line while
  `pyproject.toml` sets none; `01-install-base.sh:37` installs `pinentry` (LEAD that it
  is a leftover); `sympy`, `pandas`, `setuptools` and `wheel` are also installed from
  dnf and shadowed by venv copies; no standalone `make type-check` (repeat); `docs`,
  `jupyter`, `spyder` and `lean` list `image` as a prerequisite, so the feature-flag
  guard runs after a build (LEAD).
- Clean: `format.sh`, `docs.sh` and `proofs/check.sh` run every step and propagate
  failure; no batch target has `-it`; no agent socket, `~/.ssh`, `~/.gnupg` or whole
  runtime-directory mount; the Jupyter port is published on 127.0.0.1; every CI-run
  target has `: image`; workflows are `checkout@v5` and one `make` line with
  `MINIMAL_IMAGE=1`; every entrypoint script is executable; every target the docs name
  exists; the mdformat scripts are byte-identical to the canonical ones; `ruff`, `ty`
  and basedpyright are pinned.

## 9. Open-task backlog

### 9.1 The 23 open tasks

Priority, difficulty, date added (from `git log --diff-filter=A`), state.

| Task | Status | P | D | Added | State |
| -- | -- | -- | -- | -- | -- |
| `show-equal-displays-nothing` | proposed | 3 | 2 | 12-26 | waits for go-ahead (one question) |
| `everything-in-2d-and-the-book` | in flight | 3 | 7 | 12-26 | waits on eight proposals |
| `named-basis-vectors` (umbrella) | in progress | 4 | 6 | 12-26 | waits on step 3 |
| `port-latex-math-layout-advice-to-the-sandboxes` | proposed | 4 | 3 | 12-26 | the work is in two other repositories |
| `named-basis-vectors-step-3-graphers` | blocked | 5 | 3 | 12-26 | code built; a display check remains |
| `imgui-ids-for-labels-from-data` | proposed | 5 | 2 | 12-24 | ready on go-ahead |
| `angle-in-space-used-before-its-page` | proposed | 5 | 4 | 12-22 | one question |
| `selinux-support-across-containers` | proposed | 5 | 3 | 12-22 | waits on a doc that does not exist yet |
| `generalize-reject-reflect-higher-grade` | proposed | 5 | 4 | 06-04 | six questions, since August |
| `wire-proof-graph-check-into-make-docs` | proposed | 6 | 2 | 12-22 | one question |
| `move-generic-figure-helpers-to-epix` | proposed | 6 | 5 | 12-25 | three questions |
| `parallelogram-foundational-narrative` | blocked | 6 | 3 | 08-27 | a maintainer decision, since August |
| `frame-qr-2d-q-flips-for-a-clockwise-frame` | proposed | 7 | 2 | 12-25 | ready on go-ahead |
| `levels-of-abstraction-book-voice-pass` | proposed | 7 | 3 | 10-01 | the maintainer's own work |
| `proof-projection-book-voice-pass` | proposed | 7 | 3 | 10-04 | the maintainer's own work |
| `grassmann-absolute-relative-units` | proposed | 7 | 3 | 08-27 | deferred by the maintainer |
| `affine-flats-lines-planes-from-points` | blocked | 7 | 7 | 08-27 | a maintainer decision, since August |
| `typing-base-return-types-redesign` | parked | 7 | 6 | 11-08 | parked |
| `gn-graded-typing-implement` | proposed | 8 | 6 | 10-28 | no consumer; parked in effect |
| `push-delicate-coordinate-core-tier` | in progress | 8 | 8 | 10-03 | mostly done; doc stale |
| `verify-textbook-lesson-pages` | blocked | 8 | 1 | 11-21 | needs the maintainer's copy of the book |
| `branded-coordinate-space-types` | parked | 9 | 7 | 08-27 | parked |
| `port-book-to-osbook-latex` | parked | 10 | 9 | 10-08 | parked |

No open task's work is already done in the tree.

### 9.2 Findings

VERIFIED unless marked.

- **`tasks/proof-projection-book-voice-pass.md:20, 32, 44`** say the draft banners are
  gone; `book/docs/proof-projection.rst:17` carries the draft note (added 2026-11-09).
- **`tasks/push-delicate-coordinate-core-tier.md:249-262`** lists a dozen declarations
  as still on their bridges and says to do a speed-up task first; `:57-63` of the same
  doc (2026-12-01) says two `_coord` declarations remain, which the tree confirms
  (`NaturalBasis2D.lean:252`, `TrigEquiv.lean:50`), and the speed-up task is archived.
  Difficulty 8 no longer fits.
- **`blocked` used for a maintainer decision** in
  `affine-flats-lines-planes-from-points.md` and
  `parallelogram-foundational-narrative.md`; the standard keeps `blocked` for a testable
  outside gate, and `grassmann-absolute-relative-units.md:6` says so about itself. Two
  blocked tasks carry mid-range priority numbers (5 and 6).
- **Quoted code that has changed.** `typing-base-return-types-redesign.md:19, 87, 144`
  (the suppression is now `incompatible-method-override`);
  `generalize-reject-reflect-higher-grade.md:18, 51, 71, 108` (the default now raises a
  `ValueError`; the `assert` is a guard), with garbled Markdown at `:180-183`.
- **`tasks/named-basis-vectors.md`**: "the three steps below" above four; its Context
  still says the graphers hardcode `x`, `y`, `z` though the code is built; step links
  are relative to the doc.
- **`tasks/show-equal-displays-nothing.md:36`**: two of its six line numbers in
  `notebooks/everything-in-2d.py` moved when this branch added to that file, and the doc
  does not give the calls' arguments.
- **`tasks/selinux-support-across-containers.md:13`** depends on
  `tasks/reference/selinux-and-containers.md` in runClaudeInContainer, which does not
  exist there.
- **Work the archive leaves open that no task tracks**: the placeholder pages `hook`,
  `three-dimensions` and the prose of `frames-qr`; the overflow checker's `longtable`
  gap; the "Not done" Lean list of
  `tasks/archive/2026/12/19/lean-general-gn-product-and-hestenes-dot-wedge.md:85-93`;
  removing the deprecated `gacalc.nbplotutils` (two releases since); the six "(proof: to
  be written)" identities
  (`tasks/archive/2026/11/30/reference-notebooks-lookup-only-drop-the-equality-checks.md:37-48`);
  "Missing character U+007F" in the PDF log (noted in four records, never traced);
  whether Python adopts the general inverse; the upstream `build_py.sh` fix
  (`tasks/archive/2026/11/19/epix-type-stubs-for-pyright.md:62-67`).
- **`tasks/adhoc/lean-proofs-fit-review/lean_usage.py`** is an orphan: its task is
  archived, and promote-or-remove has been an unanswered question since 2026-11-25.
- Low: no created stamp in four tasks; prose after the Priority and Difficulty numbers
  in two.

### 9.3 Checked clean

No SHA cited by an open task or the December archive dangles (eight belong to another
repository and say so); all 48 `covers:` tokens name existing entry ids; neither outline
in `tasks/sources/` has a duplicate id, a missing parent, or a `skip` without a reason;
`tasks/adhoc/.keep` exists.

- One coverage tag is wrong in effect: `book/docs/trigonometry.rst:13-14` carries two
  `covers:` tags on a one-line placeholder, so the coverage report counts both entries
  covered. LEAD (the report was not run).

## 10. Archive hygiene (2026-11-09 to 2026-12-26; 187 docs)

No doc in the range holds a live plan, an "Open questions" section or a non-done status
line; no bare first-name stamp; every removed ad-hoc script is described as removed.

### 10.1 Not rewritten into done-records

VERIFIED.

- `tasks/archive/2026/11/09/generalize-sandwich-other-grades.md:14-120` keeps "Blocked /
  not done", "What to consider later", "Why deferred", in mixed tense.
- Four docs of 2026-11-30 keep a plan-shaped opening
  (`figures-fix-label-collisions-in-plane-figures.md`,
  `geometric-product-in-the-plane-cos-squared-plus-sin-squared.md`,
  `reference-magnitude-pythagoras-figure-and-wedge-as-base-times-height.md`,
  `reference-reverse-show-the-reverse-in-the-plane.md`); two docs cite a "Plan step"
  that was dropped.
- First-person or live wording at
  `tasks/archive/2026/11/25/apply-2026-11-06-naming-and-scope-rules.md:3, 62, 118-123`
  (a live "Owed" section) and four smaller sites;
  `tasks/archive/2026/12/22/release-0.2.0.md:45-50` keeps an "Owed to the maintainer"
  list.
- Leftover `Priority`/`Difficulty` header lines in 24 docs (18 of them on 2026-11-18).

### 10.2 Superseded decisions with no note

VERIFIED: no "Superseded" line on any of these.

- Peel head-first (`tasks/archive/2026/11/18/frame-inverse-head-first-recursion.md:16`),
  reversed the same day.
- Basis vectors written plain (`tasks/archive/2026/11/09/book-notation-sweep.md:7`,
  `book-restructure-parts.md:76`), reversed 2026-11-17.
- The three cheat-sheet pages (two docs of 2026-11-20 and 2026-11-22), replaced
  2026-11-29.
- Values first, then symbolic, with subtraction checks (three docs of 2026-11-16),
  replaced 2026-11-17 and again by the chain rule today.
- `uv pip` (`pin-image-dependencies.md:26, 41`,
  `dockerfile-pin-every-venv-install.md:16`), replaced 2026-12-01.
- "Hand-written forms are checked, not trusted" (2026-11-29), removed from the pages
  2026-11-30.

### 10.3 Dangling or stale references

VERIFIED.

- About 30 `tasks/<slug>.md` pointers in 20 docs name tasks since archived, some with
  "still open" beside them (for example three docs of 2026-11-16 on
  `tasks/bare-2d-bootstrap-pages.md`, now under `tasks/archive/2026/12/10/`).
- Two SHAs exist only as unreachable objects and will dangle after a gc: `cb74f2c` and
  `968eec6` in
  `tasks/archive/2026/11/17/notebook-text-vector-notation-matches-output.md:3, 167, 226`.
- `tasks/archive/2026/12/10/bare-2d-bootstrap-pages.md:143, 225` still says `sp*`
  figures after today's rename.
- `tasks/archive/2026/12/14/remove-gnupg-mount.md:22-24` blames 151 `ty` diagnostics on
  an unpinned `ty`; it was pinned on 2026-12-01. LEAD: the red baseline was never
  explained.
- Paths right when written and moved since, with no note: 12 docs cite
  `book/docs/notebooks/*.py` (moved 2026-11-19).

## Carried over from the previous review

Baseline: `tasks/review/2026/11/08/repo-review.md`. The status tool
(`review_status.py … --carried-over`) reports 38 follow-ups: 37 done, 1 open, 0
untracked, all matched by section. Each was re-checked against the tree where a cheap
check exists.

| Baseline item | Tool | In the tree today |
| -- | -- | -- |
| Required §2.1: `ty` step and `: image` on `make test-all-dims` | open | **fixed** (`Makefile:314`); the tool reads "open" because the parked `typing-base-return-types-redesign` cites the section |
| Required §4.1: `project` for grade(A) > grade(B) | done | fixed for pure grades; **the mixed-grade case is still wrong** (§4.1) |
| Required §4.1: `draw_ndc`, `project_sp` z-axis guard | done | fixed (`project_sp` is now `project_nb`; a new guard gap is §4.2) |
| Required §5.1: three generator bugs | done | fixed (none reproduces); a new mixing bug is §5.1 |
| Required §5.1: `tools/reorder_lean.py` | done | fixed (file removed) |
| Required §7.1: the parallel claim; the axioms gate | done | fixed |
| Required §8.1: Jupyter on 127.0.0.1 | done | fixed (`Makefile:71`) |
| Required §3.3: the sine formula and the sign claim | done | fixed |
| Recommended §8.2: `MINIMAL_IMAGE=1` and `check-notebooks` in CI | done | fixed |
| Recommended §8.1: the masked base install; pinned dependencies | done | fixed, except `pytest` (§8.1) |
| Recommended §5.2: `check_annotations.py` a gate or not called enforcement | done | fixed (documented as a report); its floor doc is stale (§2.2) |
| Recommended §6.1: tests that cannot fail | done | fixed; three new ones (§6.2) |
| Recommended §4.2, §5.3: medium library bugs; generated docstrings | done | fixed; `Scalar.from_blade_dict` and the `__rmul__` fallback **still open** (§5.3) |
| Recommended §3.2, §3.4, §3.5: book order, notation sweep, cross-references | done | fixed |
| Recommended §1.2: refresh `book-outline.md` | done | **drifted again** (§1.2) |
| Recommended §1.1: false Lean-gate and architecture claims | done | partly: the `Projection2D.lean` claim and the module count are **still wrong** (§1.1) |
| Recommended §1.2, §9.1, §2.3, §4.2, §7.2, §8.3 | done | fixed (the 0.1.0 question was resolved; a new tag gap is §8.3) |
| Optional §10.1–§10.4, §2.4, §3.6, §6.3, §6.4, §7.2 | done | fixed; the same classes recur in the newer archive (§10) and in two source citations (§2.3) |
| Optional §4.3, §5.4, §7.3: low cleanups | done | partly: `MultiVectorBase.identity`, `ScalarN` in docs, `return_construct`'s dead branch, `[[slug]]` links, `G1.lean`'s order **still present** |

## Suggested follow-ups

Required means a wrong answer, a false statement in front of a reader, or a gate that
does not do what the docs say.

- [F1] Required: fix the graded-with-higher-dimension mixing in the generator and add a
  test. §5.1
- [F2] Required: fix `project` on mixed-grade values, and validate `onto`. §4.1, §4.2
- [F3] Required: make the float predicates relative to the operands' lengths. §4.1
- [F4] Required: stop `show_equal(match_terms=True)` printing a truncated side. §4.1
- [F5] Required: pin `pytest`, and regenerate `constraints.txt` with `make update-pins`.
  §8.1
- [F6] Required: run the full-dimension gate before `make dist`, or assert the expected
  dimensions in a test. §6.1
- [F7] Required: correct the false statements on reader pages and the mislabelled
  chains. §3.3
- [F8] Required: make `tools/check_epix_keywords.py` scan the figure modules, then fix
  what it reports. §5.2
- [F9] Required: tag 0.2.0 (and decide on `0.1.1`), or correct the changelog's sentence.
  Matters at the next release, which `lean.yml` keys on. §8.3
- [F10] Recommended: rewrite the reference docs that still teach the subtraction check,
  matplotlib and `decrease_grade`, and fix the Lean names they cite. §1.1, §2.1
- [F11] Recommended: cover the five untested reference notebooks and the unasserted
  forms, or narrow the claim in `CLAUDE.md`; move the eight cancellation cells into
  tests. §6.1, §3.5
- [F12] Recommended: convert the 48 subtraction cells to chains (the rule is dated
  today, so this is the sweep it implies). §3.5
- [F13] Recommended: state the missing conditions on the proof pages and notebooks. §3.4
- [F14] Recommended: fix the teaching-order breaks (the dot product in
  `plotting-a-table`, the product-based projection in bootstrap steps 3 and 4). §3.2
- [F15] Recommended: the medium library fixes (`Gn.__eq__`, `__rmatmul__`, the
  `naturalbasis` guard, hidden zeros, the anti-parallel rotation errors, `CayleyGraph`
  cycles, figure helpers on degenerate values). §4.2
- [F16] Recommended: the generator's medium items and its untested functions. §5.3
- [F17] Recommended: make the remaining vacuous gates fail (proof graph, overflow
  patterns, hand-built symbolic, `set_option`, the generator's ruff step). §5.2, §5.3
- [F18] Recommended: refresh `lean-ga-proof-architecture.md`, `book-outline.md`,
  `galgebra-comparison.md` and the stale status text; trim `CLAUDE.md`. §1.1, §1.2, §2.2
- [F19] Recommended: update the stale open tasks, and open tasks for the untracked
  leftovers. §9.2
- [F20] Recommended: correct proposal 2 in `tasks/everything-in-2d-and-the-book.md`
  before it is acted on. §3.2
- [F21] Recommended: `.dockerignore`, the fetch scripts' credential prompts, the
  `ci_local.py` copy. §8.2, §5.3
- [F22] Optional: the notation sweep of the notebooks, figure labels and Lean comments.
  Matters when the voice pass reaches those pages. §3.6, §7.2
- [F23] Optional: remove developer text from reader pages. §3.7
- [F24] Optional: Lean cleanups (twin tags, dead declarations, scalar-argument theorems,
  unused hypotheses). §7.1
- [F25] Optional: archive hygiene (superseded notes, stale pointers, the two unreachable
  SHAs, done-record rewrites). Matters before the next history squash. §10
- [F26] Optional: low code cleanups, licence headers on the tools, test helper
  duplication. §4.3, §5.4, §6.3
- [F27] Optional: tests for the display helpers and the figure helpers. §6.2

## Open questions for the maintainer

1. Should `make dist` run `make test-all-dims` first (about 1.5 hours), or is a lighter
   check that g4 and g5 import and pass their own tests enough? (§6.1)
2. `make upload` and `make release` pass the PyPI credential into the container. Should
   the upload move to the host, as the 2026-12-14 rule says for a push, or is PyPI a
   recorded exception? (§8.2)
3. Should a graded value combined with a higher-dimension operand widen to `Gn`, as the
   full class does, or raise? (§5.1)
4. Should `book/docs/defining-g2.rst` keep "versor" for a scalar plus a bivector and
   drop the claim that it agrees with "a product of vectors", or use another word for
   the even elements? (§3.3)
5. May a reference notebook show a hand-built trigonometric versor
   (`reference-rotation.py`), since it states a form, or do the factories rule there
   too? (§3.8)
6. Should the two tasks marked `blocked` on a maintainer decision become "proposed,
   waiting on answers"? (§9.2)
7. Should `tasks/adhoc/lean-proofs-fit-review/lean_usage.py` be promoted to `tools/` or
   removed? (§9.2; asked 2026-11-25)
8. Should `gacalc.nbplotutils` be removed in the next release, which is already a
   breaking one? (§9.2)
9. Is `book/figures/epix/rotate_goal.py` exempt from the shared scene helpers, or was it
   missed? (§4.2)
