import BatchSupport
namespace Refinement
open Occupancy.Batch
variable {X K G : Type} {f : X → K} {g : X → G} {xs : List X} {bs : List (List X)}

variable [DecidableEq X]
def neither (x y : X) (s : List X) : Int := if x∈s ∨ y∈s then 0 else 1
def both (x y : X) (s : List X) : Int := if x∈s ∧ y∈s then 1 else 0

theorem eliminate {x y : X} (n : x≠y) (xs : List X) (r : Int) :
    add xs (fun z => if x=z ∨ y=z then 0 else r)=
      ((xs.length:Int)-xs.count x-xs.count y)*r := by
  induction xs with
  | nil => simp [add]
  | cons z zs ih =>
    rw [add,List.count_cons,List.count_cons,List.length_cons,ih]
    simp only [beq_iff_eq,Int.natCast_add,Int.natCast_one]
    by_cases u : z=x
    · subst z; simp [Ne.symm n]; grind
    by_cases v : z=y
    · subst z; simp [n]; grind
    · simp [u,v,Ne.symm u,Ne.symm v]; grind

theorem missing {x y : X} (n : x≠y) (xs : List X) (b : Nat) :
    add (draws xs b) (neither x y)=((xs.length:Int)-xs.count x-xs.count y)^b := by
  induction b with
  | zero => simp [draws,add,neither]
  | succ b ih =>
    rw [factor,Int.pow_succ,Int.mul_comm,← eliminate n]
    apply addExt
    intro z _
    by_cases h : x=z ∨ y=z
    · rcases h with rfl|rfl <;> simp [neither,constant]
    · simp only [neither,List.mem_cons,show x≠z by grind,show y≠z by grind,
        false_or,↓reduceIte] at ih ⊢
      exact ih

def lowerBound (n b : Nat) : Int := (n:Int)^b-2*((n:Int)-1)^b+((n:Int)-2)^b

theorem uno {xs : List X} (u : xs.Nodup) {x : X} (m : x∈xs) : xs.count x=1 := by
  induction xs with
  | nil => contradiction
  | cons y ys ih =>
    rw [List.nodup_cons] at u
    by_cases e : y=x
    · subst y; simp [List.count_eq_zero.mpr u.1]
    · simp [e,ih u.2 (by simpa [Ne.symm e] using m)]

theorem pairs {x y : X} (u : xs.Nodup) (p : x∈xs) (q : y∈xs) (n : x≠y) (b : Nat) :
    add (draws xs b) (both x y)=lowerBound xs.length b := by
  have e : both x y=fun s => 1-miss x s-miss y s+neither x y s := by
    funext s
    by_cases i : x∈s <;> by_cases j : y∈s <;> simp [both,miss,neither,i,j]
  rw [e,addBoth,addSub,addSub,absent,absent,population,missing n,uno u p,uno u q]
  unfold lowerBound
  rw [Int.natCast_one,show (xs.length:Int)-1-1=(xs.length:Int)-2 by omega]
  omega

#print axioms pairs
end Refinement
