import GateEmit
namespace Envelope
namespace CoverDAG
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q : Word → Prop} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover

open Rewire Rewire.Geometry
variable {on : Bool}

def emit (w : Word) (a : Nat) (on : Bool) : Pairs :=
  w.eraseDups.flatMap fun x =>
    ((List.range (levels w)).map fun d =>
      (slot (cap w) x d,slot (cap w) x (d+1))) ++
    ((exits w a on x).map fun (y,n) => (slot (cap w) x (n-1),y))

theorem emitLaw : (i,j)∈emit w a on ↔ graph w a on i j := by
  simp only [emit,List.mem_flatMap,List.mem_eraseDups,List.mem_append,List.mem_map,
    List.mem_range,Prod.mk.injEq]
  constructor
  · rintro ⟨x,p,⟨d,l,rfl,rfl⟩|⟨⟨y,n⟩,t,rfl,rfl⟩⟩
    · exact .next p l
    obtain ⟨b,u⟩ := (exitsLaw p).mp t
    exact .exit (by rwa [Nat.sub_add_cancel u])
  intro e
  cases e with
  | @next x d p l => exact ⟨x,p,.inl ⟨d,l,rfl,rfl⟩⟩
  | @exit x d y r =>
    have p := r.1.1
    exact ⟨x,p,.inr ⟨(j,d+1),(exitsLaw p).mpr ⟨r,by omega⟩,rfl,rfl⟩⟩

def printed (w : Word) (a : Nat) (on : Bool) : Graph :=
  fun i j => (i,j)∈emit w a on

theorem printedEq (w : Word) (a : Nat) (on : Bool) : printed w a on=graph w a on := by
  funext i j
  exact propext emitLaw

theorem result (m : Mixed w) (p : a∈w) (Q : Word → Prop) :
    let E := printed w a true
    let F := printed w a false
    let I := members w
    Box I E (ceiling w) ∧ Box I F (ceiling w) ∧ DAG E ∧ DAG F ∧
    Deletes I E F (source w a) (center w) ∧
    Leaves.ReachEq I (Rewire.row I E) (Rewire.row I F) ∧
    (Agree Q I (Rewire.row I E) (Rewire.row I F) ↔
      ¬∃ u, Trial Q u ∧ ∃ f, Ratio (u.map f) w) := by
  dsimp only
  rw [printedEq,printedEq]
  exact ⟨finite ..,finite ..,dag w a true,dag w a false,edge p,reachEq w a,detect m p⟩

#print axioms emitLaw
#print axioms result
end CoverDAG
end Envelope
