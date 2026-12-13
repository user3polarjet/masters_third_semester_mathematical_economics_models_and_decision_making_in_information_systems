import Mathlib

/-! Задача 2: правила голосування на конкретному профілі (35 виборців, 4 кандидати).
Кандидати 0..3 = A..D. Профіль: (кількість, порядок від найкращого до найгіршого). -/

abbrev Cand := Fin 4

/-- (кількість виборців, порядок) -/
def profile : List (ℕ × List Cand) :=
  [(6, [1, 2, 3, 0]), (12, [2, 1, 3, 0]), (3, [3, 0, 2, 1]), (12, [0, 3, 1, 2]), (2, [0, 3, 2, 1])]

/-- позиція кандидата у порядку -/
def pos (p : List Cand) (x : Cand) : ℕ := p.findIdx (· == x)

/-- відносна більшість -/
def plurality (x : Cand) : ℕ := (profile.map fun (c, p) => if p.head? = some x then c else 0).sum

/-- позиційне правило з вагами `w` (за позицією) -/
def positional (w : List ℕ) (x : Cand) : ℕ :=
  (profile.map fun (c, p) => c * w.getD (pos p x) 0).sum

/-- скільки виборців вважають `x` кращим за `y` -/
def pref (x y : Cand) : ℕ := (profile.map fun (c, p) => if pos p x < pos p y then c else 0).sum

/-- Копленд: перемоги мінус поразки -/
def copeland (x : Cand) : ℤ :=
  ((List.finRange 4).map fun y =>
    if y = x then (0 : ℤ) else if pref x y > pref y x then 1 else if pref x y < pref y x then -1 else 0).sum

/-- Сімпсон: найгірший результат у попарних порівняннях -/
def simpson (x : Cand) : ℕ :=
  (((List.finRange 4).filter (· ≠ x)).map (pref x)).min?.getD 0

abbrev condorcetWinner (x : Cand) : Prop := ∀ y, y ≠ x → pref y x < pref x y

/-- Переможець за відносною більшістю: A. -/
theorem plurality_winner : ∀ y : Cand, y ≠ 0 → plurality y < plurality 0 := by decide
/-- Борда (3,2,1,0): D. -/
theorem borda_winner : ∀ y : Cand, y ≠ 3 → positional [3, 2, 1, 0] y < positional [3, 2, 1, 0] 3 := by
  decide
/-- Борда (5,2,1,0): C. -/
theorem borda_custom_winner :
    ∀ y : Cand, y ≠ 2 → positional [5, 2, 1, 0] y < positional [5, 2, 1, 0] 2 := by decide
/-- Копленд: B. -/
theorem copeland_winner : ∀ y : Cand, y ≠ 1 → copeland y < copeland 1 := by decide
/-- Сімпсон: B. -/
theorem simpson_winner : ∀ y : Cand, y ≠ 1 → simpson y < simpson 1 := by decide
/-- B — переможець Кондорсе. -/
theorem B_condorcet : condorcetWinner 1 := by decide

#eval (List.finRange 4).map plurality
#eval (List.finRange 4).map (positional [3, 2, 1, 0])
#eval (List.finRange 4).map (positional [5, 2, 1, 0])
#eval (List.finRange 4).map copeland
#eval (List.finRange 4).map simpson

#print axioms B_condorcet
