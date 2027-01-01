import CutTransform
namespace Multilinear
namespace Cut
open Staircase Shared.Profiles.Linear
variable {p q n k d : Nat} {x y s t : Word} {f g : Signal} {fs : List Signal}

def linear (op : Signal → Signal) :=
  (op (fun _ => 0)=(fun _ => 0)) ∧
  (∀ f g, op (fun x => f x+g x)=(fun x => op f x+op g x)) ∧
  (∀ a f, op (fun x => a*f x)=(fun x => a*op f x))

theorem coeffLinear : linear coeff := by
  refine ⟨?_,?_,?_⟩
  · funext s
    induction s with
    | nil => rfl
    | cons b s ih =>
      cases b
      · exact ih
      rw [coeff,show delta (fun _ => 0)=(fun _ => 0) by funext x;rw [delta,Rat.sub_self]]
      exact ih
  · intro f g
    funext s
    induction s generalizing f g with
    | nil => rfl
    | cons b s ih =>
      cases b
      · exact ih (branch f false) (branch g false)
      have e : delta (fun x => f x+g x)=(fun x => delta f x+delta g x) := by
        funext z
        simp only [delta]
        grind
      rw [coeff,e,ih,coeff,coeff]
  intro a f
  funext s
  induction s generalizing f with
  | nil => rfl
  | cons b s ih =>
    cases b
    · exact ih (branch f false)
    have e : delta (fun x => a*f x)=(fun x => a*delta f x) := by
      funext z
      simp only [delta]
      grind
    rw [coeff,e,ih,coeff]

theorem invert {f g : Signal} (a : coeff f=coeff g) : f=g := by
  funext x
  rw [← reconstruct f x,a,reconstruct]

theorem identity (f : Signal) : coeff (evaluate f)=f := funext (unique f)

theorem evalLinear : linear evaluate := by
  refine ⟨invert (by rw [identity,coeffLinear.1]),?_,?_⟩
  · intro f g
    exact invert (by rw [identity,coeffLinear.2.1,identity,identity])
  intro a f
  exact invert (by rw [identity,coeffLinear.2.2,identity])

theorem evalSplit (f : Signal) (x y : Word) :
    evaluate f (x++y)=evaluate (fun t => evaluate (fun s => f (s++t)) x) y := by
  induction x generalizing f with
  | nil => rfl
  | cons b x ih =>
    cases b
    · exact ih (branch f false)
    rw [List.cons_append,evaluate,ih,ih]
    exact congrFun (evalLinear.2.1 (fun t => evaluate (fun s => branch f false (s++t)) x)
      (fun t => evaluate (fun s => branch f true (s++t)) x)).symm y

theorem spanMap {op : Signal → Signal} (h : linear op) (p : Span fs f) :
    Span (fs.map op) (op f) := by
  induction p with
  | zero => rw [h.1];exact .zero
  | feature a => exact .feature (List.mem_map_of_mem a)
  | add _ _ l r => rw [h.2.1];exact .add l r
  | scale s _ a => rw [h.2.2];exact .scale s a

#print axioms evalSplit
#print axioms spanMap
end Cut
end Multilinear
