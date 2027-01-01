import AdaptiveLabels
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

variable {D : SetList} {v s : Bits}

namespace Adaptive

namespace SupportGap
open Sharp
variable {us : List Nat} {p : Plan} {n k : Nat} {g : Energy}

def labels (ss : List Site) := (ss.map Site.i).eraseDups

theorem labelBound {d : Nat} (a : Exact (energy t ss) d n) :
    n≤(labels ss).length-2 := by
  have h : Supported (labels ss) (energy t ss) :=
    fun x y e => energySupport t ss x y (fun i m => e i (List.mem_eraseDups.mpr m))
  obtain ⟨D,_,_,u,w⟩ := almost h
  exact Nat.le_trans (a.2.2 _ w) u

theorem labelSpectrum (d n m : Nat) :
    (∃ t ss, (labels ss).length≤m ∧ Exact (energy t ss) d n) ↔
    d≤n ∧ n<2^d ∧ n≤m-2 := by
  constructor
  · rintro ⟨t,ss,b,h⟩
    have := labelBound h
    exact ⟨(limits h).1,(limits h).2,by omega⟩
  intro h
  obtain ⟨t,ss,s,a⟩ := (physicalSpectrum ..).mpr h
  have e : labels ss⊆List.range m := fun _ u => s (List.mem_eraseDups.mp u)
  exact ⟨t,ss,by simpa [labels] using (distinct _).length_le_of_subset e,a⟩

theorem minimumLabels {d : Nat} (h : d≤n) (b : n<2^d) :
    let m := if n=0 then 0 else n+2
    (∃ t ss, (labels ss).length=m ∧ Exact (energy t ss) d n) ∧
      ∀ t ss, Exact (energy t ss) d n → m≤(labels ss).length := by
  intro m
  have z : n≤m-2 := by unfold m;split <;> omega
  obtain ⟨t,ss,e,r⟩ := (labelSpectrum ..).mpr ⟨h,b,z⟩
  have u (w : Word) (l : List Site) (a : Exact (energy w l) d n) :
      m≤(labels l).length := by
    have := labelBound a
    unfold m;split <;> omega
  exact ⟨⟨_,_,Nat.le_antisymm e (u _ _ r),r⟩,u⟩

#print axioms minimumLabels
end SupportGap
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
