import ManyLaw
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Stop
open scoped Classical
variable {P : List X → Option Y} {ok a c : Y → Prop} {l : List X}

variable {seeds : List Z} {π : Plan X Y Z} {d r : Int}

namespace Many
open Sharp
variable {I : Type} {is : List I} {tail : I → List X} {accept : I → Y → Prop}
variable {f g c : Int} {estimate : List X → Z → Y}

def apart (is : List I) (accept : I → Y → Prop) :=
  is.Nodup ∧ ∀ i∈is, ∀ j∈is, ∀ y, accept i y → accept j y → i=j

theorem spacedApart (h : apart is accept) : spaced is accept ((is.length:Int)-1) := by
  intro y
  induction is with
  | nil => simp [add]
  | cons i is ih =>
    obtain ⟨d,q⟩ := List.nodup_cons.mp h.1
    rw [List.length_cons,Int.natCast_succ,add]
    by_cases p : accept i y
    · have a : add is (fun j => error (accept j) y)=add is (fun _ => 1) := by
        apply addExt
        intro j m
        have k : ¬accept j y := fun u =>
          d ((h.2 i List.mem_cons_self j (List.mem_cons_of_mem _ m) y p u).symm ▸ m)
        simp [error,k]
      rw [a,constant];simp [error,p]
    have u := ih ⟨q,fun j m k n => h.2 j (List.mem_cons_of_mem _ m) k (List.mem_cons_of_mem _ n)⟩
    rw [show error (accept i) y=1 by simp [error,p]]
    omega

theorem guessEach (is : List I) (answer : I → Y)
    (ok : ∀ i∈is, accept i (answer i)) (p : 0<is.length) :
    evenGuess is accept ((is.length:Int)-1) (is.map answer) := by
  refine ⟨by simpa,?_⟩
  intro i m
  have b (xs : List I) : add xs (fun z => error (accept i) (answer z))≤xs.length := by
    have := weaker (xs:=xs) (f:=fun z => error (accept i) (answer z)) (g:=fun _ => 1)
      (fun _ _ => by unfold error;split <;> decide)
    simpa only [constant,Int.mul_one] using this
  rw [Transition.mapAdd,List.length_map]
  apply Int.mul_le_mul_of_nonneg_left _ (Int.natCast_nonneg _)
  have v := ok i m
  obtain ⟨l,r,t⟩ := List.append_of_mem m
  rw [t,appendSum,add,List.length_append,List.length_cons,Int.natCast_add,Int.natCast_succ,
    show error (accept i) (answer i)=0 by simp [error,v]]
  have := b l
  have := b r
  omega

#print axioms guessEach
#print axioms spacedApart
end Many

end Stop
end Marginal
end Occupancy
