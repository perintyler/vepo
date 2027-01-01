import PooledBoth
namespace Envelope
namespace ForkPool
open RankedFork AuditWalk Leaves ForkClass KeepTrial
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

def column (H G : Row) (c d : Nat) := ∀ a n, H a c n → G a d n

theorem lift (p : column H G c d) (a : c=d ∨ ¬E.fresh c) :
    column (Path E H) (Path E G) c d := by
  intro x n q
  induction q with
  | old r => exact .old (p _ _ r)
  | self f =>
    rw [← a.resolve_right (fun b => b f)]
    exact .self f
  | step f m _ ih => exact .step f m (ih p a)

theorem sumCol (p : column H G c d) (s : Sum H w c n) : Sum G w d n := by
  induction w generalizing n with
  | nil => exact s
  | cons x w ih =>
    obtain ⟨a,b,u,v,rfl⟩ := s
    exact ⟨a,b,p x a u,ih v,rfl⟩

def sub (H G : Row) := ∀ c, column H G c c

theorem monotone (p : sub H G) : sub (Path E H) (Path E G) := fun c => lift (p c) (.inl rfl)

theorem preserve (s : sub H G) (b : Best G w c n) (a : Sum H w c n) : Exact G H w := by
  apply equalAt b
  exact ⟨a,fun d k p => b.2 d k (sumCol (s d) p)⟩

theorem forced (s : sub H G) (e : ¬Exact G H w) : ∃ c n, Best G w c n := by
  apply Classical.byContradiction
  intro z
  apply e
  intro c n
  constructor
  · exact fun p => (z ⟨_,_,p⟩).elim
  exact fun p => (z (attain (sumCol (s c) p.1))).elim

#print axioms lift
#print axioms forced
end ForkPool
end Envelope
