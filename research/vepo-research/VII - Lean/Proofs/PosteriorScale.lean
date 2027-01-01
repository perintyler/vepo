import PosteriorColumns
namespace Occupancy
namespace Posterior
open Hall Hall.Seed Hall.Seed.Anonymous Batch Marginal Marginal.Stop Marginal.Stop.Many
open scoped Classical
variable {I X Y Z K : Type} {is js : List I} {obs : I → List X} {key : X → K}
variable {accept : I → Y → Prop} {choices : List Y} {n : Nat} {f g : Int}

variable [DecidableEq X] {i j : I} {x y : X}

def denominator (atoms : List X) := Anonymous.common (atoms.map (fun x => atoms.count x))

theorem divisor {atoms : List X} (m : x∈atoms) : atoms.count x ∣ denominator atoms :=
  Anonymous.multiple (List.mem_map.mpr ⟨x,m,rfl⟩)

theorem denomPos (atoms : List X) : 0<denominator atoms := by
  apply Anonymous.positive
  intro k h
  obtain ⟨x,m,rfl⟩ := List.mem_map.mp h
  exact List.count_pos_iff.mpr m

theorem rescale {a b u v D : Nat} (e : a*v=b*u) (h : v∣D) :
    D*a=u*(D/v*b) := by
  calc
    _ = D/v*(a*v) := by rw [Nat.mul_comm a,← Nat.mul_assoc,Nat.div_mul_cancel h]
    _ = _ := by rw [e];ac_rfl

#print axioms rescale
end Posterior
end Occupancy
