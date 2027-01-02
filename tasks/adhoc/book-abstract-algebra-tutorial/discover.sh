#!/usr/bin/env bash
# Count, for each notion of abstract algebra, the uses and the files in
# proofs/GacalcProofs/. Comments are left in: a count is a lead, and the reference
# document tasks/reference/abstract-algebra-in-the-proofs.md says what was read.
# Run from anywhere: bash tasks/adhoc/book-abstract-algebra-tutorial/discover.sh
cd "$(git rev-parse --show-toplevel)" || exit 1

# count LABEL REGEX: one line, "LABEL: uses in files"
count() {
    local label="$1" regex="$2" uses files
    uses=$(git grep -h -o -E "$regex" -- 'proofs/GacalcProofs/*.lean' | wc -l)
    files=$(git grep -l -E "$regex" -- 'proofs/GacalcProofs/*.lean' | wc -l)
    printf '%-34s %5d uses in %3d files\n' "$label" "$uses" "$files"
}

echo "== tactics, each standing for the laws of a structure"
# A tactic is a whole word: "ring", and not "ring_nf" or "noncomm_ring".
count "ring" '(^|[^_[:alnum:]])ring($|[^_[:alnum:]])'
count "ring_nf" '(^|[^_[:alnum:]])ring_nf($|[^_[:alnum:]])'
count "field_simp" '(^|[^_[:alnum:]])field_simp($|[^_[:alnum:]])'
count "abel" '(^|[^_[:alnum:]])abel($|[^_[:alnum:]])'
count "module" '(^|[^_.[:alnum:]])module($|[^_[:alnum:]])'
count "noncomm_ring" '(^|[^_[:alnum:]])noncomm_ring($|[^_[:alnum:]])'
count "linear_combination" '(^|[^_[:alnum:]])linear_combination($|[^_[:alnum:]])'

echo "== structures named in a declaration"
# A Mathlib class name as a whole word, such as "instance : Ring (Gn n)".
for name in AddCommGroup AddCommMonoid Group CommGroup Monoid Ring CommRing Field \
    Module Algebra Subgroup Submodule Subalgebra Ideal Quotient LinearMap AlgHom RingHom \
    LinearIsometry CliffordAlgebra QuadraticForm InnerProductSpace; do
    count "$name" "(^|[^_.[:alnum:]])$name(\$|[^_[:alnum:]])"
done

echo "== maps between structures, by their arrows"
count "linear map (→ₗ)" '→ₗ'
count "algebra homomorphism (→ₐ)" '→ₐ'
count "equivalence (≃)" '≃'

echo "== instances"
git grep -n -E '^(noncomputable )?instance' -- 'proofs/GacalcProofs/*.lean'

echo "== theorems that are a law of a structure, by name"
# The usual names of the laws: mul_assoc, add_comm, mul_one, neg_add_cancel, smul_add ...
git grep -n -E 'theorem (add|mul|smul|zero|one|neg|sub)_(assoc|comm|zero|one|add|mul|smul|neg|cancel|self)' \
    -- 'proofs/GacalcProofs/*.lean' | sed -E 's/^(.{150}).*/\1/'
