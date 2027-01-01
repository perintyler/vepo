import PairRoots
namespace Envelope
namespace HistoryPairCost
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryDeep
variable {F f D : Nat → Nat} {C : Nat} {U : Extension}

theorem conflict (q : Legal Visible E) (s : Separate Visible (fork j C) E)
    (g : Separate Visible (fork i C) E) (a : 0<i) (l : i+1≥C) (p : 0<C)
    (b : 0<j) (t : Fits d E.fresh) (u : d≤2*C)
    (h : Best (Path E (fork i C)) [x,y] 2 k)
    (v : Best (Path E (fork j C)) [x,y] c n) (z : c≠2) : False := by
  have f := (HistoryDeep.far b p).low _ z
  have e := joint q s t v f
  have m := expensive s (HistoryDeep.unit b p) g a l p h v.1 f
  obtain ⟨_,r,rfl⟩ := show ∃ n', Sum (Path E (fork i C)) [x,y] c n' ∧ n'=n from by
    obtain ⟨n',r,o⟩ := HistoryDeep.cost (HistoryDeep.move (k:=i) (m:=C)) v.1
    exact ⟨n',r,o z⟩
  have y := h.2 _ _ r
  unfold Before at y
  omega

theorem agree (q : Legal Visible E) (s : Separate Visible (fork j C) E)
    (g : Separate Visible (fork i C) E) (a : 0<i) (l : i+1≥C) (p : 0<C)
    (b : 0<j) (r : j+1≥C) (t : Fits d E.fresh) (u : d≤2*C)
    (v : Picks (Path E (fork j C)) [x,y] c) : Picks (Path E (fork i C)) [x,y] c := by
  obtain ⟨h,n,v⟩ := v
  obtain ⟨_,z,e⟩ := HistoryDeep.cost (HistoryDeep.move (k:=i) (m:=C)) v.1
  obtain ⟨c',n',w⟩ := attain z
  refine ⟨h,n',?_⟩
  by_cases f : c=2
  · subst c
    by_cases y : c'=2
    · exact y ▸ w
    exact (conflict q g s b r p a t u v w y).elim
  by_cases f' : c'=2
  · subst c'
    exact (conflict q s g a l p b t u w v f).elim
  obtain ⟨_,z',e'⟩ := HistoryDeep.cost (HistoryDeep.move (k:=j) (m:=C)) w.1
  have h₁ := v.2 _ _ z'
  have h₂ := w.2 _ _ z
  have := e f
  have := e' f'
  unfold Before at h₁ h₂
  exact (show c'=c by omega) ▸ w

#print axioms conflict
#print axioms agree
end HistoryPairCost
end Envelope
