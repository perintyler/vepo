import RatioFree
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Mean
variable {w : X → Int} {r : Int}

namespace Ratio
variable {a c t s q : Int}

def blocks (d : Nat) : Nat → List Nat
  | 0 => []
  | m+1 => List.replicate d m ++ blocks d m

theorem size (d n : Nat) : (blocks d n).length=d*n := by
  induction n with
  | zero => simp [blocks]
  | succ n ih => rw [blocks,List.length_append,List.length_replicate,ih,Nat.mul_succ,Nat.add_comm]

theorem repeats {x : Nat} (m : x∈blocks k n) : x<n ∧ (blocks k n).count x=k := by
  induction n with
  | zero => cases m
  | succ n ih =>
    rw [blocks,List.count_append,List.count_replicate]
    by_cases e : n=x
    · subst x
      have v : n∉blocks k n := fun h => Nat.lt_irrefl _ (ih h).1
      simp [List.count_eq_zero_of_not_mem v]
    have h : x∈blocks k n := by simpa [blocks,List.mem_replicate,Ne.symm e] using m
    have t := ih h
    simp [e,t.2];omega

theorem extreme (k n b : Nat) : gain (blocks k n) b=(k*n:Nat)*lo (k*n) k b := by
  unfold gain
  rw [addExt (g:=fun _ => lo (k*n) k b) (by
    intro x m
    have := (repeats m).1
    have a : k≤k*n := Nat.le_mul_of_pos_right k (by omega)
    rw [weight,size,(repeats m).2,lo,Int.natCast_sub a]),constant,size]

theorem zeroDraw (h : 0<k*n) (b : Nat) :
    (∃ y, ∀ xs : List Nat, xs.length=k*n → Bounded xs k → quarter (gain xs b) y) ↔
      3*hi (k*n) b≤5*lo (k*n) k b := by
  have a : Bounded (blocks k n) k := fun _ m => Nat.le_of_eq (repeats m).2
  have c : Bounded (blocks 1 (k*n)) k := fun _ m => by
    rw [(repeats m).2]
    exact Nat.pos_of_mul_pos_right h
  have e := size k n
  have l : (blocks 1 (k*n)).length=k*n := by rw [size,Nat.one_mul]
  constructor
  · rintro ⟨y,w⟩
    apply (endpoints (b:=b) e h l (extreme k n b) (by rw [extreme,Nat.one_mul];rfl) a c).mp
    exact ⟨y,w _ e a,w _ l c⟩
  intro v
  exact ⟨(3*((k*n:Nat):Int)*hi (k*n) b,4),fun xs t w => by
    have z := free w (b:=b) (by rw [t];exact v)
    rwa [t] at z⟩

#print axioms zeroDraw
end Ratio
end Mean
end Marginal
end Occupancy
