import AnonymousErase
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

def copies (ys : List Y) (k : Nat) := (List.replicate k ys).flatten

theorem multSum (ys : List Y) (k : Nat) (f : Y → Int) :
    (copies ys k).length=k*ys.length ∧ add (copies ys k) f=k*add ys f := by
  induction k with
  | zero => simp [copies,add]
  | succ k ih =>
    have e : copies ys (k+1)=ys++copies ys k := by simp [copies,List.replicate_succ]
    rw [e,List.length_append,ih.1,appendSum,ih.2,Nat.succ_mul,Int.natCast_succ]
    exact ⟨by omega,by grind⟩

def entry (base : Y) (ys : List Y) (j : Nat) := ys[j]?.getD base

theorem sample (base : Y) (ys : List Y) (n : Nat) (h : ys.length=n) (f : Y → Int) :
    add (List.range n) (fun j => f (entry base ys j))=add ys f := by
  rw [← Transition.mapAdd]
  have e : (List.range n).map (entry base ys)=ys := by
    apply List.ext_getElem (by simp [h])
    intro i m p
    simp [entry,List.getElem?_eq_getElem p]
  rw [e]

#print axioms sample
end Anonymous
end Seed
end Hall
end Occupancy
