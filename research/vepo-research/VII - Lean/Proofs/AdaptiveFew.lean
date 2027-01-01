import AdaptiveExact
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

theorem shift (a : Family vs p f) (h : Varies vs p f) (c : Int) :
    Family vs p (fun x => c+2*f x) ∧ Varies vs p (fun x => c+2*f x) := by
  have e : (fun x => c+2*f x)=(fun x => c+(f x+f x)) := by funext x;omega
  constructor
  · rw [e]
    exact familyAdd (flatFamily ..) (familyAdd a a)
  intro v m i r j s k t u w z
  have q := h v m i r j s k t u w z
  simp only [change,mixed] at q ⊢
  omega

theorem encodeFamily (s : queries p⊆vs) (q : (queries p).Nodup) :
    ∃ t ss, Family vs p (energy t ss) ∧ Varies vs p (energy t ss) := by
  obtain ⟨f,a,h⟩ := realize s q
  let cs := clauses vs f
  have e : energy (target cs.length) (file cs []) =
      (fun x => costShift vs f+2*f x) := funext (Alternating.universal a.1)
  exact ⟨_,_,e.symm ▸ shift a h (costShift vs f)⟩

theorem template (p : Plan) (q : (queries p).Nodup) (z : vs.Nodup) (s : queries p⊆vs) :
    ∃ t ss, Supported vs (energy t ss) ∧
      Exact (energy t ss) (min (depth p) (vs.length-2)) (min (size p) (vs.length-2)) ∧
      ∀ D v, Ready (residual (energy t ss) D v) ↔ Few vs D ∨ route v p⊆D := by
  obtain ⟨t,ss,a,u⟩ := encodeFamily s q
  exact ⟨_,_,a.1,exact s a u q z,fun _ _ => residualLaw s a u⟩

theorem spectrum (d n m : Nat) :
    (∃ t ss, Supported (List.range m) (energy t ss) ∧ Exact (energy t ss) d n) ↔
    d≤n ∧ n<2^d ∧ n≤m-2 := by
  constructor
  · rintro ⟨t,ss,a,h⟩
    obtain ⟨u,v⟩ := limits h
    obtain ⟨D,_,_,w,q⟩ := almost a
    rw [List.length_range] at w
    exact ⟨u,v,Nat.le_trans (h.2.2 _ q) w⟩
  rintro ⟨a,b,h⟩
  obtain ⟨p,rfl,rfl⟩ := shape d n a b
  have w := (indexed p 0).2
  rw [← List.range_eq_range'] at w
  have q : (queries (index p 0)).Nodup := by rw [w]; exact List.nodup_range
  have s : queries (index p 0)⊆List.range m := by
    rw [w]; intro i u;rw [List.mem_range] at u ⊢;omega
  obtain ⟨t,ss,u,z,_⟩ := template _ q List.nodup_range s
  rw [(indexed p 0).1,show size (index p 0)=size p by rw [size,w,List.length_range],
    List.length_range,Nat.min_eq_left (Nat.le_trans a h),Nat.min_eq_left h] at z
  exact ⟨_,_,u,z⟩

#print axioms spectrum
end SupportGap
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
