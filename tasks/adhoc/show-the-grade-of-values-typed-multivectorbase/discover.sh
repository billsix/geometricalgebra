#!/usr/bin/env bash
# List local bindings annotated MultiVectorBase (or a list/tuple/Sequence of it) in the
# hand-written library modules and examples/. Run from anywhere; writes data/bindings.txt.
cd "$(git rev-parse --show-toplevel)" || exit 1
out=tasks/adhoc/show-the-grade-of-values-typed-multivectorbase/data/bindings.txt
git grep -nE '^\s+[A-Za-z_0-9]+: (list\[|tuple\[|Sequence\[|collections\.abc\.Sequence\[)?MultiVectorBase[^=]*= ' -- \
    src/gacalc/base.py src/gacalc/frame.py src/gacalc/gn.py src/gacalc/measure.py \
    src/gacalc/standardposition.py src/gacalc/transforms.py src/gacalc/vectorcalc.py \
    src/gacalc/functions.py src/gacalc/cayley src/gacalc/epixscene src/gacalc/gl \
    src/gacalc/nbdisplay.py examples >"$out"
wc -l <"$out"
