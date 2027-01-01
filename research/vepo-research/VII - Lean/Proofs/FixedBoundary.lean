import FixedLaw
namespace FixedGrid
open Groups.Footprints Receipts PairBound

def tags (i : Fin 3) (x : Fin 2) : Fin 4 → Bool :=
  fun r => if x.val=0 then decide (r.val=0 ∨ r.val=i.val+1)
    else decide (r.val≠0 ∧ r.val≠i.val+1)

theorem tagsApart : ∀ i j x y, (i,x)≠(j,y) →
    ∃ r, tags i x r=true ∧ tags j y r=false := by decide +kernel

theorem boundary : Feasible 3 2 4 ∧ mid (4-2)<3 := by
  let T : Tests 4 3 2 := fun r p => tags p.1 p.2 r=true
  refine ⟨⟨T,sufficesOnly.mpr ?_⟩,by decide⟩
  rintro f w ⟨i,x⟩ live
  rcases w with ⟨j,_,y,_,rfl⟩|rfl
  · let z : Fin 2 := ⟨1-y.val,by omega⟩
    have ne : (i,x)≠(j,z) := by
      intro e
      obtain ⟨rfl,rfl⟩ := Prod.mk.inj e
      exact live ⟨rfl,by intro h; have a := congrArg Fin.val h; simp [z] at a; omega⟩
    obtain ⟨r,m,k⟩ := tagsApart i j x z ne
    refine ⟨r,m,localClear.mpr ?_⟩
    intro b t
    by_cases e : b=y
    · exact e
    have eq : b=z := by apply Fin.ext; simp [z]; omega
    subst b
    exact False.elim (by change tags j z r=true at t; simp [k] at t)
  · have e : (i,x)≠(i,(⟨1-x.val,by omega⟩ : Fin 2)) := by
      intro k; have := congrArg Fin.val (Prod.mk.inj k).2; simp at this; omega
    obtain ⟨r,m,_⟩ := tagsApart _ _ _ _ e
    exact ⟨r,m,fun _ _ a => a⟩
#print axioms boundary
end FixedGrid
