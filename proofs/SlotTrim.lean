import SlotRoom
namespace Envelope
namespace ForkSlots
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}

theorem fits (s : Domain ids B i h) (l : B≤T) (p : Fits ids es i h) :
    Fits ids (inside es T) i (capacity ids h T) := by
  obtain ⟨a,hs,t,r⟩ := p
  refine ⟨fun x k v => a _ _ (Interval.more List.filter_sublist.subset v),?_⟩
  have := size s l
  by_cases u : h≤T-ids.length
  · refine ⟨hs,by unfold capacity;omega,fun x y e => r x y (List.mem_filter.mp e).1⟩
  refine ⟨free ids i T,by unfold capacity;omega,?_⟩
  intro x y e v
  have q : y<T := of_decide_eq_true (List.mem_filter.mp e).2
  rw [List.mem_cons,atRank]
  by_cases d : y=i
  · exact .inl d
  exact .inr ⟨q,d,v⟩

theorem criterion (s : Domain ids B i h) (l : B≤T) (p : Fits ids es i h)
    (g : Bound (visible ids) (expose ids es) T) :
    ForkLadder.test ids (tags ids T (ForkLadder.depth ids i (capacity ids h T))) T i
      (expose ids es) ↔ InClass ids B i es := by
  have a := shrink s l
  have q := exposeInside g
  have f : Bound (visible ids) (expose ids (inside es T)) T := by rwa [q]
  have t := ForkLadder.classify a l (fits s l p) f
  rwa [q,member a,q,←member s] at t

theorem good (s : Domain ids B i h) (l : B≤T) :
    ForkExit.decides (ForkLadder.sense (shrink s l) T) B i h := by
  intro es p
  classical
  simpa [ForkLadder.sense] using criterion s l (fitsOfSmall p.1) p.2

#print axioms fits
#print axioms criterion
#print axioms good
end ForkSlots
end Envelope
