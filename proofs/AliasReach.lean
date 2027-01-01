import AliasRaw
namespace Envelope
namespace HistoryAliases
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual
variable {F f : Nat → Nat}

theorem mixedRatio (a : Mixed w) (r : Ratio v w) (l : 0<v.length) : Mixed v := by
  have j := HistoryCover.support (u:=w) (v:=v) (fun x => (r x).symm) l
  obtain ⟨i,p,y,q,z⟩ := a
  exact ⟨i,j p,y,j q,z⟩

theorem imageMixed (p : Mixed (u.map F)) : Mixed u := by
  obtain ⟨x,a,y,b,e⟩ := p
  obtain ⟨i,p,rfl⟩ := List.mem_map.mp a
  obtain ⟨j,q,rfl⟩ := List.mem_map.mp b
  exact ⟨i,p,j,q,fun z => e (congrArg F z)⟩

theorem sourceMixed (p : Mixed w) (h : HistoryMutual.Supplies d u w) : Mixed u := by
  rcases h.2 with ⟨l,F,r⟩|⟨v,a,b,r⟩
  · exact imageMixed (mixedRatio p r (by simpa using l))
  have := HistoryShape.two (mixedRatio p r a)
  exact mixedLaw.mp (Nat.le_trans this (Nat.le_min.mp b).2)

theorem trigger (t : Condition d k Q P) : Trigger d k Q P := by
  rintro l ⟨w,p,m⟩
  obtain ⟨x,a,y,b,z⟩ := m
  let f : Nat → Nat := fun i => if i=x then 0 else 1
  have q : Mixed (w.map f) :=
    ⟨0,List.mem_map.mpr ⟨x,a,by simp [f]⟩,1,List.mem_map.mpr ⟨y,b,by simp [f,Ne.symm z]⟩,
      by decide⟩
  have j : width (w.map f)≤2 := by
    apply overCap (fit (Nat.le_refl 2))
    intro i u
    obtain ⟨i,_,rfl⟩ := List.mem_map.mp u
    unfold f Visible
    split <;> decide
  obtain ⟨u,h,r⟩ := t _ ⟨q,Nat.le_trans j l,w,⟨⟨x,a,y,b,z⟩,w,p,.inl rfl⟩,f,rfl⟩
  exact ⟨u,h,sourceMixed q r,Nat.le_trans r.1 (Nat.add_le_add_left j _)⟩

#print axioms mixedRatio
#print axioms imageMixed
#print axioms sourceMixed
#print axioms trigger
end HistoryAliases
end Envelope
