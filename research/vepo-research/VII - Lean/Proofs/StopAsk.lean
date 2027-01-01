import StopRun
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Stop
open scoped Classical
variable {P : List X → Option Y} {ok a c : Y → Prop} {l : List X}

theorem ask (xs : List X) (n : Nat) (ok : Y → Prop) (h : P l=none) :
    hits xs (n+1) P l ok=add xs (fun x => hits xs n P (x::l) ok) ∧
    cost xs (n+1) P l=(xs.length:Int)^(n+1)+add xs (fun x => cost xs n P (x::l)) := by
  unfold hits cost
  rw [factor,factor]
  simp only [run,h,Int.natCast_succ,addBoth,constant,Mean.count,Int.pow_succ]
  constructor
  · trivial
  grind

theorem sumMono {f g : X → Int} {t r : Int} (xs : List X)
    (h : ∀ x, t*f x≤r*g x) : t*add xs f≤r*add xs g := by
  rw [← Mean.multiply,← Mean.multiply]
  exact weaker (fun x _ => h x)

theorem stopped (xs ys : List X) (e : xs.length=ys.length)
    (h : ∀ y, a y → c y → False) {y : Y} (w : P l=some y) (n : Nat) :
    hits xs n P l a+hits ys n P l c≤(xs.length:Int)^n := by
  rw [(halt xs n a w).1,(halt ys n c w).1,← e,← Int.mul_add]
  have t : delivered a (some y)+delivered c (some y)≤1 := by
    rw [delivered,delivered]
    split <;> split <;> first | decide | exact False.elim (h _ (by assumption) (by assumption))
  simpa only [Int.mul_one] using Int.mul_le_mul_of_nonneg_left t
    (Int.pow_nonneg (Int.natCast_nonneg xs.length) (m:=n))

#print axioms ask
#print axioms stopped
end Stop
end Marginal
end Occupancy
