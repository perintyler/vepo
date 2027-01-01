import UnaryLeast
namespace Envelope
namespace HistoryUnarySolve
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases
variable {F f : Nat → Nat} {A C D : Word}

def shortcut (d k : Nat) (T S : List Word) :=
  (HistorySolver.tests k S).all fun v => T.any fun u => candidate d u v

theorem shortcutNecessary (h : Transfer d k 1 1 (listed T) (listed S)) :
    shortcut d k T S=true := by
  apply List.all_eq_true.mpr
  intro v p
  have a := (HistorySolver.listLaw k S).1 v p
  obtain ⟨u,b,c⟩ := HistoryMutual.necessary h v a
  exact List.any_eq_true.mpr ⟨u,b,(candidateLaw a.1).mpr c⟩

def three : List Word := [[0,1,2]]

theorem exampleTests :
    shortcut 0 3 three three=true ∧ shortcut 1 3 three three=true ∧
    miss 0 3 three three=some [0,0,1] ∧ miss 1 3 three three=some [0,1] ∧
    check 2 3 three three=true := by
  decide +kernel

theorem threeLaw : Transfer d 3 1 1 (listed three) (listed three) ↔ 2≤d := by
  constructor
  · intro t
    apply Nat.le_of_not_gt
    intro b
    have g := HistoryUnarySolve.noneLaw.mpr (grow (show d≤1 by omega) t)
    rw [exampleTests.2.2.2.1] at g
    contradiction
  exact fun l => grow l (HistoryUnarySolve.law.mp exampleTests.2.2.2.2)

theorem counterexample :
    shortcut 1 3 three three=true ∧ ¬Transfer 1 3 1 1 (listed three) (listed three) :=
  ⟨exampleTests.2.1,fun p => Nat.not_succ_le_self 1 (threeLaw.mp p)⟩

#print axioms shortcutNecessary
#print axioms exampleTests
#print axioms threeLaw
#print axioms counterexample
end HistoryUnarySolve
end Envelope
