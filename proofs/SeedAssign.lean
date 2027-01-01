import SeedBudget
namespace Occupancy
namespace Hall
open Batch Marginal
open scoped Classical
variable {I X : Type} {is : List I} {xs : List X} {i : I} {x : X}
variable {need : I → Int} {R : I → X → Prop} {s t : I → Prop}

namespace Seed
variable {Z Y : Type} {obs : I → List X} {accept : I → Y → Prop} {a g n : Nat}
variable {seeds : List Z} {est : X → Z → Y}

theorem necessary (d : is.Nodup) (p : ∀ i∈is, (obs i).Nodup)
    (h : apart is accept) (b : possible is obs accept a g) : enough is obs a g := by
  obtain ⟨_,zs,u,j,r⟩ := b
  intro s
  have v : (zs.length:Int)*mass is s (amount obs a)≤g*mass is s (wins obs accept zs u) := by
    rw [mass,mass,← Mean.multiply,← Mean.multiply]
    apply weaker
    intro i m
    by_cases w : s i
    · simpa only [w,ite_true] using r i m
    simp [w]
  have y := Int.mul_le_mul_of_nonneg_left (budget d p h s zs u) (Int.natCast_nonneg g)
  apply Int.le_of_mul_le_mul_left (a:=(zs.length:Int)) _ (by omega)
  rw [Int.mul_left_comm]
  exact Int.le_trans v y

def read (pick : X × Nat → Option I) (ans : I → Y) (base : Y) (x : X) (z : Nat) :=
  ((pick (x,z)).map ans).getD base

theorem assigned (m : i∈is) (p : (obs i).Nodup) {ans : I → Y} (v : accept i (ans i))
    (base : Y) (pick : X × Nat → Option I) (g : Nat) :
    add (tickets (keys is obs) g) (fun t => bit (copies obs i t ∧ pick t=some i)) ≤
      wins obs accept (List.range g) (read pick ans base) i := by
  rw [total,wins,restrict p m]
  apply weaker
  intro x _
  by_cases b : x∈obs i
  · rw [ite_eq_left b]
    apply weaker
    intro z _
    by_cases r : pick (x,z)=some i
    · simp [copies,known,b,r,read,v]
    simp [bit,r]
    split <;> decide
  simp [copies,known,b,bit,constant]

#print axioms assigned
#print axioms necessary
end Seed
end Hall
end Occupancy
