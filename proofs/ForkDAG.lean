import ForkCap
namespace Envelope
namespace ForkHorizon
open RankedFork AuditWalk ForkClass
variable {ids w hs : Word} {es : Edges} {I : Nat → Prop} {H : Row} {a b x y z c d i B h k m n : Nat}

def Acyclic (es : Edges) := ∀ x n, Walk es x x n → n=0

def NoReturn (ids : Word) (es : Edges) (i : Nat) :=
  ∀ y∈ids, ∀ n, ¬Walk es i y n

theorem excludeParent (g : Covers ids es (i::hs)) (a : NoReturn ids es i) :
    Interior ids es hs := by
  intro x v y w d z t p q e f
  rcases List.mem_cons.mp (hidden g x v y w d z t p q e f) with rfl|m
  · exact (a y w q f).elim
  exact m

theorem localOnly (a : Acyclic es) (d : Direct (visible ids) (expose ids es) i) :
    NoReturn ids es i := by
  intro y w n p
  have := a i _ (join p (d.1 y w).2)
  omega

theorem dag (m : Many (visible ids)) (v : World (visible ids) B i)
    (g : Covers ids es (i::hs)) (a : Acyclic es) (r : HighEnough ids i hs.length k) :
    Sufficient ids es B i k := by
  refine ⟨fun p => ?_,fun p w o l _ => p w o l⟩
  rcases Nat.eq_or_lt_of_le v.1 with e|b
  · subst i
    exact (independent unit).mpr ((flatCase unit r.1).mp p)
  have d := ((criterion unit m v.2 b r.1).mp p).1
  exact (horizon m v (excludeParent g (localOnly a d)) r).mp p

theorem dagBound (m : Many (visible ids)) (v : World (visible ids) B i)
    (g : Covers ids es (i::hs)) (a : Acyclic es) :
    Sufficient ids es B i ((i::hs).length+1) :=
  dag m v g a ⟨by simp,.inl (by simp [Nat.add_assoc])⟩

theorem cap (m : Many (visible ids)) (v : World (visible ids) B i)
    (r : Sufficient ids es B i k) (e : distinguish ids es B i=some w) :
    w.length≤k := by
  obtain ⟨p,b,_⟩ := shortest m v e
  by_cases s : 2≤k
  · exact Nat.le_of_not_gt fun u =>
      p.2.2 (r.mp ((agreementBelow m v b s).mpr u) _ p.1 p.2.1)
  exact (p.2.2 (r.mp (fun _ _ _ _ => by omega) _ p.1 p.2.1)).elim

#print axioms dag
#print axioms dagBound
#print axioms cap
end ForkHorizon
end Envelope
