# Write functions with subscript constants again (`T_b`, `S_m`), not `f(x; constants)`

**Done:** 2026-12-10, in the overnight batch the maintainer (William Emerison Six
<billsix@gmail.com>) authorized that day.

## What was done

The `f(x; constants)` notation that
`tasks/archive/2026/12/01/function-notation-general-input-x.md` put through the book was
replaced, as a forward rewrite, by subscript constants: `S_m(x)`, `T_b(x)`, `R_θ(x)`,
`R_a^b(x)`, `proj_a(x)`, `rej_a(x)`, `ref_a(x)`, composed as `f = T_b ∘ S_m`. The rules
are in `tasks/reference/function-notation.md`; the reader's explanation is
`book/docs/notation.rst`.

- **Why a forward rewrite, not `git revert`:** 125 commits sat on top of the 2026-12-01
  ones (`1ca928d4`, `39c63044`, `66644626`); a trial revert in a scratch worktree
  conflicted in 6, 9 and 40 files, and would also have dropped the rules kept below.
- **Codemod (one-shot, removed at archive; in git history):**
  `tasks/adhoc/function-notation-back-to-subscript-constants/`
  (`discover.sh`, its worklog `data/before.txt` and `data/files.txt`, and
  `rewrite_notation.py`, a balanced-parenthesis rewriter with doctests; idempotent, a
  second run changed 0 files). It rewrote about 108 files: book pages, notebooks, figure
  modules, reference docs and `CLAUDE.md`. The mappings: `t(X; b)` → `T_{b}(X)`, `s` →
  `S_`, `proj`/`rej`/`ref` with their constant → subscript, `r(X; θ)` → `R_{θ}(X)`,
  `r(X; a, b)` → `R_{a}^{b}(X)` and its inverse `(R_{a}^{b})^{-1}`; a box argument drops
  its parentheses (`T_{b} \circ S_{m}`); a function that holds no constant of interest
  (`f`, `p`, the frame map) loses the semicolon part.
- **By hand:** figure labels split across string literals (`rotate`,
  `rotation_from_vectors`, `proof_rotate_from_a_to_b`, `one_dimension` figure modules);
  `projection.rst` and `reflection.rst` (the `≝` blocks and the "Most mathematics books
  write …" sentences went; the subscript is introduced in prose);
  `proof-rotate-from-a-to-b.rst`; the `notation` chapter (`book/docs/notation.rst`,
  `notebooks/notation.py`), rewritten around `S_m`, `T_b`, `T_3 ∘ S_2` against
  `S_2 ∘ T_3`, `f = T_b ∘ S_m`, the inverses `T_3^{-1} = T_{-3}` and
  `S_2^{-1} = S_{1/2}`, and a closing paragraph naming `R_θ`, `R_a^b` and `proj_a`;
  `tasks/reference/function-notation.md` (rewritten), `CLAUDE.md` ("Functions: constants
  as subscripts"), `book-outline.md`, `book-notebook-teaching-style.md` and
  `reduction-to-standard-position.md`.
- **gacalc's labels** (`src/gacalc/functions.py`):
  `function_label(name, constants, *, superscript=None, inverse=False)` prints `T_{b}`,
  `R_{a}^{b}`, `R_{\theta}^{-1}` and `(R_{a}^{b})^{-1}`.
  `translate`/`uniform_scale`/`scale_non_uniform` print `T`/`S`, `versor_rotation` and
  `rotation_from_to` print `R_{from}^{to}`, the quarter turn `R_{\pi/2}` (generator
  `tools/gen_specialized.py` and its test). `CHANGELOG.md`'s unreleased BREAKING labels
  entry from 2026-12-01 was rewritten in place to the subscript forms, since the
  semicolon labels were never released.

## Decisions

The maintainer's, 2026-12-10 ("your recommendations to all"): keep the input `x` and
output `y`, no destructured arguments, the `e_1`-axis names and projection "`x` onto
`a`"; uppercase `S`, `T`, `R`, with `proj`/`rej`/`ref` keeping their operator names;
drop the `≝` translation sentences; rewrite the `notation` chapter; labels back to
subscripts with a `CHANGELOG.md` entry; rotation by an angle is `R_θ(x)`.

Taken by the agent during the work (logged for review):

- **The `□ + b` one-input machine in `book/docs/vector-addition.rst` stays.** It
  predates 2026-12-01 and describes "add `b` to whatever comes in", not a held constant.
- **The rejection vector `\vec{\mathbf{r}}`** in the dual-3d and frame-QR pages is a
  vector, not the rotation, so the codemod's `r(…)` rule never touched it.
- **`R` names both the rotation function and the rotor** on `geometric-product.rst`, as
  it did before 2026-12-01; the context (`R_θ(x)` against `R * x * R̃`) tells them
  apart.
- **The frame map loses its constants** (`f(x)`, label `f_{v_1, …, v_n}`), rather than
  carrying every frame vector as a subscript in prose.
- **`function_label` gained a `superscript=` keyword** for `R_a^b`, instead of encoding
  from/to as two subscripts.
- **The CHANGELOG entry was edited in place**, not given a second entry that undoes the
  first, since neither was released.

## Verification

In the image via `make shell-exec`: `entrypoint/format.sh` (ruff, ty, the prose-width
and ePiX-keyword checks, the changelog check, mdformat) clean; `make generate` and
`pytest -m "not slow"` 1474 passed, 3 skipped; `basedpyright notebooks/` 0 errors. The
book (`entrypoint/docs.sh`, HTML + PDF, with its math-overflow check) was built in the
host-built full image, since the local `gacalc` image is a lean one without ePiX: 759
pages, "0 equations and tables more than 10pt too wide". The `notation` page and the
changed figure labels (`proof_rotate_from_a_to_b`, `one_dimension.relative`) were looked
at in the HTML build. The PDF log lists about 93 "Missing character U+007F in
FreeSerif/B"; no tracked source contains that byte, so it comes from the toolchain, and
whether it predates this work was not checked.
