# `show_equal` refuses to display nothing

**Status:** done 2027-01-02 (go-ahead: William Emerison Six <billsix@gmail.com>,
2027-01-02)

**Source:** `tasks/archive/2026/12/26/equality-chains-readable-layout.md`, "What was
found"

**Commit:** `e65bdfda`

Six `show_equal` calls put an empty equation on the page, where the sentence above had
promised an equality. `equality_chain_latex` (`src/gacalc/nbdisplay.py`) left out every
value too wide to print, so a chain of two such values with no name had no steps. It now
raises `ValueError` and asks for a name on both sides, and the six cells show their
equation.

- **The cells:** in `notebooks/angle-in-any-dimension.py`, `defining-g2.py`,
  `displayg3.py`, `reflection-3d.py`, and two in `everything-in-2d.py`. Each names both
  sides, and each still checks that the sides are equal.
- **Checked:** every notebook was run and its chains recorded: of the 359 chains that
  the 69 notebooks display, none is empty. Tests in `tests/test_equality_chain.py` hold
  the refusal.
- The rule is in `tasks/reference/equality-chain-layout.md`, and the change a user of
  the package sees is in `CHANGELOG.md`.

## Decision

An empty chain raises, and does not print `(too long to print)` between the names: only
the notebook's author can name the sides. The maintainer approved fixing the six cells
on 2027-01-01 without choosing between the two; the recommendation was taken.
