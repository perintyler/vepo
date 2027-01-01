import RestoreCounter
namespace Occupancy
namespace Posterior
open Hall Hall.Seed Hall.Seed.Anonymous Batch Marginal Marginal.Stop Marginal.Stop.Many
open scoped Classical
variable {I X Y Z K : Type} {is js : List I} {obs : I → List X} {key : X → K}
variable {accept : I → Y → Prop} {choices : List Y} {n : Nat} {f g : Int}

namespace Restore
variable [DecidableEq X] [DecidableEq K] {i j : I} {x y : X} {k : K} {D : Nat}
variable {xs ys : List X} {row : K → List X}

def freq (xs : List X) (x : X) := xs.count x

theorem tensor (xs : List X) (h : ys.length=n) :
    freq (draws xs n) ys=Anonymous.weight (freq xs) ys := by
  subst n
  induction ys with
  | nil => simp [freq,draws,Anonymous.weight]
  | cons z zs ih =>
    exact (frequency z zs xs (draws xs zs.length)).trans
      (congrArg (fun t => xs.count z*t) ih)

theorem diagonalCount (xs : List X) (x : X) (n : Nat) :
    freq (draws xs n) (List.replicate n x)=(freq xs x)^n := by
  rw [tensor xs List.length_replicate]
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [List.replicate_succ,Nat.pow_succ,← ih,Nat.mul_comm]
    rfl

omit [DecidableEq X] in
theorem blockFreq (xs : List X) (key : X → K) (k : K) :
    (block key xs k).length=freq (xs.map key) k := by
  apply Int.ofNat_inj.mp
  rw [freq,blockSum,← sumAt,Transition.mapAdd]

omit [DecidableEq X] in
theorem blockTensor (xs : List X) (key : X → K) (h : ys.length=n) :
    (block (List.map key) (draws xs n) (ys.map key)).length=
      Anonymous.weight (fun x => (block key xs (key x)).length) ys := by
  apply Int.ofNat_inj.mp
  rw [blockSum,← Transition.mapDraw xs n key (fun z => bit (z=ys.map key)),sumAt]
  change (freq (draws (xs.map key) n) (ys.map key):Int)=_
  rw [tensor _ (by simp [h])]
  simp only [Anonymous.weight,List.map_map,Function.comp_def,blockFreq]

#print axioms blockTensor
end Restore
end Posterior
end Occupancy
