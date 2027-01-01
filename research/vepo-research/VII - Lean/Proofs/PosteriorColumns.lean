import PosteriorAtoms
namespace Occupancy
namespace Posterior
open Hall Hall.Seed Hall.Seed.Anonymous Batch Marginal Marginal.Stop Marginal.Stop.Many
open scoped Classical
variable {I X Y Z K : Type} {is js : List I} {obs : I → List X} {key : X → K}
variable {accept : I → Y → Prop} {choices : List Y} {n : Nat} {f g : Int}

variable [DecidableEq X] {i j : I} {x y : X}

theorem columns (p : factors is obs key) : proportional is obs key := by
  obtain ⟨d,atoms,w,q,h⟩ := p
  have e (i) (m : i∈is) (x : X) :
      d*((obs i).count x:Int)=atoms.count x*w i (key x) := by
    rw [← sumAt,h i m]
    exact atPoint atoms x (fun z => w i (key z))
  intro i m j r x y t
  apply Int.ofNat_inj.mp
  rw [Int.natCast_mul,Int.natCast_mul]
  apply Int.eq_of_mul_eq_mul_left (Int.ne_of_gt (Int.mul_pos q q))
  calc
    _ = (d*((obs i).count x:Int))*(d*((obs j).count y:Int)) := by ac_rfl
    _ = (d*((obs i).count y:Int))*(d*((obs j).count x:Int)) := by
      rw [e i m,e j r,e i m,e j r,t]
      ac_rfl
    _ = _ := by ac_rfl

theorem flatCount (is : List I) (obs : I → List X) (x : X) :
    ((is.flatMap obs).count x:Int)=add is (fun i => (obs i).count x) := by
  induction is with
  | nil => simp [add]
  | cons i is ih => simp [add,ih]

theorem cross (p : proportional is obs key) (m : i∈is) (t : key x=key y) :
    (obs i).count x*(is.flatMap obs).count y=(obs i).count y*(is.flatMap obs).count x := by
  apply Int.ofNat_inj.mp
  rw [Int.natCast_mul,Int.natCast_mul,flatCount,flatCount,← Mean.multiply,← Mean.multiply]
  apply addExt
  intro j r
  rw [← Int.natCast_mul,← Int.natCast_mul,p _ m _ r _ _ t]

#print axioms columns
end Posterior
end Occupancy
