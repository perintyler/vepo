import Observer
import Tags
import Cache

namespace Joint
open Envelope Shared Cache
variable {X Q D Err : Type} {I : Nat → Prop} {B : Nat}

structure History (I : Nat → Prop) (B : Nat) where
  row : Row
  bound : Bound I row B
  diagonal : UnitRows I row

def signature (a : History I B) (w : Word) (c n : Nat) :=
  Over I w ∧ 2 ≤ w.length ∧ Best a.row w c n

theorem historyKey (a b : History I B) :
    signature a = signature b ↔ Substitutable I a.row b.row := by
  rw [full a.bound b.bound a.diagonal b.diagonal]
  constructor
  · intro e w o l c n
    have t : signature a w c n ↔ signature b w c n := by rw [e]
    exact ⟨fun h => (t.mp ⟨o,l,h⟩).2.2,fun h => (t.mpr ⟨o,l,h⟩).2.2⟩
  · intro h
    funext w c n
    exact propext (and_congr_right fun o => and_congr_right fun l => h w o l c n)

/-- A coordinate may ask any predicate invariant under the released observer.
    Additional payloads must be justified independently. -/
structure Contract (I : Nat → Prop) (B : Nat) (X Q D : Type) where
  passes : History I B → Mask X
  respects : ∀ a b, Substitutable I a.row b.row → passes a = passes b
  request : Q → Mask X
  status : History I B → Q → Status D

abbrev Code (X Q D : Type) := (Q → Status D) × Mask X

variable (p : Contract I B X Q D)
def state (a : History I B) : State X Q D := (p.passes a,p.status a)
def code (a : History I B) : Code X Q D := key p.request (state p a)
def observe (a : History I B) := obs p.request (state p a)
def unpack (z : Code X Q D) (q : Q) := emit (z.1 q) (Sub (p.request q) z.2)

theorem factor (a b : History I B) (e : signature a = signature b)
    (availability : p.status a = p.status b) : code p a = code p b := by
  have h := p.respects a b ((historyKey a b).mp e)
  simp only [code,state,h,availability]

theorem minimalCode (a b : History I B) :
    Vepo.Agree (observe p) a b ↔ code p a = code p b :=
  tagged p.request (state p a) (state p b)

theorem correct (a : History I B) (q : Q) : unpack p (code p a) q = observe p a q := by
  change emit (p.status a q) (Sub (p.request q)
    (Key (Active p.request (p.status a)) (p.passes a))) =
    emit (p.status a q) (Sub (p.request q) (p.passes a))
  cases h : p.status a q with
  | failed => rfl
  | ready =>
    exact congrArg Answer.verdict (propext (decode ⟨q,h,rfl⟩).symm)

/-- Cold-start simulation of a complete selected hit pattern, with an
    observation decoder at each request and all acquisition errors retained. -/
theorem reuse {src : Cap (History I B)} {dst : Cap (Code X Q D)}
    (slots : src.entries ≤ dst.entries) (bytes : src.bytes ≤ dst.bytes)
    (size : ∀ a, dst.weight (code p a) ≤ src.weight a)
    (trace : List (Event (History I B) Err)) (ok : Plan src [] trace) :
    Plan dst [] (trace.map (encode (code p))) ∧
    ∀ q, (trace.map (encode (code p))).map (value (unpack p) q) =
      trace.map (value (observe p) q) :=
  ⟨simulate slots bytes size ok,fun q => replay _ _ (correct p) q trace⟩

#print axioms historyKey
#print axioms factor
#print axioms minimalCode
#print axioms correct
#print axioms reuse
end Joint
