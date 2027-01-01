import CountThin
namespace Envelope
namespace HistoryCounts
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistoryKCost

def tests (k d : Nat) : List Word :=
  if min k d<2 then [] else if d≤k then [List.range d] else thin (candidates k d)

def price (k d : Nat) := (tests k d).length

theorem reps (k d : Nat) : Reps k d (tests k d) := by
  unfold tests
  split
  · next h => exact zero h
  · next t =>
    split
    · next h => exact single (by omega) h
    · next h =>
      have c := candidate (k:=k) (d:=d) (by omega) (by omega)
      have z := packed (S:=candidates k d) (fun w p => (c w p).1)
      refine ⟨fun i p => c i (z.incl p),z.unique,z.apart,?_⟩
      intro v p
      obtain ⟨x,q,r⟩ := enough (by omega) p
      obtain ⟨u,b,g⟩ := z.all x q
      have a := (c u (z.incl b)).1
      have m := (c x q).1
      have f := (congruent a m).mpr g
      have y := (congruent m p.1).mpr r
      exact ⟨u,b,(congruent a p.1).mp ⟨compose f.1 y.1,compose y.2 f.2⟩⟩

open HistoryBinary

def Feasible (k : Nat) (w : Word) (n : Nat) :=
  ∃ (X : Type) (test : X → Word → Prop) (A : Transcript.Tree X Bool Bool),
    Decision k (One w) test A ∧ Limit test A n

theorem law (a : Uniform w) (e : width w=d) (k n : Nat) :
    (Decision k (One w) checkPair (plan (tests k d)) ∧
     Limit checkPair (plan (tests k d)) (price k d)) ∧
    (Feasible k w n ↔ price k d≤n) := by
  simp only [Feasible,uniformDecision a e]
  exact ⟨(cost (reps k d) n).1,(cost (reps k d) n).2.2⟩

theorem exactPrice (k d n : Nat) :
    Feasible k (List.range d) n ↔ price k d≤n := (cost (reps k d) n).2.2

#print axioms reps
#print axioms law
#print axioms exactPrice
end HistoryCounts
end Envelope
