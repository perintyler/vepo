import SpanLaw
namespace Envelope
namespace HistoryPairCost
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryDeep
variable {F f D : Nat → Nat} {C : Nat} {U : Extension}

theorem route (q : Legal I E) (s : Separate I H E)
    (p : Path E H x c n) (z : ∀ i m, H i c m → m=0) :
    ∃ u : Word, u.Nodup ∧ u.length=n ∧
      ∀ i∈u, E.fresh i ∧ ∃ t, t<n ∧ Path E H x i t := by
  obtain ⟨_,rank,g⟩ := q
  suffices v : ∃ u : Word, u.Nodup ∧ u.length=n ∧
      ∀ i∈u, E.fresh i ∧ E.fresh x ∧ rank i≤rank x ∧ ∃ t, t<n ∧ Path E H x i t by
    obtain ⟨u,a,b,h⟩ := v
    exact ⟨u,a,b,fun i j => ⟨(h i j).1,(h i j).2.2.2⟩⟩
  induction p with
  | old t => exact ⟨[],by simp,by simp [z _ _ t],by simp⟩
  | self _ => exact ⟨[],by simp,rfl,by simp⟩
  | @step x y c n f b p ih =>
    obtain ⟨u,a,l,h⟩ := ih z
    have lt : ∀ i∈u, rank i<rank x := by
      intro i j
      have v := (g _ f _ b).resolve_left (fun e => s.1 y e (h i j).2.1)
      exact Nat.lt_of_le_of_lt (h i j).2.2.1 v.2
    refine ⟨x::u,List.nodup_cons.mpr ⟨fun v => Nat.lt_irrefl _ (lt _ v),a⟩,
      by simp [l],?_⟩
    intro i j
    rcases List.mem_cons.mp j with rfl|t
    · exact ⟨f,f,Nat.le_refl _,0,by omega,.self f⟩
    obtain ⟨m,e,r⟩ := (h i t).2.2.2
    exact ⟨(h i t).1,f,Nat.le_of_lt (lt i t),m+1,by omega,.step f b r⟩

#print axioms route
end HistoryPairCost
end Envelope
