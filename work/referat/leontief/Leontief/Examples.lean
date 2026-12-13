import Mathlib

/-! Задача 1: відкрита модель Леонтьєва, конкретні матриці (3×3, ℚ).
Усі числа збігаються з `build/data.json` (генерує `leontief.py`). -/

open Matrix

abbrev M3 := Matrix (Fin 3) (Fin 3) ℚ

/-- Єдиність розв'язку: якщо `(E-A)·B = E`, то `(E-A)x = c ⇒ x = B c`. -/
theorem solve_unique (T B : M3) (h : B * T = 1) (x c : Fin 3 → ℚ)
    (hx : T.mulVec x = c) : x = B.mulVec c := by
  rw [← hx, mulVec_mulVec, h, one_mulVec]

/-- Продуктивність у сенсі лекції: для кожного `c ≥ 0` існує `x ≥ 0` з `(E-A)x = c`. -/
def Productive (A : M3) : Prop :=
  ∀ c : Fin 3 → ℚ, (∀ i, 0 ≤ c i) → ∃ x : Fin 3 → ℚ, (∀ i, 0 ≤ x i) ∧ (1 - A).mulVec x = c

/-- Якщо `B = (E-A)⁻¹` і `B ≥ 0`, то модель продуктивна (теорема 1.3). -/
theorem productive_of_inv_nonneg (A B : M3) (h : (1 - A) * B = 1)
    (hB : ∀ i j, 0 ≤ B i j) : Productive A := by
  intro c hc
  refine ⟨B.mulVec c, fun i => ?_, ?_⟩
  · exact Finset.sum_nonneg fun j _ => mul_nonneg (hB i j) (hc j)
  · rw [mulVec_mulVec, h, one_mulVec]

/-- Якщо `B = (E-A)⁻¹` має від'ємний елемент, то модель непродуктивна (теорема 1.4). -/
theorem not_productive_of_inv_neg (A B : M3) (h₁ : (1 - A) * B = 1) (h₂ : B * (1 - A) = 1)
    (i j : Fin 3) (hneg : B i j < 0) : ¬ Productive A := by
  intro hp
  obtain ⟨x, hx0, hx⟩ := hp (Pi.single j 1) (fun k => by
    by_cases hk : k = j <;> simp [hk])
  have := solve_unique (1 - A) B h₂ x _ hx
  have hi := congrFun this i
  have : B.mulVec (Pi.single j 1) i = B i j := by simp [mulVec_single_one]
  linarith [hx0 i, hi, this]

/-! ### Приклад 1: продуктивна, нерозкладна, `(E-A)⁻¹ > 0` -/
def A₁ : M3 := !![2/10, 3/10, 1/10; 4/10, 1/10, 3/10; 1/10, 4/10, 2/10]
def B₁ : M3 := !![12/7, 4/5, 18/35; 1, 9/5, 4/5; 5/7, 1, 12/7]

theorem ex1_inv : (1 - A₁) * B₁ = 1 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [A₁, B₁, Matrix.mul_apply, Fin.sum_univ_three] <;> norm_num
theorem ex1_pos : ∀ i j, 0 < B₁ i j := by
  intro i j; fin_cases i <;> fin_cases j <;> simp [B₁] <;> norm_num
theorem ex1_productive : Productive A₁ :=
  productive_of_inv_nonneg _ _ ex1_inv fun i j => (ex1_pos i j).le

/-! ### Приклад 2: λ* > 1, `(E-A)⁻¹` має від'ємні елементи -/
def A₂ : M3 := !![6/10, 7/10, 3/10; 5/10, 5/10, 6/10; 4/10, 6/10, 5/10]
def B₂ : M3 := !![110/537, -530/537, -190/179; -490/537, -80/537, -130/179;
                  -500/537, -520/537, 50/179]

theorem ex2_inv₁ : (1 - A₂) * B₂ = 1 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [A₂, B₂, Matrix.mul_apply, Fin.sum_univ_three] <;> norm_num
theorem ex2_inv₂ : B₂ * (1 - A₂) = 1 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [A₂, B₂, Matrix.mul_apply, Fin.sum_univ_three] <;> norm_num
theorem ex2_not_productive : ¬ Productive A₂ :=
  not_productive_of_inv_neg _ _ ex2_inv₁ ex2_inv₂ 0 1 (by simp [B₂]; norm_num)

/-! ### Приклад 3: λ* = 1, `E-A` вироджена -/
def A₃ : M3 := !![5/10, 3/10, 2/10; 2/10, 5/10, 3/10; 3/10, 2/10, 5/10]

theorem ex3_singular : (1 - A₃).det = 0 := by
  simp [A₃, Matrix.det_fin_three]; norm_num
/-- Ненульовий розв'язок `(E-A)x = 0`, `x = (1,1,1)`: сума рядків дорівнює 1. -/
theorem ex3_kernel : (1 - A₃).mulVec (fun _ => 1) = 0 := by
  ext i; fin_cases i <;> simp [A₃, mulVec, dotProduct, Fin.sum_univ_three] <;> norm_num

/-! ### Приклад 4: розкладна, `(E-A)⁻¹ ≥ 0`, але не додатна -/
def A₄ : M3 := !![2/10, 3/10, 0; 1/10, 2/10, 0; 3/10, 2/10, 4/10]
def B₄ : M3 := !![80/61, 30/61, 0; 10/61, 80/61, 0; 130/183, 125/183, 5/3]

theorem ex4_inv : (1 - A₄) * B₄ = 1 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [A₄, B₄, Matrix.mul_apply, Fin.sum_univ_three] <;> norm_num
theorem ex4_nonneg : ∀ i j, 0 ≤ B₄ i j := by
  intro i j; fin_cases i <;> fin_cases j <;> simp [B₄] <;> norm_num
theorem ex4_productive : Productive A₄ := productive_of_inv_nonneg _ _ ex4_inv ex4_nonneg
theorem ex4_not_positive : B₄ 0 2 = 0 := by simp [B₄]

#print axioms ex1_productive
#print axioms ex2_not_productive
#print axioms ex3_singular
#print axioms ex4_productive
