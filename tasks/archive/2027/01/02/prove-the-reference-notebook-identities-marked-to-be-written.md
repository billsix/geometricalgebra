# Every identity of the reference notebooks cites a proof

**Status:** done 2027-01-02 (go-ahead: William Emerison Six <billsix@gmail.com>,
2027-01-02)

**Source:** `tasks/review/2026/12/26/repo-review.md` §9.2 F19

**Commit:** `7a37e153`

Eight sentences in six reference notebooks ended "(proof: to be written)": a test
checked the identity and nothing proved it. (The review counted seven; one more is the
space section of `reference-scalar-product-contractions.py`.) Each now names a Lean
theorem, and the tests of the same identities carry their `twin:` tags.

| The identity | The theorem |
| -- | -- |
| the quarter turn is the vector times `e_12` | `rot90_eq_mul_e12`, which existed |
| a vector dotted with a bivector, in the plane | `dot_wedge_eq_signedArea_smul_rot90` |
| the same in space | `dot_wedge_eq_sub` |
| a vector contracted into a bivector is their dot product | `leftContraction_vec_bivector`, in `G2` and `G3` |
| the rejection in the plane, as a number times a quarter turn | `reject_eq_signedArea_div_smul_rot90` |
| the first reciprocal vector as a cross product | `recip1_eq_smul_cross` |
| a triple wedge and the signed volume | `wedge_wedge_eq_signedVolume_smul` |

**Checked:** `git grep "to be written" -- notebooks` finds nothing, and the Lean gate
prints `[lean] OK`.
