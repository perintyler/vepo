import TargetOptimum
import Joint
namespace Envelope
namespace JointCost
open QueryDAG Shared
variable {m a b i k : Nat} {R D : Type}

structure Policy (m : Nat) (R D : Type) where
  req : R → Mask Nat
  privateOnly : ∀ r i, req r i → Scalar.privateID m i
  schedule : R → Status D

variable (p : Policy m R D)

def hist (m a : Nat) : Joint.History (vis m) (4*N m) :=
  ⟨row m a,bounded m a,unit m a⟩

def contract : Joint.Contract (vis m) (4*N m) Nat R D where
  passes h i := Joint.signature h [0,twin m,i] (sink m i) 5
  respects h g e := by rw [(Joint.historyKey h g).mpr e]
  request := p.req
  status _ := p.schedule

def keyAt (a : Nat) := Joint.code (contract p) (hist m a)
def rowAt (a : Nat) := Joint.observe (contract p) (hist m a)

theorem passes (a : Nat) (v : Scalar.privateID m i) :
    (contract p).passes (hist m a) i ↔ a≠i := by
  have z : Over (vis m) [0,twin m,i] := by
    simp [Over,vis,N,twin];unfold Scalar.privateID at v;omega
  exact ⟨fun t => (QueryDAG.probe v).mp t.2,fun h => ⟨z,(QueryDAG.probe v).mpr h⟩⟩

theorem decodeRequest (a : Nat) (r : R) :
    rowAt p a r = emit (p.schedule r) (¬ p.req r a) := by
  change emit (p.schedule r) (Sub (p.req r) ((contract p).passes (hist m a))) = _
  apply congrArg (emit (p.schedule r))
  apply propext
  exact ⟨fun h y => (passes p a (p.privateOnly r a y)).mp (h a y) rfl,
    fun h i y => (passes p a (p.privateOnly r i y)).mpr (fun e => h (e ▸ y))⟩

#print axioms passes
#print axioms decodeRequest
end JointCost
end Envelope
