import RayDecision
import HistoryData
namespace Envelope
namespace LiteralTest
namespace Rays
open Menus Winners Copies
variable {I : Nat → Prop} {H G : Row} {T U : Table} {i j n m c D : Nat} {ts : List Item}

variable {xs ys : List Token} {t : Token}

namespace Decide
open Counts Counts.Alphabet
variable {ids targets : Word} {d : Nat}

open Duel.Data

def trim (ids targets : Word) (T : Table) : Table :=
  fun i c => if i∈ids then restrict targets T i c else none

def cap (ids targets : Word) (T : Table) :=
  (0::ids.flatMap (fun i => targets.map fun c => (T i c).getD 0)).max (by simp)

def run (ids targets : Word) (T U : Table) :=
  check (trim ids targets T) (trim ids targets U) ids targets
    (max (cap ids targets T) (cap ids targets U))

theorem memberships (r : trim ids targets T i c=some n) :
    i∈ids ∧ c∈targets ∧ T i c=some n := by
  unfold trim restrict at r
  split at r
  · split at r <;> simp_all
  contradiction

theorem completeList : covers (trim ids targets T) targets :=
  fun _ _ _ r => (memberships r).2.1

theorem completeCost (b : cap ids targets T≤D) : short (trim ids targets T) D := by
  intro i c n r
  obtain ⟨a,d,e⟩ := memberships r
  refine Nat.le_trans ?_ b
  exact List.le_max_of_mem (List.mem_cons.mpr (Or.inr (List.mem_flatMap.mpr
    ⟨i,a,List.mem_map.mpr ⟨c,d,by simp [e]⟩⟩)))

theorem correctTrim : Valid (row ids targets T) (visible ids) (trim ids targets T) := by
  constructor
  · intro i m c
    simpa only [trim,ite_eq_left (show i∈ids from m)] using
      (Duel.Data.valid (T:=T) (targets:=targets)).reached i m c
  intro i m c t
  simpa only [trim,ite_eq_left (show i∈ids from m)] using Duel.Data.valid.costed i m c t

theorem runLaw : run ids targets T U=true ↔
    Equivalent (visible ids) (row ids targets T) (row ids targets U) :=
  checkLaw (fun _ => Iff.rfl) completeList completeList
    (bounded (right:=targets) (.inl rfl)) (bounded (.inr rfl)) correctTrim correctTrim
    (completeCost (Nat.le_max_left ..)) (completeCost (Nat.le_max_right ..))

#print axioms runLaw
end Decide
end Rays
end LiteralTest
end Envelope
