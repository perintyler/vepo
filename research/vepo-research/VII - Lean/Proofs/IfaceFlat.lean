import IfaceCore
namespace Envelope
namespace HistoryInterface
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth

theorem selfWin (r : UnitRows I H) (p : I x) (l : 0<n) :
    Best H (List.replicate n x) x 0 := by
  refine ⟨repeated r p n,?_⟩
  intro y m s
  by_cases t : x=y
  · unfold Before;omega
  exact .inl (Nat.lt_of_lt_of_le l (penalty r t _ s))

theorem constant (r : UnitRows I H) (s : UnitRows I G) (o : Over I w)
    (l : 0<w.length) (m : ¬Mixed w) : Exact H G w := by
  obtain ⟨x,p⟩ := List.exists_mem_of_ne_nil w (by intro h;subst w;simp at l)
  have e : w=List.replicate w.length x := List.eq_replicate_iff.mpr
    ⟨rfl,fun y q => Classical.byContradiction fun t => m ⟨y,q,x,p,t⟩⟩
  have a := selfWin r (o x p) l
  have b := selfWin s (o x p) l
  rw [e]
  intro c n
  constructor
  · intro t
    obtain ⟨rfl,rfl⟩ := unique t a
    exact b
  intro t
  obtain ⟨rfl,rfl⟩ := unique t b
  exact a

theorem recover (h : Bound I H B) (g : Bound I G B)
    (r : UnitRows I H) (s : UnitRows I G) (saw : Agree Q I H G)
    (c : CoversAt k Q P) (t : Targets k P v) :
    Leaves.ReachEq I H G ∧ Scores I H G v := by
  have b := (capTarget.mpr c) I H G B h g r s saw
  exact extracted h g b ⟨t.1,v,t,.inl rfl⟩

#print axioms selfWin
#print axioms constant
#print axioms recover
end HistoryInterface
end Envelope
