import LongSum
namespace Envelope
namespace HistoryLong
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon
variable {on detour : Bool}

def StableBelow (H G : Row) (w : Word) (B a : Nat) :=
  (∀ c n, Sum H w c n → ∃ m, Sum G w c m) ∧
  (∀ c n, Sum H w c n → n≤B → Sum G w c n) ∧
  ∀ c n, Sum H w c n → c≠a → n≤B

theorem low (h : StableBelow H G w B a) (g : StableBelow G H w B a)
    (p : Best H w c n) (q : Best G w i m) (l : n≤B) : c=i := by
  have b := q.2 c n (h.2.1 _ _ p.1 l)
  unfold Before at b
  have r := p.2 i m (g.2.1 _ _ q.1 (by omega))
  unfold Before at r
  omega

theorem sameID (h : StableBelow H G w B a) (g : StableBelow G H w B a)
    (p : Best H w c n) (q : Best G w i m) : c=i := by
  by_cases t : c=a
  · by_cases u : i=a
    · exact t.trans u.symm
    exact (low g h q p (g.2.2 _ _ q.1 u)).symm
  exact low h g p q (h.2.2 _ _ p.1 t)

theorem pass (h : StableBelow H G w B a) (g : StableBelow G H w B a)
    (p : Picks H w i) : Picks G w i := by
  obtain ⟨l,n,b⟩ := p
  obtain ⟨_,r⟩ := h.1 _ _ b.1
  obtain ⟨c,m,q⟩ := attain r
  exact ⟨l,m,(sameID h g b q).symm ▸ q⟩

theorem stable (q : Legal Visible E) (s : Separate Visible (chain k) E)
    (t : Fits d E.fresh) (l : w.length*d<k) :
    StableBelow (Path E (chain k)) (Path E (chain j)) w (w.length*d) 1 := by
  refine ⟨?_,fun _ _ p b => cheap _ p (Nat.lt_of_le_of_lt b l),
    fun _ _ p e => small q s p e t⟩
  intro c n p
  obtain ⟨m,y,_⟩ := shift j p
  exact ⟨m,y⟩

#print axioms low
#print axioms sameID
#print axioms pass
#print axioms stable
end HistoryLong
end Envelope
