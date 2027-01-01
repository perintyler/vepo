import AdaptivePhysical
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

theorem physicalTemplate (s : queries p⊆vs) (q : (queries p).Nodup) (z : vs.Nodup)
    (m : 0∈vs) :
    ∃ t ss, (ss.map Site.i)⊆vs ∧
      Exact (energy t ss) (min (depth p) (vs.length-2)) (min (size p) (vs.length-2)) := by
  obtain ⟨f,a,h⟩ := realize s q
  let cs := clauses vs f
  have e : energy (target cs.length) (file cs []) =
      (fun x => costShift vs f+2*f x) := funext (Alternating.universal a.1)
  obtain ⟨u,w⟩ := shift a h (costShift vs f)
  exact ⟨_,_,physical f m,e.symm ▸ exact s u w q z⟩

theorem physicalSpectrum (d n m : Nat) :
    (∃ t ss, (ss.map Site.i)⊆List.range m ∧ Exact (energy t ss) d n) ↔
    d≤n ∧ n<2^d ∧ n≤m-2 := by
  constructor
  · rintro ⟨t,ss,a,h⟩
    exact (spectrum ..).mp ⟨t,ss,fun x y e => energySupport t ss x y (fun i p => e i (a p)),h⟩
  rintro ⟨a,b,h⟩
  by_cases u : m=0
  · have v : n=0 := by omega
    have w : d=0 := by omega
    subst n d
    have l : Ready (energy [] []) := tiny (energySupport [] []) (by simp)
    have s : Within (energy [] []) [] 0 := l
    exact ⟨[],[],List.nil_subset _,⟨[],s,by simpa using exponential s⟩,
      fun _ _ _ => Nat.zero_le _,fun _ _ => Nat.zero_le _⟩
  obtain ⟨p,rfl,rfl⟩ := shape d n a b
  have w := (indexed p 0).2
  rw [← List.range_eq_range'] at w
  have q : (queries (index p 0)).Nodup := by rw [w]; exact List.nodup_range
  have s : queries (index p 0)⊆List.range m := by
    rw [w]; intro i u;rw [List.mem_range] at u ⊢;omega
  obtain ⟨t,ss,g,z⟩ := physicalTemplate s q List.nodup_range (by simp;omega)
  rw [(indexed p 0).1,show size (index p 0)=size p by rw [size,w,List.length_range],
    List.length_range,Nat.min_eq_left (Nat.le_trans a h),Nat.min_eq_left h] at z
  exact ⟨_,_,g,z⟩

#print axioms physicalSpectrum
end SupportGap
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
