import CausalTrace
namespace Envelope
namespace HistoryCausal
open HistoryFrontierTags Cache Cache.Residence Cache.Causal HistoryResidence
variable {X K E : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {I : Nat → Prop} {B : Nat} {Y Z : Type} (P : Panel I B X Y Z)
  {L : List (Joint.History I B)} {n : Nat}
  {s : Cap (HistoryFrontierTags.Entry L)} {d : Cap (Joint.Code X Y Z)}

theorem bounded (b : 1≤n) (m : ∀ a∈L, Bad P a → Earlier P.base a) :
    Online n E s d (encodeEntry P) ∧ Window P n E s d ↔
      Covers P L ∧ Room n s d (encodeEntry P) := by
  rw [Cache.Causal.law,HistoryResidence.bounded P b m]
  exact ⟨fun h => ⟨h.2.1,h.1⟩,fun h => ⟨h.2,h.1,offline h.2⟩⟩

theorem law (m : ∀ a∈L, Bad P a → Earlier P.base a) :
    Universal E s d (encodeEntry P) ∧ Replay P E s d ↔
      Covers P L ∧ AllFit s d (encodeEntry P) := by
  rw [Cache.Causal.allLaw,HistoryResidence.law P m]
  refine ⟨fun h => ⟨h.2.1,h.1⟩,?_⟩
  rintro ⟨c,h⟩
  refine ⟨h,c,?_⟩
  intro l v
  exact offline (n:=2*l.length) (fun k u _ => h k u) _ v (Nat.le_refl _)

#print axioms bounded
#print axioms law
end HistoryCausal
end Envelope
