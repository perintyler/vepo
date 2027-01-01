import PairRoute
namespace Envelope
namespace HistoryPairCost
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryDeep
variable {F f D : Nat → Nat} {C : Nat} {U : Extension}

theorem pairSum (p : H x c i) (r : H y c j) : Sum H [x,y] c (i+j) :=
  ⟨i,j,p,⟨j,0,r,rfl,by omega⟩,rfl⟩

theorem split (p : Sum H [x,y] c n) : ∃ i j, H x c i ∧ H y c j ∧ n=i+j := by
  obtain ⟨i,k,a,⟨j,t,b,h,u⟩,e⟩ := p
  change t=0 at h
  exact ⟨i,j,a,b,by omega⟩

theorem joint (q : Legal I E) (s : Separate I H E) (t : Fits d E.fresh)
    (p : Best (Path E H) [x,y] c n) (z : ∀ i m, H i c m → m=0) : n≤d := by
  obtain ⟨i,j,a,b,rfl⟩ := HistoryPairCost.split p.1
  obtain ⟨u,h,l,f⟩ := route q s a z
  obtain ⟨v,g,r,e⟩ := route q s b z
  have nodup : (u++v).Nodup := by
    refine List.nodup_append.mpr ⟨h,g,?_⟩
    rintro k m _ o rfl
    obtain ⟨i',h',a'⟩ := (f _ m).2
    obtain ⟨j',g',b'⟩ := (e _ o).2
    have := p.2 _ _ (pairSum a' b')
    unfold Before at this
    omega
  obtain ⟨w,c,d⟩ := t
  have sub : u++v⊆w := by
    intro k m
    exact d _ ((List.mem_append.mp m).elim (fun t => (f k t).1) (fun t => (e k t).1))
  have := nodup.length_le_of_subset sub
  rw [List.length_append] at this
  omega

#print axioms pairSum
#print axioms split
#print axioms joint
end HistoryPairCost
end Envelope
