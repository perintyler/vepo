import PooledRivals
namespace Envelope
namespace ForkPool
open RankedFork AuditWalk Leaves ForkClass KeepTrial
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

open ForkLoss ForkHorizon ForkLimited

structure Question (ids : Word) (T : Nat) where
  ext : Extension
  word : Word
  legal : Legal (visible ids) ext
  later : Late T ext
  ok : Over (Vis (visible ids) ext) word
  long : 2≤word.length

def same (q : Question ids T) (es gs : Edges) :=
  Exact (Path q.ext (expose ids es)) (Path q.ext (expose ids gs)) q.word

def admissible (ids : Word) (i h T : Nat) (es : Edges) :=
  Small ids es i h ∧ Bound (visible ids) (expose ids es) T

def complete (ids : Word) (B i h T : Nat) (qs : List (Question ids T)) :=
  ∀ es gs, admissible ids i h T es → admissible ids i h T gs →
    (∀ q∈qs, same q es gs) → (InClass ids B i es ↔ InClass ids B i gs)

theorem rival (s : Space ids B i h x j) (l : B≤T) (p : shape ids es i j) :
    admissible ids i h T es := by
  have b : Below (visible ids) T := fun z v => Nat.lt_of_lt_of_le (s.low z v) l
  refine ⟨small s p,b,?_⟩
  rintro a c n ⟨v,r⟩
  refine ⟨v,?_⟩
  rcases path s p r with ⟨e,_⟩|⟨e,_⟩
  · exact e ▸ b _ v
  have := (p _ _ e).2
  have := s.pos
  have := s.early
  omega

theorem baseline (s : Domain ids B i h) (l : B≤T) :
    admissible ids i h T (graph ids B i) ∧ InClass ids B i (graph ids B i) := by
  refine ⟨⟨control s,?_⟩,(member s).mpr ?_⟩
  · rw [model (world s)]
    exact Attached.raiseBound (RankedFork.bounded s.low) l
  rw [model (world s)]
  exact fun _ _ _ _ _ => Iff.rfl

theorem oneFails (s : Space ids B i h x j) (l : B≤T) (q : Question ids T) :
    ∃ es, admissible ids i h T es ∧ ¬InClass ids B i es ∧ same q (graph ids B i) es := by
  have a : ¬q.ext.fresh j := by
    intro f
    have := q.later _ f
    have := s.early
    have := s.pos
    omega
  rcases indistinguishable (trap s) a q.word with e|e
  · exact ⟨_,rival s l left,rejectLeft s,e⟩
  exact ⟨_,rival s l right,rejectRight s,e⟩

theorem lower (s : Space ids B i h x j) (l : B≤T) {qs : List (Question ids T)}
    (a : complete ids B i h T qs) : 2≤qs.length := by
  obtain ⟨u,v⟩ := baseline s.toDomain l
  cases qs with
  | nil =>
    exact (rejectLeft s ((a _ _ u (rival s l (left (x:=x))) (by simp)).mp v)).elim
  | cons q qs =>
    cases qs with
    | nil =>
      obtain ⟨_,b,p,e⟩ := oneFails s l q
      exact (p ((a _ _ u b (by simpa using e)).mp v)).elim
    | cons => simp

#print axioms oneFails
#print axioms lower
end ForkPool
end Envelope
