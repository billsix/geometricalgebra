import GacalcProofs.G2
import GacalcProofs.G3

/-! # Grade projection: `r_vector_part`, `even_part`, `odd_part`

    The grade-r selector `⟨a⟩_r` keeps the grade-r coefficients and zeros the rest (gacalc
    `r_vector_part`, base.py); it is defined in `G2.lean` and `G3.lean`, above the wedge that is
    written with it; `even_part`/`odd_part` sum the even/odd grade parts
    (base.py). The projection laws — idempotence, completeness (the parts reassemble the
    whole), and even+odd = whole — are coordinate leaves. "Obvious by construction," but named here so
    the contraction/inner-product proofs can lean on them. -/
namespace GacalcProofs

namespace G2

/-- Even part `⟨a⟩₀ + ⟨a⟩₂`. -/
noncomputable def evenPart (a : G2) : G2 := add (rVectorPart 0 a) (rVectorPart 2 a)

/-- Odd part `⟨a⟩₁`. -/
noncomputable def oddPart (a : G2) : G2 := rVectorPart 1 a

/-- **Idempotence:** `⟨⟨a⟩_r⟩_r = ⟨a⟩_r`. -/
theorem rVectorPart_idem (r : ℕ) (a : G2) :
    rVectorPart r (rVectorPart r a) = rVectorPart r a := by
  rcases r with _ | _ | _ | n <;>
    simp only [rVectorPart, add, smul, one, e_1, e_2, e_12] <;> ext <;> ring

/-- **Completeness:** `⟨a⟩₀ + ⟨a⟩₁ + ⟨a⟩₂ = a`. -/
theorem rVectorPart_complete (a : G2) :
    add (add (rVectorPart 0 a) (rVectorPart 1 a)) (rVectorPart 2 a) = a := by
  simp only [rVectorPart, add, smul, one, e_1, e_2, e_12]; ext <;> ring

/-- **Even + odd = whole:** `even_part a + odd_part a = a`. -/
theorem even_add_odd (a : G2) : add (evenPart a) (oddPart a) = a := by
  simp only [evenPart, oddPart, rVectorPart, add, smul, one, e_1, e_2, e_12]; ext <;> ring

/-! ### dot and wedge as grade projections (the Python `r_vector_part` view)

    Python defines the products AS grade projections of the geometric product
    (`inner_product = ⟨a*b⟩_|r−s|`, `outer_product = ⟨a*b⟩_(r+s)`, `scalar_product = ⟨a*b⟩₀`); the Lean
    `scalarProduct`/`wedge` are coordinate-level for speed. These bridges record that the coordinate forms ARE the
    grade projections. See `tasks/reference/lean-ga-proof-architecture.md` → "Scalars into the algebra". -/

/-- **Lean's `scalarProduct` is the grade-0 part of the geometric product** — Python's
    `scalar_product = ⟨a*b⟩₀`: `scalar (a·b) = ⟨a b⟩₀`. (`scalarProduct` reads `(a b).s`; this names it as a grade
    projection.) Holds for all multivectors; it is the book's dot product only for two vectors. -/
theorem scalarProduct_eq_rVectorPart_zero (a b : G2) : scalar (scalarProduct a b) = rVectorPart 0 (mul a b) := by
  simp only [scalar, scalarProduct, rVectorPart, smul, one]; ext <;> ring

/-- **The wedge of two vectors is the grade-2 part of their geometric product** — Python's
    `outer_product = ⟨a*b⟩_(r+s)` with `r = s = 1`: `a∧b = ⟨a b⟩₂` for vectors. -/
theorem wedge_eq_rVectorPart_two {a b : G2} (ha : IsVector a) (hb : IsVector b) :
    wedge a b = rVectorPart 2 (mul a b) := by
  obtain ⟨has, ha12⟩ := ha
  obtain ⟨hbs, hb12⟩ := hb
  simp only [wedge_table, rVectorPart, mul_table, smul, e_12, has, ha12, hbs, hb12]; ext <;> ring

end G2

namespace G3

/-- Even part `⟨a⟩₀ + ⟨a⟩₂`. -/
noncomputable def evenPart (a : G3) : G3 := add (rVectorPart 0 a) (rVectorPart 2 a)

/-- Odd part `⟨a⟩₁ + ⟨a⟩₃`. -/
noncomputable def oddPart (a : G3) : G3 := add (rVectorPart 1 a) (rVectorPart 3 a)

/-- **Idempotence:** `⟨⟨a⟩_r⟩_r = ⟨a⟩_r`. -/
theorem rVectorPart_idem (r : ℕ) (a : G3) :
    rVectorPart r (rVectorPart r a) = rVectorPart r a := by
  rcases r with _ | _ | _ | _ | n <;> rfl

/-- **Completeness:** `⟨a⟩₀ + ⟨a⟩₁ + ⟨a⟩₂ + ⟨a⟩₃ = a`. -/
theorem rVectorPart_complete (a : G3) :
    add (add (add (rVectorPart 0 a) (rVectorPart 1 a)) (rVectorPart 2 a)) (rVectorPart 3 a) = a := by
  simp only [rVectorPart, add]; ext <;> ring

/-- **Even + odd = whole:** `even_part a + odd_part a = a`. -/
theorem even_add_odd (a : G3) : add (evenPart a) (oddPart a) = a := by
  simp only [evenPart, oddPart, rVectorPart, add]; ext <;> ring

/-! ### dot and wedge as grade projections (the Python `r_vector_part` view) — see the G2 note above -/

/-- **Lean's `scalarProduct` is the grade-0 part of the geometric product** (3D) — Python
    `scalar_product = ⟨a*b⟩₀`: `scalar (a·b) = ⟨a b⟩₀`. Holds for all multivectors; it is the book's dot
    product only for two vectors. -/
theorem scalarProduct_eq_rVectorPart_zero (a b : G3) : scalar (scalarProduct a b) = rVectorPart 0 (mul a b) := by
  simp only [scalar, scalarProduct, rVectorPart, zero]

/-- **The wedge of two vectors is the grade-2 part of their geometric product** (3D) — Python
    `outer_product = ⟨a*b⟩_(r+s)` with `r = s = 1`: `a∧b = ⟨a b⟩₂` for vectors. -/
theorem wedge_eq_rVectorPart_two {a b : G3} (ha : IsVector a) (hb : IsVector b) :
    wedge a b = rVectorPart 2 (mul a b) := by
  obtain ⟨has, ha12, ha13, ha23, ha123⟩ := ha
  obtain ⟨hbs, hb12, hb13, hb23, hb123⟩ := hb
  simp only [wedge_table, rVectorPart, mul_table, has, ha12, ha13, ha23, ha123, hbs, hb12, hb13, hb23, hb123]
  ext <;> ring

end G3

end GacalcProofs
