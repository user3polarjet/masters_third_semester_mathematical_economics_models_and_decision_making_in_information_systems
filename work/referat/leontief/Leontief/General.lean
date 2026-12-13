import Mathlib

/-! Загальна теорія відкритої моделі Леонтьєва (довільний розмір, ℝ).
`A ≥ 0`. Сильна продуктивність: ∃ x > 0, Ax < x (по всіх компонентах).

 (a) ∃ x > 0, Ax < x
 (b) E − A оборотна і (E − A)⁻¹ ≥ 0           [теорема 1.3 + 1.4]
 (c) усі власні числа A (над ℂ) за модулем < 1  [λ* < 1]
-/

open Matrix

variable {ι : Type*} [Fintype ι] [DecidableEq ι]

/-- Сильна продуктивність. -/
def StrictProductive (A : Matrix ι ι ℝ) : Prop :=
  ∃ x : ι → ℝ, (∀ i, 0 < x i) ∧ ∀ i, (A *ᵥ x) i < x i

/-- Ключова лема (екстремальний індекс): якщо `y = Ay + c`, `c ≥ 0`, то `y ≥ 0`. -/
theorem nonneg_of_sub_mulVec_nonneg {A : Matrix ι ι ℝ} (hA : ∀ i j, 0 ≤ A i j)
    {x : ι → ℝ} (hx : ∀ i, 0 < x i) (hAx : ∀ i, (A *ᵥ x) i < x i)
    {y c : ι → ℝ} (hc : ∀ i, 0 ≤ c i) (hy : (1 - A) *ᵥ y = c) : ∀ i, 0 ≤ y i := by
  by_contra hneg
  push_neg at hneg
  obtain ⟨i₁, hi₁⟩ := hneg
  have hne : (Finset.univ : Finset ι).Nonempty := ⟨i₁, Finset.mem_univ _⟩
  obtain ⟨i₀, -, hmax⟩ := Finset.exists_max_image Finset.univ (fun j => -y j / x j) hne
  set s := -y i₀ / x i₀ with hs
  have hs_pos : 0 < s := by
    have := hmax i₁ (Finset.mem_univ _)
    have h1 : 0 < -y i₁ / x i₁ := div_pos (by linarith) (hx _)
    linarith
  have hyj : ∀ j, -s * x j ≤ y j := by
    intro j
    have := hmax j (Finset.mem_univ _)
    rw [div_le_iff₀ (hx j)] at this
    linarith
  have hyi : y i₀ = -s * x i₀ := by
    rw [hs]; field_simp [(hx i₀).ne']
  have hrow : y i₀ = (A *ᵥ y) i₀ + c i₀ := by
    have := congrFun hy i₀
    simp [sub_mulVec, one_mulVec] at this
    linarith
  have hbound : -s * (A *ᵥ x) i₀ ≤ (A *ᵥ y) i₀ := by
    simp only [mulVec, dotProduct, Finset.mul_sum]
    apply Finset.sum_le_sum
    intro j _
    have := mul_le_mul_of_nonneg_left (hyj j) (hA i₀ j)
    linarith
  have := hAx i₀
  nlinarith [hc i₀]

/-- (a) ⇒ (b). -/
theorem isUnit_and_inv_nonneg_of_strictProductive {A : Matrix ι ι ℝ} (hA : ∀ i j, 0 ≤ A i j)
    (h : StrictProductive A) : IsUnit (1 - A) ∧ ∀ i j, 0 ≤ (1 - A)⁻¹ i j := by
  obtain ⟨x, hx, hAx⟩ := h
  have hinj : Function.Injective (1 - A).mulVec := by
    have key : ∀ y, (1 - A) *ᵥ y = 0 → y = 0 := by
      intro y hy
      have h1 := nonneg_of_sub_mulVec_nonneg hA hx hAx (c := 0) (fun _ => le_rfl) hy
      have h2 := nonneg_of_sub_mulVec_nonneg hA hx hAx (y := -y) (c := 0) (fun _ => le_rfl)
        (by rw [mulVec_neg, hy]; simp)
      ext i
      have := h1 i; have := h2 i
      simp at *; linarith
    intro a b hab
    have : (1 - A) *ᵥ (a - b) = 0 := by rw [mulVec_sub, hab, sub_self]
    exact sub_eq_zero.mp (key _ this)
  have hU : IsUnit (1 - A) := Matrix.mulVec_injective_iff_isUnit.mp hinj
  refine ⟨hU, fun i j => ?_⟩
  have hy := nonneg_of_sub_mulVec_nonneg hA hx hAx (y := (1 - A)⁻¹ *ᵥ Pi.single j 1)
    (c := Pi.single j 1)
    (fun k => by by_cases hk : k = j <;> simp [hk])
    (by
      rw [mulVec_mulVec, Matrix.mul_nonsing_inv _ ((Matrix.isUnit_iff_isUnit_det _).mp hU),
        one_mulVec])
  have := hy i
  simpa [mulVec_single_one] using this

/-- (b) ⇒ (a). -/
theorem strictProductive_of_inv_nonneg {A : Matrix ι ι ℝ} (hA : ∀ i j, 0 ≤ A i j)
    (hU : IsUnit (1 - A)) (hB : ∀ i j, 0 ≤ (1 - A)⁻¹ i j) : StrictProductive A := by
  set x := (1 - A)⁻¹ *ᵥ (fun _ => (1 : ℝ)) with hxdef
  have hx1 : (1 - A) *ᵥ x = fun _ => 1 := by
    rw [hxdef, mulVec_mulVec, Matrix.mul_nonsing_inv _ ((Matrix.isUnit_iff_isUnit_det _).mp hU),
      one_mulVec]
  have hx0 : ∀ i, 0 ≤ x i := fun i =>
    Finset.sum_nonneg fun j _ => mul_nonneg (hB i j) zero_le_one
  have hAx0 : ∀ i, 0 ≤ (A *ᵥ x) i := fun i =>
    Finset.sum_nonneg fun j _ => mul_nonneg (hA i j) (hx0 j)
  have key : ∀ i, x i = 1 + (A *ᵥ x) i := by
    intro i
    have := congrFun hx1 i
    simp [sub_mulVec, one_mulVec] at this
    linarith
  exact ⟨x, fun i => by linarith [key i, hAx0 i], fun i => by linarith [key i]⟩

theorem strictProductive_iff {A : Matrix ι ι ℝ} (hA : ∀ i j, 0 ≤ A i j) :
    StrictProductive A ↔ IsUnit (1 - A) ∧ ∀ i j, 0 ≤ (1 - A)⁻¹ i j :=
  ⟨isUnit_and_inv_nonneg_of_strictProductive hA, fun h => strictProductive_of_inv_nonneg hA h.1 h.2⟩

/-- (a) ⇒ (c): усі власні числа `A` над ℂ за модулем `< 1` (тобто `λ* < 1`). -/
theorem eigenvalue_norm_lt_one {A : Matrix ι ι ℝ} (hA : ∀ i j, 0 ≤ A i j)
    (h : StrictProductive A) (μ : ℂ) (y : ι → ℂ) (hy : y ≠ 0)
    (hμ : (A.map (algebraMap ℝ ℂ)) *ᵥ y = μ • y) : ‖μ‖ < 1 := by
  obtain ⟨x, hx, hAx⟩ := h
  have hne : (Finset.univ : Finset ι).Nonempty := by
    obtain ⟨i, _⟩ := Function.ne_iff.mp hy
    exact ⟨i, Finset.mem_univ _⟩
  obtain ⟨i₀, -, hmax⟩ := Finset.exists_max_image Finset.univ (fun j => ‖y j‖ / x j) hne
  set t := ‖y i₀‖ / x i₀ with ht
  have hyj : ∀ j, ‖y j‖ ≤ t * x j := fun j => by
    have := hmax j (Finset.mem_univ _)
    rwa [div_le_iff₀ (hx j)] at this
  have hyi : ‖y i₀‖ = t * x i₀ := by rw [ht]; field_simp [(hx i₀).ne']
  have hpos : 0 < ‖y i₀‖ := by
    obtain ⟨i, hi⟩ := Function.ne_iff.mp hy
    have h1 : 0 < ‖y i‖ := norm_pos_iff.mpr hi
    have h2 := hmax i (Finset.mem_univ _)
    have : 0 < ‖y i‖ / x i := div_pos h1 (hx i)
    have : 0 < t := lt_of_lt_of_le this h2
    rw [hyi]; exact mul_pos this (hx _)
  have hrow := congrFun hμ i₀
  have hnorm : ‖μ‖ * ‖y i₀‖ ≤ t * (A *ᵥ x) i₀ := by
    have e : ‖μ‖ * ‖y i₀‖ = ‖∑ j, (A i₀ j : ℂ) * y j‖ := by
      rw [← norm_mul]
      simp only [mulVec, dotProduct, Matrix.map_apply, Pi.smul_apply, smul_eq_mul] at hrow
      simp [← hrow]
    rw [e]
    calc ‖∑ j, (A i₀ j : ℂ) * y j‖ ≤ ∑ j, ‖(A i₀ j : ℂ) * y j‖ := norm_sum_le _ _
      _ = ∑ j, A i₀ j * ‖y j‖ := by
          apply Finset.sum_congr rfl; intro j _
          rw [norm_mul, Complex.norm_real, Real.norm_of_nonneg (hA i₀ j)]
      _ ≤ ∑ j, A i₀ j * (t * x j) :=
          Finset.sum_le_sum fun j _ => mul_le_mul_of_nonneg_left (hyj j) (hA i₀ j)
      _ = t * (A *ᵥ x) i₀ := by
          simp only [mulVec, dotProduct, Finset.mul_sum]
          apply Finset.sum_congr rfl; intro j _; ring
  have ht0 : 0 < t := by
    by_contra h
    push_neg at h
    nlinarith [hx i₀]
  by_contra hge
  push_neg at hge
  have h1 : ‖y i₀‖ ≤ ‖μ‖ * ‖y i₀‖ := by nlinarith
  have h2 := mul_lt_mul_of_pos_left (hAx i₀) ht0
  linarith
