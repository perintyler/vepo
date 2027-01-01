import RestorePowers
namespace Occupancy
namespace Posterior
open Hall Hall.Seed Hall.Seed.Anonymous Batch Marginal Marginal.Stop Marginal.Stop.Many
open scoped Classical
variable {I X Y Z K : Type} {is js : List I} {obs : I → List X} {key : X → K}
variable {accept : I → Y → Prop} {choices : List Y} {n : Nat} {f g : Int}

namespace Restore
variable [DecidableEq X] [DecidableEq K] {i j : I} {x y : X} {k : K} {D : Nat}
variable {xs ys : List X} {row : K → List X}

theorem denominatorLaw : cost is obs key ∣ D ↔ divides is obs key D := by
  rw [cost,lcmLaw]
  constructor
  · intro p i m x h
    exact (reducedLaw (blockPos key h) _ _).mp (p _
      (List.mem_flatMap.mpr ⟨i,m,List.mem_map.mpr ⟨x,h,rfl⟩⟩))
  intro p _ m
  obtain ⟨i,h,r⟩ := List.mem_flatMap.mp m
  obtain ⟨x,t,rfl⟩ := List.mem_map.mp r
  exact (reducedLaw (blockPos key t) _ _).mpr (p _ h _ t)

omit [DecidableEq X] in
theorem multipleWeight (a b : X → Nat) (p : ∀ x∈xs, b x ∣ D*a x) :
    Anonymous.weight b xs ∣ D^xs.length*Anonymous.weight a xs := by
  induction xs with
  | nil => simp [Anonymous.weight]
  | cons x xs ih =>
    have e := Nat.mul_dvd_mul (p x List.mem_cons_self)
      (ih (fun _ m => p _ (List.mem_cons_of_mem _ m)))
    rw [Nat.mul_mul_mul_comm, Nat.mul_comm D (D^xs.length),← Nat.pow_succ] at e
    exact e

theorem upper (is : List I) (obs : I → List X) (key : X → K) (n : Nat) :
    cost is (Powers.words obs n) (List.map key) ∣ (cost is obs key)^n := by
  apply denominatorLaw.mpr
  intro i m l r
  obtain ⟨h,p⟩ := Powers.drawn.mp r
  change (block (List.map key) (draws (obs i) n) (l.map key)).length ∣
    (cost is obs key)^n * freq (draws (obs i) n) l
  rw [blockTensor _ _ h,tensor _ h,← h]
  have e : divides is obs key (cost is obs key) := denominatorLaw.mp (Nat.dvd_refl _)
  exact multipleWeight _ _ (fun x t => e i m x (p t))

#print axioms upper
end Restore
end Posterior
end Occupancy
