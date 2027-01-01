import ExitQuestion
namespace Envelope
namespace ForkExit
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}

def both (ids : Word) (B i j a b : Nat) := graph ids B i ++ [(a,j),(b,j)]

theorem plus : (x,c)∈both ids B i j a b ↔
    (x,c)∈graph ids B i ∨ (x=a ∨ x=b) ∧ c=j := by
  simp [both]
  grind

theorem normal : shape ids (graph ids B i) i j := by
  intro a b e
  obtain ⟨_,v,m⟩ := RankedFork.edge.mp e
  exact ⟨v,.inl m⟩

theorem paired (u : a∈ids) (v : b∈ids) : shape ids (both ids B i j a b) i j := by
  intro x c e
  rcases plus.mp e with e|⟨rfl|rfl,rfl⟩
  · exact normal _ _ e
  · exact ⟨u,.inr rfl⟩
  exact ⟨v,.inr rfl⟩

theorem badPair (s : Space ids B i h z j) (u : a∈ids) (v : b∈ids) (d : a≠b) :
    ¬InClass ids B i (both ids B i j a b) := by
  intro g
  have p := ((common unit s.many s.invisible s.pos).mp ((member s.toDomain).mp g)).1
  exact Nat.not_le_of_gt s.early (p.2 a b u v d j s.free
    ⟨u,.step .start (plus.mpr (.inr ⟨.inl rfl,rfl⟩))⟩
    ⟨v,.step .start (plus.mpr (.inr ⟨.inr rfl,rfl⟩))⟩)

theorem across (s : Space ids B i h z j) (hx : x∈ids) : Space ids B i h x j := by
  obtain ⟨p,a,u,b,v,r,t,d⟩ := s.three
  refine ⟨s.toDomain,s.spare,s.early,s.free,hx,?_⟩
  by_cases k : a=x
  · subst a
    exact ⟨z,p,b,v,Ne.symm r,Ne.symm d,Ne.symm t⟩
  by_cases m : b=x
  · subst b
    exact ⟨a,u,z,p,k,Ne.symm t,r⟩
  exact ⟨a,u,b,v,k,m,d⟩

theorem outside (s : Space ids B i h z j) (a b : Nat) :
    ∃ x∈ids, x≠a ∧ x≠b := by
  obtain ⟨p,x,u,y,v,r,t,d⟩ := s.three
  by_cases k : z≠a ∧ z≠b
  · exact ⟨z,p,k⟩
  by_cases m : x≠a ∧ x≠b
  · exact ⟨x,u,m⟩
  exact ⟨y,v,by omega⟩

#print axioms badPair
#print axioms across
end ForkExit
end Envelope
