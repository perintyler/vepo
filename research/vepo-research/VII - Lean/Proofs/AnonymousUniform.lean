import AnonymousSample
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

def simulate (mult : X → Nat) (D g : Nat) (base : Y) (u : X × Nat → Nat → Y)
    (x : X) (z : Nat) :=
  let rules := (tickets (List.range (mult x)) g).map (fun p => u (x,p.1) p.2)
  entry base (copies rules (D/mult x)) z

theorem uniform (h : mult x ∣ D) (base : Y) (u : X × Nat → Nat → Y)
    (f : Y → Int) (g : Nat) :
    (mult x:Int)*add (List.range (D*g)) (fun z => f (simulate mult D g base u x z))=
      D*add (List.range (mult x)) (fun j => add (List.range g) (fun k => f (u (x,j) k))) := by
  let l := (tickets (List.range (mult x)) g).map (fun p => u (x,p.1) p.2)
  have a : l.length=mult x*g := by
    unfold l
    rw [List.length_map]
    have s (xs : List Nat) : (tickets xs g).length=xs.length*g := by
      induction xs with
      | nil => simp [tickets]
      | cons i xs ih => simp [tickets] at ih ⊢;rw [ih,Nat.succ_mul];omega
    rw [s,List.length_range]
  obtain ⟨b,c⟩ := multSum l (D/mult x) f
  rw [a,← Nat.mul_assoc,Nat.div_mul_cancel h] at b
  unfold simulate
  rw [sample base _ _ b,c,← Int.mul_assoc,← Int.natCast_mul,Nat.mul_div_cancel' h]
  unfold l
  rw [Transition.mapAdd,total]

#print axioms uniform
end Anonymous
end Seed
end Hall
end Occupancy
