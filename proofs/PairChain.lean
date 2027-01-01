import PairLower
namespace Envelope
namespace HistoryPairProbe
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine
variable {F f D : Nat → Nat} {C : Nat} {U : Extension}

def test (B x y : Nat) (w : Word) : Extension where
  fresh i := i=B ∨ i∈w
  parents i := if i=B then [y,w.headD x] else [HistoryLine.parent x i w]

theorem linked (a : w.Nodup) (b : B∉w) : Linked (test B x y w) x w := by
  apply HistoryLine.build a
  intro i t
  exact ⟨.inr t,ite_eq_right (show i≠B from fun e => b (e ▸ t))⟩

theorem narrow : Prune.Narrow (test B x y w) 2 := by
  intro i _
  simp only [test]
  split <;> simp

theorem legal (a : w.Nodup) (b : B∉w) (z : x∉w) (p : I x) (q : I y) :
    Legal I (test B x y w) := by
  obtain ⟨⟨j,t⟩,rank,g⟩ := HistoryOldPadding.legal a p z
  obtain ⟨k,r⟩ := Leaves.ceiling rank j
  refine ⟨⟨B+j+1,?_⟩,fun i => if i=B then k else rank i,?_⟩
  · rintro i (rfl|m)
    · omega
    have := t i m
    omega
  rintro i (rfl|m) u l
  · simp [test] at l
    rcases l with rfl|rfl
    · exact .inl q
    cases w with
    | nil => exact .inl p
    | cons v w =>
      have e : v∈v::w := by simp
      have h : v≠i := fun z => b (z ▸ e)
      exact .inr ⟨.inr e,by simp [h];exact r v (t v e)⟩
  have e : i≠B := fun z => b (z ▸ m)
  simp only [test,ite_eq_right e] at l
  rcases g i m u l with h|⟨f,s⟩
  · exact .inl h
  have ne : u≠B := fun e => b (e ▸ (show u∈w from f))
  exact .inr ⟨.inr f,by simp [ne,e,s]⟩

#print axioms linked
#print axioms narrow
#print axioms legal
end HistoryPairProbe
end Envelope
