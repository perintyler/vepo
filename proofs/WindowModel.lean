import WindowRoom
namespace EndTrim
namespace Layers
namespace Window
open Graph Tags
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

variable {ms w u v : Word} {r s D K P : Nat} {A : Nat → Prop}

def clean (ms : Word) (q n : Nat) :=
  ∀ j, j≤n+1 → ∀ xs∈picks j (shifts q),
    noTriple (cells ms q) (marked ms) (endsAt q xs)

theorem priceCriterion (a : 0<q) (c : Counts ms q K A)
    (z : room ms q n) :
    Model ms q K n (rate q A) ↔ clean ms q n := by
  constructor
  · intro e j h xs y
    exact (countLaw a c y (roomAt z h y)).mp (e j h xs y).2
  intro e j h xs y
  refine ⟨?_,(countLaw a c y (roomAt z h y)).mpr (e j h xs y)⟩
  rw [←lengthPick y,←allSize xs q]
  exact List.length_filter_le ..

theorem cleanLaw (a : 0<q) (b : 0<n) (c : Counts ms q K A) :
    clean ms q n ↔ isolated ms q := by
  constructor
  · intro e l r s x y t u v w
    obtain ⟨xs,h,k⟩ := smallWitness (show 0<r-l by omega)
      (show r-l<s-l by omega) (show s-l≤q by omega)
    have p : noTriple (cells ms q) (marked ms) (endsAt q xs) := by
      rcases List.mem_append.mp h with f|f
      · exact e 1 (by omega) xs f
      exact e 2 (by omega) xs f
    exact p _ k l (List.mem_range.mpr ((centered.mp c.one l u).2)) (by
      simp only [List.forall_mem_cons,marked]
      simp [u,show l+(r-l)=r by omega,show l+(s-l)=s by omega,v,w])
  exact fun h _ _ _ y => emptyOfSparse (clears h) (incEnd a y) (endFits (fitPick y))

theorem modelLaw (a : 0<q) (b : 0<n) (c : Counts ms q K A)
    (z : room ms q n) :
    Model ms q K n (rate q A) ↔ isolated ms q :=
  (priceCriterion a c z).trans (cleanLaw a b c)

#print axioms modelLaw
end Window
end Layers
end EndTrim
