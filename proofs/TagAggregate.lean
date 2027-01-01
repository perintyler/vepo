import TagPacked
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

namespace Tags

variable {p q r f s t : Nat} {l m : Word}

theorem powerTwo (n : Nat) : (2:Int)^(2*n)=2^n * 2^n := by
  rw [Nat.two_mul,Int.pow_add]

theorem powerThree (n r : Nat) : (2:Int)^(3*n+r)=2^n * 2^n * 2^n * 2^r := by
  rw [Int.pow_add,show 3*n=n+n+n by omega,Int.pow_add,Int.pow_add]

theorem oneGroup (n : Nat) (a b c : Prop) :
    group (2^n) (total n (2*n+1) a b c) (extract a b c) := by
  refine ⟨unit a b c,-mid a b c,-low a b c,2*high a b c,?_,by unfold extract;omega,?_⟩
  · unfold total
    rw [show n+(2*n+1)=3*n+1 by omega,powerThree,Nat.add_sub_cancel,powerTwo]
    grind
  unfold unit mid low num
  split <;> split <;> split <;> split <;> split <;> omega

theorem oneWord (n r d : Nat) (R : X → Nat → Nat → Prop) (x : X) :
    packed (2^n) (measure R d n (2*n+1) (3*n+r) x) (value R d x) 1 := by
  unfold measure value tally test
  rw [powerThree]
  exact combine _ (oneGroup ..) (oneGroup ..) (oneGroup ..)

theorem aggregate (t : 4≤a+1) (n r : Nat) (ms : Word) :
    packed (2^n) (count ms (a+1) n (2*n+1) (3*n+r)) (signed ms a a (a+1))
      (outputs ms (a+1) (a+1) (a+1)).length := by
  rw [countLaw t (by omega),←projection ms (by omega : 3≤a+1)]
  exact packedSum _ _ _ (fun _ => oneWord ..)

#print axioms aggregate
end Tags
end EndTrim
