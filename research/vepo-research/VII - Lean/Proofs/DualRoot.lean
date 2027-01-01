import DualPath
namespace Envelope
namespace ForkDual
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

theorem highMid (g : Bound (visible ids) H T) (p : x∈ids) (b : T≤c)
    (s : Path (build ids w T) H (mid T x) c n) :
    (c=mid T x ∧ n=0) ∨ (c=arm T x ∧ n=1) ∨ (c=T ∧ n=2) := by
  rcases (viaMid g p).mp s with a|a|a|⟨_,h,_⟩
  · exact .inl a
  · exact .inr (.inl a)
  · exact .inr (.inr a)
  exact (Nat.not_le_of_gt (g.row _ _ _ h).2 b).elim

theorem uniqueRoot (g : Bound (visible ids) H T) (m : Many (visible ids))
    (a : ids⊆w) (b : T≤c)
    (s : Sum (Path (build ids w T) H) (upper w T) c n) : c=T := by
  have test : ∀ x∈w, c=top T x ∨ c=T ∨ ∃ y∈ids, y≠x ∧ (c=mid T y ∨ c=arm T y) := by
    intro x v
    obtain ⟨_,p,_⟩ := entry s (List.mem_map.mpr ⟨x,v,rfl⟩)
    rcases (viaTop g v).mp p with q|⟨y,d,t,_,u,_⟩
    · exact .inl q.1
    rcases highMid g d b u with f|f|f
    · exact .inr (.inr ⟨y,d,t,.inl f.1⟩)
    · exact .inr (.inr ⟨y,d,t,.inr f.1⟩)
    exact .inr (.inl f.1)
  obtain ⟨x,y,u,v,d⟩ := m
  rcases test x (a u) with e|e|⟨z,l,_,e⟩
  · rcases test y (a v) with t|t|⟨_,_,_,t⟩ <;> unfold top at e
    · unfold top at t;omega
    · exact t
    unfold mid arm at t;omega
  · exact e
  unfold mid arm at e
  rcases test z (a l) with t|t|⟨_,_,_,t⟩
  · unfold top at t;omega
  · exact t
  unfold mid arm at t
  omega

#print axioms uniqueRoot
end ForkDual
end Envelope
