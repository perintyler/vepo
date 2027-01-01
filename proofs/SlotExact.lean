import SlotLimit
namespace Envelope
namespace ForkSlots
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}

theorem attains (s : Domain ids B i h) (l : B≤T) :
    ForkExit.decides (ForkLadder.sense (shrink s l) T) B i h ∧
      (ForkLadder.sense (shrink s l) T).ask.word.length=price ids i h T :=
  ⟨good s l,(ForkLadder.attains (shrink s l) l).2⟩

theorem exactPrice (s : Space ids B i h z j) (l : B≤T) :
    ((∃ r : ForkDual.Sense ids T, ForkExit.decides r B i h ∧ r.ask.word.length≤n) ↔
      price ids i h T≤n) ∧
    ((∃ q : Question ids T, ForkExit.separates q B i h ∧ q.word.length≤n) ↔
      price ids i h T≤n) := by
  have a : (∃ r : ForkDual.Sense ids T, ForkExit.decides r B i h ∧ r.ask.word.length≤n) →
      ∃ q : Question ids T, ForkExit.separates q B i h ∧ q.word.length≤n := by
    rintro ⟨_,f,e⟩
    exact ⟨_,ForkExit.tested s.toDomain l f,e⟩
  have b : (∃ q : Question ids T, ForkExit.separates q B i h ∧ q.word.length≤n) →
      price ids i h T≤n := by
    rintro ⟨_,p,t⟩
    exact Nat.le_trans (required s l p) t
  have c : price ids i h T≤n →
      ∃ r : ForkDual.Sense ids T, ForkExit.decides r B i h ∧ r.ask.word.length≤n := by
    obtain ⟨v,t⟩ := attains s.toDomain l
    exact fun _ => ⟨_,v,by omega⟩
  exact ⟨⟨b ∘ a,c⟩,⟨b,a ∘ c⟩⟩

theorem fixed (s : Space ids B i h z j) (l : B≤T) (f : T-ids.length≤h) :
    price ids i h T=price ids i (T-ids.length) T ∧ 2*ids.length≤price ids i h T ∧
    price ids i h T≤max (2*ids.length) T := by
  have := size s.toDomain l
  unfold price ForkLadder.width ForkLadder.depth capacity
  split <;> omega

#print axioms attains
#print axioms exactPrice
#print axioms fixed
end ForkSlots
end Envelope
