import WeightPrice
namespace Envelope
namespace ForkWeight
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}
open ForkExit

def withinBudget (q : Question ids T) (n : Nat) :=
  q.word.eraseDups.length≤2*ids.length ∧ q.word.length≤n

theorem transfer (s : Space ids B i h z j) (l : B≤T)
    (w : ∃ r : ForkDual.Sense ids T, decides r B i h ∧
      withinBudget r.ask (minimumLength ids i (ForkSlots.capacity ids h T))) :
    ((∃ r : ForkDual.Sense ids T, decides r B i h ∧ withinBudget r.ask n) ↔
      minimumLength ids i (ForkSlots.capacity ids h T)≤n) ∧
    ((∃ q : Question ids T, separates q B i h ∧ withinBudget q n) ↔
      minimumLength ids i (ForkSlots.capacity ids h T)≤n) := by
  have a : (∃ r : ForkDual.Sense ids T, decides r B i h ∧ withinBudget r.ask n) →
      ∃ q : Question ids T, separates q B i h ∧ withinBudget q n := by
    rintro ⟨r,p,t⟩
    exact ⟨_,tested s.toDomain l p,t⟩
  have b : (∃ q : Question ids T, separates q B i h ∧ withinBudget q n) →
      minimumLength ids i (ForkSlots.capacity ids h T)≤n := by
    rintro ⟨q,p,f,g⟩
    exact Nat.le_trans (bound (q:=q) (z:=z) (j:=j) ⟨s,l,p,f⟩) g
  have c : minimumLength ids i (ForkSlots.capacity ids h T)≤n →
      ∃ r : ForkDual.Sense ids T, decides r B i h ∧ withinBudget r.ask n := by
    obtain ⟨r,p,f,g⟩ := w
    exact fun e => ⟨r,p,f,Nat.le_trans g e⟩
  exact ⟨⟨b ∘ a,c⟩,⟨b,a ∘ c⟩⟩

theorem uniformPrice (s : Space ids B i h z j) (l : B≤T)
    (p : uniform ids i (ForkSlots.capacity ids h T)) :
    ((∃ r : ForkDual.Sense ids T, decides r B i h ∧ withinBudget r.ask n) ↔
      minimumLength ids i (ForkSlots.capacity ids h T)≤n) ∧
    ((∃ q : Question ids T, separates q B i h ∧ withinBudget q n) ↔
      minimumLength ids i (ForkSlots.capacity ids h T)≤n) := by
  obtain ⟨r,f,g⟩ := witness s.toDomain l
  exact transfer s l ⟨_,r,Nat.le_of_eq f,Nat.le_of_eq (g.trans (matchesLength p))⟩

#print axioms transfer
#print axioms uniformPrice
end ForkWeight
end Envelope
