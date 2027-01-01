import FixedStable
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

def Blocked (ids : Word) (B : Nat) (T : Winners.Table) (S : Nat → Prop) :=
  (∃ j, S j) ∧ ∀ j, S j → j<B ∧ ∃ i∈ids, ∃ d, T i j=some (d+1) ∧
    ∀ x, T i x=some d → Allowed ids B T x j → S x

def residue (ids : Word) (B : Nat) (T : Winners.Table) (x : Nat) :=
  x<B ∧ ready ids B T B x=false

theorem witness (h : Metric ids B T) (a : accepts ids B T=false) :
    Blocked ids B T (residue ids B T) := by
  constructor
  · apply Classical.byContradiction
    intro w
    have t : accepts ids B T=true := by
      simp only [accepts,Bool.and_eq_true,Width.validLaw,List.all_eq_true,List.mem_range]
      refine ⟨h,?_⟩
      intro i p
      cases z : ready ids B T B i with
      | false => exact False.elim (w ⟨i,p,z⟩)
      | true => rfl
    simp [t] at a
  rintro j ⟨z,e⟩
  refine ⟨z,?_⟩
  apply Classical.byContradiction
  intro v
  rw [stable] at e
  have t : ready ids B T (B+1) j=true := by
    refine readyLaw.mpr ⟨z,?_⟩
    intro i p d s
    apply Classical.byContradiction
    intro w
    apply v
    refine ⟨i,p,d,s,fun x u g => ⟨g.1,?_⟩⟩
    exact Bool.eq_false_iff.mpr fun r => w ⟨x,r,u,g⟩
  simp [t] at e

theorem reject {S : Nat → Prop} (s : Blocked ids B T S) : accepts ids B T=false := by
  apply Bool.eq_false_iff.mpr
  intro p
  have absent (t j) (m : S j) : ¬ready ids B T t j=true := by
    induction t generalizing j with
    | zero => simp [ready]
    | succ t ih =>
      intro r
      obtain ⟨_,i,v,d,e,u⟩ := s.2 j m
      obtain ⟨x,f,g,q⟩ := (readyLaw.mp r).2 i v d e
      exact ih _ (u x g q) f
  obtain ⟨j,r⟩ := s.1
  exact absent B j r (List.all_eq_true.mp (Bool.and_eq_true_iff.mp p).2 j
    (List.mem_range.mpr (s.2 _ r).1))

def forcedCycle : Winners.Table := fun i j =>
  if i=j then some 0 else if j=2 then some 1 else if i=1 ∧ j=0 then some 2 else none

theorem separation :
    (∃ E, Real [0,1] 3 forcedCycle E) ∧ Anti [0,1] forcedCycle ∧
    ¬∃ E, Real [0,1] 3 forcedCycle E ∧ DAG E := by
  rw [← checkLaw,← acceptsLaw]
  refine ⟨by decide,?_,by decide⟩
  intro i p j q d n e s
  simp at p q
  rcases p with rfl|rfl <;> rcases q with rfl|rfl <;> simp [forcedCycle] at *

#print axioms witness
#print axioms reject
#print axioms separation
end Fixed
end Geometry
end Rewire
end Envelope
