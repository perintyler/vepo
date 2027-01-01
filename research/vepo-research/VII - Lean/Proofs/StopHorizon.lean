import StopBound
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Stop
open scoped Classical
variable {P : List X → Option Y} {ok a c : Y → Prop} {l : List X}

abbrev Plan (X Y Z : Type) := Z → List X → Option Y

def volume (xs : List X) (seeds : List Z) (n : Nat) :=
  (seeds.length:Int)*(xs.length:Int)^n

noncomputable def wins (xs : List X) (seeds : List Z) (π : Plan X Y Z)
    (ok : Y → Prop) (n : Nat) :=
  add seeds (fun z => hits xs n (π z) [] ok)

def work (xs : List X) (seeds : List Z) (π : Plan X Y Z) (n : Nat) :=
  add seeds (fun z => cost xs n (π z) [])

theorem horizon (xs ys zs : List X) (e : ys.length=zs.length)
    (h : ∀ y, a y → c y → False) (seeds : List Z) (π : Plan X Y Z) (n : Nat) :
    ((xs++ys).length:Int)*
      (wins (xs++ys) seeds π a n+wins (xs++zs) seeds π c n-volume (xs++ys) seeds n)
      ≤ ys.length*work (xs++ys) seeds π n := by
  have b := sumMono (f:=fun z => hits (xs++ys) n (π z) [] a+hits (xs++zs) n (π z) [] c-
    ((xs++ys).length:Int)^n) (g:=fun z => cost (xs++ys) n (π z) [])
    seeds (fun z => finite xs ys zs e h (π z) [] n)
  rw [addSub,addBoth,constant] at b
  exact b

theorem twoSides (xs ys zs : List X) (e : ys.length=zs.length)
    (h : ∀ y, a y → c y → False) (seeds : List Z) (π : Plan X Y Z) (n : Nat) :
    ((xs++ys).length:Int)*
      (wins (xs++ys) seeds π a n+wins (xs++zs) seeds π c n-volume (xs++ys) seeds n) ≤
      ys.length*min (work (xs++ys) seeds π n) (work (xs++zs) seeds π n) := by
  have l := horizon xs ys zs e h seeds π n
  have r := horizon xs zs ys e.symm (a:=c) (c:=a) (fun y p q => h y q p) seeds π n
  rw [Int.add_comm (wins ..) (wins ..)] at r
  have v : volume (xs++zs) seeds n=volume (xs++ys) seeds n := by simp [volume,e]
  rw [v,show (xs++zs).length=(xs++ys).length by simp [e],← e] at r
  rcases Int.le_total (work (xs++ys) seeds π n) (work (xs++zs) seeds π n) with z|z
  · rw [Int.min_eq_left z];exact l
  rw [Int.min_eq_right z];exact r

#print axioms horizon
#print axioms twoSides
end Stop
end Marginal
end Occupancy
