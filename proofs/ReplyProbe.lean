import ReplyTrace
namespace Envelope
namespace ReplyCost
variable {Q : Type} {r a b : Q → Bool} {q : Q} {qs : List Q} {x y : Bool} {f g h e n k m p : Nat}

open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited
variable {ids : Word} {es gs : Edges} {i j B T z : Nat}

structure Probe (ids : Word) (T : Nat) where
  question : Question ids T
  read : Edges → Bool
  agrees : ∀ es gs, same question es gs → read es=read gs

def truth (es : Edges) (p : Probe ids T) := p.read es

noncomputable def asks (i : Nat) (q : Question ids T) : Probe ids T := by
  classical
  refine ⟨q,fun es => decide (yes es i q),?_⟩
  intro es gs a
  exact Bool.eq_iff_iff.mpr (by
    rw [decide_eq_true_eq,decide_eq_true_eq]
    exact and_congr Iff.rfl (exists_congr fun _ => a _ _))

theorem askLaw (q : Question ids T) : truth es (asks i q)=true ↔ yes es i q := by
  classical
  simp [truth,asks]

noncomputable def panel (s : Domain ids B i h) (l : B≤T) :=
  (ForkOne.plan s l).map (asks i)

theorem width (s : Domain ids B i h) (l : B≤T) :
    (panel s l).length=ForkOne.price ids i h := by
  rw [panel,List.length_map]
  unfold ForkOne.plan ForkOne.price
  split <;> rfl

theorem all (s : Domain ids B i h) (l : B≤T) (a : ForkOne.allowed ids es i h T) :
    (panel s l).all (truth es)=true ↔ InClass ids B i es := by
  rw [←ForkOne.correct s l a]
  simp [panel,List.all_eq_true,askLaw]

theorem collision (s : Space ids B i h z j) (l : B≤T) :
    apart (truth (ids:=ids) (T:=T) (graph ids B i))
      (truth (dropEdge ids i z)) (truth (addEdges ids B i z j)) := by
  intro q
  have a : ¬q.question.ext.fresh j := by
    intro f
    have := q.question.later _ f
    have := s.early
    have := s.pos
    omega
  exact (indistinguishable (trap s) a q.question.word).imp (q.agrees _ _) (q.agrees _ _)

#print axioms all
#print axioms collision
end ReplyCost
end Envelope
