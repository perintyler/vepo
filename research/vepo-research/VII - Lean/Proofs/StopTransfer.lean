import StopFixed
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Stop
open scoped Classical
variable {P : List X → Option Y} {ok a c : Y → Prop} {l : List X}

variable {seeds : List Z} {π : Plan X Y Z} {d r : Int}

theorem transfer {f : List X → Unit → Int × Int} {target : Int}
    (h : succeeds xs k [()] f target) :
    eventual xs [()] (fun _ => fixed k (fun l => f l ())) (quarter target) ∧
    within xs [()] (fun _ => fixed k (fun l => f l ())) k 1 := by
  have w (y : Int × Int) : delivered (quarter target) (some y)=1-error (quarter target) y := by
    unfold error
    rw [delivered]
    split <;> decide
  constructor
  · intro j p
    refine ⟨k,?_⟩
    intro n hn
    obtain ⟨m,rfl⟩ := Nat.exists_eq_add_of_le hn
    have a := fixedHits (k:=k) (l:=[]) (n:=k) xs (fun l => f l ()) (quarter target) (by simp) m
    simp only [List.reverse_nil,List.nil_append,w,addSub,population] at a
    simp [succeeds,failures,add] at h
    simp [volume,wins,add,a,Int.pow_add]
    have q := Int.pow_nonneg (Int.natCast_nonneg xs.length) (m:=m)
    have r := Int.pow_nonneg (Int.natCast_nonneg xs.length) (m:=k)
    have := Int.mul_le_mul_of_nonneg_left h (Int.mul_nonneg (Int.le_of_lt p) q)
    have := Int.mul_nonneg q r
    grind
  intro n
  simpa [volume,work,add] using fixedCost xs k (fun l => f l ()) n

#print axioms transfer

end Stop
end Marginal
end Occupancy
