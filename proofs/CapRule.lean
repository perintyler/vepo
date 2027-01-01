import PairFixed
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

namespace Cap
variable {f g : Int}

def untilCap (tag : X → Option Y) (n : Nat) (y : Y) (l : List X) :=
  match seek tag l with
  | some q => some q
  | none => if l.length<n then none else some y

theorem exhausted (tag : X → Option Y) (z : Y) (e : l.length+xs.length=n)
    (p : seek tag l=none) :
    (run (untilCap tag n z) l xs).1=some (fallback tag xs z) ∧
    (run (untilCap tag n z) l xs).2=(run (seek tag) l xs).2 := by
  induction xs generalizing l with
  | nil =>
    have : l.length=n := by simpa using e
    simp [run,untilCap,p,this,fallback]
  | cons x xs ih =>
    rw [List.length_cons] at e
    have w : untilCap tag n z l=none := by simp [untilCap,p,show l.length<n by omega]
    simp only [run,w,p]
    cases h : tag x with
    | none =>
      have u := ih (l:=x::l) (by rw [List.length_cons];omega) h
      simpa only [fallback,List.findSome?_cons,h,Nat.add_right_cancel_iff] using u
    | some a =>
      have j : seek tag (x::l)=some a := h
      have k : untilCap tag n z (x::l)=some a := by simp [untilCap,j]
      cases xs <;> simp [run,k,j,fallback,h]

#print axioms exhausted
end Cap
end Sharp

end Stop
end Marginal
end Occupancy
