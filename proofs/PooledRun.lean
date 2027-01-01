import PooledEmit
namespace Envelope
namespace ForkPool
open RankedFork AuditWalk Leaves ForkClass KeepTrial
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

open ForkLoss ForkHorizon ForkLimited

open EmitGraph

def next (ids : Word) (T : Nat) := T+ids.length+3

def second (ids : Word) (T i k : Nat) :=
  let U := next ids T
  emit ids (tags ids U k) U i

def first (ids : Word) (T i : Nat) := ForkGate.emit T 0 i ids

def pairBits (ids : Word) (es : Edges) (T i k : Nat) :=
  let p := first ids T i
  (observe es p,observe (es++edges p) (second ids T i k))

def classify (ids : Word) (es : Edges) (T i k : Nat) :=
  let bits := pairBits ids es T i k
  bits.1 && bits.2

theorem size :
    (first ids T i).rows.length=ids.length+3 ∧
    (second ids T i k).rows.length=max ids.length k := by
  refine ⟨ForkGate.rows.2.1,?_⟩
  simp [second,emit,inputs,tags]
  omega

theorem run (s : Domain ids B i h) (g : Bound (visible ids) (expose ids es) T)
    (z : Isolated es T) (b : i<T) :
    ForkGate.valid es [first ids T i,second ids T i k] ∧
    (classify ids es T i k=true ↔ bothBits ids (expose ids es) (next ids T) i k) := by
  let U := next ids T
  let p := first ids T i
  have o : Over (visible ids) ids := fun _ m => m
  have l : T≤U := by unfold U next;omega
  have t : Between T U (edges p) := by
    have a := (ForkGate.rows (T:=T) (δ:=0) (i:=i) (w:=ids)).2
    rw [a.1] at a
    simpa [p,first,U,next,Nat.add_assoc] using a.2
  have f := future g t
  have ng := Attached.raiseBound g l
  have u := (tagsLaw (k:=k) s.clean ng.visible).2.1
  have ng' := ng
  rw [← f] at ng'
  obtain ⟨a,d⟩ := observeFan (i:=i) ng' (KeepTrial.retain z l t) u
  rw [f] at d
  obtain ⟨v,m⟩ := ForkGate.walk (δ:=0) (i:=i) g z o
  have e := (truth v).trans m
  rw [ForkGate.lexical g o (many s.many) b] at e
  refine ⟨⟨v,a,trivial⟩,?_⟩
  rw [classify,Bool.and_eq_true]
  exact and_congr (e.trans (ForkGate.lexical ng o (many s.many)
    (Nat.lt_of_lt_of_le b l)).symm) d

theorem check (s : Domain ids B i h) (a : Fits ids es i h)
    (g : Bound (visible ids) (expose ids es) T) (z : Isolated es T) (b : i<T) :
    classify ids es T i (h+1)=true ↔ InClass ids B i es := by
  have l : T≤next ids T := by unfold next;omega
  exact (run s g z b).2.trans (dagCase s a (Attached.raiseBound g l) (Nat.lt_of_lt_of_le b l))

theorem checkCycles (s : Domain ids B i h) (p : hs.length≤h) (a : Covers ids es hs)
    (g : Bound (visible ids) (expose ids es) T) (z : Isolated es T) (b : i<T) :
    classify ids es T i (h+2)=true ↔ InClass ids B i es := by
  have l : T≤next ids T := by unfold next;omega
  exact (run s g z b).2.trans (cycles s p a (Attached.raiseBound g l) (Nat.lt_of_lt_of_le b l))

#print axioms run
#print axioms check
#print axioms checkCycles
#print axioms optimal
end ForkPool
end Envelope
