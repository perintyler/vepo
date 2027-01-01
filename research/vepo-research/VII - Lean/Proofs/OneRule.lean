import OneScore
namespace Envelope
namespace ForkOne
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

def Hard (ids : Word) (B i h : Nat) := ∃ x j, Space ids B i h x j

theorem rule (s : Domain ids B i h) (z : ¬Hard ids B i h)
    (l : hs.length<h) (p : Covers ids es (i::hs)) :
    linkRule ids (expose ids es) i ↔ Direct (visible ids) (expose ids es) i := by
  constructor
  · rintro ⟨a,b⟩
    refine ⟨a,?_⟩
    intro x y u v d c t f g
    apply Nat.le_of_not_gt
    intro e
    have q : c∈hs := by
      have k : c∈i::hs := by
        have r := f.2
        cases r with
        | step h m =>
          cases h with
          | start => exact p _ _ m t
      exact (List.mem_cons.mp k).resolve_left (Nat.ne_of_lt e)
    have r := List.length_pos_of_mem q
    apply Nat.not_le_of_gt e (b c t ?_)
    intro j w
    by_cases h : x=j
    · exact h ▸ f
    by_cases k : y=j
    · exact k ▸ g
    exact (z ⟨j,c,s,by omega,e,t,w,x,u,y,v,h,k,d⟩).elim
  intro a
  obtain ⟨x,y,u,v,d⟩ := s.many
  exact ⟨a.1,fun c t b => a.2 x y u v d c t (b _ u) (b _ v)⟩

theorem horizonOne (s : Domain ids B i h) (z : ¬Hard ids B i h)
    (l : hs.length<h) (p : Covers ids es (i::hs)) (a : ids⊆w) (u : w.Nodup) :
    accepts ids w (expose ids es) i ↔
      Through (visible ids) (expose ids es) (row (visible ids) B i) (w.length+1) := by
  obtain ⟨x,_,f,_,_⟩ := s.many
  have e := List.length_pos_of_mem (a f)
  rw [law unit s.many s.invisible s.clean a u,rule s z l p,
    ForkClass.criterion unit s.many s.invisible s.pos (by omega)]

#print axioms rule
#print axioms horizonOne
end ForkOne
end Envelope
