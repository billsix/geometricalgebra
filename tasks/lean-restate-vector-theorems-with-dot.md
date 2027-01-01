# Lean: restate the theorems about two vectors with `dot`

**Status:** in progress (go-ahead: William Emerison Six <billsix@gmail.com>, 2027-01-01)

**Priority:** 7

**Difficulty:** 6

**Created:** 2027-01-01

**Source:**
`tasks/archive/2027/01/01/lean-dot-or-scalar-product-in-each-vector-theorem.md`, finding
5; `tasks/reference/lean-ga-proof-architecture.md`, "Dot or scalar product in a
statement about two vectors"

**Depends on:**
`tasks/archive/2027/01/01/lean-dot-links-and-missing-vector-theorems.md`, and the
answers to questions 1 and 2 of
`tasks/archive/2027/01/01/lean-dot-or-scalar-product-in-each-vector-theorem.md`

## BLUF

100 theorems state a fact about two vectors with `scalarProduct`, where the page, the
Python and Hestenes write the dot product. Restate each in the form the table gives it.
Done when `tasks/reference/lean-scalar-product-statements.md`, regenerated, has no row
of the first two classes left in form (i), and the Lean gate passes.

## Context

Read first: `tasks/reference/lean-ga-proof-architecture.md`, "Dot or scalar product in a
statement about two vectors"; `tasks/reference/lean-scalar-product-statements.md` (the
worklist: the rows whose class is "the dot product of two vectors is meant", 83, or "…
one with no theorem that it is a vector", 17); `CLAUDE.md`, "What the Lean proofs are
for" and "Every piece of math comes in three forms".

- **The forms.** (ii) `dot a b` where the product is a multivector or compared with
  zero; (iii) `(dot a b).s` where the number enters arithmetic. By the table: 45
  theorems take (ii), 43 take (iii), 12 take both, use by use.
- **What a restatement costs** was measured on 16 samples
  (`tasks/adhoc/lean-restate-vector-theorems-with-dot/DotForms.lean`): a form (iii)
  proof starts with `rw [dot_s_vec ha hb]` and then runs as it does now; a form (ii)
  hypothesis is used through `(dot_eq_zero_iff ha hb).mp`.
- **Callers.** A restated theorem's callers rewrite with it, so each restatement is
  followed by a build; work file by file in import order.
- **Twins and pages.** 33 of the 168 carry a `twin:` tag and 45 are named on a book
  page. If names change (question 2), the tags and the citations change in the same
  commit; `git grep "twin: <name>"` finds the twins.
- The definitions `cos_between`, `frameMap`, `invReciprocal`, `peelLast`, `peelMid` and
  `peelFirst` use the product as a number and are part of this task: form (iii).

## Milestones

The check of each is `make shell-exec CMD="bash proofs/check.sh"`: `[lean] OK`, exit 0,
and `python tools/check_one_step_proofs.py` finds no fault. Group by file, in import
order, so every milestone is a tree that builds:

1. **The algebra files** (`G2`, `G3`, `Gn`, `GnG2G3`): the split
   `mul a b = add (dot a b) (wedge a b)` and the norm theorems.
2. **Projection, rejection, reflection and the natural basis.**
3. **The cross product, the measures and the trigonometric forms,** with `cos_between`.
4. **The reciprocal frames** (`ReciprocalFrame2D`, `ReciprocalFrame3D`; 34 theorems),
   with their four definitions.
5. **The rest,** and the table regenerated.
6. **Twins, pages and documents.** Check: `make test` passes, the format gate, and
   `python tools/check_lean_arch_doc_names.py`.
7. **One voice.**

## Decisions

1. **The house form:** `dot a b` where the product is a multivector or is compared with
   zero, `(dot a b).s` where the number enters arithmetic (William Emerison Six
   <billsix@gmail.com>, 2027-01-01, taking the recommendation; answer 1 of
   `tasks/archive/2027/01/01/lean-dot-or-scalar-product-in-each-vector-theorem.md`).
2. **A restated theorem whose name contains `scalarProduct` is renamed to say `dot`,**
   in the commit that restates it, with its `twin:` tags and the book's citations
   (William Emerison Six <billsix@gmail.com>, 2027-01-01; answer 2 of the same).

## Open questions

None.
