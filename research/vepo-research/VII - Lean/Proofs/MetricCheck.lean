import MetricClip
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}
open Edits
variable {V A C : Winners.Table} {k : Nat} {ds : List Cell}
namespace Width
variable {m r : Nat}
open Atomic
variable {ts : Word}

def checkTri : Option Nat → Option Nat → Option Nat → Bool
  | some d,some n,some b => decide (b≤d+n)
  | some _,some _,none => false
  | _,_,_ => true

theorem triLaw {x y z : Option Nat} : checkTri x y z=true ↔
    ∀ d n, x=some d → y=some n → ∃ b, z=some b ∧ b≤d+n := by
  cases x <;> cases y <;> cases z <;> simp [checkTri]

def valid (ids : Word) (B : Nat) (T : Winners.Table) :=
  ids.all fun i => decide (i<B) && decide (T i i=some 0) &&
    (List.range B).all (fun j => decide (T i j=some 0 → i=j)) &&
    ids.all (fun j => (List.range B).all fun k => checkTri (T i j) (T j k) (T i k))

theorem validLaw : valid ids B T=true ↔ Metric ids B T := by
  simp only [valid,List.all_eq_true,Bool.and_eq_true,decide_eq_true_eq,List.mem_range,triLaw]
  exact ⟨fun h => ⟨fun _ a => (h _ a).1.1.1,fun _ a => (h _ a).1.1.2,
    fun _ a => (h _ a).1.2,fun _ a => (h _ a).2⟩,
    fun h _ a => ⟨⟨⟨h.inside _ a,h.self _ a⟩,h.zero _ a⟩,h.tri _ a⟩⟩

#print axioms validLaw
end Width
end Geometry
end Rewire
end Envelope
