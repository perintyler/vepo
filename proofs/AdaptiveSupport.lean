import AdaptiveCompact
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

theorem single (d : File) : Ready (price [d]) := by
  let s : Bits := fun i => if i=(key d).1 then decide (0<CutModel.delta (group [d] (key d))) else false
  refine ⟨⟨_,rfl⟩,s,(flipLaw ..).mpr ?_⟩
  rintro i j b ⟨h,e,_,rfl⟩
  have m : (i,j)=key d := by simpa [keys] using h
  simp [s,← m,Ne.symm e]

theorem two (h : Supported [i,j] f) : Ready f := by
  let d : File := ⟨i,j,fun a b => f (corner i j a b base)⟩
  have e : price [d]=f := by
    funext x
    simp only [price,d,Int.add_zero]
    apply h
    intro k m
    rcases List.mem_cons.mp m with rfl|m
    · simp [corner]
    have z : k=j := by simpa using m
    subst k
    by_cases e : j=i <;> simp [corner,e]
  exact e ▸ single d

theorem tiny (h : Supported vs f) (s : vs.length≤2) : Ready f := by
  match vs with
  | [] => exact two (i:=0) (j:=0) (fun x y _ => h x y (by simp))
  | [i] => exact two (i:=i) (j:=i) (fun x y m => h x y (by simpa using m))
  | [i,j] => exact two h
  | _::_::_::_ => simp at s

theorem rest (h : Supported vs f) (D : SetList) (v : Bits) :
    Supported (vs.filter (· ∉ D)) (residual f D v) := by
  intro x y m
  refine h _ _ (fun i e => ?_)
  by_cases q : i∈D
  · simp [force,q]
  simp [force,q,m i (by simp [e,q])]

theorem almost (h : Supported vs f) :
    Fixed f vs (vs.length-2) := by
  let D := vs.take (vs.length-2)
  refine clean (List.take_subset ..) (D:=D) ?_ (by simp [D])
  intro v
  apply tiny (vs:=vs.drop (vs.length-2))
  · intro x y m
    refine h _ _ (fun i e => ?_)
    by_cases q : i∈D
    · simp [force,q]
    have u : i∈D++vs.drop (vs.length-2) := by simpa [D] using e
    simp [force,q,m _ ((List.mem_append.mp u).resolve_left q)]
  rw [List.length_drop];omega

theorem minimum {d : Nat} (h : Supported vs f) (e : Exact f d n) (a : 0<n) :
    n+2≤vs.length := by
  obtain ⟨D,_,_,u,w⟩ := almost h
  have := e.2.2 D w
  omega

#print axioms minimum
end SupportGap
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
