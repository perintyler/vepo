import KCostUniform
namespace Envelope
namespace HistoryRefine
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistoryKCost

variable {f : Nat → Nat}

theorem collision (l : width (w.map f)<width w) :
    ∃ x∈w, ∃ y∈w, f x=f y ∧ x≠y := by
  apply Classical.byContradiction
  intro h
  have a : Named w.eraseDups f := fun i p j q e =>
    Classical.byContradiction fun n =>
      h ⟨i,List.mem_eraseDups.mp p,j,List.mem_eraseDups.mp q,e,n⟩
  have t : w.eraseDups.map f ⊆ (w.map f).eraseDups := by
    intro i p
    obtain ⟨x,r,rfl⟩ := List.mem_map.mp p
    exact List.mem_eraseDups.mpr (List.mem_map_of_mem (List.mem_eraseDups.mp r))
  have b := (namedMap a (Arms.distinct _)).length_le_of_subset t
  rw [List.length_map] at b
  exact Nat.not_le_of_lt l b

theorem step (l : width (w.map f)<width w) :
    ∃ g h : Nat → Nat, width (w.map g)=width (w.map f)+1 ∧
      (w.map g).map h=w.map f := by
  obtain ⟨x,b,y,c,e,n⟩ := collision l
  let z := center (w.map f)
  let g := fun i => if i=x then z else f i
  let h := fun i => if i=z then f x else i
  have r : z∉w.map f := fun t => Nat.lt_irrefl _ (middle t)
  have d : ∀ i∈w, f i≠z :=
    fun i p a => r (List.mem_map.mpr ⟨i,p,a⟩)
  refine ⟨g,h,?_,?_⟩
  · have q : (w.map g).eraseDups.Perm (z::(w.map f).eraseDups) := by
      apply (List.perm_ext_iff_of_nodup (Arms.distinct _)
        (List.nodup_cons.mpr ⟨by simpa using r,Arms.distinct _⟩)).mpr
      intro i
      rw [List.mem_eraseDups,List.mem_cons,List.mem_eraseDups]
      constructor
      · intro a
        obtain ⟨j,t,rfl⟩ := List.mem_map.mp a
        by_cases u : j=x
        · exact .inl (by simp [g,u])
        exact .inr (List.mem_map.mpr ⟨j,t,by simp [g,u]⟩)
      rintro (rfl|p)
      · exact List.mem_map.mpr ⟨x,b,by simp [g]⟩
      obtain ⟨j,t,rfl⟩ := List.mem_map.mp p
      by_cases u : j=x
      · subst j
        exact List.mem_map.mpr ⟨y,c,by simp [g,Ne.symm n,e]⟩
      exact List.mem_map.mpr ⟨j,t,by simp [g,u]⟩
    exact q.length_eq
  rw [List.map_map]
  apply List.map_congr_left
  intro i p
  by_cases u : i=x
  · simp [g,h,u]
  simp [g,h,u,d i p]

#print axioms collision
#print axioms step
end HistoryRefine
end Envelope
