import JumpOrder
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}
namespace Fixed
variable {k : Nat}
variable {z : Nat}

namespace Jump
variable {r : Request} {p : Nat → Bool}

def acyclic (r : Request) :=
  valid r && (List.range r.bound).all (free r r.bound)

def construct (r : Request) (x : Nat) : Word :=
  (List.range r.bound).filter fun y =>
    common r x y && (List.range r.bound).any fun t => free r t x && !(free r t y)

theorem constructLaw : Planner.arcs (construct r)=select r (before r) := by
  funext x y
  apply propext
  simp [Planner.arcs,construct,commonLaw,select,before]
  exact fun h _ _ _ _ => h.1.2.1

theorem witness (h : acyclic r=true) :
    Pair r (Planner.arcs (construct r)) ∧ DAG (union (Planner.arcs (construct r)) (H r)) := by
  simp only [acyclic,Bool.and_eq_true,validLaw,List.all_eq_true,List.mem_range] at h
  obtain ⟨a,b⟩ := sufficient h.1 (F:=before r) (supports h.1 h.2)
  rw [constructLaw]
  exact ⟨a,fun _ _ p => order h.1 _ _ (subset p b)⟩

theorem acyclicLaw : acyclic r=true ↔ ∃ E, Pair r E ∧ DAG (union E (H r)) := by
  refine ⟨fun h => ⟨_,witness h⟩,?_⟩
  rintro ⟨E,a,g⟩
  simp only [acyclic,Bool.and_eq_true,validLaw,List.all_eq_true,List.mem_range]
  refine ⟨(required a).1,fun j l => release a g l ?_⟩
  unfold height
  exact Nat.le_trans List.filter_sublist.length_le (by simp)

def knot : Request :=
  ⟨[0],3,fun _ j => [0,1,2][j]?,fun _ j => [0,1,1][j]?,[(0,2),(2,1)]⟩

theorem gap :
    (∃ E, Pair knot E) ∧ (∃ E, Real [0] 3 knot.old E ∧ DAG E) ∧
    (∃ E, Real [0] 3 knot.new E ∧ DAG E) ∧ DAG (H knot) ∧
    ¬∃ E, Pair knot E ∧ DAG (union E (H knot)) := by
  rw [← possibleLaw,← acceptsLaw,← acceptsLaw,← acyclicLaw]
  refine ⟨by decide,by decide,by decide,?_,by decide⟩
  let f (i : Nat) := if i=1 then 3 else i
  have up {i j n} (t : Route (H knot) i j n) : f i+n≤f j := by
    induction t with
    | self => simp
    | step e _ ih =>
      simp [H,knot] at e
      rcases e with ⟨rfl,rfl⟩|⟨rfl,rfl⟩ <;> simp [f] at * <;> omega
  intro i n t
  have := up t
  omega

#print axioms acyclicLaw
#print axioms witness
#print axioms gap
end Jump
end Fixed
end Geometry
end Rewire
end Envelope
