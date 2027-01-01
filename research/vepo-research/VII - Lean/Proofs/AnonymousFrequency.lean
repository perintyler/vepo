import AnonymousLaw
namespace Occupancy
namespace Hall
open Batch Marginal
open scoped Classical
variable {I X : Type} {is : List I} {xs : List X} {i : I} {x : X}
variable {need : I → Int} {R : I → X → Prop} {s t : I → Prop}

namespace Seed
variable {Z Y : Type} {obs : I → List X} {accept : I → Y → Prop} {a g n : Nat}
variable {seeds : List Z} {est : X → Z → Y}

namespace Anonymous
variable {D : Nat} {mult : X → Nat}

def weight (mult : X → Nat) (xs : List X) := (xs.map mult).prod

theorem divides (h : ∀ x∈xs, mult x ∣ D) :
    weight mult xs ∣ D^xs.length := by
  induction xs with
  | nil => simp [weight]
  | cons x xs ih =>
    rw [List.length_cons,Nat.pow_succ,Nat.mul_comm]
    exact Nat.mul_dvd_mul (h _ List.mem_cons_self) (ih (fun _ m => h _ (List.mem_cons_of_mem _ m)))

variable [DecidableEq X]

local instance (priority := high) : BEq (List X) := instBEqOfDecidableEq
local instance (priority := high) : LawfulBEq (List X) := by
  change @LawfulBEq (List X) instBEqOfDecidableEq
  infer_instance

theorem frequency (x : X) (ys : List X) (xs : List X) (ls : List (List X)) :
    (xs.flatMap (fun z => ls.map (z::·))).count (x::ys)=xs.count x*ls.count ys := by
  induction xs with
  | nil => simp
  | cons z xs ih =>
    rw [List.flatMap_cons,List.count_append,ih,List.count_cons (a:=x)]
    by_cases e : z=x
    · subst z
      have a : (ls.map (x::·)).count (x::ys)=ls.count ys := by
        rw [List.count_eq_countP,List.countP_map,List.count_eq_countP (a:=ys)]
        apply List.countP_congr
        intro l _
        simp
      rw [a]
      simp [Nat.add_mul,Nat.add_comm]
    have m : x::ys∉ls.map (z::·) := by simp [e]
    simp [List.count_eq_zero_of_not_mem m,e]

theorem consistentDraws (h : consistent mult xs) (n : Nat) :
    consistent (weight mult) (draws xs n) := by
  intro l m
  induction n generalizing l with
  | zero =>
    have e : l=[] := by simpa [draws] using m
    simp [e,draws,weight]
  | succ n ih =>
    obtain ⟨x,p,k⟩ := List.mem_flatMap.mp m
    obtain ⟨l,r,rfl⟩ := List.mem_map.mp k
    exact (show mult x * weight mult l = xs.count x * (draws xs n).count l by rw [h _ p,ih _ r]).trans
      (frequency x l xs (draws xs n)).symm

#print axioms consistentDraws
end Anonymous
end Seed
end Hall
end Occupancy
