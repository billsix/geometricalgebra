#!/usr/bin/env bash
# The discovery step of tasks/archive/2027/01/01/lean-dot-or-scalar-product-in-each-vector-theorem.md:
# every line of the Lean proofs that mentions `scalarProduct`, saved as a snapshot, and
# then the inventory of the declarations those lines belong to.
#
# Run from anywhere: bash tasks/adhoc/lean-restate-vector-theorems-with-dot/discover.sh
# It writes data/mentions.txt and data/inventory.tsv beside itself and prints the counts.
set -u
here="$(cd "$(dirname "$0")" && pwd)"
cd "$(git -C "$here" rev-parse --show-toplevel)" || exit 1

status=0
mkdir -p "$here/data"

# Each line is "file:line:text" for a line holding the whole word scalarProduct or a
# name built on it, such as scalarProduct_comm or toG2_scalarProduct.
git grep -n 'scalarProduct' -- 'proofs/GacalcProofs/*.lean' >"$here/data/mentions.txt" || status=1
echo "lines that mention scalarProduct: $(wc -l <"$here/data/mentions.txt")"

python3 "$here/inventory.py" >"$here/data/inventory.tsv" || status=1
echo "declarations in the inventory: $(($(wc -l <"$here/data/inventory.tsv") - 1))"

exit "$status"
