import AtomSection
namespace Envelope
namespace HistoryAtom
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q : Word → Prop} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover

theorem hasMixed (r : Matches w v) : Mixed w := by
  obtain ⟨u,t,⟨x,a,y,b,z⟩,_⟩ := r
  exact ⟨x,subset t a,y,subset t b,z⟩

theorem inheritFace (p : Matches w v) (q : Face v u) (m : Mixed u) :
    Matches w u := by
  rcases q with rfl|⟨g,rfl⟩
  · exact p
  obtain ⟨r,t,e,f,b⟩ := p
  have s : v⊆w.map f := (onto e b).trans (List.Sublist.subset ?_)
  · obtain ⟨l,d,a⟩ := select ((subset (w:=v) (.inr ⟨g,rfl⟩)).trans s)
      (List.filter_sublist.nodup (Arms.distinct v))
    exact ⟨l,d,sourceMixed a.symm.subset m,f,permRatio a⟩
  apply List.Sublist.map
  rcases t with rfl|⟨_,rfl⟩
  · exact List.Sublist.refl _
  exact List.filter_sublist.trans (MaxKey.dedupSub _)

theorem witness : (∃ u, Trial Q u ∧ ∃ f, Ratio (u.map f) v) ↔
    ∃ w, Q w ∧ Matches w v := by
  constructor
  · rintro ⟨u,⟨m,w,t,e⟩,h⟩
    exact ⟨w,t,u,e,m,h⟩
  rintro ⟨w,t,u,e,m,h⟩
  exact ⟨u,⟨m,w,t,e⟩,h⟩

theorem rawLaw : Covers Q P ↔ Raw Q P := by
  constructor
  · exact fun r v p m => witness.mp (r _ ⟨m,v,p,.inl rfl⟩)
  intro a v t
  obtain ⟨w,p,m,b⟩ := contains t
  obtain ⟨u,q,r⟩ := a w p m
  exact witness.mpr ⟨u,q,inheritFace r b t.1⟩

#print axioms inheritFace
#print axioms witness
#print axioms rawLaw
end HistoryAtom
end Envelope
