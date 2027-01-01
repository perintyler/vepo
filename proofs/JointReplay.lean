import JointPrice
namespace Envelope
namespace JointCost
open QueryDAG Shared
variable {m a b i k : Nat} {R D : Type}
variable (p : Policy m R D)

abbrev StateID (m : Nat) := Fin (m+1)

noncomputable def program :=
  Target.scan m (keyAt p) (Target.active m (keyAt p)) 0

noncomputable def build (a : StateID m) :=
  Transcript.readout (Target.observe m a.val) (program p)

theorem finished (a : StateID m) :
    build p a = keyAt p a.val ∧
    (Transcript.trace (Target.observe m a.val) (program p)).length = price p := by
  have t := Target.upperBound m (keyAt p)
  exact ⟨t.1 a.val (Nat.le_of_lt_succ a.isLt),by
    have h := t.2 a.val
    rw [support p] at h
    exact h⟩

theorem decoded (a : StateID m) (r : R) :
    Joint.unpack (contract p) (build p a) r = rowAt p a.val r := by
  rw [(finished p a).1]
  exact Joint.correct _ _ _

variable {Err : Type}

def successes : List (Cache.Event (StateID m) Err) → Nat
  | [] => 0
  | (.error _,_)::es => successes es
  | (.ok _,_)::es => successes es + 1

noncomputable def calls : List (Cache.Event (StateID m) Err) → Nat
  | [] => 0
  | (.error _,_)::es => calls es
  | (.ok a,_)::es => calls es + (Transcript.trace (Target.observe m a.val) (program p)).length

theorem metered (es : List (Cache.Event (StateID m) Err)) :
    calls p es = successes es * price p := by
  induction es with
  | nil => simp [calls,successes]
  | cons e es ih =>
    obtain ⟨u,b⟩ := e
    cases u with
    | error => exact ih
    | ok x => simp only [calls,successes,ih,(finished p x).2,Nat.add_mul,Nat.one_mul]

theorem reuse {src : Cache.Cap (StateID m)} {dst : Cache.Cap (Joint.Code Nat R D)}
    (slots : src.entries ≤ dst.entries) (bytes : src.bytes ≤ dst.bytes)
    (size : ∀ x, dst.weight (keyAt p x.val) ≤ src.weight x)
    (es : List (Cache.Event (StateID m) Err)) (run : Cache.Plan src [] es) :
    Cache.Plan dst [] (es.map (Cache.encode (build p))) ∧
    calls p es = successes es * price p ∧
    ∀ r, (es.map (Cache.encode (build p))).map (Cache.value (Joint.unpack (contract p)) r) =
      es.map (Cache.value (fun a => rowAt p a.val) r) := by
  have weight (x) : dst.weight (build p x) ≤ src.weight x := by
    rw [(finished p x).1];exact size x
  exact ⟨Cache.simulate slots bytes weight run,metered p es,
    fun r => Cache.replay _ _ (decoded p) r es⟩

#print axioms reuse
end JointCost
end Envelope
