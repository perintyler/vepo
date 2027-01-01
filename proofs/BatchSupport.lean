import BatchLinks
namespace Refinement
open Occupancy.Batch
variable {X K G : Type} {f : X → K} {g : X → G} {xs : List X} {bs : List (List X)}

def Pairs (bs : List (List X)) (xs : List X) :=
  ∀ x∈xs, ∀ y∈xs, x≠y → Together bs x y

theorem certified (c : Connected bs f xs) (h : Even bs f g) : Safe f g xs :=
  fun x m y n t => paths.mp h x y (c x m y n t)

theorem direct (p : Pairs bs xs) (f : X → K) : Connected bs f xs := by
  intro x m y n t
  by_cases q : x=y
  · subst y; exact .start
  exact .step .start (p x m y n q) t

theorem allKeys : Pairs bs xs ↔ ∀ f g : X → Prop, Even bs f g → Safe f g xs := by
  constructor
  · exact fun p f _ => certified (direct p f)
  · intro h x m y n e
    apply Classical.byContradiction
    intro no
    let f (z : X) := z=x ∨ z=y
    let g (z : X) := z=x
    have a : Even bs f g := by
      apply exactBatches.mpr
      intro l b i u j v t
      apply propext
      have d : i=x ∨ i=y ↔ j=x ∨ j=y := Iff.of_eq t
      have z : ¬(x∈l ∧ y∈l) := fun q => no ⟨l,b,q⟩
      unfold g
      grind
    have r := h _ _ a x m y n (by simp [f])
    exact e (Eq.symm (Eq.mp r rfl))

theorem repeatIn {x : X} (m : x∈xs) (b : Nat) : List.replicate b x ∈ draws xs b := by
  induction b with
  | zero => simp [draws]
  | succ b ih =>
    exact List.mem_flatMap.mpr ⟨_,m,List.mem_map.mpr ⟨_,ih,(List.replicate_succ).symm⟩⟩

theorem witness {x y : X} (m : x∈xs) (n : y∈xs) (b : Nat) :
    x::y::List.replicate b x∈draws xs (b+2) := by
  exact List.mem_flatMap.mpr ⟨_,m,List.mem_map.mpr
    ⟨_,List.mem_flatMap.mpr ⟨_,n,List.mem_map.mpr ⟨_,repeatIn m _,rfl⟩⟩,rfl⟩⟩

theorem iid (b : Nat) : Even (draws xs (b+2)) f g ↔ Safe f g xs := by
  have p : Pairs (draws xs (b+2)) xs := fun x m y n _ => ⟨_,witness m n b,by simp⟩
  refine ⟨certified (direct p f),?_⟩
  intro h
  apply exactBatches.mpr
  exact fun _ l x m y n => h x (occurs l m) y (occurs l n)

#print axioms allKeys
#print axioms iid
end Refinement
