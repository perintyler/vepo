import WindowExact
namespace EndTrim
namespace Layers
namespace Window
open Graph Tags
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

variable {ms w u v : Word} {r s D K P : Nat} {A : Nat → Prop}

structure Counts (ms : Word) (q K : Nat) (A : Nat → Prop) : Prop where
  one : ∀ i, i≤q → hits (cells ms q) (marked ms i)=markers ms
  two : ∀ i j, i<j → j≤q →
    hits (cells ms q) (fun x => marked ms i x ∧ marked ms j x)=amountAt A K (j-i)

def sparse (ms : Word) (q : Nat) :=
  ∀ x∈cells ms q, ∀ i j k, i<j → j<k → k≤q →
    marked ms i x → marked ms j x → ¬marked ms k x

theorem incEnd (a : 0<q) (h : xs∈picks n (shifts q)) : Inc (endsAt q xs) := by
  obtain ⟨_,b,t⟩ := interior.mp h
  rw [endsAt,Inc,List.pairwise_cons,List.pairwise_append]
  refine ⟨?_,b,List.pairwise_singleton _ _,?_⟩
  · intro i y
    rcases List.mem_append.mp y with u|u
    · exact (t i u).1
    simp at u;omega
  intro i y j z
  simp at z
  subst j
  exact (t i y).2

theorem fitPick (h : xs∈picks n (shifts q)) : fits q xs :=
  fun _ b => Nat.le_of_lt ((interior.mp h).2.2 _ b).2

theorem emptyOfSparse (s : sparse ms q) (h : Inc xs) (b : fits q xs) :
    noTriple (cells ms q) (marked ms) xs := by
  intro ys y x t u
  obtain ⟨f,z⟩ := pickLaw.mp y
  have j := h.sublist z
  have w : fits q ys := fun _ a => b _ (z.subset a)
  match ys with
  | [i,j',k] =>
    simp only [List.pairwise_cons,List.forall_mem_cons] at j
    exact s x t i j' k j.1.1 j.2.1.1 (w k (by simp))
      (u i (by simp)) (u j' (by simp)) (u k (by simp))
  | [] | [_] | [_,_] | _::_::_::_::_ => simp at f

#print axioms emptyOfSparse
end Window
end Layers
end EndTrim
