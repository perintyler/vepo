import FixedLower
import Layer
namespace FixedGrid
open Shared Receipts Receipts.Policy Groups.Footprints PairBound Binary
variable {n g d : Nat}

def scheme (F : Fin g → Word n) : Tests (d+n) g d :=
  Fin.addCases (motive:=fun _ => Mask (Fin g × Fin d))
    (fun x p => p.2=x) (fun r p => F p.1 r=true)

theorem make (b : g≤mid n) (d : Nat) : Feasible g d (d+n) := by
  obtain ⟨F,h⟩ := code b
  refine ⟨scheme F,sufficesOnly.mpr ?_⟩
  intro f w p live
  obtain ⟨i,x⟩ := p
  rcases w with ⟨j,_,y,_,rfl⟩|rfl
  · by_cases e : i=j
    · subst j
      have z : x=y := Classical.byContradiction fun ne => live ⟨rfl,ne⟩
      refine ⟨Fin.castAdd n x,by simp [scheme],localClear.mpr ?_⟩
      simp [scheme,z]
    · obtain ⟨r,a,c⟩ := h i j e
      refine ⟨Fin.natAdd d r,by simp [scheme,a],localClear.mpr ?_⟩
      simp [scheme,c]
  · exact ⟨Fin.castAdd n x,by simp [scheme],noneClear _⟩

theorem fixedLaw (m : 0<g) (size : 2≤d) (budget : n<d+d) :
    Feasible g d n ↔ d≤n ∧ g≤mid (n-d) := by
  refine ⟨upper m size budget,?_⟩
  rintro ⟨p,b⟩
  have a := make b d
  rwa [Nat.add_sub_of_le p] at a

theorem lift {k} (l : n≤k) (h : Feasible g d n) : Feasible g d k := by
  obtain ⟨x,rfl⟩ := Nat.exists_eq_add_of_le l
  obtain ⟨T,z⟩ := h
  let U : Tests (n+x) g d :=
    Fin.addCases (motive:=fun _ => Mask (Fin g × Fin d)) T (fun _ _ => False)
  refine ⟨U,sufficesOnly.mpr ?_⟩
  intro f w p a
  obtain ⟨r,b,c⟩ := sufficesOnly.mp z f w p a
  exact ⟨Fin.castAdd x r,by simpa [U] using b,by simpa [U] using c⟩

set_option maxHeartbeats 1500000 in
theorem fixedFrontier : mid 124 < 2^121 ∧ 2^121 ≤ mid 125 := by decide +kernel

theorem largeFixed (n : Nat) : Feasible (2^121) 128 n ↔ 253≤n := by
  constructor
  · intro p
    by_cases short : n≤252
    · have z := (upper (by decide) (by decide) (by decide) (lift short p)).2
      exact False.elim (Nat.not_le_of_lt fixedFrontier.1 z)
    omega
  · intro h
    exact lift h (make fixedFrontier.2 128)

theorem gap (n : Nat) :
    GridCost (2^121) 128 n ∧ ¬ Feasible (2^121) 128 n ↔ 165≤n ∧ n<253 := by
  rw [largeGrid,largeFixed]; omega

#print axioms fixedLaw
#print axioms fixedFrontier
#print axioms largeFixed
#print axioms gap
end FixedGrid
