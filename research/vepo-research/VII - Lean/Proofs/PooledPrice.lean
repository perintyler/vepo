import PooledLower
namespace Envelope
namespace ForkPool
open RankedFork AuditWalk Leaves ForkClass KeepTrial
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

open ForkLoss ForkHorizon ForkLimited

def directQ (s : Domain ids B i h) (l : B≤T) : Question ids T := by
  have g := (baseline s l).1.2
  have o : Over (visible ids) ids := fun _ a => a
  refine ⟨ForkGate.build T 0 ids,ForkGate.ports T 0 ids,
    ForkGate.legal g o,ForkGate.late,fun _ e => .inr (ForkGate.fringe g o e).1,?_⟩
  simpa [ForkGate.ports,tips] using many s.many

def poolQ (ids : Word) (T h : Nat) (e : 1≤h) : Question ids T := by
  let w := tags ids T (h+1)
  refine ⟨fan ids w T,inputs T w,legal,late,fun _ v => .inr v,?_⟩
  simp [inputs,w,tags]
  omega

def pairQ (s : Domain ids B i h) (l : B≤T) :=
  [directQ s l,poolQ ids T h s.slots]

def yes (es : Edges) (i : Nat) (q : Question ids T) :=
  Picks (Path q.ext (expose ids es)) q.word i

theorem decidePair (s : Domain ids B i h) (l : B≤T) (a : admissible ids i h T es) :
    (∀ q∈pairQ s l, yes es i q) ↔ InClass ids B i es := by
  rw [←dagCase s (fitsOfSmall a.1) a.2 (Nat.lt_of_lt_of_le s.pos l)]
  simp [pairQ]
  rfl

theorem upper (s : Domain ids B i h) (l : B≤T) : complete ids B i h T (pairQ s l) := by
  intro es gs a b p
  rw [←decidePair s l a,←decidePair s l b]
  exact forall_congr' fun q => forall_congr' fun m =>
    and_congr Iff.rfl (exists_congr fun _ => p q m _ _)

theorem optimal (s : Space ids B i h x j) (l : B≤T) :
    (∃ qs : List (Question ids T), qs.length≤k ∧ complete ids B i h T qs) ↔ 2≤k := by
  constructor
  · rintro ⟨_,a,b⟩
    exact Nat.le_trans (lower s l b) a
  exact fun e => ⟨pairQ s.toDomain l,e,upper s.toDomain l⟩

#print axioms decidePair
#print axioms optimal
end ForkPool
end Envelope
