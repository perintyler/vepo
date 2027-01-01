import CopyFloor
namespace CutModel
namespace Transport
open Allocation

def allOn : Bits := fun _ => true
def topUp (s : Volume) : Volume := fun i => max 0 (-s i)
def add (s d : Volume) : Volume := fun i => s i+d i

theorem shift (s d : Volume) (i : Nat) (a : Int) :
    add (debit s i a) d=debit (add s d) i a := by
  funext k
  simp only [add,debit]
  split <;> omega

theorem negative (vs : List Nat) (s : Volume) :
    mass (topUp s) allOn vs= -mass s (fun i => decide (s i<0)) vs := by
  induction vs with
  | nil => rfl
  | cons i is ih =>
    rw [mass,mass,ih]
    by_cases p : s i<0 <;> simp [part,allOn,topUp,p] <;> omega

def repair (k : Int) (vs : List Nat) (es : List Ticket) (s t : Volume) :=
  ∃ d f, (∀ i, 0≤d i ∧ 0≤f i) ∧ mass d allOn vs+mass f allOn vs≤ -k ∧
    split es (add s d) (add t f)

theorem baseRepair (vs : List Nat) (s t : Volume) (k : Int) (h : floorAt k vs [] s t) :
    repair k vs [] s t := by
  refine ⟨topUp s,topUp t,fun i => by unfold topUp;omega,?_,?_⟩
  · rw [negative,negative]
    have := h (fun i => decide (s i<0)) (fun i => decide (t i<0))
    rw [slack,forced] at this
    omega
  intro i
  unfold add topUp
  omega

#print axioms baseRepair
end Transport
end CutModel
