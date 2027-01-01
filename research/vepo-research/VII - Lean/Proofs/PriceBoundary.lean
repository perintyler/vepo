import PriceJump
namespace Occupancy
namespace Price
open Batch Envelope Envelope.Histogram
variable {X : Type} [DecidableEq X] {xs ys : List X}
  {k m : Nat} {f g : Row} {T : Int}

theorem finalDraw {n : Nat} (h : Bounded xs (n+4)) (g : Bounded ys (n+4))
    (e : xs.length=ys.length) (x : X)
    (a : ∀ j<n+4, occupancy xs j=occupancy ys j) :
    cost xs=cost ys ↔ occupancy xs (n+4)=occupancy ys (n+4) := by
  constructor
  · intro z
    have r : Match (n+4) xs.length (profile xs) (profile ys) (n+3) := by
      intro j l
      rw [matchesDraws h,e,matchesDraws g,a j (by omega)]
    have t := Classical.byContradiction (fun s => jump h g e x r s z)
    exact (tableLaw h g e).mpr t _ (by omega)
  intro p
  apply stable h g e x
  apply (tableLaw h g e).mp
  intro j l
  rcases Nat.eq_or_lt_of_le l with rfl|t
  · exact p
  exact a j t

def Conflict (k m : Nat) :=
  ∃ xs ys : List Nat, xs.length=m ∧ ys.length=m ∧ Bounded xs k ∧ Bounded ys k ∧
    (∀ b<k, occupancy xs b=occupancy ys b) ∧ cost xs≠cost ys

theorem boundary (n m : Nat) : Conflict (n+4) m ↔ (n+4)*2^(n+2)≤m := by
  rw [← cutoff (n+2) m]
  constructor
  · rintro ⟨xs,ys,r,t,h,g,a,s⟩
    exact ⟨xs,ys,r,t,h,g,a,mt (finalDraw h g (r.trans t.symm) 0 a).mpr s⟩
  rintro ⟨xs,ys,r,t,h,g,a,s⟩
  exact ⟨xs,ys,r,t,h,g,a,mt (finalDraw h g (r.trans t.symm) 0 a).mp s⟩

def Fits (m : Nat) (F : Nat → Nat) (k : Nat) :=
  ∃ qs, Classes.Identifies m (Target.observe m) F qs ∧ qs.length≤k

def Different (m : Nat) (F G : Nat → Nat) := ¬∀ k, Fits m F k ↔ Fits m G k

theorem unequal (m : Nat) (F G : Nat → Nat) :
    Different m F G ↔ cost (outputs m F)≠cost (outputs m G) := by
  simp only [Different,Fits,Histogram.optimum]
  apply not_congr
  constructor
  · intro t
    exact Nat.le_antisymm ((t _).mpr (Nat.le_refl _)) ((t _).mp (Nat.le_refl _))
  intro t k
  rw [t]

def GraphConflict (k m : Nat) :=
  ∃ F G : Nat → Nat, Bounded (outputs m F) k ∧ Bounded (outputs m G) k ∧
    (∀ b<k, occupancy (outputs m F) b=occupancy (outputs m G) b) ∧ Different m F G

theorem transfer (k m : Nat) : GraphConflict k m ↔ Conflict k m := by
  constructor
  · rintro ⟨F,G,p,q,a,b⟩
    exact ⟨_,_,by simp [outputs,PrivateQuery.labels],by simp [outputs,PrivateQuery.labels],
      p,q,a,(unequal _ _ _).mp b⟩
  rintro ⟨xs,ys,r,t,h,g,a,s⟩
  obtain ⟨F,u⟩ := tabulate xs 0
  obtain ⟨G,v⟩ := tabulate ys 0
  rw [r] at u
  rw [t] at v
  refine ⟨F,G,?_⟩
  rw [unequal,u,v]
  exact ⟨h,g,a,s⟩

theorem sharp (n m : Nat) : GraphConflict (n+4) m ↔ (n+4)*2^(n+2)≤m := by
  rw [transfer,boundary]

#print axioms finalDraw
#print axioms sharp
end Price
end Occupancy
