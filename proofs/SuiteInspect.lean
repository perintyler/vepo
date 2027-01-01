import SuiteStable
namespace Envelope
namespace Conformance
open AuditWalk Interval Copies Residual
variable {lo mid hi : Edges} {H G : Row} {I : Nat → Prop} {B x c n T : Nat} {ids w : Word} {f : Book}

variable {r : Test}

def run (lo : Edges) (f : Book) (r : Test) :=
  r.word.all fun x => (table f x r.label).any fun n => decide (r.label ∈ wave lo x n)

theorem runLaw (h : Checked hi ids f) (a : lo ⊆ hi) (m : r∈suite ids f) :
    run lo f r=true ↔ Pass (expose ids lo) r := by
  obtain ⟨p,t⟩ := member h m
  have inc : Includes (expose ids lo) (expose ids hi) := fun _ _ _ u => ⟨u.1,more a u.2⟩
  rw [passLaw inc p,run,List.all_eq_true,Intact]
  apply forall_congr'
  intro x
  apply forall_congr'
  intro u
  obtain ⟨i,l⟩ := (t x).mp u
  simp [table,(used h i l).2,waveLaw,expose,i]

def firstLoss (lo : Edges) (ids : Word) (f : Book) :=
  (suite ids f).find? fun r => !(run lo f r)

def inspect (lo hi : Edges) (ids : Word) (f : Book) : Option (Option Test) :=
  if included lo hi && audit hi ids f then some (firstLoss lo ids f) else none

theorem identity (h : Checked hi ids f) (a : lo ⊆ hi) :
    firstLoss lo ids f=none ↔ Equivalent ids lo hi := by
  rw [←complete h a,firstLoss,List.find?_eq_none]
  exact forall_congr' fun _ => forall_congr' fun m => by simpa using runLaw h a m

theorem agrees : (inspect lo hi ids f).map Option.isNone = oneBook lo hi ids f := by
  unfold inspect oneBook
  split
  · rename_i e
    obtain ⟨l,t⟩ := Bool.and_eq_true_iff.mp e
    have a := inclusion.mp l
    have h := auditLaw.mp t
    rw [Option.map_some,Option.some.injEq,Bool.eq_iff_iff,Option.isNone_iff_eq_none,
      identity h a,allLaw a h,interval a]
  rfl

theorem failure (e : inspect lo hi ids f=some (some r)) :
    lo ⊆ hi ∧ Checked hi ids f ∧ r ∈ suite ids f ∧ ¬Pass (expose ids lo) r := by
  unfold inspect at e
  split at e
  · rename_i u
    obtain ⟨l,t⟩ := Bool.and_eq_true_iff.mp u
    have a := inclusion.mp l
    have h := auditLaw.mp t
    have v := Option.some.inj e
    have m := List.mem_of_find?_eq_some v
    refine ⟨a,h,m,?_⟩
    intro p
    have z := List.find?_some v
    simp [(runLaw h a m).mpr p] at z
  contradiction

#print axioms agrees
#print axioms failure
end Conformance
end Envelope
