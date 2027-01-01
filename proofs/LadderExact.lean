import LadderPrice
namespace Envelope
namespace ForkLadder
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open Label
variable {r : Label}

def ask (s : Domain ids B i h) (T : Nat) : Question ids T := by
  let w := tags ids T (depth ids i h)
  refine ⟨make ids w T,raw ids w T,legal,late,over,?_⟩
  have := ForkPool.many s.many
  simp [raw,middle,upper]
  omega

noncomputable def sense (s : Domain ids B i h) (T : Nat) : ForkDual.Sense ids T := by
  classical
  let w := tags ids T (depth ids i h)
  refine ⟨ask s T,fun es => decide (test ids w T i (expose ids es)),?_⟩
  intro es gs p
  apply Bool.eq_iff_iff.mpr
  rw [decide_eq_true_eq,decide_eq_true_eq]
  exact and_congr (p.2.1 i) (p.2.2 i)

theorem attains (s : Domain ids B i h) (l : B≤T) :
    ForkExit.decides (sense s T) B i h ∧
    (sense s T).ask.word.length=ids.length+width ids i h := by
  constructor
  · intro es p
    classical
    simpa [sense] using classify s l (fitsOfSmall p.1) p.2
  have b : Below (visible ids) T := fun x v => Nat.lt_of_lt_of_le (s.low x v) l
  simp [sense,ask,raw,middle,upper,width,(tagsLaw (k:=depth ids i h) s.clean b).2.2]

theorem price (s : Space ids B i h z j) (l : B+(h-1)≤T) :
    ((∃ r : ForkDual.Sense ids T, ForkExit.decides r B i h ∧ r.ask.word.length≤n) ↔
      ids.length+width ids i h≤n) ∧
    ((∃ q : Question ids T, ForkExit.separates q B i h ∧ q.word.length≤n) ↔
      ids.length+width ids i h≤n) := by
  have a : B≤T := by omega
  have b : (∃ r : ForkDual.Sense ids T, ForkExit.decides r B i h ∧ r.ask.word.length≤n) →
      ∃ q : Question ids T, ForkExit.separates q B i h ∧ q.word.length≤n := by
    rintro ⟨_,f,e⟩
    exact ⟨_,ForkExit.tested s.toDomain a f,e⟩
  have c : (∃ q : Question ids T, ForkExit.separates q B i h ∧ q.word.length≤n) →
      ids.length+width ids i h≤n := by
    rintro ⟨_,p,t⟩
    exact Nat.le_trans (required s l p) t
  have d : ids.length+width ids i h≤n →
      ∃ r : ForkDual.Sense ids T, ForkExit.decides r B i h ∧ r.ask.word.length≤n := by
    obtain ⟨v,t⟩ := attains s.toDomain a
    exact fun _ => ⟨_,v,by omega⟩
  exact ⟨⟨c ∘ b,d⟩,⟨c,b ∘ d⟩⟩

#print axioms attains
#print axioms price
end ForkLadder
end Envelope
