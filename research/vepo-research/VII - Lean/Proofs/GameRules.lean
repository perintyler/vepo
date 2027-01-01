import MarginalEvent
import DualCheck
namespace Occupancy
namespace Game
open Batch Counts
variable {I J : Type} {rows : List I} {cols : List J} {M : I → J → Int} {ys : List Nat}

def spread : List I → List Nat → List I
  | [], _ => []
  | _::_, [] => []
  | i::is, k::ks => List.replicate k i ++ spread is ks

theorem subset (is : List I) (ys : List Nat) : spread is ys⊆is := by
  induction is generalizing ys with
  | nil => simp [spread]
  | cons x xs ih =>
    cases ys with
    | nil => simp [spread]
    | cons k ks =>
      intro y m
      rw [spread,List.mem_append,List.mem_replicate] at m
      exact List.mem_cons.mpr (m.imp And.right (fun h => ih ks h))

theorem read (is : List I) (ys : List Nat) (v : I → Int) :
    dot v is ys=add (spread is ys) v := by
  induction is generalizing ys with
  | nil => rfl
  | cons x xs ih =>
    cases ys with
    | nil => rfl
    | cons k ks =>
      have e : add (List.replicate k x) v=v x*k := by
        induction k with
        | zero => simp [add]
        | succ k h => rw [List.replicate_succ,add,h,Int.natCast_succ];grind
      rw [dot,spread,Marginal.appendSum,e,ih]

theorem pull (is : List I) (ys : List Nat) (a : I → J) (v : J → Int) :
    dot v (is.map a) ys=add (spread is ys) (fun i => v (a i)) := by
  rw [← read]
  induction is generalizing ys with
  | nil => rfl
  | cons x xs ih => cases ys <;> simp [dot,ih]

def base : Rule J := ⟨fun _ => 1,1⟩
def row (M : I → J → Int) (i : I) : Rule J := ⟨M i,0⟩
def rules (rows : List I) (M : I → J → Int) := base::rows.map (row M)

def mixed (rows : List I) (cols : List J) (M : I → J → Int) :=
  ∃ l, l⊆cols ∧ 0<l.length ∧ ∀ i∈rows, 0≤add l (M i)

def prior (rows : List I) (cols : List J) (M : I → J → Int) :=
  ∃ l, l⊆rows ∧ ∀ j∈cols, add l (fun i => M i j)<0

#print axioms pull
end Game
end Occupancy
