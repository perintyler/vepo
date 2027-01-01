import SupportFace
namespace Exterior
namespace Packing
open Pivot
variable {α : Type} {xs : List α} {ps : Counts.System α} {ys : List Nat}
  {rs us : List Vec} {x v r : Vec} {n i : Nat}

theorem less (a : max 1 ps.length < xs.length) (h : Counts.Solves xs ys (total::ps)) :
    ∃ xs' : List α, xs'.Sublist xs ∧ xs'.length+1=xs.length ∧
      ∃ zs, Counts.Solves xs' zs (total::ps) := by
  obtain ⟨u,F,P,i,b,z⟩ := boundary (by omega) (by omega) h
  obtain ⟨us,y,l,zs,v⟩ := removed b z
  refine ⟨us,y,l,zs,fun p m => ?_⟩
  have w (i) (r : i<xs.length) : 0 ≤ tail u i := by
    have f := F _ (covers (i+1) (by omega))
    rw [eval _ (by omega)] at f
    exact f
  have e := F _ (List.mem_append_right _ (List.mem_map.mpr ⟨p,m,rfl⟩))
  change 0 ≤ u 0*(-(p.demand:Int)) + dot xs.length (tail u) (columns p.coeff xs) at e
  have t := Int.mul_le_mul_of_nonneg_right (show 1 ≤ u 0 by omega) (Int.natCast_nonneg p.demand)
  rw [Int.one_mul] at t
  rw [Int.mul_neg] at e
  rw [Counts.Holds,v,recover _ w]
  omega

theorem nonempty {xs : List α} {ys : List Nat} (h : Counts.Solves xs ys (total::ps)) :
    ∃ us : List α, us.Sublist xs ∧ us.length ≤ max 1 ps.length ∧
      ∃ zs, Counts.Solves us zs (total::ps) := by
  by_cases b : xs.length ≤ max 1 ps.length
  · exact ⟨xs,.refl _,b,ys,h⟩
  obtain ⟨us,t,l,zs,v⟩ := less (by omega) h
  obtain ⟨ws,e,f,g⟩ := nonempty v
  exact ⟨ws,e.trans t,f,g⟩
termination_by xs.length
decreasing_by omega

variable {cs : Counts.Formula α}

theorem planLength (e : ps ∈ Counts.plans cs) : ps.length=cs.length := by
  induction cs generalizing ps with
  | nil => simp [Counts.plans] at e;subst ps;rfl
  | cons c cs ih =>
    obtain ⟨p,_,g⟩ := List.mem_flatMap.mp e
    obtain ⟨qs,h,rfl⟩ := List.mem_map.mp g
    simp [ih h]

theorem sparseFormula (a : Counts.Models xs ys cs) (h : Counts.Holds xs ys total) :
    ∃ us : List α, us.Sublist xs ∧ us.length ≤ max 1 cs.length ∧
      ∃ zs, Counts.Models us zs cs ∧ Counts.Holds us zs total := by
  obtain ⟨ps,t,g⟩ := Counts.iffPlan.mp a
  obtain ⟨us,b,l,zs,y⟩ := nonempty (ps:=ps) (xs:=xs) (ys:=ys)
    (by simp [Counts.Solves,h];exact g)
  rw [planLength t] at l
  exact ⟨us,b,l,zs,Counts.iffPlan.mpr ⟨ps,t,fun _ m => y _ (List.mem_cons_of_mem _ m)⟩,
    y _ (by simp)⟩

#print axioms sparseFormula
end Packing
end Exterior
