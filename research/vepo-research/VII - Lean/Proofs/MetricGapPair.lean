import MetricGap
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}
open Edits
variable {V A C : Winners.Table} {k : Nat} {ds : List Cell}
namespace Width
variable {m r : Nat}
namespace Gap
variable {u : Bool}

abbrev view (m : Nat) (u : Bool) := input (starts m) (m+1) (costs m u)

theorem beats (a : 0<m) (s : Sum (view m true) w m n) :
    ∃ k, Sum (view m true) w 0 k ∧ k≤n := by
  induction w generalizing n with
  | nil => exact ⟨_,s,Nat.le_refl _⟩
  | cons i w ih =>
    obtain ⟨x,y,r,g,rfl⟩ := s
    obtain ⟨k,t,l⟩ := ih g
    obtain ⟨v,_,z⟩ := dataLaw.mp r
    have q : i<m := List.mem_range.mp v
    simp [costs,cap,Nat.ne_of_lt q] at z
    refine ⟨(if i=0 then 0 else 1)+k,⟨_,_,dataLaw.mpr ⟨v,by omega,?_⟩,t,rfl⟩,?_⟩
    · simp [costs,cap];split <;> rfl
    split <;> omega

theorem excluded (a : 0<m) (p : Mark (starts m) (List.range (m+1)) (costs m true) (i,j)) :
    j<m := by
  have v : j<m+1 := List.mem_range.mp (value p).1.2
  by_cases h : j<m
  · exact h
  have e : j=m := by omega
  subst j
  obtain ⟨w,_,_,_,n,t⟩ := p
  obtain ⟨k,g,l⟩ := beats a t.1
  have u := t.2 _ _ g
  unfold Before at u
  simp only at u
  omega

theorem old (b : j<m) : costs m true i j=costs m false i j := by
  simp [costs,cap,b,Nat.lt_succ_of_lt b]

theorem pair (a : 0<m) : EquivData (starts m) (m+1) (costs m true) (costs m false) := by
  have s : Stable (starts m) (List.range (m+1)) (costs m true) (costs m false) := by
    rintro ⟨i,j⟩ p
    exact old (excluded a p)
  have l : Slows (starts m) (List.range (m+1)) (costs m true) (costs m false) := by
    rintro ⟨i,j⟩ v
    by_cases h : j<m
    · unfold Edits.get;simp only;rw [old h];exact laterSelf _
    have q : i<m := List.mem_range.mp v.1
    simp [Later,Edits.get,costs,cap,h,show i≠j by omega]
  refine ⟨(slowLaw l).mpr ⟨?_,s⟩,s⟩
  intro i j _ b
  have y : j<m := List.mem_range.mp b
  simp [Reach,Duel.Data.row,Duel.Data.restrict,old y]

#print axioms pair
end Gap
end Width
end Geometry
end Rewire
end Envelope
