import TransitionMenu
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Stop
open scoped Classical
variable {P : List X → Option Y} {ok a c : Y → Prop} {l : List X}

/-- Past reports are stored newest first. At each decision, none requests a draw. -/
def run (P : List X → Option Y) (l : List X) : List X → Option Y × Nat
  | [] => (P l,0)
  | x::xs =>
    match P l with
    | some y => (some y,0)
    | none =>
      let r := run P (x::l) xs
      (r.1,r.2+1)

noncomputable def delivered (ok : Y → Prop) : Option Y → Int
  | none => 0
  | some y => if ok y then 1 else 0

noncomputable def hits (xs : List X) (n : Nat) (P : List X → Option Y)
    (l : List X) (ok : Y → Prop) :=
  add (draws xs n) (fun r => delivered ok (run P l r).1)

def cost (xs : List X) (n : Nat) (P : List X → Option Y) (l : List X) :=
  add (draws xs n) (fun r => (run P l r).2)

theorem bounds (xs : List X) (n : Nat) (P : List X → Option Y)
    (l : List X) (ok : Y → Prop) :
    hits xs n P l ok≤(xs.length:Int)^n ∧ 0≤cost xs n P l := by
  constructor
  · rw [← population]
    apply weaker
    intro r _
    cases (run P l r).1 with
    | none => rw [delivered];decide
    | some y => rw [delivered];split <;> decide
  exact positive _ (fun _ => Int.natCast_nonneg _)

theorem halt (xs : List X) (n : Nat) (ok : Y → Prop) {y : Y} (h : P l=some y) :
    hits xs n P l ok=(xs.length:Int)^n*delivered ok (some y) ∧ cost xs n P l=0 := by
  have v (r : List X) : run P l r=(some y,0) := by cases r <;> simp [run,h]
  simp only [hits,cost,v,constant,Mean.count,Int.natCast_zero,Int.mul_zero,and_self]

#print axioms halt
end Stop
end Marginal
end Occupancy
