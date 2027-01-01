import CutLookupLaw
namespace CutModel
namespace Records
open Pins.Lines

abbrev Word := List (Option Nat)
def text := source 0 2 1 3 (4 : Nat)

def subs : Word → List Word
  | [] => [[]]
  | x::xs => subs xs ++ (subs xs).map (x::·)

theorem lists (z xs : Word) : z∈subs xs ↔ z.Sublist xs := by
  induction xs generalizing z with
  | nil => simp [subs]
  | cons x xs ih =>
    rw [subs,List.mem_append,List.mem_map,List.sublist_cons_iff]
    simp only [ih]
    grind

def check (xs ys : Word) (d : Nat) :=
  let options := (subs ys).filter (fun z => decide (z∈subs xs))
  options.any (fun z => d+2*z.length==xs.length+ys.length) &&
  options.all (fun z => decide (d+2*z.length≤xs.length+ys.length))

def Least (xs ys : Word) (d : Nat) :=
  Cost xs ys d ∧ ∀ e, Cost xs ys e → d≤e

theorem checked {xs ys : Word} {d : Nat} (h : check xs ys d=true) : Least xs ys d := by
  simp only [check,Bool.and_eq_true,List.any_eq_true,List.all_eq_true,
    List.mem_filter,decide_eq_true_eq,lists,beq_iff_eq] at h
  obtain ⟨⟨z,⟨a,b⟩,p⟩,t⟩ := h
  refine ⟨⟨z,b,a,p⟩,?_⟩
  rintro e ⟨w,m,n,u⟩
  have := t w ⟨n,m⟩
  omega

inductive Target where
  | marker
  | reverse
  | left
deriving DecidableEq

def goal : Target → Word
  | .marker => [none]
  | .reverse => [some 1,some 2]
  | .left => [some 2,none,none]

def rate : Target → Bool → Bool → Nat
  | .marker,x,y => if x && y then 6 else 4
  | .reverse,x,y => if y then 7 else if x then 5 else 3
  | .left,x,y => if x then (if y then 4 else 2) else if y then 4 else 6

theorem tariffs (t : Target) (x y : Bool) : Least (text x y) (goal t) (rate t x y) := by
  apply checked
  cases t <;> cases x <;> cases y <;> decide

#print axioms tariffs
end Records
end CutModel
