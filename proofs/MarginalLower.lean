import MarginalThird
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

noncomputable def succeeds (obs : List X) (n : Nat) (seeds : List Z)
    (estimate : List X → Z → Int × Int) (target : Int) :=
  3*failures obs n seeds estimate (quarter target) ≤
      (seeds.length:Int)*(obs.length:Int)^n

theorem necessary {a c : Int} {seeds : List Z} {estimate : List X → Z → Int × Int}
    (h : 5*a<3*c) (e : ys.length=zs.length) (t : 0<xs.length+ys.length)
    (p : 0<seeds.length)
    (u : succeeds (xs++ys) n seeds estimate a)
    (v : succeeds (xs++zs) n seeds estimate c) :
    xs.length+ys.length≤3*n*ys.length := by
  have w := coupling xs ys zs n seeds estimate _ _ (separated h)
  unfold succeeds at u v
  rw [List.length_append] at u
  rw [List.length_append,← e] at v
  have l : 3*(xs.length:Int)^n ≤ 2*((xs.length+ys.length:Nat):Int)^n := by
    apply Int.le_of_mul_le_mul_left (a:=(seeds.length:Int)) _ (by omega)
    rw [Int.mul_left_comm,Int.mul_left_comm _ 2]
    omega
  have b := third (by omega) (by omega) (by omega) l
  simp only [Int.natCast_add,show (xs.length:Int)+ys.length-xs.length=ys.length by omega] at b
  have r : ((xs.length+ys.length:Nat):Int)≤((3*n*ys.length:Nat):Int) := by
    simpa using b
  omega

#print axioms necessary
end Marginal
end Occupancy
