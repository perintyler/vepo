import RepeatHorizon
namespace Envelope
namespace ForkRepeat
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label
variable {r : Nat}

def ask (s : Domain ids B i h) (l : B≤T) : Question ids T := by
  let w := marks ids T i h
  refine ⟨make ids w T,trial ids T (more ids i h),ForkLadder.legal,ForkLadder.late,fits (params s l).1,?_⟩
  have := ForkPool.many s.many
  simp only [trial,List.length_append,ForkLadder.upper,List.length_map]
  omega

noncomputable def sense (s : Domain ids B i h) (l : B≤T) : ForkDual.Sense ids T := by
  classical
  let w := marks ids T i h
  refine ⟨ask s l,fun es => decide (verdict ids w T i (more ids i h) (expose ids es)),?_⟩
  intro es gs p
  apply Bool.eq_iff_iff.mpr
  rw [decide_eq_true_eq,decide_eq_true_eq]
  exact and_congr (p.2.1 i) (p.2.2 i)

theorem attains (s : Domain ids B i h) (l : B≤T) :
    ForkExit.decides (sense s l) B i h ∧
    (sense s l).ask.word.eraseDups.length=2*ids.length ∧
    (sense s l).ask.word.length=(more ids i h+2)*ids.length := by
  constructor
  · intro es p
    classical
    simpa [sense] using classify p.2 s l (fitsOfSmall p.1)
  exact ⟨by change (trial ids T (more ids i h)).eraseDups.length=_
            rw [distinctTrial s.clean]
            simp [ForkLadder.raw,middle,ForkLadder.upper];omega,trialLength⟩

theorem price (s : Space ids B i h z j) (l : B≤T) :
    ((∃ r : ForkDual.Sense ids T, ForkExit.decides r B i h ∧ r.ask.word.eraseDups.length≤n) ↔
      2*ids.length≤n) ∧
    ((∃ q : Question ids T, ForkExit.separates q B i h ∧ q.word.eraseDups.length≤n) ↔
      2*ids.length≤n) := by
  have a : B≤T := by omega
  have b : (∃ r : ForkDual.Sense ids T, ForkExit.decides r B i h ∧ r.ask.word.eraseDups.length≤n) →
      ∃ q : Question ids T, ForkExit.separates q B i h ∧ q.word.eraseDups.length≤n := by
    rintro ⟨_,f,e⟩
    exact ⟨_,ForkExit.tested s.toDomain a f,e⟩
  have c : (∃ q : Question ids T, ForkExit.separates q B i h ∧ q.word.eraseDups.length≤n) →
      2*ids.length≤n := by
    rintro ⟨_,p,t⟩
    exact Nat.le_trans (ForkExit.positions s l p).1 t
  have d : 2*ids.length≤n →
      ∃ r : ForkDual.Sense ids T, ForkExit.decides r B i h ∧ r.ask.word.eraseDups.length≤n := by
    obtain ⟨v,t,_⟩ := attains s.toDomain a
    exact fun _ => ⟨_,v,by omega⟩
  exact ⟨⟨c ∘ b,d⟩,⟨c,b ∘ d⟩⟩

#print axioms price
#print axioms attains
end ForkRepeat
end Envelope
