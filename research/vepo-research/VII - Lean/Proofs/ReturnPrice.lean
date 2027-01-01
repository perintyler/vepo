import ReturnSense
namespace Envelope
namespace ForkReturn
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}
open ForkExit ForkSlots ForkWeight ForkSkew

theorem testedAll (s : Domain ids B i h) (l : B≤T) {r : ForkDual.Sense ids T}
    (d : decideOn (allowed ids i h T) r B i) : tests r.ask B i h := by
  intro es a p e
  obtain ⟨u,v⟩ := baseline s l
  apply p
  rw [←d es a,←r.faithful _ _ (ForkExit.erase e)]
  exact (d _ (includes u).1).mpr v

theorem transfer (s : Space ids B i h z j) (l : B≤T)
    (w : ∃ r : ForkDual.Sense ids T, decideOn (allowed ids i h T) r B i ∧
      withinBudget r.ask (minimumLength ids i (ForkSlots.capacity ids h T+1))) :
    ((∃ r : ForkDual.Sense ids T, decideOn (allowed ids i h T) r B i ∧ withinBudget r.ask n) ↔
      minimumLength ids i (ForkSlots.capacity ids h T+1)≤n) ∧
    ((∃ q : Question ids T, tests q B i h ∧ withinBudget q n) ↔
      minimumLength ids i (ForkSlots.capacity ids h T+1)≤n) := by
  have a : (∃ r : ForkDual.Sense ids T, decideOn (allowed ids i h T) r B i ∧ withinBudget r.ask n) →
      ∃ q : Question ids T, tests q B i h ∧ withinBudget q n := by
    rintro ⟨r,p,t⟩
    exact ⟨_,testedAll s.toDomain l p,t⟩
  have b : (∃ q : Question ids T, tests q B i h ∧ withinBudget q n) →
      minimumLength ids i (ForkSlots.capacity ids h T+1)≤n := by
    rintro ⟨q,p,f,g⟩
    exact Nat.le_trans (bound (q:=q) (z:=z) (j:=j) ⟨s,l,restrict p,f⟩ p) g
  have c : minimumLength ids i (ForkSlots.capacity ids h T+1)≤n →
      ∃ r : ForkDual.Sense ids T, decideOn (allowed ids i h T) r B i ∧ withinBudget r.ask n := by
    obtain ⟨r,p,f,g⟩ := w
    exact fun e => ⟨r,p,f,Nat.le_trans g e⟩
  exact ⟨⟨b ∘ a,c⟩,⟨b,a ∘ c⟩⟩


theorem optimal (s : Space ids B i h z j) (l : B≤T) :
    ((∃ r : ForkDual.Sense ids T, decideOn (allowed ids i h T) r B i ∧ withinBudget r.ask n) ↔
      minimumLength ids i (ForkSlots.capacity ids h T+1)≤n) ∧
    ((∃ q : Question ids T, tests q B i h ∧ withinBudget q n) ↔
      minimumLength ids i (ForkSlots.capacity ids h T+1)≤n) := by
  have u : Domain ids B i (ForkSlots.capacity ids h T+1) := {s.toDomain with slots:=by omega}
  obtain ⟨r,f,d,g⟩ := template u l (allowed ids i h T) fun _ p => ⟨p.2,(eitherBound s.toDomain l p).1⟩
  exact transfer s l ⟨r,f,Nat.le_of_eq d,Nat.le_of_eq g⟩

#print axioms testedAll
#print axioms optimal
end ForkReturn
end Envelope
