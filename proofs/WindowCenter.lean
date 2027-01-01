import WindowClip
namespace EndTrim
namespace Layers
namespace Window
open Graph Tags
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

variable {ms w u v : Word} {r s D K P : Nat} {A : Nat → Prop}

theorem centered :
    (∀ i, i≤q → hits (cells ms q) (marked ms i)=markers ms) ↔
    ∀ j, ms[j]?=some false → q≤j ∧ j<width ms q := by
  constructor
  · intro h j y
    have e := (within (Nat.zero_le q)).mp (h 0 (Nat.zero_le q)) j y
    exact ⟨((within (Nat.le_refl _)).mp (h q (Nat.le_refl _)) j y).1,by omega⟩
  intro h i b
  apply (within b).mpr
  intro j y
  have := h j y;omega

def isolated (ms : Word) (q : Nat) :=
  ∀ a b c, a<b → b<c → c≤a+q →
    ms[a]?=some false → ms[b]?=some false → ms[c]?≠some false

theorem clears (h : isolated ms q) : sparse ms q := by
  intro x _ i j k u v y
  exact h (x+i) (x+j) (x+k) (by omega) (by omega) (by omega)

theorem smallWitness (a : 0<i) (b : i<j) (z : j≤q) :
    ∃ xs∈picks 1 (shifts q) ++ picks 2 (shifts q),
      [0,i,j]∈picks 3 (endsAt q xs) := by
  by_cases e : j=q
  · subst j
    refine ⟨[i],List.mem_append_left _ (interior.mpr ?_),pickLaw.mpr ⟨rfl,List.Sublist.refl _⟩⟩
    exact ⟨rfl,List.pairwise_singleton _ _,by simp [a,b]⟩
  refine ⟨[i,j],List.mem_append_right _ (interior.mpr ?_),pickLaw.mpr ⟨rfl,?_⟩⟩
  · simp [Inc,b];grind
  exact List.sublist_append_left [0,i,j] [q]

#print axioms smallWitness
end Window
end Layers
end EndTrim
