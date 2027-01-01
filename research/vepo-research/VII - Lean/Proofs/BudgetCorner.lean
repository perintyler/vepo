import BudgetMass
namespace Cache
namespace BudgetRange
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {A B D : Type} {R : Moves A K E} {T : Moves B K D}
  {i : A → Prop} {j : B → Prop} {c : Cap K} {w v : List K}
variable {lo hi d : K → Nat} {m : Nat}

def Inside (lo hi d : K → Nat) := ∀ k, lo k ≤ d k ∧ d k ≤ hi k

open Classical in
noncomputable def tip (lo hi : K → Nat) (w : List K) (k : K) :=
  if k∈w then hi k else lo k

def Pays (lo hi : K → Nat) (w v : List K) :=
  mass hi (diff w v) ≤ mass lo (diff v w)

theorem insideTip (h : Inside lo hi d) (w : List K) : Inside lo hi (tip lo hi w) := by
  intro k
  have l := Nat.le_trans (h k).1 (h k).2
  unfold tip
  split <;> simp [l]

theorem high (lo hi : K → Nat) (w : List K) : mass (tip lo hi w) w=mass hi w := by
  unfold mass
  rw [List.map_congr_left (g:=hi) (fun k z => show tip lo hi w k=hi k by simp [tip,z])]

theorem corner (a : v.Nodup) (b : w.Nodup) :
    mass (tip lo hi w) w ≤ mass (tip lo hi w) v ↔ Pays lo hi w v := by
  rw [cancel a b,Pays]
  unfold mass
  rw [List.map_congr_left (g:=hi)
    (fun k z => show tip lo hi w k=hi k by simp [tip,(part.mp z).1]),
    List.map_congr_left (g:=lo)
    (fun k z => show tip lo hi w k=lo k by simp [tip,(part.mp z).2])]

theorem every (a : v.Nodup) (b : w.Nodup) (p : Pays lo hi w v) (h : Inside lo hi d) :
    mass d w ≤ mass d v :=
  (cancel a b).mpr (Nat.le_trans (monotone (fun k _ => (h k).2))
     (Nat.le_trans p (monotone (fun k _ => (h k).1))))

theorem uniform (l h : Nat) :
    Pays (fun _ => l) (fun _ => h) w v ↔
    h*(diff w v).length ≤ l*(diff v w).length := by
  have x (u : List K) (n : Nat) : mass (fun _ => n) u=n*u.length := by
    induction u with
    | nil => simp [mass]
    | cons _ _ ih =>
      unfold mass at *
      simp [ih,Nat.mul_succ,Nat.add_comm]
  rw [Pays,x,x]

#print axioms insideTip
#print axioms high
#print axioms corner
#print axioms every
#print axioms uniform
end BudgetRange
end Cache
