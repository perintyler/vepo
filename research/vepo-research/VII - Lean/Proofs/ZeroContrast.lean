import ZeroKey
namespace Envelope
namespace HistoryZero
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin

def Visible (i : Nat) := i<2

def edge (on : Bool) : Row := fun x y n =>
  Visible x ∧ ((x=y ∧ n=0) ∨ (on=true ∧ x=0 ∧ y=1 ∧ n=1))

theorem bound (on : Bool) : Bound Visible (edge on) 2 := by
  refine ⟨fun _ t => t,?_⟩
  rintro x y n ⟨u,t⟩
  exact ⟨u,by unfold Visible at u;omega⟩

theorem unit (on : Bool) : UnitRows Visible (edge on) :=
  ⟨fun _ t => ⟨t,.inl ⟨rfl,rfl⟩⟩,by simp [edge]⟩

theorem differs : ¬Off Visible (edge true) (edge false) := by
  intro p
  have t := (p 0 1 (by simp [Visible]) (by simp [Visible]) (by decide)).mp
    ⟨1,by simp [edge,Visible]⟩
  simp [Reach,edge] at t

theorem fit (a : 2≤k) : Fits k Visible :=
  ⟨[0,1],a,fun i t => by simp;unfold Visible at t;omega⟩

def reflexive (on : Bool) : Row := fun i j n => on=true ∧ i=0 ∧ j=0 ∧ n=0

theorem diagonal :
    AtMost 0 (fun x => x=0) (reflexive true) (reflexive false) [0,1] ∧
    ¬Leaves.ReachEq (fun x => x=0) (reflexive true) (reflexive false) := by
  constructor
  · apply sufficient
    · rintro i j rfl rfl z
      exact (z rfl).elim
    · intro f a b
      exact (show (0:Nat)≠1 by decide) (a 0 (by simp) 1 (by simp)
        ((b _ (List.mem_map_of_mem (by simp : 0∈[0,1]))).trans
          (b _ (List.mem_map_of_mem (by simp : 1∈[0,1]))).symm)) |>.elim
    exact mixedLaw.mp (by decide)
  intro t
  have z := (t 0 0 rfl rfl).mp ⟨0,by simp [reflexive]⟩
  simp [Reach,reflexive] at z

#print axioms bound
#print axioms unit
#print axioms differs
#print axioms fit
#print axioms diagonal
end HistoryZero
end Envelope
