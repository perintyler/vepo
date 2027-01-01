import QuadraticPad
namespace Multilinear
namespace Quadratic
open Influence Cut
variable {i j n k d p q r : Nat} {f g : Signal} {x s : Word}

def attain (p q d r : Nat) := ∃ f, binary (p+q) f ∧ degreeLE (p+q) d f ∧
  ∀ k, Cut.width p q f k → r≤k

theorem left (h : attain p q d r) : attain (p+1) q d r := by
  obtain ⟨f,b,a,t⟩ := h
  refine ⟨front f,?_,?_,fun _ z => t _ (unpadLeft z)⟩
  · intro x m
    exact b x.tail (by rw [List.length_tail];omega)
  rw [Nat.add_right_comm]
  exact padLeft a

theorem right (h : attain p q d r) : attain p (q+1) d r := by
  obtain ⟨f,b,a,t⟩ := h
  refine ⟨back f,?_,?_,fun _ z => t _ (unpadRight z)⟩
  · intro x m
    exact b x.dropLast (by rw [List.length_dropLast];omega)
  exact padRight a

theorem enlarge (h : attain i j d r) (a : i≤p) (b : j≤q) : attain p q d r := by
  have l : attain p j d r := by
    induction a with
    | refl => exact h
    | step _ ih => exact left ih
  induction b with
  | refl => exact l
  | step _ ih => exact right ih

theorem one (p q d : Nat) : attain p q d 1 := by
  apply enlarge (i:=0) (j:=0) _ (Nat.zero_le _) (Nat.zero_le _)
  refine ⟨fun _ => 1,fun _ _ => Or.inr rfl, (degreeLaw _ _ _).mpr
    (fun s _ h => Influence.constant _ _ (by omega)),?_⟩
  rintro k ⟨fs,l,z⟩
  obtain ⟨g,m,e⟩ := z [] (member.mpr rfl)
  have t : g []≠0 := by rw [e _ (member.mpr rfl)];change (1:Rat)≠0;grind
  obtain ⟨_,u,_⟩ := Shared.Profiles.Linear.drop m t
  omega

#print axioms enlarge
#print axioms one
end Quadratic
end Multilinear
