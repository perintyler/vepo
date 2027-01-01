import StopCost
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Stop
open scoped Classical
variable {P : List X → Option Y} {ok a c : Y → Prop} {l : List X}

variable {seeds : List Z} {π : Plan X Y Z} {d r : Int}

def fixed (k : Nat) (f : List X → Y) (l : List X) :=
  if l.length<k then none else some (f l.reverse)

theorem fixedWork (f : List X → Y) (p : l.length+n=k) (ys : List X) :
    (run (fixed k f) l ys).2≤n := by
  induction n generalizing l ys with
  | zero =>
    have v : fixed k f l=some (f l.reverse) := by simp [fixed];omega
    cases ys <;> simp [run,v]
  | succ n ih =>
    have v : fixed k f l=none := by simp [fixed,show l.length<k by omega]
    cases ys with
    | nil => simp [run]
    | cons y ys =>
      rw [run,v]
      exact Nat.succ_le_succ (ih (l:=y::l) (by rw [List.length_cons];omega) _)

theorem fixedCost (xs : List X) (k : Nat) (f : List X → Y) (m : Nat) :
    cost xs m (fixed k f) [] ≤ (k:Int)*(xs.length:Int)^m := by
  have t := weaker (xs:=draws xs m) (f:=fun ys => ((run (fixed k f) [] ys).2:Int))
    (g:=fun _ => (k:Int)) (fun ys _ => Int.ofNat_le.mpr (fixedWork f (by simp) ys))
  rw [constant,Mean.count,Int.mul_comm] at t
  exact t

theorem fixedHits (xs : List X) (f : List X → Y) (a : Y → Prop)
    (p : l.length+n=k) (m : Nat) :
    hits xs (n+m) (fixed k f) l a=
      (xs.length:Int)^m*add (draws xs n) (fun ys => delivered a (some (f (l.reverse++ys)))) := by
  induction n generalizing l with
  | zero =>
    have v : fixed k f l=some (f l.reverse) := by simp [fixed];omega
    rw [Nat.zero_add,(halt _ m a v).1]
    simp [draws,add]
  | succ n ih =>
    have v : fixed k f l=none := by simp [fixed,show l.length<k by omega]
    rw [Nat.succ_add,(ask _ _ a v).1,factor,← Mean.multiply]
    apply addExt
    intro x _
    have j := ih (l:=x::l) (by rw [List.length_cons];omega)
    simpa only [List.reverse_cons,List.append_assoc,List.singleton_append] using j

#print axioms fixedCost
#print axioms fixedHits
end Stop
end Marginal
end Occupancy
