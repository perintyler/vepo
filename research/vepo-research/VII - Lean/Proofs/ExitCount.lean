import ExitOmit
namespace Envelope
namespace ForkExit
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}

theorem select (R : Nat → Nat → Prop) (d : ids.Nodup)
    (p : ∀ x∈ids, ∃ y∈w, R x y)
    (t : ∀ x∈ids, ∀ a∈ids, ∀ y∈w, R x y → R a y → x=a) :
    ∃ u : Word, u.Nodup ∧ u.length=ids.length ∧ u⊆w ∧ ∀ y∈u, ∃ x∈ids, R x y := by
  let f : Nat → Nat := fun x => if h : x∈ids then Classical.choose (p x h) else 0
  have law : ∀ x∈ids, f x∈w ∧ R x (f x) := by
    intro x v
    simp only [f,dite_eq_left v]
    exact Classical.choose_spec (p x v)
  refine ⟨ids.map f,List.pairwise_map.mpr (List.Pairwise.imp_of_mem ?_ d),
    List.length_map f,?_,?_⟩
  · intro x a v b g e
    exact g (t x v a b _ (law x v).1 (law x v).2 (e.symm ▸ (law a b).2))
  · intro y r
    obtain ⟨x,v,rfl⟩ := List.mem_map.mp r
    exact (law _ v).1
  intro y r
  obtain ⟨x,v,rfl⟩ := List.mem_map.mp r
  exact ⟨x,v,(law _ v).2⟩

theorem uniqueKept : (kept q B i).Nodup :=
  (Arms.distinct _).sublist List.filter_sublist

theorem counts (s : Space ids B i h z j) (l : B≤T) (p : separates q B i h) :
    ids.length≤(kept q B i).length ∧
    ids.length+(kept q B i).length≤q.word.eraseDups.length := by
  obtain ⟨u,hu,t,r,_⟩ := select (w:=kept q B i)
    (fun x y => ¬hit (base q B i) i y x) s.clean (fun x _ => omitted s l p x)
    (fun _ a _ b _ v e f => Classical.byContradiction fun d =>
      (meets s l p a b d v).elim e f)
  refine ⟨t ▸ hu.length_le_of_subset r,?_⟩
  obtain ⟨v,hv,m,k,e⟩ := select (w:=q.word)
    (fun x y => single ids (base q B i) i y x) s.clean (fun _ => rawSolo s l p)
    (fun _ a _ _ _ _ c d => d.2 _ a c.1)
  have a : (v++kept q B i).Nodup := by
    refine List.nodup_append.mpr ⟨hv,uniqueKept,?_⟩
    rintro y f _ g rfl
    obtain ⟨_,b,c⟩ := e _ f
    exact removedSolo s l p b c g
  rw [←m,←List.length_append]
  exact a.length_le_of_subset fun _ r => List.mem_eraseDups.mpr
    ((List.mem_append.mp r).elim (fun z => k z) within)

#print axioms select
#print axioms counts
end ForkExit
end Envelope
