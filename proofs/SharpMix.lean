import SharpDecay
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Stop
open scoped Classical
variable {P : List X → Option Y} {ok a c : Y → Prop} {l : List X}

variable {seeds : List Z} {π : Plan X Y Z} {d r : Int}

namespace Sharp
variable {tag : X → Option Y} {y z : Y}

def plan (tag : X → Option Y) : Plan X Y (Option Y)
  | some y => fun _ => some y
  | none => seek tag

def mix (y z : Y) := [some y,some z,none]

theorem guesses (xs : List X) (z y : Y) (tag : X → Option Y) (n : Nat) (ok : Y → Prop) :
    wins xs (mix y z) (plan tag) ok n=
      (xs.length:Int)^n*(delivered ok (some y)+delivered ok (some z))+
      hits xs n (seek tag) [] ok ∧
    work xs (mix y z) (plan tag) n=cost xs n (seek tag) [] ∧
    volume xs (mix y z) n=3*(xs.length:Int)^n := by
  have a := halt (P:=plan tag (some y)) (l:=[]) (y:=y) xs n ok rfl
  have b := halt (P:=plan tag (some z)) (l:=[]) (y:=z) xs n ok rfl
  simp only [wins,volume,work,mix,add,a.1,b.1,a.2,b.2,Int.add_zero,Int.zero_add,
    Int.mul_add,Int.add_assoc]
  exact ⟨rfl,rfl,rfl⟩

theorem realize {a b : Y} (h : ∀ x∈xs, tag x=none) (u : ∀ x∈ys, tag x=some y)
    (v : ok y) (e : 0<ys.length)
    (p : delivered ok (some a)+delivered ok (some b)=1) :
    eventual (xs++ys) (mix a b) (plan tag) ok ∧
    within (xs++ys) (mix a b) (plan tag) (xs++ys).length (3*ys.length) := by
  constructor
  · intro j _
    refine ⟨(j*((xs++ys).length:Int)).toNat,?_⟩
    intro n hn
    have q := guesses (xs++ys) b a tag n ok
    rw [q.2.2,q.1,p,seekHits h u v rfl]
    have := cutoff (Int.natCast_nonneg xs.length) (show (xs.length:Int)<(xs++ys).length by
      rw [List.length_append];omega) n hn
    grind
  intro n
  have q := guesses (xs++ys) b a tag n ok
  rw [q.2.2,q.2.1]
  have := seekCost (l:=[]) h u rfl n
  have := Int.mul_nonneg (Int.natCast_nonneg (xs++ys).length)
    (Int.pow_nonneg (Int.natCast_nonneg xs.length) (m:=n))
  grind

#print axioms realize
end Sharp

end Stop
end Marginal
end Occupancy
