import Mathlib

/-! # 𝒢₂ from scratch: dot and wedge as the parts of the geometric product

    A self-contained construction of the 2D geometric algebra over ℝ in the basis
    {1, e₁, e₂, e₁*e₂}, with the Euclidean geometric product (e₁²=e₂²=1,
    e₁*e₂=−e₂*e₁). It proves the facts the book derives from rotation:

      * for vectors u, v:  u*v = (u·v) + (u∧v)*e₁*e₂,
      * the **dot product** is the symmetric part  ½*(u*v + v*u)  (its scalar part), and
      * the **wedge product** is the antisymmetric part  ½*(u*v − v*u)  (its e₁*e₂ part),
      * the unit pseudoscalar squares to −1:  I² = −1 = (−1)^(r*(r−1)/2) with r = 2.

    ## Representation: coordinates as fields, basis blades as *elements*

    A multivector is a real linear combination of the four basis blades
    `1`, `e₁`, `e₂`, `e₁*e₂`. We store it concretely by its four real **coefficients**
    (`s`, `c1`, `c2`, `c12`) — a field is a coefficient, so it is an `ℝ`. But the
    basis blades themselves are NOT reals: `e₁`, `e₂` are *vectors* and `e₁*e₂` a
    *bivector* — elements of the algebra. So they are defined below as genuine values
    `one`, `e_1`, `e_2`, `e_12` of type `G2` (e.g. `e_1 : G2`, not `ℝ`), and the GA
    multiplication table (`e_1_sq`, `e_1_mul_e_2`, `e_2_mul_e_1`, `e_12_sq`) is proved
    from the product. `eq_smul_basis` shows every `g : G2` is `s*1 + c1*e₁ + c2*e₂ +
    c12*e₁*e₂`, tying the coefficient fields back to the basis elements.

    This mirrors the standard GA-in-Lean formalizations — Mathlib's `CliffordAlgebra`
    and pygae/lean-ga (Wieser & Song, *Formalizing Geometric Algebra in Lean*, 2021,
    arXiv:2110.03551) — where a basis vector `eᵢ` maps into the algebra via the linear
    map `ι Q : M →ₗ[R] CliffordAlgebra Q`, so `ι Q eᵢ : CliffordAlgebra Q` is an
    *element of the algebra* and the scalars enter via `algebraMap R _`. Those use a
    basis-free tensor-algebra quotient; gacalc's Lean policy is standalone/from-scratch
    (see `tasks/reference/lean-for-gacalc.md`), so we use the concrete coordinate model
    here and reserve the abstract `CliffordAlgebra` for the *equivalence* direction.

    "Special case + equivalence to the general case": the dot here equals the
    coordinate sum u₁*v₁ + u₂*v₂ (`scalarProduct_vec`), i.e. the general Euclidean dot
    product / Mathlib's `@inner ℝ (EuclideanSpace ℝ (Fin 2))`. (The book's full
    sin/cos → rotation → geometric-product derivation is in `Rotation2D.lean`; this
    module establishes the dot/wedge-as-parts step it culminates in.) -/
namespace GacalcProofs

/-- An element of 𝒢₂, stored by its four real **coefficients** on the basis blades
    {1, e₁, e₂, e₁*e₂}. The fields are coefficients, hence reals; the basis blades
    themselves are the elements `one`/`e_1`/`e_2`/`e_12 : G2` defined below.

    (No `deriving Repr/DecidableEq`: `ℝ` is noncomputable, so those instances don't
    compile — and proofs don't need them. `@[ext]` gives the `ext` tactic a
    componentwise extensionality lemma.) -/
@[ext]
structure G2 where
  s : ℝ    -- coefficient of the scalar unit 1     (grade 0)
  c1 : ℝ   -- coefficient of the basis vector e₁    (grade 1)
  c2 : ℝ   -- coefficient of the basis vector e₂    (grade 1)
  c12 : ℝ  -- coefficient of the unit bivector e₁*e₂ (grade 2)

namespace G2

/-! ### The basis blades as elements, and the vector constructor -/

/-- The zero multivector — an element of 𝒢₂, the additive identity. -/
def zero : G2 := { s := 0, c1 := 0, c2 := 0, c12 := 0 }

/-- The scalar unit `1` (grade 0) — an element of 𝒢₂. -/
def one : G2 := { s := 1, c1 := 0, c2 := 0, c12 := 0 }

/-- The basis vector e₁ (grade 1) — an element of 𝒢₂, NOT a real. -/
def e_1 : G2 := { s := 0, c1 := 1, c2 := 0, c12 := 0 }

/-- The basis vector e₂ (grade 1) — an element of 𝒢₂. -/
def e_2 : G2 := { s := 0, c1 := 0, c2 := 1, c12 := 0 }

/-- The unit bivector e₁*e₂ (grade 2) — an element of 𝒢₂. Equals `mul e_1*e_2`
    (`e_1_mul_e_2`); it is the unit pseudoscalar `I` in 2D. -/
def e_12 : G2 := { s := 0, c1 := 0, c2 := 0, c12 := 1 }

/-- A grade-1 vector from its two coordinates (its e₁ and e₂ coefficients); equals
    `x*e₁ + y*e₂` (`vec_eq_smul`). -/
def vec (x y : ℝ) : G2 := { s := 0, c1 := x, c2 := y, c12 := 0 }

/-- A **scalar** `a` (grade 0) as a 𝒢₂ element, in place of `⟨a,0,0,0⟩` — the embedding ℝ ↪ 𝒢₂
    `a ↦ a*1`. The grade-0 constructor; pairs with `IsScalar` exactly as `vec` pairs with `IsVector`.
    Preferred over `smul a one` for turning a scalar into an element of the algebra. -/
def scalar (a : ℝ) : G2 := { s := a, c1 := 0, c2 := 0, c12 := 0 }

/-- The unit pseudoscalar I = e₁*e₂. -/
def I : G2 := e_12

/-! ### Addition and the vector-space operations -/

/-- Componentwise addition. -/
noncomputable def add (a b : G2) : G2 := ⟨a.s + b.s, a.c1 + b.c1, a.c2 + b.c2, a.c12 + b.c12⟩

/-- Componentwise subtraction. -/
noncomputable def sub (a b : G2) : G2 := ⟨a.s - b.s, a.c1 - b.c1, a.c2 - b.c2, a.c12 - b.c12⟩

/-- Componentwise negation. -/
noncomputable def neg (a : G2) : G2 := ⟨-a.s, -a.c1, -a.c2, -a.c12⟩

/-- Scalar multiple. -/
noncomputable def smul (r : ℝ) (a : G2) : G2 := ⟨r * a.s, r * a.c1, r * a.c2, r * a.c12⟩

/-- The sum of a list of multivectors: `sum [x, y, z]` is `x + (y + (z + 0))`. -/
noncomputable def sum (terms : List G2) : G2 := terms.foldr add zero

/-- The sum of no terms is `zero`. -/
theorem sum_nil : sum [] = zero := rfl

/-- The sum of a list is its first term plus the sum of the others. -/
theorem sum_cons (x : G2) (xs : List G2) : sum (x :: xs) = add x (sum xs) := rfl

/-- A multiple of `1` is a scalar. -/
theorem smul_one_eq_scalar (r : ℝ) : smul r one = scalar r := by
  simp only [smul, one, scalar]; ext <;> ring

/-! ### The geometric product, the wedge, the inner product and the dot, and the scalar product -/

/-- The geometric product of any two multivectors of 𝒢₂: write `a` and `b` in the basis,
    distribute, and replace each product of two basis blades by the blade it comes to, with
    its sign. That is sixteen terms, one for each pair of blades, by the blade of `a` and then
    the blade of `b`; the comment beside a term is the basis product it uses. This is the
    product of `Gn` (`Gn.mul_apply`) with the dimension fixed. The terms are the output of
    `tools/derive_lean_algebra.py 2 --lean-mul`. -/
noncomputable def mul (a b : G2) : G2 :=
  sum [
    -- `a.s*1` times each term of `b`
    sum [
      smul (a.s * b.s) one,  -- 1*1 = 1
      smul (a.s * b.c1) e_1,  -- 1*e₁ = e₁
      smul (a.s * b.c2) e_2,  -- 1*e₂ = e₂
      smul (a.s * b.c12) e_12],  -- 1*e₁₂ = e₁₂
    -- `a.c1*e₁` times each term of `b`
    sum [
      smul (a.c1 * b.s) e_1,  -- e₁*1 = e₁
      smul (a.c1 * b.c1) one,  -- e₁*e₁ = 1
      smul (a.c1 * b.c2) e_12,  -- e₁*e₂ = e₁₂
      smul (a.c1 * b.c12) e_2],  -- e₁*e₁₂ = e₂
    -- `a.c2*e₂` times each term of `b`
    sum [
      smul (a.c2 * b.s) e_2,  -- e₂*1 = e₂
      smul (-(a.c2 * b.c1)) e_12,  -- e₂*e₁ = −e₁₂
      smul (a.c2 * b.c2) one,  -- e₂*e₂ = 1
      smul (-(a.c2 * b.c12)) e_1],  -- e₂*e₁₂ = −e₁
    -- `a.c12*e₁₂` times each term of `b`
    sum [
      smul (a.c12 * b.s) e_12,  -- e₁₂*1 = e₁₂
      smul (-(a.c12 * b.c1)) e_2,  -- e₁₂*e₁ = −e₂
      smul (a.c12 * b.c2) e_1,  -- e₁₂*e₂ = e₁
      smul (-(a.c12 * b.c12)) one]]  -- e₁₂*e₁₂ = −1

-- twin: GacalcProofs.G2.mul_table
/-- `mul` in coordinates: the terms of the sum collected blade by blade. The same table
    gacalc's `Gn` computes (`tools/derive_lean_algebra.py`). -/
theorem mul_table (a b : G2) : mul a b =
    { s := a.s * b.s + a.c1 * b.c1 + a.c2 * b.c2 - a.c12 * b.c12,
      c1 := a.s * b.c1 + a.c1 * b.s - a.c2 * b.c12 + a.c12 * b.c2,
      c2 := a.s * b.c2 + a.c2 * b.s + a.c1 * b.c12 - a.c12 * b.c1,
      c12 := a.s * b.c12 + a.c12 * b.s + a.c1 * b.c2 - a.c2 * b.c1 } := by
  -- each basis blade is a list of coefficients, one of them 1 and the others 0
  simp only [mul, sum_cons, sum_nil, add, zero, smul, one, e_1, e_2, e_12]
  -- collect (ring: + and * are commutative and associative, * is distributive over +,
  -- and a term on another blade is multiplied by 0)
  ext
  · -- the coefficient of 1, from 1*1, e₁*e₁, e₂*e₂ and e₁₂*e₁₂
    ring
  · -- the coefficient of e₁, from 1*e₁, e₁*1, e₂*e₁₂ and e₁₂*e₂
    ring
  · -- the coefficient of e₂, from 1*e₂, e₁*e₁₂, e₂*1 and e₁₂*e₁
    ring
  · -- the coefficient of e₁₂, from 1*e₁₂, e₁*e₂, e₂*e₁ and e₁₂*1
    ring

/-- Grade-r projection `⟨a⟩_r` on 𝒢₂ (grades 0,1,2; higher r gives 0), as the linear
    combination of the grade-r basis blades (the `e_*` constants) rather than a positional
    struct literal — the Lean mirror of gacalc's "build from the basis constants". -/
noncomputable def rVectorPart (r : ℕ) (a : G2) : G2 :=
  match r with
  | 0 => smul a.s one
  | 1 => add (smul a.c1 e_1) (smul a.c2 e_2)
  | 2 => smul a.c12 e_12
  | _ => ⟨0, 0, 0, 0⟩

-- twin: GacalcProofs.G2.eq_sum_rVectorPart
-- chain
/-- **A multivector is the sum of its grade parts** (H&S eq. 1.9): `a = ⟨a⟩₀ + ⟨a⟩₁ + ⟨a⟩₂`. The first
    step of every calculation that breaks a product down by grades. -/
theorem eq_sum_rVectorPart (a : G2) :
    a = add (add (rVectorPart 0 a) (rVectorPart 1 a)) (rVectorPart 2 a) := by
  calc a
    -- a multivector is its four coefficients
    _ = ⟨a.s, a.c1, a.c2, a.c12⟩ := rfl
    -- a number times 1 is itself, a number times 0 is 0, and adding 0 changes nothing
    _ = ⟨a.s * 1 + (a.c1 * 0 + a.c2 * 0) + a.c12 * 0,
          a.s * 0 + (a.c1 * 1 + a.c2 * 0) + a.c12 * 0,
          a.s * 0 + (a.c1 * 0 + a.c2 * 1) + a.c12 * 0,
          a.s * 0 + (a.c1 * 0 + a.c2 * 0) + a.c12 * 1⟩ := by
        simp only [_root_.mul_one, MulZeroClass.mul_zero, _root_.add_zero, _root_.zero_add]
    -- those are the coefficients of `a` written in the basis
    _ = add (add (smul a.s one) (add (smul a.c1 e_1) (smul a.c2 e_2))) (smul a.c12 e_12) := rfl
    -- grade 0, grade 1 and grade 2
    _ = add (add (rVectorPart 0 a) (rVectorPart 1 a)) (rVectorPart 2 a) := rfl

/-! The grade parts, and the product of any two of them, multiplied out. `wedge` and `inner`
    are sums of these with one grade kept of each. -/

theorem rVectorPart_0 (a : G2) : rVectorPart 0 a = ⟨a.s, 0, 0, 0⟩ := by
  simp only [rVectorPart, smul, one]; ext <;> ring
theorem rVectorPart_1 (a : G2) : rVectorPart 1 a = ⟨0, a.c1, a.c2, 0⟩ := by
  simp only [rVectorPart, add, smul, e_1, e_2]; ext <;> ring
theorem rVectorPart_2 (a : G2) : rVectorPart 2 a = ⟨0, 0, 0, a.c12⟩ := by
  simp only [rVectorPart, smul, e_12]; ext <;> ring
theorem rVectorPart_above (r : ℕ) (a : G2) : rVectorPart (r + 3) a = ⟨0, 0, 0, 0⟩ := rfl

theorem mul_grades_0_0 (a b : G2) : mul (rVectorPart 0 a) (rVectorPart 0 b) =
    ⟨a.s * b.s, 0, 0, 0⟩ := by
  simp only [mul_table, rVectorPart_0]; ext <;> ring
theorem mul_grades_0_1 (a b : G2) : mul (rVectorPart 0 a) (rVectorPart 1 b) =
    ⟨0, a.s * b.c1, a.s * b.c2, 0⟩ := by
  simp only [mul_table, rVectorPart_0, rVectorPart_1]; ext <;> ring
theorem mul_grades_0_2 (a b : G2) : mul (rVectorPart 0 a) (rVectorPart 2 b) =
    ⟨0, 0, 0, a.s * b.c12⟩ := by
  simp only [mul_table, rVectorPart_0, rVectorPart_2]; ext <;> ring
theorem mul_grades_1_0 (a b : G2) : mul (rVectorPart 1 a) (rVectorPart 0 b) =
    ⟨0, a.c1 * b.s, a.c2 * b.s, 0⟩ := by
  simp only [mul_table, rVectorPart_0, rVectorPart_1]; ext <;> ring
theorem mul_grades_1_1 (a b : G2) : mul (rVectorPart 1 a) (rVectorPart 1 b) =
    ⟨a.c1 * b.c1 + a.c2 * b.c2, 0, 0, a.c1 * b.c2 - a.c2 * b.c1⟩ := by
  simp only [mul_table, rVectorPart_1]; ext <;> ring
theorem mul_grades_1_2 (a b : G2) : mul (rVectorPart 1 a) (rVectorPart 2 b) =
    ⟨0, -(a.c2 * b.c12), a.c1 * b.c12, 0⟩ := by
  simp only [mul_table, rVectorPart_1, rVectorPart_2]; ext <;> ring
theorem mul_grades_2_0 (a b : G2) : mul (rVectorPart 2 a) (rVectorPart 0 b) =
    ⟨0, 0, 0, a.c12 * b.s⟩ := by
  simp only [mul_table, rVectorPart_0, rVectorPart_2]; ext <;> ring
theorem mul_grades_2_1 (a b : G2) : mul (rVectorPart 2 a) (rVectorPart 1 b) =
    ⟨0, a.c12 * b.c2, -(a.c12 * b.c1), 0⟩ := by
  simp only [mul_table, rVectorPart_1, rVectorPart_2]; ext <;> ring
theorem mul_grades_2_2 (a b : G2) : mul (rVectorPart 2 a) (rVectorPart 2 b) =
    ⟨-(a.c12 * b.c12), 0, 0, 0⟩ := by
  simp only [mul_table, rVectorPart_2]; ext <;> ring

/-- The outer (wedge) product of any two multivectors of 𝒢₂ (H&S eq. 1.22):
    `⟨⟨a⟩_r * ⟨b⟩_s⟩_(r+s)` summed over the grades `r` and `s` from 0 to 2, written
    out. A term with `r + s` above 2 is a grade part that 𝒢₂ does not have, so it is
    zero. This is `Gn.outer` with the dimension fixed. -/
noncomputable def wedge (a b : G2) : G2 :=
  sum [
    rVectorPart (0 + 0) (mul (rVectorPart 0 a) (rVectorPart 0 b)),
    rVectorPart (0 + 1) (mul (rVectorPart 0 a) (rVectorPart 1 b)),
    rVectorPart (0 + 2) (mul (rVectorPart 0 a) (rVectorPart 2 b)),
    rVectorPart (1 + 0) (mul (rVectorPart 1 a) (rVectorPart 0 b)),
    rVectorPart (1 + 1) (mul (rVectorPart 1 a) (rVectorPart 1 b)),
    rVectorPart (1 + 2) (mul (rVectorPart 1 a) (rVectorPart 2 b)),
    rVectorPart (2 + 0) (mul (rVectorPart 2 a) (rVectorPart 0 b)),
    rVectorPart (2 + 1) (mul (rVectorPart 2 a) (rVectorPart 1 b)),
    rVectorPart (2 + 2) (mul (rVectorPart 2 a) (rVectorPart 2 b))]

-- twin: GacalcProofs.G2.wedge_table
-- chain
/-- `wedge` in coordinates: what the sum over grades comes to, blade by blade. The same table
    gacalc's `Gn` computes (`tools/derive_lean_algebra.py`). -/
theorem wedge_table (a b : G2) : wedge a b =
    { s := a.s * b.s,
      c1 := a.c1 * b.s + a.s * b.c1,
      c2 := a.c2 * b.s + a.s * b.c2,
      c12 := a.c1 * b.c2 - a.c2 * b.c1 + a.c12 * b.s + a.s * b.c12 } := by
  calc wedge a b
    -- the definition: the grade `r + s` part of each product of grade parts
    _ = sum [
        rVectorPart (0 + 0) (mul (rVectorPart 0 a) (rVectorPart 0 b)),
        rVectorPart (0 + 1) (mul (rVectorPart 0 a) (rVectorPart 1 b)),
        rVectorPart (0 + 2) (mul (rVectorPart 0 a) (rVectorPart 2 b)),
        rVectorPart (1 + 0) (mul (rVectorPart 1 a) (rVectorPart 0 b)),
        rVectorPart (1 + 1) (mul (rVectorPart 1 a) (rVectorPart 1 b)),
        rVectorPart (1 + 2) (mul (rVectorPart 1 a) (rVectorPart 2 b)),
        rVectorPart (2 + 0) (mul (rVectorPart 2 a) (rVectorPart 0 b)),
        rVectorPart (2 + 1) (mul (rVectorPart 2 a) (rVectorPart 1 b)),
        rVectorPart (2 + 2) (mul (rVectorPart 2 a) (rVectorPart 2 b))] := rfl
    -- multiply the grade parts, each product a list of coefficients
    _ = sum [
        rVectorPart 0 ⟨a.s * b.s, 0, 0, 0⟩,
        rVectorPart 1 ⟨0, a.s * b.c1, a.s * b.c2, 0⟩,
        rVectorPart 2 ⟨0, 0, 0, a.s * b.c12⟩,
        rVectorPart 1 ⟨0, a.c1 * b.s, a.c2 * b.s, 0⟩,
        rVectorPart 2 ⟨a.c1 * b.c1 + a.c2 * b.c2, 0, 0, a.c1 * b.c2 - a.c2 * b.c1⟩,
        rVectorPart 3 ⟨0, -(a.c2 * b.c12), a.c1 * b.c12, 0⟩,
        rVectorPart 2 ⟨0, 0, 0, a.c12 * b.s⟩,
        rVectorPart 3 ⟨0, a.c12 * b.c2, -(a.c12 * b.c1), 0⟩,
        rVectorPart 4 ⟨-(a.c12 * b.c12), 0, 0, 0⟩] := by
        rw [mul_grades_0_0, mul_grades_0_1, mul_grades_0_2, mul_grades_1_0, mul_grades_1_1, mul_grades_1_2, mul_grades_2_0, mul_grades_2_1, mul_grades_2_2]
    -- keep the one grade of each product; there is no grade above 2
    _ = sum [
        ⟨a.s * b.s, 0, 0, 0⟩,
        ⟨0, a.s * b.c1, a.s * b.c2, 0⟩,
        ⟨0, 0, 0, a.s * b.c12⟩,
        ⟨0, a.c1 * b.s, a.c2 * b.s, 0⟩,
        ⟨0, 0, 0, a.c1 * b.c2 - a.c2 * b.c1⟩,
        ⟨0, 0, 0, 0⟩,
        ⟨0, 0, 0, a.c12 * b.s⟩,
        ⟨0, 0, 0, 0⟩,
        ⟨0, 0, 0, 0⟩] := by
        simp only [rVectorPart_0, rVectorPart_1, rVectorPart_2, rVectorPart_above]
    -- add them, coefficient by coefficient: each is the sum of a list of numbers
    _ = ⟨[a.s * b.s, 0, 0, 0, 0, 0, 0, 0, 0].sum,
        [0, a.s * b.c1, 0, a.c1 * b.s, 0, 0, 0, 0, 0].sum,
        [0, a.s * b.c2, 0, a.c2 * b.s, 0, 0, 0, 0, 0].sum,
        [0, 0, a.s * b.c12, 0, a.c1 * b.c2 - a.c2 * b.c1, 0, a.c12 * b.s, 0, 0].sum⟩ := rfl
    -- add up each list; adding 0 changes nothing
    _ = ⟨a.s * b.s,
        a.s * b.c1 + a.c1 * b.s,
        a.s * b.c2 + a.c2 * b.s,
        a.s * b.c12 + ((a.c1 * b.c2 - a.c2 * b.c1) + a.c12 * b.s)⟩ := by
        simp only [List.sum_cons, List.sum_nil, _root_.add_zero, _root_.zero_add]
    -- the same terms in the table's order (ring: + and * are commutative and associative,
    -- * is distributive over +)
    _ = _ := G2.ext (by ring) (by ring) (by ring) (by ring)

/-- Hestenes' inner product of any two multivectors of 𝒢₂ (H&S eq. 1.21):
    `⟨⟨a⟩_r * ⟨b⟩_s⟩_|r−s|` summed over the grades `r` and `s` from 1 to 2, written out
    (four terms). Each term takes the grade-`r` part of `a` and the grade-`s` part of `b`,
    multiplies them, and keeps the part of grade `|r−s|`, the lowest grade that product can
    have. The sum starts at grade 1 because the inner product with a grade-0 part is zero.
    This is `Gn.inner` with the dimension fixed, and Python's `inner_product`. -/
noncomputable def inner (a b : G2) : G2 :=
  sum [
    rVectorPart 0 (mul (rVectorPart 1 a) (rVectorPart 1 b)),
    rVectorPart 1 (mul (rVectorPart 1 a) (rVectorPart 2 b)),
    rVectorPart 1 (mul (rVectorPart 2 a) (rVectorPart 1 b)),
    rVectorPart 0 (mul (rVectorPart 2 a) (rVectorPart 2 b))]

-- twin: GacalcProofs.G2.inner_table
-- chain
/-- `inner` in coordinates: what the sum over grades comes to, blade by blade. The same table
    gacalc's `Gn` computes (`tools/derive_lean_algebra.py`). -/
theorem inner_table (a b : G2) : inner a b =
    { s := a.c1 * b.c1 - a.c12 * b.c12 + a.c2 * b.c2,
      c1 := a.c12 * b.c2 - a.c2 * b.c12,
      c2 := a.c1 * b.c12 - a.c12 * b.c1,
      c12 := 0 } := by
  calc inner a b
    -- the definition: the grade `|r−s|` part of each product of grade parts, from grade 1
    _ = sum [
        rVectorPart 0 (mul (rVectorPart 1 a) (rVectorPart 1 b)),
        rVectorPart 1 (mul (rVectorPart 1 a) (rVectorPart 2 b)),
        rVectorPart 1 (mul (rVectorPart 2 a) (rVectorPart 1 b)),
        rVectorPart 0 (mul (rVectorPart 2 a) (rVectorPart 2 b))] := rfl
    -- multiply the grade parts, each product a list of coefficients
    _ = sum [
        rVectorPart 0 ⟨a.c1 * b.c1 + a.c2 * b.c2, 0, 0, a.c1 * b.c2 - a.c2 * b.c1⟩,
        rVectorPart 1 ⟨0, -(a.c2 * b.c12), a.c1 * b.c12, 0⟩,
        rVectorPart 1 ⟨0, a.c12 * b.c2, -(a.c12 * b.c1), 0⟩,
        rVectorPart 0 ⟨-(a.c12 * b.c12), 0, 0, 0⟩] := by
        rw [mul_grades_1_1, mul_grades_1_2, mul_grades_2_1, mul_grades_2_2]
    -- keep the one grade of each product
    _ = sum [
        ⟨a.c1 * b.c1 + a.c2 * b.c2, 0, 0, 0⟩,
        ⟨0, -(a.c2 * b.c12), a.c1 * b.c12, 0⟩,
        ⟨0, a.c12 * b.c2, -(a.c12 * b.c1), 0⟩,
        ⟨-(a.c12 * b.c12), 0, 0, 0⟩] := by
        simp only [rVectorPart_0, rVectorPart_1]
    -- add them, coefficient by coefficient: each is the sum of a list of numbers
    _ = ⟨[a.c1 * b.c1 + a.c2 * b.c2, 0, 0, -(a.c12 * b.c12)].sum,
        [0, -(a.c2 * b.c12), a.c12 * b.c2, 0].sum,
        [0, a.c1 * b.c12, -(a.c12 * b.c1), 0].sum,
        [0, 0, 0, 0].sum⟩ := rfl
    -- add up each list; adding 0 changes nothing
    _ = ⟨(a.c1 * b.c1 + a.c2 * b.c2) + -(a.c12 * b.c12),
        -(a.c2 * b.c12) + a.c12 * b.c2,
        a.c1 * b.c12 + -(a.c12 * b.c1),
        0⟩ := by
        simp only [List.sum_cons, List.sum_nil, _root_.add_zero, _root_.zero_add]
    -- the same terms in the table's order (ring: + and * are commutative and associative,
    -- * is distributive over +)
    _ = _ := G2.ext (by ring) (by ring) (by ring) (by ring)

/-- The dot product `a·b` of any two multivectors of 𝒢₂: a spelling of `inner`, as
    Python's `dot` is a spelling of `inner_product`. Its value is a multivector; for two
    vectors it is the number `scalarProduct a b` as a scalar (`inner_vec`). -/
noncomputable def dot (a b : G2) : G2 := inner a b

/-- The scalar product `a·b = ⟨a b⟩₀` in 𝒢₂ (scalar part of the geometric product): Python's
    `scalar_product`. It equals the book's dot product, the Euclidean `a₁*b₁ + a₂*b₂`, only on two
    vectors. -/
noncomputable def scalarProduct (a b : G2) : ℝ := (mul a b).s

/-- The reverse `ã` in 𝒢₂: the grade-`r` part takes the sign `(−1)^(r*(r−1)/2)`, since
    putting the `r` vector factors of a blade in the opposite order takes `r*(r−1)/2` swaps (H&S
    eq. 1.19, p. 5; `tasks/sources/hestenes-sobczyk.toml`, entry `reverse-sign-by-grade`). Written out for
    the grades 0 to 2: `⟨a⟩₀ + ⟨a⟩₁ − ⟨a⟩₂`. -/
noncomputable def reverse (a : G2) : G2 :=
  add (add (rVectorPart 0 a) (rVectorPart 1 a)) (neg (rVectorPart 2 a))

-- twin: GacalcProofs.G2.reverse_table
-- chain
/-- `reverse` in coordinates: what the signed sum of grade parts comes to, blade by blade.
    Only the coefficient of `e₁*e₂` changes sign. -/
theorem reverse_table (a : G2) : reverse a = ⟨a.s, a.c1, a.c2, -a.c12⟩ := by
  calc reverse a
    -- the definition: each grade part with its sign
    _ = add (add (rVectorPart 0 a) (rVectorPart 1 a)) (neg (rVectorPart 2 a)) := rfl
    -- each grade part is a list of coefficients
    _ = add (add ⟨a.s, 0, 0, 0⟩
      ⟨0, a.c1, a.c2, 0⟩)
      (neg ⟨0, 0, 0, a.c12⟩) := by
        rw [rVectorPart_0, rVectorPart_1, rVectorPart_2]
    -- add them, coefficient by coefficient
    _ = ⟨a.s + 0 + -0, 0 + a.c1 + -0, 0 + a.c2 + -0, 0 + 0 + -a.c12⟩ := rfl
    -- adding 0 changes nothing
    _ = ⟨a.s, a.c1, a.c2, -a.c12⟩ := by
        simp only [neg_zero, _root_.add_zero, _root_.zero_add]

/-- Reverse is an involution: `R̃̃ = R`. -/
theorem reverse_reverse (a : G2) : reverse (reverse a) = a := by
  simp only [reverse_table]; ext <;> ring

/-- The **squared magnitude** `|A|² = ⟨A Ã⟩₀` (Hestenes p.13 eq 1.49, gacalc `magnitude_squared`). -/
noncomputable def magnitudeSquared (a : G2) : ℝ := (mul a (reverse a)).s

/-- The **magnitude** `|A| = √⟨A Ã⟩`, for all grades. -/
noncomputable def magnitude (a : G2) : ℝ := Real.sqrt (magnitudeSquared a)

/-! ### The algebra laws

    `G2` is an **associative, unital ℝ-algebra**. The laws come in the order a student meets them
    (`tasks/reference/algebra-teaching-order.md`): addition first (commutative, associative, the
    identity `zero`, the inverse `neg`), then the geometric product (associative, the identity `one`,
    `zero` annihilates, then distributivity over addition and subtraction, which links the two
    operations), then the scalar laws. Each is a fact about the coefficients, one real number at a
    time. The laws of the product show which law of the real numbers they rest on: the product
    distributes because `*` on real numbers does. The short ones are left to `ring`. The
    GA-specific `vec_anticomm_perp` (orthogonal vectors anticommute) is stated further down,
    beside the wedge/anticommutativity material it rests on. -/

/-- Addition is **commutative**. -/
theorem add_comm (a b : G2) : add a b = add b a := by simp only [add]; ext <;> ring

/-- Addition is **associative**. -/
theorem add_assoc (a b c : G2) : add (add a b) c = add a (add b c) := by
  simp only [add]; ext <;> ring

/-- `zero` is a **right identity** for addition. -/
theorem add_zero (a : G2) : add a zero = a := by simp only [add, zero]; ext <;> ring

/-- `zero` is a **left identity** for addition. -/
theorem zero_add (a : G2) : add zero a = a := by simp only [add, zero]; ext <;> ring

/-- `neg a` is the **additive inverse**: `a + (−a) = 0`. -/
theorem add_neg_cancel (a : G2) : add a (neg a) = zero := by
  simp only [add, neg, zero]; ext <;> ring

-- twin: GacalcProofs.G2.mul_assoc
/-- The geometric product is **associative**. -/
theorem mul_assoc (a b c : G2) : mul (mul a b) c = mul a (mul b c) := by
  -- both sides in coordinates
  simp only [mul_table]
  -- one coefficient at a time: `*` on real numbers is distributive, which writes each side as a
  -- sum of products of three numbers, and associative, (x*y)*z = x*(y*z)
  ext <;> simp only [_root_.mul_add, _root_.add_mul, _root_.mul_sub, _root_.sub_mul, _root_.mul_assoc]
  -- the same products on both sides, in another order: `+` is commutative and associative
  all_goals abel

/-- `one` is a **left identity**. -/
theorem one_mul (a : G2) : mul one a = a := by simp only [mul_table, one]; ext <;> ring

/-- `one` is a **right identity**. -/
theorem mul_one (a : G2) : mul a one = a := by simp only [mul_table, one]; ext <;> ring

/-- `zero` **annihilates** from the left: `0*a = 0`. -/
theorem zero_mul (a : G2) : mul zero a = zero := by simp only [mul_table, zero]; ext <;> ring

-- twin: GacalcProofs.G2.mul_add
/-- The product **distributes over addition on the left**. -/
theorem mul_add (a b c : G2) : mul a (add b c) = add (mul a b) (mul a c) := by
  -- both sides in coordinates
  simp only [mul_table, add]
  -- one coefficient at a time: `*` on real numbers is distributive over `+`, x*(y + z) = x*y + x*z
  ext <;> simp only [_root_.mul_add]
  -- the same products on both sides, in another order: `+` is commutative and associative
  all_goals abel

/-- The product **distributes over addition on the right**. -/
theorem add_mul (a b c : G2) : mul (add a b) c = add (mul a c) (mul b c) := by
  -- both sides in coordinates
  simp only [mul_table, add]
  -- one coefficient at a time: `*` on real numbers is distributive over `+`, (x + y)*z = x*z + y*z
  ext <;> simp only [_root_.add_mul]
  -- the same products on both sides, in another order: `+` is commutative and associative
  all_goals abel

-- twin: GacalcProofs.G2.mul_eq_sum_rVectorPart_mul
-- chain
/-- **The product, expanded by grades:** `a*b = Σ_r Σ_s ⟨a⟩_r*⟨b⟩_s`, nine terms. `wedge` keeps
    the grade `r + s` of each term, and `inner` the grade `|r−s|` of the terms with `r` and `s`
    from 1 up. This is `Gn.mul_eq_sum_rVectorPart_mul` with the dimension fixed. -/
theorem mul_eq_sum_rVectorPart_mul (a b : G2) :
    mul a b =
      add (add
        (add (add (mul (rVectorPart 0 a) (rVectorPart 0 b))
          (mul (rVectorPart 0 a) (rVectorPart 1 b)))
          (mul (rVectorPart 0 a) (rVectorPart 2 b)))
        (add (add (mul (rVectorPart 1 a) (rVectorPart 0 b))
          (mul (rVectorPart 1 a) (rVectorPart 1 b)))
          (mul (rVectorPart 1 a) (rVectorPart 2 b))))
        (add (add (mul (rVectorPart 2 a) (rVectorPart 0 b))
          (mul (rVectorPart 2 a) (rVectorPart 1 b)))
          (mul (rVectorPart 2 a) (rVectorPart 2 b))) := by
  calc mul a b
    -- each factor is the sum of its grade parts
    _ = mul (add (add (rVectorPart 0 a) (rVectorPart 1 a)) (rVectorPart 2 a))
          (add (add (rVectorPart 0 b) (rVectorPart 1 b)) (rVectorPart 2 b)) := by
        rw [← eq_sum_rVectorPart a, ← eq_sum_rVectorPart b]
    -- the product distributes over the sum on the left …
    _ = add (add
          (mul (rVectorPart 0 a) (add (add (rVectorPart 0 b) (rVectorPart 1 b)) (rVectorPart 2 b)))
          (mul (rVectorPart 1 a) (add (add (rVectorPart 0 b) (rVectorPart 1 b)) (rVectorPart 2 b))))
          (mul (rVectorPart 2 a) (add (add (rVectorPart 0 b) (rVectorPart 1 b)) (rVectorPart 2 b))) := by
        simp only [add_mul]
    -- … and over the sum on the right
    _ = _ := by simp only [mul_add]

/-- The product **distributes over subtraction on the right**. -/
theorem sub_mul (a b c : G2) : mul (sub a b) c = sub (mul a c) (mul b c) := by
  -- both sides in coordinates
  simp only [mul_table, sub]
  -- one coefficient at a time: `*` on real numbers is distributive over `−`, (x − y)*z = x*z − y*z
  ext <;> simp only [_root_.sub_mul]
  -- the same products on both sides, in another order: `+` is commutative and associative
  all_goals abel

/-- The product **distributes over subtraction on the left**. -/
theorem mul_sub (a b c : G2) : mul a (sub b c) = sub (mul a b) (mul a c) := by
  -- both sides in coordinates
  simp only [mul_table, sub]
  -- one coefficient at a time: `*` on real numbers is distributive over `−`, x*(y − z) = x*y − x*z
  ext <;> simp only [_root_.mul_sub]
  -- the same products on both sides, in another order: `+` is commutative and associative
  all_goals abel

/-- A minus sign pulls out of the **left** factor. -/
theorem neg_mul (a b : G2) : mul (neg a) b = neg (mul a b) := by
  -- both sides in coordinates
  simp only [mul_table, neg]
  -- one coefficient at a time: a minus sign comes out of a product of real numbers, (−x)*y = −(x*y)
  ext <;> simp only [_root_.neg_mul]
  -- and out of the sum of them
  all_goals abel

/-- A minus sign pulls out of the **right** factor. -/
theorem mul_neg (a b : G2) : mul a (neg b) = neg (mul a b) := by
  -- both sides in coordinates
  simp only [mul_table, neg]
  -- one coefficient at a time: a minus sign comes out of a product of real numbers, x*(−y) = −(x*y)
  ext <;> simp only [_root_.mul_neg]
  -- and out of the sum of them
  all_goals abel

/-- Two minus signs cancel: `−(−a) = a`. -/
theorem neg_neg (a : G2) : neg (neg a) = a := by
  simp only [neg]; ext <;> ring

/-- A scalar pulls out of the **left** factor. -/
theorem smul_mul (k : ℝ) (a b : G2) : mul (smul k a) b = smul k (mul a b) := by
  -- both sides in coordinates
  simp only [mul_table, smul]
  -- one coefficient at a time: `*` on real numbers is associative, (k*x)*y = k*(x*y), and
  -- distributive, so `k` multiplies each product of the sum
  ext <;> simp only [_root_.mul_add, _root_.mul_sub, _root_.mul_assoc]

/-- A scalar pulls out of the **right** factor. -/
theorem mul_smul (k : ℝ) (a b : G2) : mul a (smul k b) = smul k (mul a b) := by
  -- both sides in coordinates
  simp only [mul_table, smul]
  -- one coefficient at a time: `*` on real numbers is commutative and associative, x*(k*y) = k*(x*y), and
  -- distributive, so `k` multiplies each product of the sum
  ext <;> simp only [_root_.mul_add, _root_.mul_sub, _root_.mul_left_comm]

/-- Scalar multiples compose: `k • (m • a) = (k·m) • a`. -/
theorem smul_smul (k m : ℝ) (a : G2) : smul k (smul m a) = smul (k * m) a := by
  simp only [smul]; ext <;> ring

/-- Multiplying by an embedded scalar is scalar multiplication: `(scalar k) b = k • b` — the algebra
    companion of the `scalar` constructor, so a `scalar k` factor pulls straight out as a `smul`
    (one rewrite, not a `smul k one` factor plus `smul_mul`/`one_mul`). -/
theorem scalar_mul (k : ℝ) (b : G2) : mul (scalar k) b = smul k b := by
  simp only [mul_table, scalar, smul]; ext <;> ring

/-- `1 • a = a`. -/
theorem one_smul (a : G2) : smul 1 a = a := by simp only [smul]; ext <;> ring

/-- `magnitudeSquared a = Σ (component)²` — the scalar part of `a ã` is positive-definite (every blade's reverse
    sign cancels its square's sign). -/
theorem magnitudeSquared_eq_sum_sq (a : G2) : magnitudeSquared a = a.s ^ 2 + a.c1 ^ 2 + a.c2 ^ 2 + a.c12 ^ 2 := by
  simp only [magnitudeSquared, mul_table, reverse_table]; ring

theorem magnitudeSquared_nonneg (a : G2) : 0 ≤ magnitudeSquared a := by
  rw [magnitudeSquared_eq_sum_sq]; positivity

/-- `|a|² = magnitudeSquared a` for ANY multivector — the one `√` fact the magnitude tier needs. -/
theorem magnitude_sq_eq_magnitudeSquared (a : G2) : magnitude a ^ 2 = magnitudeSquared a := by
  simp only [magnitude]; exact Real.sq_sqrt (magnitudeSquared_nonneg a)

theorem magnitude_ne_zero_of_magnitudeSquared_ne_zero {a : G2} (h : magnitudeSquared a ≠ 0) : magnitude a ≠ 0 := by
  simp only [magnitude]
  exact Real.sqrt_ne_zero'.mpr (lt_of_le_of_ne (magnitudeSquared_nonneg a) (Ne.symm h))

/-- **Leaf:** `|a|² = a₁² + a₂²` on a coordinate vector. -/
theorem magnitudeSquared_vec (a1 a2 : ℝ) : magnitudeSquared (vec a1 a2) = a1 ^ 2 + a2 ^ 2 := by
  simp only [magnitudeSquared, mul_table, reverse_table, vec]; ring

/-- Every element is the linear combination of the basis blades with its coefficients:
    `g = s*1 + c1*e₁ + c2*e₂ + c12*e₁*e₂`. This is the bridge between the coefficient
    fields and the basis *elements*. -/
theorem eq_smul_basis (g : G2) :
    g = add (add (smul g.s one) (smul g.c1 e_1)) (add (smul g.c2 e_2) (smul g.c12 e_12)) := by
  simp only [add, smul, one, e_1, e_2, e_12]; ext <;> ring

/-- A vector is `x*e₁ + y*e₂`. -/
theorem vec_eq_smul (x y : ℝ) : vec x y = add (smul x e_1) (smul y e_2) := by
  simp only [vec, add, smul, e_1, e_2]; ext <;> ring

/-! ### The geometric-product multiplication table for the basis vectors -/

/-- e₁² = 1. -/
theorem e_1_sq : mul e_1 e_1 = one := by simp only [mul_table, e_1, one]; ext <;> ring

/-- e₂² = 1. -/
theorem e_2_sq : mul e_2 e_2 = one := by simp only [mul_table, e_2, one]; ext <;> ring

/-- e₁*e₂ = e₁₂ (the bivector is the product of the two basis vectors). -/
theorem e_1_mul_e_2 : mul e_1 e_2 = e_12 := by simp only [mul_table, e_1, e_2, e_12]; ext <;> ring

/-- e₂*e₁ = −e₁₂ (anticommuting: the product is antisymmetric on orthogonal vectors). -/
theorem e_2_mul_e_1 : mul e_2 e_1 = neg e_12 := by simp only [mul_table, e_2, e_1, e_12, neg]; ext <;> ring

-- twin: GacalcProofs.G2.e_1_mul_e_12
/-- e₁*e₁₂ = e₂ (the first basis vector times the plane: a quarter turn, `e₁ ↦ e₂`). -/
theorem e_1_mul_e_12 : mul e_1 e_12 = e_2 := by simp only [mul_table, e_1, e_12, e_2]; ext <;> ring

-- twin: GacalcProofs.G2.e_2_mul_e_12
/-- e₂*e₁₂ = −e₁ (the second basis vector times the plane: a quarter turn, `e₂ ↦ −e₁`). -/
theorem e_2_mul_e_12 : mul e_2 e_12 = neg e_1 := by simp only [mul_table, e_2, e_12, e_1, neg]; ext <;> ring

/-- **(e₁*e₂)² = −1**, by the book's flip (`blade-square-sign.rst`): slide the second `e₁` past `e₂`,
    which costs one sign, and both pairs cancel to `1`. -/
theorem e_12_sq : mul e_12 e_12 = neg one := by
  calc mul e_12 e_12
      = mul e_1 (mul (mul e_2 e_1) e_2) := by rw [← e_1_mul_e_2]; simp only [mul_assoc]
    _ = neg (mul e_1 (mul (mul e_1 e_2) e_2)) := by
        rw [e_2_mul_e_1, ← e_1_mul_e_2, neg_mul, mul_neg]          -- one flip
    _ = neg (mul (mul e_1 e_1) (mul e_2 e_2)) := by simp only [mul_assoc]
    _ = neg one := by rw [e_1_sq, e_2_sq, one_mul]                  -- both pairs cancel

/-! ### Dot and wedge as the parts of the geometric product -/

/-- A multivector is a **vector** (grade 1) exactly when its scalar and bivector (pseudoscalar) parts
    vanish — how "`a` is a vector" is stated for an arbitrary `a : G2` (no vector subtype). -/
def IsVector (a : G2) : Prop := a.s = 0 ∧ a.c12 = 0

/-- A grade-1 multivector is the `vec` of its own coordinates (2D) — the bridge to the `vec …` lemmas. -/
theorem eq_vec_of_isVector {a : G2} (ha : IsVector a) : a = vec a.c1 a.c2 := by
  obtain ⟨hs, h12⟩ := ha
  ext <;> simp only [vec] <;> first | rfl | assumption

/-- A coordinate vector `vec x y` is a vector (grade 1) — lets a caller discharge the `IsVector`
    hypothesis of an object-level theorem when it holds a concrete `vec`. -/
theorem isVector_vec (x y : ℝ) : IsVector (vec x y) := ⟨rfl, rfl⟩

/-- Grade-1 is closed under scalar multiplication (2D). -/
theorem IsVector.smul {a : G2} (ha : IsVector a) (k : ℝ) : IsVector (GacalcProofs.G2.smul k a) := by
  obtain ⟨hs, h12⟩ := ha
  refine ⟨?_, ?_⟩ <;> simp [GacalcProofs.G2.smul, hs, h12]

/-- Grade-1 is closed under addition (2D). -/
theorem IsVector.add {a b : G2} (ha : IsVector a) (hb : IsVector b) : IsVector (GacalcProofs.G2.add a b) := by
  obtain ⟨has, ha12⟩ := ha
  obtain ⟨hbs, hb12⟩ := hb
  refine ⟨?_, ?_⟩ <;> simp [GacalcProofs.G2.add, has, ha12, hbs, hb12]

/-- Grade-1 is closed under subtraction (2D). -/
theorem IsVector.sub {a b : G2} (ha : IsVector a) (hb : IsVector b) : IsVector (GacalcProofs.G2.sub a b) := by
  obtain ⟨has, ha12⟩ := ha
  obtain ⟨hbs, hb12⟩ := hb
  refine ⟨?_, ?_⟩ <;> simp [GacalcProofs.G2.sub, has, ha12, hbs, hb12]

/-- A multivector is a **bivector** (grade 2 — the pseudoscalar's grade in 2D) exactly when its scalar
    and vector parts vanish — the 𝒢₂ mirror of Python's `is_bivector`. `zero` qualifies. -/
def IsBivector (B : G2) : Prop := B.s = 0 ∧ B.c1 = 0 ∧ B.c2 = 0

/-- The unit pseudoscalar `I₂` is a bivector (it *is* `e₁₂`). -/
theorem isBivector_I : IsBivector I := ⟨rfl, rfl, rfl⟩

/-! ### Dot and wedge facts: bilinearity, the dot/wedge split, antisymmetry, and grade -/

/-- `scalarProduct` distributes over subtraction on the left (it is bilinear) — the 𝒢₂ twin of
    `G3.scalarProduct_sub_left`, letting projection proofs be structural rather than coordinate-based. -/
theorem scalarProduct_sub_left (u w v : G2) : scalarProduct (sub u w) v = scalarProduct u v - scalarProduct w v := by
  simp only [scalarProduct, mul_table, sub]; ring

/-- `scalarProduct` pulls out a scalar on the left. -/
theorem scalarProduct_smul_left (k : ℝ) (u v : G2) : scalarProduct (smul k u) v = k * scalarProduct u v := by
  simp only [scalarProduct, mul_table, smul]; ring

/-- **The scalar product is symmetric:** `a·b = b·a` (2D). -/
theorem scalarProduct_comm (a b : G2) : scalarProduct a b = scalarProduct b a := by simp only [scalarProduct, mul_table]; ring

/-- `scalarProduct` distributes over addition on the left (2D). -/
theorem scalarProduct_add_left (u w v : G2) : scalarProduct (add u w) v = scalarProduct u v + scalarProduct w v := by
  simp only [scalarProduct, mul_table, add]; ring

/-- `scalarProduct` distributes over addition on the right (2D, bilinear on the right too). -/
theorem scalarProduct_add_right (u v w : G2) : scalarProduct u (add v w) = scalarProduct u v + scalarProduct u w := by
  simp only [scalarProduct, mul_table, add]; ring

/-- `scalarProduct` distributes over subtraction on the right (2D). -/
theorem scalarProduct_sub_right (u v w : G2) : scalarProduct u (sub v w) = scalarProduct u v - scalarProduct u w := by
  simp only [scalarProduct, mul_table, sub]; ring

/-- `scalarProduct` pulls out a scalar on the right (2D). -/
theorem scalarProduct_smul_right (k : ℝ) (u v : G2) : scalarProduct u (smul k v) = k * scalarProduct u v := by
  simp only [scalarProduct, mul_table, smul]; ring

/-- **Leaf:** the dot product on coordinate vectors is `a₁*b₁ + a₂*b₂` (2D). -/
theorem scalarProduct_vec (a1 a2 b1 b2 : ℝ) : scalarProduct (vec a1 a2) (vec b1 b2) = a1 * b1 + a2 * b2 := by
  simp only [scalarProduct, mul_table, vec]; ring

/-- The wedge distributes over subtraction on the right (2D). -/
theorem wedge_sub_right (a u w : G2) : wedge a (sub u w) = sub (wedge a u) (wedge a w) := by
  simp only [wedge_table, sub]; ext <;> ring

/-- The wedge distributes over addition on the right (2D). -/
theorem wedge_add_right (a u w : G2) : wedge a (add u w) = add (wedge a u) (wedge a w) := by
  simp only [wedge_table, add]; ext <;> ring

/-- The wedge pulls out a scalar on the right (2D). -/
theorem wedge_smul_right (k : ℝ) (a u : G2) : wedge a (smul k u) = smul k (wedge a u) := by
  simp only [wedge_table, smul]; ext <;> ring

/-- The wedge distributes over subtraction on the left (2D). -/
theorem wedge_sub_left (u w a : G2) : wedge (sub u w) a = sub (wedge u a) (wedge w a) := by
  simp only [wedge_table, sub]; ext <;> ring

/-- The wedge distributes over addition on the left (2D). -/
theorem wedge_add_left (u w a : G2) : wedge (add u w) a = add (wedge u a) (wedge w a) := by
  simp only [wedge_table, add]; ext <;> ring

/-- The wedge pulls out a scalar on the left (2D). -/
theorem wedge_smul_left (k : ℝ) (u a : G2) : wedge (smul k u) a = smul k (wedge u a) := by
  simp only [wedge_table, smul]; ext <;> ring

/-- `a ∧ a = 0` for a vector `a` (2D). -/
theorem wedge_self_vec {a : G2} (ha : IsVector a) : wedge a a = (⟨0, 0, 0, 0⟩ : G2) := by
  obtain ⟨has, _⟩ := ha
  simp only [wedge_table, has]; ext <;> ring

/-- **The wedge of vectors is antisymmetric:** `a∧b = −(b∧a)` (2D), for vectors `a`, `b`. -/
theorem wedge_antisymm {a b : G2} (ha : IsVector a) (hb : IsVector b) :
    wedge a b = neg (wedge b a) := by
  rw [eq_vec_of_isVector ha, eq_vec_of_isVector hb]
  simp only [wedge_table, vec, neg]; ext <;> ring

-- twin: GacalcProofs.G2.inner_vec
/-- **For two vectors Hestenes' inner product is the scalar product**, as a scalar of the algebra:
    `a·b = ⟨a*b⟩₀`. The only term of the sum over grades that a vector has is `r = s = 1`, the
    grade-0 part of `a*b`. The 𝒢₂ form of `Gn.inner_vec`. -/
theorem inner_vec {a b : G2} (ha : IsVector a) (hb : IsVector b) :
    inner a b = scalar (scalarProduct a b) := by
  obtain ⟨has, ha12⟩ := ha
  obtain ⟨hbs, hb12⟩ := hb
  simp only [inner_table, scalar, scalarProduct, mul_table, has, ha12, hbs, hb12]; ext <;> ring

/-- **For two vectors the dot product is their scalar product, as a scalar:** `inner_vec` under
    the name `dot`. A statement about two vectors is written with `dot`; this and the two
    theorems below are how its proof reaches the number. -/
theorem dot_vec {a b : G2} (ha : IsVector a) (hb : IsVector b) : dot a b = scalar (scalarProduct a b) :=
  inner_vec ha hb

/-- **The number read out of the dot product of two vectors is their scalar product.** A proof
    about `(dot a b).s` starts by rewriting with this. -/
theorem dot_s_vec {a b : G2} (ha : IsVector a) (hb : IsVector b) : (dot a b).s = scalarProduct a b := by
  rw [dot_vec ha hb]; rfl

/-- **The dot product of two vectors is the zero multivector exactly when their scalar product
    is the number zero.** -/
theorem dot_eq_zero_iff {a b : G2} (ha : IsVector a) (hb : IsVector b) :
    dot a b = zero ↔ scalarProduct a b = 0 := by
  rw [dot_vec ha hb]
  constructor
  · intro h
    exact congrArg G2.s h
  · intro h
    rw [h]; rfl

/-- **The dot product of two vectors is not the zero multivector exactly when their scalar
    product is not the number zero.** -/
theorem dot_ne_zero_iff {a b : G2} (ha : IsVector a) (hb : IsVector b) :
    dot a b ≠ zero ↔ scalarProduct a b ≠ 0 :=
  not_congr (dot_eq_zero_iff ha hb)

/-- **The fundamental identity `a b = a·b + a∧b`, for arbitrary vectors** (2D): for grade-1 `a`, `b`,
    the geometric product splits into its scalar (inner) part `a·b` and its pseudoscalar (outer) part
    `a∧b`. The 2D twin of the 𝒢₃ `mul_eq_dot_add_wedge`. -/
theorem mul_eq_dot_add_wedge {a b : G2} (ha : IsVector a) (hb : IsVector b) :
    mul a b = add (dot a b) (wedge a b) := by
  rw [dot_vec ha hb]
  obtain ⟨_, ha12⟩ := ha
  obtain ⟨hbs, hb12⟩ := hb
  simp only [mul_table, wedge_table, scalar, scalarProduct, add]
  ext <;> simp only [ha12, hbs, hb12] <;> ring

/-- **Orthogonal vectors' geometric product is their wedge** (2D, arbitrary vectors): `a·b = 0 ⟹ a b = a∧b`. -/
theorem mul_eq_wedge_of_perp {a b : G2} (ha : IsVector a) (hb : IsVector b) (h : dot a b = zero) :
    mul a b = wedge a b := by
  rw [dot_eq_zero_iff ha hb] at h
  rw [mul_eq_dot_add_wedge ha hb, dot_vec ha hb, h]
  simp only [scalar, add]; ext <;> ring

/-- **Orthogonal vectors anticommute:** if `u·v = 0` then `u v = −(v u)` — the 𝒢₂ twin of the 𝒢₃
    `G3.vec_anticomm_perp`. Objects in (two vectors + a perpendicularity hypothesis), object out:
    each product is its wedge (`mul_eq_wedge_of_perp`), and the wedge is antisymmetric. -/
theorem vec_anticomm_perp {u v : G2} (hu : IsVector u) (hv : IsVector v) (h : dot u v = zero) :
    mul u v = neg (mul v u) := by
  rw [dot_eq_zero_iff hu hv] at h
  have hvu : scalarProduct v u = 0 := by rw [scalarProduct_comm v u]; exact h
  rw [mul_eq_wedge_of_perp hu hv ((dot_eq_zero_iff hu hv).mpr h), mul_eq_wedge_of_perp hv hu ((dot_eq_zero_iff hv hu).mpr hvu), wedge_antisymm hu hv]

/-- **The dot product is the symmetric part of the geometric product** (2D): `½(ab + ba) = (a·b)*1`
    for vectors. Split both products: the dot is the same in either order and the wedge changes sign,
    so adding them keeps the dot twice and cancels the wedge. -/
theorem dot_is_sym_part {a b : G2} (ha : IsVector a) (hb : IsVector b) :
    smul (1 / 2) (add (mul a b) (mul b a)) = dot a b := by
  rw [dot_vec ha hb]
  rw [mul_eq_dot_add_wedge ha hb, dot_vec ha hb, mul_eq_dot_add_wedge hb ha, dot_vec hb ha, scalarProduct_comm b a, wedge_antisymm hb ha]
  ext <;> simp only [smul, add, neg, scalar] <;> ring

/-- **The wedge product is the antisymmetric part of the geometric product** (2D): `½(ab − ba) = a∧b`
    for vectors. The same split: subtracting cancels the dot and keeps the wedge twice. -/
theorem wedge_is_antisym_part {a b : G2} (ha : IsVector a) (hb : IsVector b) :
    smul (1 / 2) (sub (mul a b) (mul b a)) = wedge a b := by
  rw [mul_eq_dot_add_wedge ha hb, dot_vec ha hb, mul_eq_dot_add_wedge hb ha, dot_vec hb ha, scalarProduct_comm b a, wedge_antisymm hb ha]
  ext <;> simp only [smul, sub, add, neg, scalar] <;> ring

/-- **A vector wedged with a bivector is zero in 𝒢₂**: grade 1 + 2 = 3 exceeds the dimension, so a
    vector has no component outside the pseudoscalar plane — object form over `IsVector`/`IsBivector`. -/
theorem wedge_isVector_isBivector_eq_zero {a B : G2} (ha : IsVector a) (hB : IsBivector B) :
    wedge a B = (⟨0, 0, 0, 0⟩ : G2) := by
  obtain ⟨has, ha12⟩ := ha
  obtain ⟨hBs, hB1, hB2⟩ := hB
  simp only [wedge_table, has, ha12, hBs, hB1, hB2]; ext <;> ring

/-! ### Duals and the pseudoscalar -/

/-- The unit pseudoscalar squares to −1 (a scalar): `I² = −1`. Object form (`neg one`, not the
    coordinate literal `⟨-1,0,0,0⟩`), matching `G3.I_sq`. `I` is `e₁*e₂`, so this is `e_12_sq`. -/
theorem I_sq : mul I I = neg one := e_12_sq

/-- I² = (−1)^(r*(r−1)/2) with r = 2 — the special case of the general
    pseudoscalar-square sign (`tasks/reference/pseudoscalar-square-sign.md`). -/
theorem I_sq_eq_sign : (mul I I).s = (-1 : ℝ) ^ (2 * (2 - 1) / 2) := by
  rw [I_sq]; norm_num [neg, one]

/-! ### The dual, and: the dual of a vector is perpendicular to it (2D) -/

/-- The inverse unit pseudoscalar I₂⁻¹ = −e₁₂ (since I₂² = −1, so I₂⁻¹ = −I₂). -/
def I_inv : G2 := { s := 0, c1 := 0, c2 := 0, c12 := -1 }

/-- I₂ · I₂⁻¹ = 1, confirming `I_inv` is the inverse of the pseudoscalar `I`. -/
theorem I_mul_I_inv : mul I I_inv = one := by
  simp only [mul_table, I, e_12, I_inv, one]; ext <;> ring

/-- The dual `A* = A · I₂⁻¹` (grade r ↦ grade 2−r), matching gacalc's `dual` (base.py). -/
noncomputable def dual (a : G2) : G2 := mul a I_inv

/-- The dual of a vector is again a vector — the −90° rotation `(x, y) ↦ (y, −x)`. -/
theorem dual_vec (x y : ℝ) : dual (vec x y) = vec y (-x) := by
  simp only [dual, I_inv, mul_table, vec]; ext <;> ring

/-- **The dual of a vector is a vector** (𝒢₂). -/
theorem isVector_dual {a : G2} (ha : IsVector a) : IsVector (dual a) := by
  obtain ⟨hs, h12⟩ := ha
  refine ⟨?_, ?_⟩ <;> simp only [dual, I_inv, mul_table, hs, h12] <;> ring

-- twin: GacalcProofs.G2.magnitudeSquared_dual_of_isVector
/-- **The dual of a vector has the same length** (𝒢₂): `|v*|² = |v|²` — the quarter turn keeps lengths. -/
theorem magnitudeSquared_dual_of_isVector {a : G2} (ha : IsVector a) : magnitudeSquared (dual a) = magnitudeSquared a := by
  obtain ⟨hs, h12⟩ := ha
  simp only [magnitudeSquared, dual, I_inv, mul_table, reverse_table, hs, h12]
  ring

/-! ### Reverse is an anti-automorphism, and reverses a product of vectors -/

/-- **Reverse is an anti-automorphism:** `(a b)~ = b~ a~`. General (no evenness needed) — the
    2D twin of `GacalcProofs.G3.reverse_mul`. -/
theorem reverse_mul (a b : G2) : reverse (mul a b) = mul (reverse b) (reverse a) := by
  simp only [reverse_table, mul_table]; ext <;> ring

/-- `reverse` fixes a coordinate vector (grade 1): the grade-2 part it flips is absent. -/
theorem reverse_vec (x y : ℝ) : reverse (vec x y) = vec x y := by
  simp only [reverse_table, vec]; ext <;> ring

/-- `reverse` fixes any grade-1 element (the `IsVector` form of `reverse_vec`). -/
theorem reverse_of_isVector {a : G2} (ha : IsVector a) : reverse a = a := by
  obtain ⟨_, h12⟩ := ha
  simp only [reverse_table]; ext <;> simp [h12]

/-- **Reverse reverses a product of vectors:** `(a b)~ = b a` for vectors `a, b` (2D). Corollary of
    the anti-automorphism `reverse_mul` and `reverse` fixing a vector (`reverse_of_isVector`). -/
theorem reverse_mul_vec {a b : G2} (ha : IsVector a) (hb : IsVector b) :
    reverse (mul a b) = mul b a := by
  rw [reverse_mul, reverse_of_isVector ha, reverse_of_isVector hb]

/-- `a · a = |a|²` for a vector `a` (2D twin of `G3.dot_self_vec_eq_magnitudeSquared`). -/
theorem dot_self_vec_eq_magnitudeSquared {a : G2} (ha : IsVector a) : (dot a a).s = magnitudeSquared a := by
  rw [dot_s_vec ha ha]
  obtain ⟨has, ha12⟩ := ha
  simp only [scalarProduct, magnitudeSquared, mul_table, reverse_table, has, ha12]
  ring

/-- A vector squares to its squared magnitude: `a*a = |a|²*1` (2D twin of `G3.mul_vec_self`). -/
theorem mul_vec_self {a : G2} (ha : IsVector a) :
    mul a a = scalar (magnitudeSquared a) := by
  obtain ⟨has, ha12⟩ := ha
  simp only [mul_table, magnitudeSquared, reverse_table, scalar, has, ha12]
  ext <;> ring

/-- **Pythagoras for vectors**: if `u·v = 0` then `|u + v|² = |u|² + |v|²`. Multiply out
    `(u + v)·(u + v)`; the two cross terms are `u·v = 0`. -/
theorem magnitudeSquared_add_of_perp {u v : G2} (hu : IsVector u) (hv : IsVector v) (h : dot u v = zero) :
    magnitudeSquared (add u v) = magnitudeSquared u + magnitudeSquared v := by
  rw [dot_eq_zero_iff hu hv] at h
  rw [← dot_self_vec_eq_magnitudeSquared (hu.add hv), dot_s_vec (hu.add hv) (hu.add hv), scalarProduct_add_left, scalarProduct_add_right, scalarProduct_add_right, scalarProduct_comm v u,
    h, ← dot_s_vec hu hu, dot_self_vec_eq_magnitudeSquared hu, ← dot_s_vec hv hv, dot_self_vec_eq_magnitudeSquared hv]
  ring

/-- **Pythagoras with one leg flipped**: if `u·v = 0` then `|u − v|² = |u|² + |v|²` too. Turning a leg
    around does not change the hypotenuse. -/
theorem magnitudeSquared_sub_of_perp {u v : G2} (hu : IsVector u) (hv : IsVector v) (h : dot u v = zero) :
    magnitudeSquared (sub u v) = magnitudeSquared u + magnitudeSquared v := by
  rw [dot_eq_zero_iff hu hv] at h
  rw [← dot_self_vec_eq_magnitudeSquared (hu.sub hv), dot_s_vec (hu.sub hv) (hu.sub hv), scalarProduct_sub_left, scalarProduct_sub_right, scalarProduct_sub_right, scalarProduct_comm v u,
    h, ← dot_s_vec hu hu, dot_self_vec_eq_magnitudeSquared hu, ← dot_s_vec hv hv, dot_self_vec_eq_magnitudeSquared hv]
  ring

end G2

end GacalcProofs
