import PairChoice
namespace Envelope
namespace HistoryPairCost
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryDeep
variable {F f D : Nat → Nat} {C : Nat} {U : Extension}

theorem observed (q : Legal Visible E) (s : Separate Visible (fork j C) E)
    (g : Separate Visible (fork i C) E) (a : 0<i) (l : i+1≥C) (p : 0<C)
    (b : 0<j) (r : j+1≥C) (t : Fits d E.fresh) (u : d≤2*C)
    (w : Word) (h : w.length≤2) :
    Same (Path E (fork j C)) (Path E (fork i C)) w := by
  have y : ∀ v : Word, v.length≤2 → ∀ c,
      Picks (Path E (fork j C)) v c ↔ Picks (Path E (fork i C)) v c := by
    rintro (_|⟨x,_|⟨y,_|⟨z,v⟩⟩⟩) e c
    · simp [Picks]
    · simp [Picks]
    · exact ⟨agree q s g a l p b r t u,agree q g s b r p a l t u⟩
    simp at e
  have o : Off (fun _ => True) (Path E (fork j C)) (Path E (fork i C)) := by
    intro x y _ _ _
    constructor <;> rintro ⟨_,z⟩
    · obtain ⟨_,z',_⟩ := HistoryDeep.walk (HistoryDeep.move (k:=i) (m:=C)) z
      exact ⟨_,z'⟩
    obtain ⟨_,z',_⟩ := HistoryDeep.walk (HistoryDeep.move (k:=j) (m:=C)) z
    exact ⟨_,z'⟩
  have e := maximaEq (v:=w) (fun _ _ => trivial) o
  refine ⟨e,y _ h,?_⟩
  rw [e]
  apply y
  apply Nat.le_trans List.filter_sublist.length_le
  exact Nat.le_trans ((Arms.distinct _).length_le_of_subset
    (fun _ a => List.mem_eraseDups.mp a)) h

theorem free (p : 2≤C) (u : d≤2*C) (h : w.length≤2) :
    HistoryMany.Free d Visible (fork C C) (fork (C-1) C) w := by
  intro E q s g t F _ _
  exact observed q s g (by omega) (by omega) (by omega) (by omega) (by omega) t u _
    (by simpa using h)

#print axioms observed
#print axioms free
end HistoryPairCost
end Envelope
