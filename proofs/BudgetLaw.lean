import BudgetSplit
namespace Envelope
namespace HistoryCaps
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {B d k m i j n a b c x y z t : Nat}

theorem reverse (s : SameAt I H G d m) : SameAt I G H d m := by
  intro E l g h v o t
  obtain ⟨a,b,c⟩ := s E l h g v o t
  exact ⟨a.symm,fun _ => (b _).symm,fun _ => (c _).symm⟩

theorem recover (h : Bound I H B) (g : Bound I G B) (s : SameAt I H G d m)
    (a : 2≤d) (o : Over I w) (r : 2≤w.length) (f : Fits d m w)
    (p : Best H w c n) : Best G w c n := by
  obtain ⟨u,q,t⟩ := upper h g s a o r f p
  obtain ⟨v,l,b⟩ := upper g h (reverse s) a o r f q
  have := (unique p l).2
  exact (show u=n by omega) ▸ q

/-- Count distinct queried labels and all positions. Extension size is unrestricted. -/
theorem law (h : Bound I H B) (g : Bound I G B) (a : 2≤d) (b : 2≤m) :
    SameAt I H G d m ↔ Leaves.ReachEq I H G ∧ PureAt I H G d m := by
  refine ⟨fun s => ⟨?_,?_⟩,fun z => sufficesTo z.1 z.2⟩
  · intro x y ix iy
    apply Classical.byContradiction
    intro no
    obtain ⟨f,u,v,_,o,e⟩ := Duel.exposeReach h g ix iy no
    exact e (s _ f u v _ o ⟨Nat.le_trans (MaxKey.dedupSub _).length_le a,b⟩).1
  intro w o r f c n
  exact ⟨recover h g s a o r f,recover g h (reverse s) a o r f⟩

#print axioms recover
#print axioms law
end HistoryCaps
end Envelope
