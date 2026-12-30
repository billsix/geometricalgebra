#!/bin/sh
# Discovery commands for the Hestenes and Sobczyk survey (2026-12-30).
# Run from the repo root. Paths are relative; the gitignored generated
# modules src/gacalc/g1.py, g2.py, g3.py are not searched: tools/gen_specialized.py
# is their source of truth.
set -eu

# All mentions (98 lines; saved as hits.txt in this directory).
git grep -n -i -E "hestenes|sobczyk" -- '*.py'

# Full-title page citations (19 lines).
git grep -n "Clifford Algebra to Geometric Calculus" -- '*.py'

# Page and equation citations, filtered from the full hit list.
git grep -n -i -E "hestenes|sobczyk" -- '*.py' | grep -i -E "p\. |page|eq\.? ?[0-9]|eqs? ?[0-9]"
