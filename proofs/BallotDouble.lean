import BallotPolicy
namespace Envelope
namespace Ballot
open Prune Leaves Attached Routed
variable {I : Nat → Prop} {H G : Row} {B K s a x y z c n k m T : Nat} {w : Word} {E : Extension}

theorem double (p : Best H w c n) : Best H (w++w) c (n+n) := by
  refine ⟨Residual.sumAppend.mpr ⟨_,_,p.1,p.1,rfl⟩,fun d m y => ?_⟩
  obtain ⟨j,k,u,v,rfl⟩ := Residual.sumAppend.mp y
  have := p.2 d j u
  have := p.2 d k v
  unfold Before at *
  omega

theorem halve (p : Best H (w++w) c n) : ∃ k, Best H w c k ∧ n=k+k := by
  obtain ⟨j,k,u,v,rfl⟩ := Residual.sumAppend.mp p.1
  obtain ⟨d,m,t⟩ := attain u
  obtain ⟨e,f⟩ := unique p (double t)
  exact ⟨m,e.symm ▸ t,f⟩

theorem clone (r : Room I E B K) (h : Bound I H B) (o : Over (Vis I E) w)
    (l : 2≤w.length) (p : Rule T c) :
    Chooses p (Path (grow E K w) H) (tips K w) ↔ Chooses p (Path E H) w := by
  constructor
  · rintro ⟨n,u,v⟩
    obtain ⟨m,y,e⟩ := (shifted r h o l).mp u
    refine ⟨m,y,fun d k t => ?_⟩
    have := v d _ ((shifted r h o l).mpr ⟨_,t,rfl⟩)
    rcases this with a|⟨a,b⟩
    · exact .inl (by omega)
    exact .inr ⟨by omega,b⟩
  rintro ⟨n,u,v⟩
  refine ⟨n+w.length,(shifted r h o l).mpr ⟨_,u,rfl⟩,fun d k t => ?_⟩
  obtain ⟨m,y,e⟩ := (shifted r h o l).mp t
  have := v d m y
  rcases this with a|⟨a,b⟩
  · exact .inl (by omega)
  exact .inr ⟨by omega,b⟩

#print axioms halve
#print axioms clone
end Ballot
end Envelope
