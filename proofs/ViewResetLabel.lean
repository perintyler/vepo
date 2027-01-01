import PastViewPreview
namespace Cache
namespace ViewReset
open SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

variable {d : Nat} {q y : List (Event X E)} {x : Event X E}
  {g₀ : View K E → O} {A : List (Event X E) → Prop}
  {u : O → List K} {v : View K E}

def old (f : X → K) (d : Nat) (g₀ : View K E → O) : Label X E O :=
  fun q t => g₀ (observe f d q t)

def known (L : List (Event X E) → Prop) (f : X → K) (d : Nat) (v : View K E) :=
  Seen L (observe f d) v

open Classical in
noncomputable def reset (L : List (Event X E) → Prop) (f : X → K) (d : Nat)
    (g₀ : View K E → O) (s : O) : View K E → O :=
  fun v => if known L f d v then g₀ v else s

theorem used (p : known L f d v) : reset L f d g₀ s v=g₀ v := by
  simp [reset,p]

theorem unseen (p : ¬known L f d v) : reset L f d g₀ s v=s := by
  simp [reset,p]

theorem original (m : L (q++y)) :
    old f d (reset L f d g₀ s) q y=old f d g₀ q y :=
  used ⟨_,_,m,rfl⟩

theorem range (a : Init L (old f d g₀) s) (v : View K E) :
    Seen L (old f d g₀) (reset L f d g₀ s v) := by
  by_cases p : known L f d v
  · rw [used p]
    obtain ⟨q,y,m,rfl⟩ := p
    exact ⟨_,_,m,rfl⟩
  rw [unseen p]
  obtain ⟨t,m,rfl⟩ := a
  exact ⟨[],t,m,rfl⟩

#print axioms used
#print axioms unseen
#print axioms original
#print axioms range
end ViewReset
end Cache
