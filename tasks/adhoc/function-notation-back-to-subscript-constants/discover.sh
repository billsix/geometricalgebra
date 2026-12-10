#!/usr/bin/env bash
# Lists every line that writes a function with constants after a semicolon, an empty
# box, or the definition sign, in the places a reader sees math.
cd "$(git rev-parse --show-toplevel)" || exit 1
git grep -n -E '\\Box|□|≝|overset\{\\text\{def\}\}|\([^();]*; [^()]*\)' -- \
    book notebooks src/gacalc tasks/reference CLAUDE.md README.md CHANGELOG.md \
    ':!tasks/archive' ':!book/docs/notebooks' \
    > tasks/adhoc/function-notation-back-to-subscript-constants/data/before.txt
wc -l < tasks/adhoc/function-notation-back-to-subscript-constants/data/before.txt
