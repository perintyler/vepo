import RestoreRows
namespace Occupancy
namespace Posterior
open Hall Hall.Seed Hall.Seed.Anonymous Batch Marginal Marginal.Stop Marginal.Stop.Many
open scoped Classical
variable {I X Y Z K : Type} {is js : List I} {obs : I → List X} {key : X → K}
variable {accept : I → Y → Prop} {choices : List Y} {n : Nat} {f g : Int}

namespace Restore
variable [DecidableEq X] [DecidableEq K] {i j : I} {x y : X} {k : K} {D : Nat}
variable {xs ys : List X} {row : K → List X}

def normalize (xs : List X) (D : Nat) :=
  (labeled (fun x => D*xs.count x/xs.length) xs).map Prod.fst

theorem normalizeCount (xs : List X) (D : Nat) (x : X) :
    (normalize xs D).count x=D*xs.count x/xs.length := by
  rw [normalize,labeled,collectEq,labelCount x (nodup _)]
  by_cases e : x∈xs
  · simp [member,e]
  simp [member,e,List.count_eq_zero_of_not_mem e]

theorem normalizeSize (q : 0<xs.length) (p : ∀ x, xs.length ∣ D*xs.count x) :
    (normalize xs D).length=D := by
  have e : (Anonymous.copies (normalize xs D) xs.length).Perm (Anonymous.copies xs D) := by
    apply List.perm_iff_count.mpr
    intro x
    rw [copiesCount,copiesCount,normalizeCount,Nat.mul_div_cancel' (p x)]
  have l (ys : List X) (n : Nat) := (multSum ys n (fun _ => 0)).1
  have w := e.length_eq
  rw [l,l,Nat.mul_comm D] at w
  exact Nat.eq_of_mul_eq_mul_left q w

theorem normalizeSub (xs : List X) (D : Nat) : normalize xs D⊆xs := by
  intro x m
  obtain ⟨y,h,rfl⟩ := List.mem_map.mp m
  exact ((labelIn _ _ _).mp h).1

theorem blockCount (key : X → K) (xs : List X) {x : X} (e : key x=k) :
    (block key xs k).count x=xs.count x := by
  induction xs with
  | nil => rfl
  | cons z xs ih =>
    unfold block at *
    by_cases h : key z=k
    · simp only [List.filter_cons,decide_eq_true h,↓reduceIte,List.count_cons,ih]
    have d : z≠x := fun v => h (v ▸ e)
    simp [h,d,ih]

#print axioms normalizeSize
end Restore
end Posterior
end Occupancy
