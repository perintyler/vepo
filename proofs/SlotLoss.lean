import BadChain
namespace Obstructions
open Resident

variable {Q : Type} {D : Q → Q → Prop} {A : Q → Nat → Prop} {k : Nat}

abbrev Mask := Nat → Prop
def erase (A : Q → Nat → Prop) (e : Mask) (q : Q) (i : Nat) := A q i ∧ ¬ e i
def hits (A : Q → Nat → Prop) (k : Nat) (x : Nat → Q) : Mask :=
  fun i => i < k ∧ A (x i) i
def Safe (D : Q → Q → Prop) (A : Q → Nat → Prop) (k : Nat) (loss : Mask → Prop) :=
  ∀ e, loss e → ∃ t, Plan D (erase A e) k t

theorem lost (o : Order D) (e : Mask) :
    (¬ ∃ t, Plan D (erase A e) k t) ↔
      ∃ x, Chain D k x ∧ ∀ i, hits A k x i → e i := by
  rw [dual o]
  constructor
  · rintro ⟨x,c,no⟩
    exact ⟨x,c,fun i h => Classical.byContradiction (fun b => no i h.1 ⟨h.2,b⟩)⟩
  · rintro ⟨x,c,m⟩
    exact ⟨x,c,fun i l a => a.2 (m i ⟨l,a.1⟩)⟩

theorem tolerance {loss : Mask → Prop} (o : Order D) (d : Closed loss) :
    Safe D A k loss ↔ ∀ x, Chain D k x → ¬ loss (hits A k x) := by
  constructor
  · intro s x c l
    exact (lost o _).mpr ⟨x,c,fun _ h => h⟩ (s _ l)
  · intro h e m
    apply Classical.byContradiction
    intro no
    obtain ⟨x,c,b⟩ := (lost o e).mp no
    exact h x c (d _ _ b m)

open Classical in
noncomputable def cost (w : Nat → Nat) (e : Mask) : Nat → Nat
  | 0 => 0
  | i+1 => cost w e i + if e i then w i else 0

theorem cheaper {e f : Mask} (w : Nat → Nat) (h : ∀ i, e i → f i) :
    cost w e k ≤ cost w f k := by
  induction k with
  | zero => exact Nat.le_refl _
  | succ i ih =>
    rw [cost,cost]
    have := h i
    split <;> split <;> first | omega | contradiction | grind

theorem budget (o : Order D) (w : Nat → Nat) (b : Nat) :
    Safe D A k (fun e => cost w e k ≤ b) ↔
      ∀ x, Chain D k x → b < cost w (hits A k x) k := by
  rw [tolerance o (fun _ _ h m => Nat.le_trans (cheaper w h) m)]
  simp only [Nat.not_le]

/-- A single response rule sees each slot only when it arrives. -/
def Serve (D : Q → Q → Prop) (A : Q → Nat → Prop) (q : Q) (i : Nat) :=
  Waits D A i q ∧ ¬ Waits D A (i+1) q

theorem samePast {B : Q → Nat → Prop} (h : ∀ q i, i < k → (A q i ↔ B q i)) (q : Q) :
    Waits D A k q ↔ Waits D B k q := by
  induction k generalizing q with
  | zero => simp [Waits]
  | succ i ih =>
    rw [Waits,Waits]
    simp only [ih (fun u j l => h u j (by omega)),fun u => h u i (by omega)]

theorem causal {B : Q → Nat → Prop} (h : ∀ q i, i ≤ k → (A q i ↔ B q i)) (q : Q) :
    Serve D A q k ↔ Serve D B q k :=
  and_congr (samePast (fun p j l => h p j (by omega)) q)
    (not_congr (samePast (fun p j l => h p j (by omega)) q))

theorem online (o : Order D) (s : ∃ t, Plan D A k t) :
    ∃ t, Plan D A k t ∧ ∀ q i, Serve D A q i ↔ i = t q := by
  obtain ⟨t,p,w,_⟩ := first o ((feasible o).mp s)
  refine ⟨t,p,fun q i => ?_⟩
  have prior (j : Nat) (l : j ≤ t q) : Waits D A j q := by
    have all (a b : Nat) (le : a ≤ b) : Waits D A b q → Waits D A a q := by
      induction le with
      | refl => exact id
      | step _ ih => exact fun u => ih (nested o u)
    exact all j _ l (w q)
  constructor
  · rintro ⟨a,b⟩
    have := lower p a
    have := mt (prior (i+1)) b
    omega
  · rintro rfl
    exact ⟨w q,fun h => Nat.not_succ_le_self _ (lower p h)⟩

#print axioms lost
#print axioms tolerance
#print axioms budget
#print axioms causal
#print axioms online
end Obstructions
