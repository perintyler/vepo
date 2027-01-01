import PooledColumn
namespace Envelope
namespace ForkPool
open RankedFork AuditWalk Leaves ForkClass KeepTrial
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

variable {A : Row}

structure Trap (A H G : Row) (i j : Nat) : Prop where
  small : sub A H
  large : sub H G
  keep : ∀ c, c≠i → column H A c c
  fixed : ∀ c, c≠j → column G H c c
  turn : column G A j i

theorem extend (z : Trap A H G i j) (f : ¬E.fresh j) :
    Trap (Path E A) (Path E H) (Path E G) i j :=
  ⟨monotone z.small,monotone z.large,fun _ d => lift (z.keep _ d) (.inl rfl),
    fun _ d => lift (z.fixed _ d) (.inl rfl),lift z.turn (.inr f)⟩

theorem obstruction (z : Trap A H G i j) (w : Word) : Exact H A w ∨ Exact H G w := by
  by_cases e : Exact H A w
  · exact .inl e
  obtain ⟨c,n,b⟩ := forced z.small e
  have miss : ¬Sum A w c n := fun p => e (preserve z.small b p)
  have : c=i := Classical.byContradiction fun d => miss (sumCol (z.keep _ d) b.1)
  subst c
  right
  apply equalAt b
  refine ⟨sumCol (z.large i) b.1,?_⟩
  intro d k p
  by_cases u : d=j
  · subst d
    have a := sumCol z.turn p
    have g := b.2 i k (sumCol (z.small i) a)
    have h : k≠n := fun t => miss (t ▸ a)
    unfold Before at *
    omega
  exact b.2 d k (sumCol (z.fixed _ u) p)

theorem indistinguishable (z : Trap A H G i j) (f : ¬E.fresh j) (w : Word) :
    Exact (Path E H) (Path E A) w ∨ Exact (Path E H) (Path E G) w :=
  obstruction (extend z f) w

#print axioms obstruction
#print axioms indistinguishable
end ForkPool
end Envelope
