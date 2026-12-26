# Named basis vectors, step 1: names and printing

Built on 2026-12-26, part of `tasks/named-basis-vectors.md`.

`base.set_basis_names("time", "distance")` replaced the whole `set_blade_symbols` map
with one entry per blade of the named vectors, a higher blade printing as their product;
with no names it reset to the e-notation. Names were held to letters, digits and spaces.
`base.basis_label(index, default)` returned one vector's current name, and
`base.with_basis_names(latex)` rewrote hand-typed e-notation. A blade mixing named and
unnamed vectors kept its e-notation. `latex_visible_length` already skipped `\mathrm`.
Tests went into `tests/test_blade_symbols.py`.
