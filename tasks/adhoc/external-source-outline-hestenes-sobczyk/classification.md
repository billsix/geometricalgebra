# Hestenes and Sobczyk survey, classification (2026-12-30)

Source: `discover.sh` (run from the repo root); the raw output is `hits.txt` (98 lines).
Scope: all of `src/`, `tests/`, `tools/`, `notebooks/`; entries in
`tasks/sources/hestenes-sobczyk.toml` were built from `src/` and `tests/` only. No
citation in any file was changed.

## Counts

- 98 hits total. 37 are name-only: `make_orthogonal_frame_hestenes*` / `hestenes_*`
  identifiers and Lean `twin:` names, not citations.
- 19 full-title page citations: 17 in `src/gacalc/base.py`, 1 in `src/gacalc/frame.py`,
  2 in `tests/test_frame.py`. Every page is 4-27.
- 5 equations cited by number: 2.9c, 3.1, 3.2, 3.6, 3.7.
- The rest are bare mentions (notation, "Hestenes dot", naming): see below.

## Page citations -> outline entry

- p. 4: `src/gacalc/base.py:2169` `r_vector_part`, `:2208` `is_homogeneous_of_grade_r`,
  `:2256` `is_r_vector`, `:2656` `scalar_part` -> `grades`
- p. 5: `src/gacalc/base.py:2730` `reverse` -> `reverse`
- p. 6: `src/gacalc/base.py:1727` `inner_product`, `:1827` `outer_product` ->
  `inner-and-outer-products`
- p. 8: `src/gacalc/base.py:2926` `even_part`, `:2951` `odd_part` -> `parity`
- p. 9: `src/gacalc/base.py:2531` `is_orthogonal_to` -> `orthogonality`
- p. 13: `src/gacalc/base.py:1517` `magnitude`, `:1884` `scalar_product` ->
  `magnitude-and-scalar-product`
- p. 14: `src/gacalc/base.py:2977` `cosine` -> `cosine`
- p. 18: `src/gacalc/base.py:2783` `inverse`, `:3091` `project`, `:3223` `reject` ->
  `inverses-projection-rejection`
- p. 27: `src/gacalc/frame.py:16` (module docstring, frame definition),
  `tests/test_frame.py:17`, `:234` -> `frames`

## Equation citations -> outline entry

- Eq. 2.9c: `src/gacalc/base.py:3184` (inside `project`; no page given) -> `eq-2-9c`
- Eq. 3.1: `src/gacalc/frame.py:233`, `:377` (prefix blades `A_k`);
  `tests/test_frame.py:234` -> `eq-3-1`
- Eq. 3.2: `src/gacalc/frame.py:244`, `:382` (closed-form orthogonalization);
  `tests/test_frame.py:234` -> `eq-3-2`
- Eqs. 3.6, 3.7: `src/gacalc/frame.py:582` (reciprocal frame from the frame's
  pseudoscalar) -> `eq-3-6`, `eq-3-7`
- `src/gacalc/frame.py:244` also cites "(H&S p. 27-28)" for the reciprocal frame;
  recorded in the `frames` entry's note, not as a separate entry.

## Bare mentions (no page or equation; survey only)

- `src/gacalc/base.py:1624` (explicitly "Not from Hestenes/Sobczyk"), `:1786`,
  `:1982-1985`, `:2050`, `:3031`, `:4316`
- `src/gacalc/frame.py:57`, `:306`, `:374`, `:400-401`, `:442`, `:463-464`
- `src/gacalc/gn.py:148` (Hestenes' notation); `src/gacalc/measure.py:93` (content,
  "Hestenes/Williamson-Trotter's way"); `src/gacalc/naturalbasis.py:3, 37, 273`
- `tools/gen_specialized.py:142, 144, 371, 395, 410, 426, 1481, 1488, 1495, 5155`
  (notation and the grade-0-excluding dot; no pages)
- `tests/test_fixed_grade_dot_wedge.py:16`, `tests/test_naturalbasis.py:20, 69`,
  `tests/test_frame.py:232, 242, 249-291, 341` (comments, docstrings and
  `make_orthogonal_frame_hestenes` uses)
- `notebooks/everything-in-2d.py:3808`, `notebooks/frame-qr-2d.py:635`,
  `notebooks/levels-of-abstraction.py:44`

## Not entered

Edition, publisher, year and ISBN: not stated anywhere in the code, so the banner
carries only authors and title. Every harvested page is `page_verified = false`. No
`decision` was stated for any entry, so all are left `undecided`. Equation statements
from `src/gacalc/frame.py` were not copied into the outline; only the equation numbers
were.
