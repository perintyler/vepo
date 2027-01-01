import WeightBound
namespace Envelope
namespace ForkWeight
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}
open ForkExit

def uniform (ids : Word) (i C : Nat) :=
  C≤ids.length ∨ ForkHorizon.Last ids i ∨ ∀ y∈ids, i<y

theorem matchesLength (p : uniform ids i h) :
    (ForkRepeat.more ids i h+2)*ids.length=minimumLength ids i h := by
  unfold minimumLength ForkRepeat.more ForkLadder.width ForkLadder.depth
  by_cases cap : ids.length<h
  · rw [ite_eq_left cap]
    rcases p with e|e|e
    · omega
    · have n : later ids i=[] := by
        apply List.eq_nil_iff_forall_not_mem.mpr
        intro y g
        obtain ⟨v,f⟩ := List.mem_filter.mp g
        have := e _ v
        have := of_decide_eq_true f
        omega
      rw [n,ite_eq_left (ForkLadder.earlyLaw.mpr e),List.length_nil,Nat.add_zero,Nat.mul_comm]
      congr 1
      omega
    have v : later ids i=ids := List.filter_eq_self.mpr fun _ g => decide_eq_true (e _ g)
    rw [v]
    by_cases d : ids=[]
    · simp [d]
    obtain ⟨x,u⟩ := List.exists_mem_of_ne_nil _ d
    have f : ¬ForkLadder.early ids i=true := fun g => Nat.lt_asymm (e _ u) (ForkLadder.earlyLaw.mp g _ u)
    rw [ite_eq_right f,←Nat.mul_succ,Nat.mul_comm]
    congr 1
    omega
  have b : max ids.length (if ForkLadder.early ids i then h-1 else h)=ids.length := by
    split <;> omega
  rw [b,Nat.sub_self,ite_eq_right cap]

theorem witness (s : Domain ids B i h) (l : B≤T) :
    let u := ForkSlots.shrink s l
    decides (ForkRepeat.sense u l) B i h ∧
      (ForkRepeat.sense u l).ask.word.eraseDups.length=2*ids.length ∧
      (ForkRepeat.sense u l).ask.word.length=(ForkRepeat.more ids i (ForkSlots.capacity ids h T)+2)*ids.length := by
  intro u
  refine ⟨?_,(ForkRepeat.attains u l).2⟩
  intro es p
  classical
  have b : Bound (visible ids) (expose ids (ForkSlots.inside es T)) T :=
    by rw [ForkSlots.exposeInside p.2];exact p.2
  have t := ForkRepeat.classify b u l (ForkSlots.fits s l (fitsOfSmall p.1))
  rw [ForkSlots.exposeInside p.2,member u,ForkSlots.exposeInside p.2,←member s] at t
  simpa [ForkRepeat.sense] using t

#print axioms matchesLength
#print axioms witness
end ForkWeight
end Envelope
