import Mathlib

/-! # 𝒢₁ — the one-dimensional geometric algebra (the teaching twin of `G2`/`G3`)

    The smallest geometric algebra: basis {1, e₁}, Euclidean product e₁² = 1. Modelled for teaching
    (gacalc `src/gacalc/g1.py`): every construction of `G2.lean`/`G3.lean` has its degenerate 1D form
    here, and the three contrasts are the lesson —

      * the unit pseudoscalar is the vector `e₁` itself and `I² = +1` (not `−1` as in 𝒢₂/𝒢₃: the sign
        `(−1)^{r(r−1)/2}` is `+1` for `r = 1`);
      * the wedge of two vectors is **always zero** (any two 1D vectors are parallel), so the geometric
        product of vectors is pure scalar, `u*v = u·v`;
      * the algebra is **commutative** (𝒢₁ ≅ ℝ ⊕ ℝe₁; `mul_comm`), and the reverse is the identity.

    Same representation as the higher algebras: coefficients as fields, basis blades as elements
    (`one`, `e_1 : G1`). The product and wedge were transcribed from gacalc's `Gn` oracle
    (`tools/derive_lean_algebra.py 1`). -/
namespace GacalcProofs

/-- An element of 𝒢₁ by its two real coefficients on {1, e₁}. -/
@[ext]
structure G1 where
  s : ℝ   -- coefficient of the scalar unit 1 (grade 0)
  c1 : ℝ  -- coefficient of the basis vector e₁ (grade 1)

namespace G1

/-! ### Basis blades as elements, and the constants -/

def zero : G1 := { s := 0, c1 := 0 }
def one : G1 := { s := 1, c1 := 0 }

/-- The basis vector `e₁` — an element of the algebra, not a real. -/
def e_1 : G1 := { s := 0, c1 := 1 }

/-- A vector `x*e₁`. -/
def vec (x : ℝ) : G1 := { s := 0, c1 := x }

/-- The unit pseudoscalar of 𝒢₁ is the vector `e₁` itself. -/
def I : G1 := e_1

/-- `I⁻¹ = e₁` too, since `e₁² = 1`. -/
def I_inv : G1 := e_1

/-! ### Addition and the vector-space operations -/

noncomputable def add (a b : G1) : G1 := ⟨a.s + b.s, a.c1 + b.c1⟩

noncomputable def smul (r : ℝ) (a : G1) : G1 := ⟨r * a.s, r * a.c1⟩

/-- Componentwise subtraction. -/
noncomputable def sub (a b : G1) : G1 := ⟨a.s - b.s, a.c1 - b.c1⟩

/-- Componentwise negation. -/
noncomputable def neg (a : G1) : G1 := ⟨-a.s, -a.c1⟩

/-- The sum of a list of multivectors: `sum [x, y, z]` is `x + (y + (z + 0))`. -/
noncomputable def sum (terms : List G1) : G1 := terms.foldr add zero

/-- The sum of no terms is `zero`. -/
theorem sum_nil : sum [] = zero := rfl

/-- The sum of a list is its first term plus the sum of the others. -/
theorem sum_cons (x : G1) (xs : List G1) : sum (x :: xs) = add x (sum xs) := rfl

/-- Addition is **commutative**. -/
theorem add_comm (a b : G1) : add a b = add b a := by simp only [add]; ext <;> ring

/-- Addition is **associative**. -/
theorem add_assoc (a b c : G1) : add (add a b) c = add a (add b c) := by
  simp only [add]; ext <;> ring

/-- `zero` is a **right identity** for addition. -/
theorem add_zero (a : G1) : add a zero = a := by simp only [add, zero]; ext <;> ring

/-- `zero` is a **left identity** for addition. -/
theorem zero_add (a : G1) : add zero a = a := by simp only [add, zero]; ext <;> ring

/-- `neg a` is the **additive inverse**: `a + (−a) = 0`. -/
theorem add_neg_cancel (a : G1) : add a (neg a) = zero := by
  simp only [add, neg, zero]; ext <;> ring

/-! ### The geometric product, the wedge, the inner product and the dot -/

/-- The geometric product of any two multivectors of 𝒢₁: write `a` and `b` in the basis,
    distribute, and replace each product of two basis blades by the blade it comes to, with
    its sign. That is four terms, one for each pair of blades, by the blade of `a` and then
    the blade of `b`; the comment beside a term is the basis product it uses. This is the
    product of `Gn` (`Gn.mul_apply`) with the dimension fixed. The terms are the output of
    `tools/derive_lean_algebra.py 1 --lean-mul`. -/
noncomputable def mul (a b : G1) : G1 :=
  sum [
    -- `a.s*1` times each term of `b`
    sum [
      smul (a.s * b.s) one,  -- 1*1 = 1
      smul (a.s * b.c1) e_1],  -- 1*e₁ = e₁
    -- `a.c1*e₁` times each term of `b`
    sum [
      smul (a.c1 * b.s) e_1,  -- e₁*1 = e₁
      smul (a.c1 * b.c1) one]]  -- e₁*e₁ = 1

-- twin: GacalcProofs.G1.mul_table
/-- `mul` in coordinates: the terms of the sum collected blade by blade. The same table
    gacalc's `Gn` computes (`tools/derive_lean_algebra.py`). -/
theorem mul_table (a b : G1) : mul a b =
    ⟨a.c1 * b.c1 + a.s * b.s, a.c1 * b.s + a.s * b.c1⟩ := by
  -- each basis blade is a list of coefficients, one of them 1 and the others 0
  simp only [mul, sum_cons, sum_nil, add, zero, smul, one, e_1]
  -- collect (ring: + and * are commutative and associative, * is distributive over +,
  -- and a term on another blade is multiplied by 0)
  ext
  · -- the coefficient of 1, from 1*1 and e₁*e₁
    ring
  · -- the coefficient of e₁, from 1*e₁ and e₁*1
    ring

/-- Grade-r projection `⟨a⟩_r` on 𝒢₁ (grades 0 and 1; higher r gives 0). -/
noncomputable def rVectorPart (r : ℕ) (a : G1) : G1 :=
  match r with
  | 0 => ⟨a.s, 0⟩
  | 1 => ⟨0, a.c1⟩
  | _ => ⟨0, 0⟩

-- twin: GacalcProofs.G1.eq_sum_rVectorPart
-- chain
/-- **A multivector is the sum of its grade parts** (H&S eq. 1.9): `a = ⟨a⟩₀ + ⟨a⟩₁`. The first
    step of every calculation that breaks a product down by grades. -/
theorem eq_sum_rVectorPart (a : G1) :
    a = add (rVectorPart 0 a) (rVectorPart 1 a) := by
  calc a
    -- a multivector is its two coefficients
    _ = ⟨a.s, a.c1⟩ := rfl
    -- adding 0 changes nothing
    _ = ⟨a.s + 0, 0 + a.c1⟩ := by simp only [_root_.add_zero, _root_.zero_add]
    -- the same coefficients as two multivectors, one for each grade
    _ = add ⟨a.s, 0⟩ ⟨0, a.c1⟩ := rfl
    -- each is a grade part of `a`
    _ = add (rVectorPart 0 a) (rVectorPart 1 a) := rfl

/-! The grade parts, and the product of any two of them, multiplied out. `wedge` and `inner`
    are sums of these with one grade kept of each. -/

theorem rVectorPart_0 (a : G1) : rVectorPart 0 a = ⟨a.s, 0⟩ := rfl
theorem rVectorPart_1 (a : G1) : rVectorPart 1 a = ⟨0, a.c1⟩ := rfl
theorem rVectorPart_above (r : ℕ) (a : G1) : rVectorPart (r + 2) a = ⟨0, 0⟩ := rfl

theorem mul_grades_0_0 (a b : G1) : mul (rVectorPart 0 a) (rVectorPart 0 b) =
    ⟨a.s * b.s, 0⟩ := by
  simp only [mul_table, rVectorPart_0]; ext <;> ring
theorem mul_grades_0_1 (a b : G1) : mul (rVectorPart 0 a) (rVectorPart 1 b) =
    ⟨0, a.s * b.c1⟩ := by
  simp only [mul_table, rVectorPart_0, rVectorPart_1]; ext <;> ring
theorem mul_grades_1_0 (a b : G1) : mul (rVectorPart 1 a) (rVectorPart 0 b) =
    ⟨0, a.c1 * b.s⟩ := by
  simp only [mul_table, rVectorPart_0, rVectorPart_1]; ext <;> ring
theorem mul_grades_1_1 (a b : G1) : mul (rVectorPart 1 a) (rVectorPart 1 b) =
    ⟨a.c1 * b.c1, 0⟩ := by
  simp only [mul_table, rVectorPart_1]; ext <;> ring

/-- The outer (wedge) product of any two multivectors of 𝒢₁ (H&S eq. 1.22):
    `⟨⟨a⟩_r * ⟨b⟩_s⟩_(r+s)` summed over the grades `r` and `s` from 0 to 1, written
    out. A term with `r + s` above 1 is a grade part that 𝒢₁ does not have, so it is
    zero. This is `Gn.outer` with the dimension fixed. -/
noncomputable def wedge (a b : G1) : G1 :=
  sum [
    rVectorPart (0 + 0) (mul (rVectorPart 0 a) (rVectorPart 0 b)),
    rVectorPart (0 + 1) (mul (rVectorPart 0 a) (rVectorPart 1 b)),
    rVectorPart (1 + 0) (mul (rVectorPart 1 a) (rVectorPart 0 b)),
    rVectorPart (1 + 1) (mul (rVectorPart 1 a) (rVectorPart 1 b))]

-- twin: GacalcProofs.G1.wedge_table
-- chain
/-- `wedge` in coordinates: what the sum over grades comes to, blade by blade. The same table
    gacalc's `Gn` computes (`tools/derive_lean_algebra.py`). -/
theorem wedge_table (a b : G1) : wedge a b = ⟨a.s * b.s, a.c1 * b.s + a.s * b.c1⟩ := by
  calc wedge a b
    -- the definition: the grade `r + s` part of each product of grade parts
    _ = sum [
        rVectorPart (0 + 0) (mul (rVectorPart 0 a) (rVectorPart 0 b)),
        rVectorPart (0 + 1) (mul (rVectorPart 0 a) (rVectorPart 1 b)),
        rVectorPart (1 + 0) (mul (rVectorPart 1 a) (rVectorPart 0 b)),
        rVectorPart (1 + 1) (mul (rVectorPart 1 a) (rVectorPart 1 b))] := rfl
    -- multiply the grade parts, each product a list of coefficients
    _ = sum [
        rVectorPart 0 ⟨a.s * b.s, 0⟩,
        rVectorPart 1 ⟨0, a.s * b.c1⟩,
        rVectorPart 1 ⟨0, a.c1 * b.s⟩,
        rVectorPart 2 ⟨a.c1 * b.c1, 0⟩] := by
        rw [mul_grades_0_0, mul_grades_0_1, mul_grades_1_0, mul_grades_1_1]
    -- keep the one grade of each product; there is no grade above 1
    _ = sum [
        ⟨a.s * b.s, 0⟩,
        ⟨0, a.s * b.c1⟩,
        ⟨0, a.c1 * b.s⟩,
        ⟨0, 0⟩] := by
        simp only [rVectorPart_0, rVectorPart_1, rVectorPart_above]
    -- add them, coefficient by coefficient: each is the sum of a list of numbers
    _ = ⟨[a.s * b.s, 0, 0, 0].sum,
        [0, a.s * b.c1, a.c1 * b.s, 0].sum⟩ := rfl
    -- add up each list; adding 0 changes nothing
    _ = ⟨a.s * b.s,
        a.s * b.c1 + a.c1 * b.s⟩ := by
        simp only [List.sum_cons, List.sum_nil, _root_.add_zero, _root_.zero_add]
    -- the same terms in the table's order (ring: + and * are commutative and associative,
    -- * is distributive over +)
    _ = _ := G1.ext (by ring) (by ring)

/-- Hestenes' inner product of any two multivectors of 𝒢₁ (H&S eq. 1.21):
    `⟨⟨a⟩_r * ⟨b⟩_s⟩_|r−s|` summed over the grades `r` and `s` from 1 to 1, written out
    (one term). Each term takes the grade-`r` part of `a` and the grade-`s` part of `b`,
    multiplies them, and keeps the part of grade `|r−s|`, the lowest grade that product can
    have. The sum starts at grade 1 because the inner product with a grade-0 part is zero.
    This is `Gn.inner` with the dimension fixed, and Python's `inner_product`. -/
noncomputable def inner (a b : G1) : G1 :=
  rVectorPart 0 (mul (rVectorPart 1 a) (rVectorPart 1 b))

-- twin: GacalcProofs.G1.inner_table
-- chain
/-- `inner` in coordinates: what the sum over grades comes to, blade by blade. The same table
    gacalc's `Gn` computes (`tools/derive_lean_algebra.py`). -/
theorem inner_table (a b : G1) : inner a b = ⟨a.c1 * b.c1, 0⟩ := by
  calc inner a b
    -- the definition: the grade `|r−s|` part of each product of grade parts, from grade 1
    _ = rVectorPart 0 (mul (rVectorPart 1 a) (rVectorPart 1 b)) := rfl
    -- multiply the grade parts, each product a list of coefficients
    _ = rVectorPart 0 ⟨a.c1 * b.c1, 0⟩ := by
        rw [mul_grades_1_1]
    -- keep the one grade of each product
    _ = ⟨a.c1 * b.c1, 0⟩ := by
        simp only [rVectorPart_0]

/-- The dot product `a·b` of any two multivectors of 𝒢₁: a spelling of `inner`, as
    Python's `dot` is a spelling of `inner_product`. Its value is a multivector; for two
    vectors it is the number `scalarProduct a b` as a scalar (`inner_vec`). -/
noncomputable def dot (a b : G1) : G1 := inner a b

/-- The reverse `ã` in 𝒢₁: the grade-`r` part takes the sign `(−1)^(r*(r−1)/2)`, since
    putting the `r` vector factors of a blade in the opposite order takes `r*(r−1)/2` swaps (H&S
    eq. 1.19, p. 5; `tasks/sources/hestenes-sobczyk.toml`, entry `reverse-sign-by-grade`). Written out for
    the grades 0 to 1: `⟨a⟩₀ + ⟨a⟩₁`. Both signs are `+`, so it is the identity (`reverse_table`). -/
noncomputable def reverse (a : G1) : G1 :=
  add (rVectorPart 0 a) (rVectorPart 1 a)

-- twin: GacalcProofs.G1.reverse_table
-- chain
/-- `reverse` in coordinates: what the signed sum of grade parts comes to, blade by blade.
    Every coefficient stays: in 𝒢₁ the reverse changes nothing. -/
theorem reverse_table (a : G1) : reverse a = ⟨a.s, a.c1⟩ := by
  calc reverse a
    -- the definition: each grade part with its sign
    _ = add (rVectorPart 0 a) (rVectorPart 1 a) := rfl
    -- each grade part is a list of coefficients
    _ = add ⟨a.s, 0⟩
      ⟨0, a.c1⟩ := by
        rw [rVectorPart_0, rVectorPart_1]
    -- add them, coefficient by coefficient
    _ = ⟨a.s + 0, 0 + a.c1⟩ := rfl
    -- adding 0 changes nothing
    _ = ⟨a.s, a.c1⟩ := by
        simp only [_root_.add_zero, _root_.zero_add]

/-! ### Magnitude (squared is the primitive) -/

noncomputable def magnitudeSquared (a : G1) : ℝ := (mul a (reverse a)).s

noncomputable def magnitude (a : G1) : ℝ := Real.sqrt (magnitudeSquared a)

/-! ### The scalar product, the dual, and the inverse -/

/-- The scalar product `⟨a*b⟩₀` in 𝒢₁ (H&S eq. 1.44), the scalar part of the geometric product:
    Python's `scalar_product`. On two vectors it is the dot product as a number. The same
    definition as in `G2`/`G3`. -/
noncomputable def scalarProduct (a b : G1) : ℝ := (mul a b).s

noncomputable def dual (a : G1) : G1 := mul a I_inv

noncomputable def inverse (a : G1) : G1 := smul (1 / magnitudeSquared a) (reverse a)

/-! ### The multiplication table and the pseudoscalar sign (I² = +1) -/

theorem e_1_sq : mul e_1 e_1 = one := by simp only [mul_table, e_1, one]; ext <;> ring

/-- **`I² = +1` in 𝒢₁** — the contrast with `G2.I_sq`/`G3.I_sq` (`−1`): `(−1)^{r(r−1)/2} = +1` for `r = 1`. -/
theorem I_sq : mul I I = one := e_1_sq
theorem I_sq_eq_sign : (mul I I).s = (-1 : ℝ) ^ (1 * (1 - 1) / 2) := by
  simp only [mul_table, I, e_1]; norm_num
theorem I_mul_I_inv : mul I I_inv = one := e_1_sq
theorem reverse_reverse (a : G1) : reverse (reverse a) = a := by
  simp only [reverse_table]

/-! ### Commutativity and the algebra laws -/

/-- **𝒢₁ is commutative** (it is ℝ ⊕ ℝe₁ with `e₁² = 1`; no anticommuting pair exists). -/
theorem mul_comm (a b : G1) : mul a b = mul b a := by simp only [mul_table]; ext <;> ring

theorem mul_assoc (a b c : G1) : mul (mul a b) c = mul a (mul b c) := by
  -- both sides in coordinates
  simp only [mul_table]
  -- one coefficient at a time: `*` on real numbers is distributive, which writes each side as a
  -- sum of products of three numbers, and associative, (x*y)*z = x*(y*z)
  ext <;> simp only [_root_.mul_add, _root_.add_mul, _root_.mul_assoc]
  -- the same products on both sides, in another order: `+` is commutative and associative
  all_goals abel

theorem one_mul (a : G1) : mul one a = a := by simp only [mul_table, one]; ext <;> ring

theorem mul_add (a b c : G1) : mul a (add b c) = add (mul a b) (mul a c) := by
  -- both sides in coordinates
  simp only [mul_table, add]
  -- one coefficient at a time: `*` on real numbers is distributive over `+`, x*(y + z) = x*y + x*z
  ext <;> simp only [_root_.mul_add]
  -- the same products on both sides, in another order: `+` is commutative and associative
  all_goals abel

/-- The product **distributes over addition on the right**. -/
theorem add_mul (a b c : G1) : mul (add a b) c = add (mul a c) (mul b c) := by
  -- both sides in coordinates
  simp only [mul_table, add]
  -- one coefficient at a time: `*` on real numbers is distributive over `+`, (x + y)*z = x*z + y*z
  ext <;> simp only [_root_.add_mul]
  -- the same products on both sides, in another order: `+` is commutative and associative
  all_goals abel

-- twin: GacalcProofs.G1.mul_eq_sum_rVectorPart_mul
-- chain
/-- **The product, expanded by grades:** `a*b = Σ_r Σ_s ⟨a⟩_r*⟨b⟩_s`, four terms. `wedge` keeps
    the grade `r + s` of each term, and `inner` the grade `|r−s|` of the terms with `r` and `s`
    from 1 up. This is `Gn.mul_eq_sum_rVectorPart_mul` with the dimension fixed. -/
theorem mul_eq_sum_rVectorPart_mul (a b : G1) :
    mul a b =
      add
        (add (mul (rVectorPart 0 a) (rVectorPart 0 b))
          (mul (rVectorPart 0 a) (rVectorPart 1 b)))
        (add (mul (rVectorPart 1 a) (rVectorPart 0 b))
          (mul (rVectorPart 1 a) (rVectorPart 1 b))) := by
  calc mul a b
    -- each factor is the sum of its grade parts
    _ = mul (add (rVectorPart 0 a) (rVectorPart 1 a))
          (add (rVectorPart 0 b) (rVectorPart 1 b)) := by
        rw [← eq_sum_rVectorPart a, ← eq_sum_rVectorPart b]
    -- the product distributes over the sum on the left …
    _ = add
          (mul (rVectorPart 0 a) (add (rVectorPart 0 b) (rVectorPart 1 b)))
          (mul (rVectorPart 1 a) (add (rVectorPart 0 b) (rVectorPart 1 b))) := by
        simp only [add_mul]
    -- … and over the sum on the right
    _ = _ := by simp only [mul_add]

/-- `one` is a **right identity**. -/
theorem mul_one (a : G1) : mul a one = a := by simp only [mul_table, one]; ext <;> ring

/-- `zero` **annihilates** from the left: `0*a = 0`. -/
theorem zero_mul (a : G1) : mul zero a = zero := by simp only [mul_table, zero]; ext <;> ring

/-- A scalar pulls out of the **left** factor. -/
theorem smul_mul (k : ℝ) (a b : G1) : mul (smul k a) b = smul k (mul a b) := by
  -- both sides in coordinates
  simp only [mul_table, smul]
  -- one coefficient at a time: `*` on real numbers is associative, (k*x)*y = k*(x*y), and
  -- distributive, so `k` multiplies each product of the sum
  ext <;> simp only [_root_.mul_add, _root_.mul_assoc]

/-- A scalar pulls out of the **right** factor. -/
theorem mul_smul (k : ℝ) (a b : G1) : mul a (smul k b) = smul k (mul a b) := by
  -- both sides in coordinates
  simp only [mul_table, smul]
  -- one coefficient at a time: `*` on real numbers is commutative and associative, x*(k*y) = k*(x*y), and
  -- distributive, so `k` multiplies each product of the sum
  ext <;> simp only [_root_.mul_add, _root_.mul_left_comm]

/-- Scalar multiples compose: `k • (m • a) = (k·m) • a`. -/
theorem smul_smul (k m : ℝ) (a : G1) : smul k (smul m a) = smul (k * m) a := by
  simp only [smul]; ext <;> ring

/-- `1 • a = a`. -/
theorem one_smul (a : G1) : smul 1 a = a := by simp only [smul]; ext <;> ring

/-! ### Grade-1 predicate -/

/-- `a` is a vector (grade 1): its scalar part vanishes. -/
def IsVector (a : G1) : Prop := a.s = 0

/-- A vector is `x e₁`: `a = vec a.c1`. -/
theorem eq_vec_of_isVector {a : G1} (ha : IsVector a) : a = vec a.c1 := by
  ext
  · exact ha
  · rfl

/-! ### Vectors: products, wedge, scalar product, magnitude, dual, and the vector inverse -/

/-- **The product of two vectors is a pure scalar**, `(x e₁)(y e₁) = xy` — there is no wedge part, so
    the product is the dot product times `1`. -/
theorem vec_mul {a b : G1} (ha : IsVector a) (hb : IsVector b) :
    mul a b = dot a b := by
  unfold IsVector at ha hb
  simp only [dot, inner_table, mul_table, ha, hb]; ext <;> ring

/-- **Any two 1D vectors are parallel:** their wedge is zero. -/
theorem wedge_vec {a b : G1} (ha : IsVector a) (hb : IsVector b) : wedge a b = zero := by
  unfold IsVector at ha hb
  simp only [wedge_table, zero, ha, hb]; ext <;> ring

/-- The dot product of two vectors is the product of their coordinates, `(x e₁)·(y e₁) = x y`. -/
theorem scalarProduct_vec (x y : ℝ) : scalarProduct (vec x) (vec y) = x * y := by simp only [scalarProduct, mul_table, vec]; ring

-- twin: GacalcProofs.G1.inner_vec
/-- **For two vectors Hestenes' inner product is the scalar product**, as a scalar of the algebra:
    `a·b = ⟨a*b⟩₀`. The only term of the sum over grades that a vector has is `r = s = 1`, the
    grade-0 part of `a*b`. The 𝒢₁ form of `Gn.inner_vec`. -/
theorem inner_vec {a b : G1} (ha : IsVector a) (hb : IsVector b) :
    inner a b = smul (scalarProduct a b) one := by
  unfold IsVector at ha hb
  simp only [inner_table, smul, scalarProduct, mul_table, one, ha, hb]; ext <;> ring

/-- **For two vectors the dot product is their scalar product, as a scalar:** `inner_vec` under
    the name `dot`. A statement about two vectors is written with `dot`; this and the two
    theorems below are how its proof reaches the number. -/
theorem dot_vec {a b : G1} (ha : IsVector a) (hb : IsVector b) : dot a b = smul (scalarProduct a b) one :=
  inner_vec ha hb

/-- **The number read out of the dot product of two vectors is their scalar product.** A
    statement writes the number as `scalarProduct a b`; this is the link for a proof that meets
    `(dot a b).s`. -/
theorem dot_s_vec {a b : G1} (ha : IsVector a) (hb : IsVector b) : (dot a b).s = scalarProduct a b := by
  rw [dot_vec ha hb]; simp only [smul, one, _root_.mul_one]

/-- **The dot product of two vectors is the zero multivector exactly when their scalar product
    is the number zero.** -/
theorem dot_eq_zero_iff {a b : G1} (ha : IsVector a) (hb : IsVector b) :
    dot a b = zero ↔ scalarProduct a b = 0 := by
  rw [dot_vec ha hb]
  constructor
  · intro h
    simpa only [smul, one, zero, _root_.mul_one] using congrArg G1.s h
  · intro h
    rw [h]; ext <;> simp only [smul, one, zero, MulZeroClass.zero_mul]

/-- **The dot product of two vectors is not the zero multivector exactly when their scalar
    product is not the number zero.** -/
theorem dot_ne_zero_iff {a b : G1} (ha : IsVector a) (hb : IsVector b) :
    dot a b ≠ zero ↔ scalarProduct a b ≠ 0 :=
  not_congr (dot_eq_zero_iff ha hb)

/-- The fundamental identity `u v = u·v + u∧v`, degenerate: the wedge term is `0`. -/
theorem vec_mul_eq_dot_add_wedge {a b : G1} (ha : IsVector a) (hb : IsVector b) :
    mul a b = add (dot a b) (wedge a b) := by
  rw [wedge_vec ha hb, vec_mul ha hb]
  ext <;> simp only [add, zero] <;> ring

/-- `|x|²` of the vector `x e₁` is `x²`. -/
theorem magnitudeSquared_vec (x : ℝ) : magnitudeSquared (vec x) = x ^ 2 := by simp only [magnitudeSquared, mul_table, reverse_table, vec]; ring

/-- `|x e₁| = |x|`. -/
theorem magnitude_vec (x : ℝ) : magnitude (vec x) = |x| := by
  rw [magnitude, magnitudeSquared_vec, Real.sqrt_sq_eq_abs]

/-- The dual of a vector is a scalar (grade `1 ↦ 0`): `(x e₁) I⁻¹ = x`. -/
theorem dual_vec {a : G1} (ha : IsVector a) : dual a = smul a.c1 one := by
  unfold IsVector at ha
  simp only [dual, mul_table, I_inv, e_1, smul, one, ha]; ext <;> ring

/-- A nonzero vector times its inverse is `1`. -/
theorem mul_vec_inverse_self {a : G1} (ha : IsVector a) (han : magnitudeSquared a ≠ 0) :
    mul a (inverse a) = one := by
  unfold IsVector at ha
  have hn : magnitudeSquared a = a.c1 ^ 2 := by simp only [magnitudeSquared, mul_table, reverse_table, ha]; ring
  rw [hn] at han
  have hc : a.c1 ≠ 0 := fun h => han (by rw [h]; ring)
  simp only [inverse, hn, mul_table, smul, reverse_table, one, ha]
  ext
  · field_simp [hc]
    ring
  · ring

end G1
end GacalcProofs
