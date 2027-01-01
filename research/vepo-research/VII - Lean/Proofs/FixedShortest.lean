import FixedChoice
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}
namespace Fixed
variable {k : Nat}
variable {z : Nat}

theorem shrink {K : Prop} (b : Real ids B T F) (a : Eligible ids B T (Keep K F) E)
    (xs : List (Nat × Nat)) (cover : ∀ c, Diff E F c → c∈xs) :
    ∃ ds, Schedule ids B T (Keep K F) E F ds ∧ ds.Nodup ∧ ∀ c∈ds, Diff E F c := by
  generalize l : xs.length=n
  induction n using Nat.strongRecOn generalizing E xs with
  | ind n ih =>
    by_cases e : E=F
    · subst E;exact ⟨[],.done a,List.nodup_nil,by simp⟩
    obtain ⟨c,G,u,v,h⟩ := choose a b e
    have d : Diff E F c := fun t => u.1 (t.trans v.symm)
    have m := cover c d
    have lt : (xs.erase c).length<n := by
      rw [List.length_erase_of_mem m]
      have := List.length_pos_of_mem m
      omega
    have smaller (z) (r : Diff G F z) : z≠c ∧ Diff E F z := by
      have f : z≠c := by rintro rfl;exact r v
      exact ⟨f,fun t => r ((u.2 _ f).symm.trans t)⟩
    have w (z) (r : Diff G F z) : z∈xs.erase c :=
      (List.mem_erase_of_ne (smaller z r).1).mpr (cover z (smaller z r).2)
    obtain ⟨ds,q,t,p⟩ := ih _ lt h _ w rfl
    refine ⟨c::ds,.step a u q,List.nodup_cons.mpr ⟨fun z => p c z v,t⟩,?_⟩
    intro z m
    rcases List.mem_cons.mp m with rfl|y
    · exact d
    exact (smaller z (p z y)).2

theorem shortest (a : Real ids B T E) (b : Real ids B T F) :
    ∃ ds, Schedule ids B T (Keep (DAG E) F) E F ds ∧ ds.Nodup ∧
      (∀ c, c∈ds ↔ Diff E F c) ∧
      ∀ (P : Graph → Prop) es, Schedule ids B T P E F es → ds.length≤es.length := by
  let xs := (List.range B).flatMap fun i => (List.range B).map fun j => (i,j)
  have cover (c) (r : Diff E F c) : c∈xs := by
    obtain ⟨i,j⟩ := c
    have p : i<B ∧ j<B := by
      by_cases t : E i j
      · exact a.1.2 _ _ t
      have v : F i j := Classical.byContradiction fun u => r (iff_of_false t u)
      exact b.1.2 _ _ v
    exact List.mem_flatMap.mpr ⟨i,List.mem_range.mpr p.1,
      List.mem_map.mpr ⟨j,List.mem_range.mpr p.2,rfl⟩⟩
  obtain ⟨ds,t,v,u⟩ := shrink (K:=DAG E) b ⟨a,fun h _ => h⟩ xs cover
  exact ⟨ds,t,v,fun c => ⟨u c,compulsory t c⟩,fun _ _ w =>
    v.length_le_of_subset (fun _ p => compulsory w _ (u _ p))⟩

#print axioms shortest
end Fixed
end Geometry
end Rewire
end Envelope
