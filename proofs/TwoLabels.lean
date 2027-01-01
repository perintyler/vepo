import MinimalLoss
namespace Windows
open Obstructions
variable {k a j b : Nat} {F : System} {d : Mask}

open Classical in
noncomputable def price (d : Mask) (a j b i : Nat) :=
  (if d i then 0 else 2) + (if i=a then 1 else 0) +
    (if i=j then 1 else 0) + (if i=b then 1 else 0)

theorem parity (d : Mask) (a j b v : Nat) :
    start (price d a j b) v % 2 =
      ((if a<v then 1 else 0) + (if j<v then 1 else 0) + (if b<v then 1 else 0)) % 2 := by
  induction v with
  | zero => simp [start]
  | succ i ih =>
    have step (x : Nat) : (if x<i+1 then 1 else 0) =
        (if x<i then 1 else 0) + (if i=x then 1 else 0) := by
      split <;> split <;> split <;> omega
    rw [step a,step j,step b,start]
    unfold price at ih ⊢
    split <;> omega

theorem survives (m : Minimal F k d) (l : a < b) (u : b < k) (x : d a) (y : d b) :
    Robust F (price d a j b) k 2 := by
  intro e h
  let w := price d a j b
  have incl (i : Nat) (t : i < k) (p : e i) : d i := by
    apply Classical.byContradiction
    intro no
    have big : 1 < w i := by simp [w,price,no]; omega
    have := room t p big
    unfold w at this
    omega
  apply Classical.byContradiction
  intro bad
  have low (i : Nat) (p : i=a ∨ i=b) : 0 < w i := by
    rcases p with rfl|rfl <;> simp [w,price] <;> omega
  have one := room l (m.2 e bad incl a (by omega) x) (low a (.inl rfl))
  have two := room u (m.2 e bad incl b u y) (low b (.inr rfl))
  unfold w at one two
  omega

theorem misses (l : a < j) (r : j < b) (gap : ¬ d j) {i : Nat} (h : d i) :
    ¬ has (price d a j b) (1 : Fin 2) i := by
  rintro ⟨s,u,t⟩
  have ne : i ≠ j := fun e => gap (e ▸ h)
  change (start (price d a j b) i + s) % 2 = 1 at t
  have := parity d a j b i
  simp only [price,h,ne,↓reduceIte] at u
  by_cases e : i=a
  · subst i
    simp [show a ≠ b by omega] at u
    simp [Nat.not_lt.mpr (Nat.le_of_lt l),show ¬b<a by omega] at this
    omega
  by_cases f : i=b
  · subst i
    simp [e] at u
    simp [r,show a<b by omega] at this
    omega
  simp [e,f] at u

theorem necessity (loc : Local F k)
    (rule : ∀ w, Robust F w k 2 → Cyclic F w k 2) : Simple F k := by
  apply characterization.mpr
  intro d m a j b l r bk x y
  apply Classical.byContradiction
  intro gap
  have left : a < j := by
    have : a ≠ j := fun e => gap (e ▸ x)
    omega
  have right : j < b := by
    have : j ≠ b := fun e => gap (e.symm ▸ y)
    omega
  have ok := rule _ (survives (j:=j) m (Nat.lt_trans left right) bk x y) 1
  exact m.1 (loc d _ (fun _ _ h => misses left right gap h) ok)

theorem exactRule (loc : Local F k) :
    Simple F k ↔ ∀ w g, Robust F w k g → Cyclic F w k g :=
  ⟨fun h _ _ => cyclic h,fun h => necessity loc (fun w => h w 2)⟩

#print axioms necessity
#print axioms exactRule
end Windows
