import Mathlib
import Leontief.General

/-! (c) ⇒ (b): якщо всі власні числа `A` за модулем `< 1`, то `Aⁿ → 0`,
`E − A` оборотна й `(E − A)⁻¹ ≥ 0`.  Інструменти: формула Гельфанда + ряд Неймана. -/

open Matrix Filter Topology

variable {ι : Type*} [Fintype ι] [DecidableEq ι]

section
attribute [local instance] Matrix.linftyOpNormedRing Matrix.linftyOpNormedAlgebra

/-- Елемент матриці не більший за `linfty`-норму. -/
theorem norm_entry_le (M : Matrix ι ι ℂ) (i j : ι) : ‖M i j‖ ≤ ‖M‖ := by
  rw [Matrix.linfty_opNorm_def]
  have h1 := Finset.le_sup (f := fun i => ∑ j, ‖M i j‖₊) (Finset.mem_univ i)
  have h2 := Finset.single_le_sum (f := fun j => ‖M i j‖₊) (fun _ _ => by positivity)
    (Finset.mem_univ j)
  exact_mod_cast h2.trans h1

/-- Усі власні числа за модулем `< 1` ⇒ спектральний радіус `< 1`. -/
theorem spectralRadius_lt_one [Nonempty ι] (A : Matrix ι ι ℂ)
    (h : ∀ (μ : ℂ) (y : ι → ℂ), y ≠ 0 → A *ᵥ y = μ • y → ‖μ‖ < 1) :
    spectralRadius ℂ A < 1 := by
  obtain ⟨z, hz, hzr⟩ := spectrum.exists_nnNorm_eq_spectralRadius A
  rw [← hzr]
  have hz' : z ∈ spectrum ℂ A.toLin' := by rwa [Matrix.spectrum_toLin']
  have hev := Module.End.hasEigenvalue_iff_mem_spectrum.mpr hz'
  obtain ⟨v, hmem, hne⟩ := hev.exists_hasEigenvector
  rw [Module.End.mem_eigenspace_iff, Matrix.toLin'_apply] at hmem
  have := h z v hne hmem
  exact_mod_cast this

/-- `Aⁿ → 0` (поелементно), якщо всі власні числа за модулем `< 1`. -/
theorem pow_tendsto_zero (A : Matrix ι ι ℝ)
    (h : ∀ (μ : ℂ) (y : ι → ℂ), y ≠ 0 → (A.map (algebraMap ℝ ℂ)) *ᵥ y = μ • y → ‖μ‖ < 1)
    (i j : ι) : Tendsto (fun N : ℕ => (A ^ N) i j) atTop (𝓝 0) := by
  rcases isEmpty_or_nonempty ι with hι | hι
  · exact (hι.false i).elim
  set Ac : Matrix ι ι ℂ := A.map (algebraMap ℝ ℂ) with hAc
  have hρ := spectralRadius_lt_one Ac h
  have hG := spectrum.pow_norm_pow_one_div_tendsto_nhds_spectralRadius Ac
  obtain ⟨r, hr0, hρr, hr1⟩ := ENNReal.lt_iff_exists_real_btwn.mp hρ
  have hrpos : 0 < r := by
    rcases hr0.eq_or_lt with h0 | h0
    · simp [← h0] at hρr
    · exact h0
  have hr1' : r < 1 := by
    have := ENNReal.ofReal_lt_one.mp hr1
    exact this
  have hev : ∀ᶠ n : ℕ in atTop, ENNReal.ofReal (‖Ac ^ n‖ ^ (1 / n : ℝ)) < ENNReal.ofReal r :=
    hG.eventually (gt_mem_nhds hρr)
  have hbound : ∀ᶠ n : ℕ in atTop, ‖(A ^ n) i j‖ ≤ r ^ n := by
    filter_upwards [hev, eventually_ge_atTop 1] with n hn hn1
    have h1 : ‖Ac ^ n‖ ^ (1 / n : ℝ) < r := (ENNReal.ofReal_lt_ofReal_iff hrpos).mp hn
    have h2 : ‖Ac ^ n‖ ≤ r ^ n := by
      have h3 : (‖Ac ^ n‖ ^ (1 / n : ℝ)) ^ n ≤ r ^ n :=
        pow_le_pow_left₀ (Real.rpow_nonneg (norm_nonneg _) _) h1.le n
      rwa [one_div, Real.rpow_inv_natCast_pow (norm_nonneg _) (by omega)] at h3
    have h4 : (Ac ^ n) i j = ((A ^ n) i j : ℂ) := by
      have hm : Ac ^ n = (A ^ n).map (algebraMap ℝ ℂ) :=
        ((algebraMap ℝ ℂ).mapMatrix.map_pow A n).symm
      rw [hm]; rfl
    have h5 := norm_entry_le (Ac ^ n) i j
    rw [h4, Complex.norm_real] at h5
    exact h5.trans h2
  exact squeeze_zero_norm' hbound (tendsto_pow_atTop_nhds_zero_of_lt_one hrpos.le hr1')
end

/-- (c) ⇒ (b). -/
theorem isUnit_and_inv_nonneg_of_eigenvalues {A : Matrix ι ι ℝ} (hA : ∀ i j, 0 ≤ A i j)
    (h : ∀ (μ : ℂ) (y : ι → ℂ), y ≠ 0 → (A.map (algebraMap ℝ ℂ)) *ᵥ y = μ • y → ‖μ‖ < 1) :
    IsUnit (1 - A) ∧ ∀ i j, 0 ≤ (1 - A)⁻¹ i j := by
  have hT := pow_tendsto_zero A h
  have hinj : Function.Injective (1 - A).mulVec := by
    have key : ∀ y, (1 - A) *ᵥ y = 0 → y = 0 := by
      intro y hy
      have hyA : y = A *ᵥ y := by
        have := hy; rw [sub_mulVec, one_mulVec, sub_eq_zero] at this; exact this
      have hpow : ∀ N : ℕ, y = (A ^ N) *ᵥ y := by
        intro N
        induction N with
        | zero => simp
        | succ N ih => rw [pow_succ, ← mulVec_mulVec, ← hyA]; exact ih
      ext i
      have hlim : Tendsto (fun N : ℕ => ((A ^ N) *ᵥ y) i) atTop (𝓝 0) := by
        simp only [mulVec, dotProduct]
        simpa using tendsto_finsetSum _ fun j _ => (hT i j).mul_const (y j)
      have : Tendsto (fun _ : ℕ => y i) atTop (𝓝 0) := by
        refine hlim.congr fun N => ?_
        rw [← hpow N]
      simpa using tendsto_nhds_unique tendsto_const_nhds this
    intro a b hab
    have : (1 - A) *ᵥ (a - b) = 0 := by rw [mulVec_sub, hab, sub_self]
    exact sub_eq_zero.mp (key _ this)
  have hU : IsUnit (1 - A) := Matrix.mulVec_injective_iff_isUnit.mp hinj
  refine ⟨hU, fun i j => ?_⟩
  set B := (1 - A)⁻¹ with hB
  have hBinv : B * (1 - A) = 1 := Matrix.nonsing_inv_mul _ ((Matrix.isUnit_iff_isUnit_det _).mp hU)
  have hpownn : ∀ k : ℕ, ∀ a b, 0 ≤ (A ^ k) a b := by
    intro k
    induction k with
    | zero => intro a b; by_cases hab : a = b <;> simp [hab]
    | succ k ih =>
      intro a b
      rw [pow_succ, Matrix.mul_apply]
      exact Finset.sum_nonneg fun l _ => mul_nonneg (ih a l) (hA l b)
  have hid : ∀ N : ℕ, B = (∑ k ∈ Finset.range N, A ^ k) + B * A ^ N := by
    intro N
    have h1 : (1 - A) * ∑ k ∈ Finset.range N, A ^ k = 1 - A ^ N := mul_neg_geom_sum A N
    have h2 : B * ((1 - A) * ∑ k ∈ Finset.range N, A ^ k) = ∑ k ∈ Finset.range N, A ^ k := by
      rw [← Matrix.mul_assoc, hBinv, Matrix.one_mul]
    rw [h1, Matrix.mul_sub, Matrix.mul_one] at h2
    rw [← h2]; abel
  have hlim : Tendsto (fun N : ℕ => (B * A ^ N) i j) atTop (𝓝 0) := by
    simp only [Matrix.mul_apply]
    simpa using tendsto_finsetSum _ fun l _ => (hT l j).const_mul (B i l)
  refine le_of_tendsto hlim (Eventually.of_forall fun N => ?_)
  have := congrFun₂ (hid N) i j
  have hS : 0 ≤ (∑ k ∈ Finset.range N, A ^ k) i j := by
    rw [Matrix.sum_apply]; exact Finset.sum_nonneg fun k _ => hpownn k i j
  rw [Matrix.add_apply] at this
  linarith

/-- **Головна теорема.** Для `A ≥ 0` рівносильні:
(a) `∃ x > 0, Ax < x` (сильна продуктивність);
(b) `E − A` оборотна і `(E − A)⁻¹ ≥ 0` (ВМЛ виробляє будь-який `c ≥ 0`);
(c) усі власні числа `A` над ℂ за модулем `< 1` (`λ* < 1`). -/
theorem leontief_main {A : Matrix ι ι ℝ} (hA : ∀ i j, 0 ≤ A i j) :
    List.TFAE
      [ StrictProductive A,
        IsUnit (1 - A) ∧ ∀ i j, 0 ≤ (1 - A)⁻¹ i j,
        ∀ (μ : ℂ) (y : ι → ℂ), y ≠ 0 → (A.map (algebraMap ℝ ℂ)) *ᵥ y = μ • y → ‖μ‖ < 1 ] := by
  tfae_have 1 → 2 := isUnit_and_inv_nonneg_of_strictProductive hA
  tfae_have 2 → 1 := fun h => strictProductive_of_inv_nonneg hA h.1 h.2
  tfae_have 1 → 3 := fun h μ y hy hμ => eigenvalue_norm_lt_one hA h μ y hy hμ
  tfae_have 3 → 2 := isUnit_and_inv_nonneg_of_eigenvalues hA
  tfae_finish

#print axioms leontief_main
