import StopAsk
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Stop
open scoped Classical
variable {P : List X → Option Y} {ok a c : Y → Prop} {l : List X}

theorem combine (xs ys zs : List X) (f g w : X → Int) {s : Int}
    (e : ys.length=zs.length) (u : ∀ x, f x≤s) (v : ∀ x, g x≤s)
    (z : ∀ x, 0≤w x) (h : ∀ x, ((xs++ys).length:Int)*(f x+g x-s)≤ys.length*w x) :
    let t := ((xs++ys).length:Int)
    t*(add (xs++ys) f+add (xs++zs) g-s*t)≤
      ys.length*(s*t+add (xs++ys) w) := by
  intro t
  have b := sumMono (f:=fun x => f x+g x-s) (g:=w) xs h
  rw [addSub,addBoth,constant] at b
  have r := weaker (xs:=ys) (fun x _ => u x)
  have q := weaker (xs:=zs) (fun x _ => v x)
  rw [constant] at r
  rw [constant,← e] at q
  have p := Int.mul_le_mul_of_nonneg_left r (Int.natCast_nonneg (xs++ys).length)
  have k := Int.mul_le_mul_of_nonneg_left q (Int.natCast_nonneg (xs++ys).length)
  have j := Int.mul_nonneg (Int.natCast_nonneg ys.length) (positive ys z)
  rw [appendSum,appendSum,appendSum]
  unfold t
  simp only [List.length_append,Int.natCast_add] at *
  grind

theorem finite (xs ys zs : List X) (e : ys.length=zs.length)
    (h : ∀ y, a y → c y → False) (P : List X → Option Y) (l : List X) (n : Nat) :
    let t := ((xs++ys).length:Int)
    t*(hits (xs++ys) n P l a+hits (xs++zs) n P l c-t^n)≤
      ys.length*cost (xs++ys) n P l := by
  have eq : (xs++ys).length=(xs++zs).length := by simp [e]
  induction n generalizing l with
  | zero =>
    intro t
    unfold t
    cases w : P l with
    | none =>
      simp [hits,cost,draws,add,run,w,delivered]
      omega
    | some y =>
      have b := stopped _ _ eq h w 0
      rw [(halt _ _ a w).2,Int.mul_zero]
      exact Int.mul_nonpos_of_nonneg_of_nonpos (by omega) (by omega)
  | succ n ih =>
    intro t
    unfold t
    cases w : P l with
    | some y =>
      have b := stopped _ _ eq h w (n+1)
      rw [(halt _ _ a w).2,Int.mul_zero]
      exact Int.mul_nonpos_of_nonneg_of_nonpos (by omega) (by omega)
    | none =>
      rw [(ask _ _ a w).1,(ask _ _ c w).1,(ask _ _ a w).2,Int.pow_succ]
      exact combine xs ys zs _ _ _ e (fun x => (bounds _ n P (x::l) a).1)
        (fun x => by rw [eq];exact (bounds _ n P (x::l) c).1)
        (fun x => (bounds _ n P (x::l) a).2) (fun x => ih (x::l))

#print axioms finite
end Stop
end Marginal
end Occupancy
