import ParetoLaw
namespace Envelope
namespace ForkPareto
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label ForkRepeat ForkWeight ForkReturn
variable {r : Nat}

def ask (s : Domain ids B i h) (T : Nat) : Question ids T := by
  let w := marks ids T i h
  refine ⟨make ids w T,inputs ids T (more ids i h),ForkLadder.legal,ForkLadder.late,fun _ f => ForkLadder.over _ (fits tagged f),?_⟩
  have := ForkPool.many s.many
  simp only [inputs,ForkLadder.raw,middle,List.length_append,ForkLadder.upper,List.length_map]
  omega

noncomputable def sense (s : Domain ids B i h) (T : Nat) : ForkDual.Sense ids T := by
  classical
  let w := marks ids T i h
  refine ⟨ask s T,fun es => decide (verdict ids w T i (more ids i h) (expose ids es)),?_⟩
  intro es gs p
  apply Bool.eq_iff_iff.mpr
  rw [decide_eq_true_eq,decide_eq_true_eq]
  exact and_congr (p.2.1 i) (p.2.2 i)


def cheap (ids : Word) (i k : Nat) := ids.length+ForkLadder.width ids i k

theorem counts (b : Below (visible ids) T) (d : ids.Nodup) :
    (inputs ids T (more ids i k)).eraseDups.length=2*ids.length+min (more ids i k) 1 ∧
    (inputs ids T (more ids i k)).length=cheap ids i k := by
  rw [erase b d]
  have v : ids.length≤ForkLadder.width ids i k := by unfold ForkLadder.width;omega
  simp [inputs,ForkLadder.raw,middle,ForkLadder.upper,tops,cheap,more]
  omega

theorem template (s : Domain ids B i k) (l : B≤T) (F : Edges → Prop)
    (p : ∀ es, F es → Bound (visible ids) (expose ids es) T ∧ detects ids es i k) :
    ∃ r : ForkDual.Sense ids T, decideOn F r B i ∧
      r.ask.word.eraseDups.length≤2*ids.length+1 ∧ r.ask.word.length=cheap ids i k := by
  have b : Below (visible ids) T := fun _ v => Nat.lt_of_lt_of_le (s.low _ v) l
  obtain ⟨a,c⟩ := counts (k:=k) (i:=i) b s.clean
  refine ⟨sense s T,?_,?_,c⟩
  · intro es e
    classical
    simpa [sense] using sufficesAt s l (p _ e).1 (p _ e).2
  exact Nat.le_trans (Nat.le_of_eq a) (Nat.add_le_add_left (Nat.min_le_right _ _) _)

#print axioms counts
#print axioms template
end ForkPareto
end Envelope
