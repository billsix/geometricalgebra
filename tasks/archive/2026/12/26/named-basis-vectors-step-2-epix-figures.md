# Named basis vectors, step 2: the ePiX figures

Built on 2026-12-26, part of `tasks/named-basis-vectors.md`.

Every hand-typed basis label in `gacalc.epixscene` and `nbplotutils` was wrapped in
`with_basis_names` (a one-shot codemod, then `paper_scene.carried_paper` by hand, since
a default argument is evaluated at import). `check_epix_keywords.py` learned the new
call. With no names set the function returned its argument unchanged, so the book's
figure labels were unchanged by construction; `make docs` was left to `make ci-local`.
