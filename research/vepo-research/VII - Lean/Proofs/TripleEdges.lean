import TripleSort
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

variable {D : SetList} {v s : Bits}

namespace Triples
variable {k n : Nat} {us : List Nat} {g : Energy}

abbrev Graph := List (List Nat)

def Covers (es : Graph) (D : SetList) := ∀ e∈es, ∃ i∈e, i∈D

def edges (t : Word) (ss : List Site) : Graph :=
  let vs := (ss.map Site.i).eraseDups
  vs.flatMap fun i => vs.flatMap fun j => vs.flatMap fun k =>
    if i<j ∧ j<k then
      if (values t ss i j k).any (· != 0) then [[i,j,k]] else []
    else []

theorem edgesLaw {e : List Nat} :
    e∈edges t ss ↔ ∃ i∈ss.map Site.i, ∃ j∈ss.map Site.i, ∃ k∈ss.map Site.i,
      i<j ∧ j<k ∧ e=[i,j,k] ∧ ∃ x, third (energy t ss) i j k x≠0 := by
  simp only [edges,List.mem_flatMap,List.mem_eraseDups]
  refine exists_congr fun i => and_congr_right fun _ =>
    exists_congr fun j => and_congr_right fun _ =>
    exists_congr fun k => and_congr_right fun _ => ?_
  split
  · rename_i h
    simp only [h.1,h.2,true_and]
    split
    · rename_i r
      simp only [List.any_eq_true,valuesLaw,bne_iff_ne] at r
      obtain ⟨a,⟨x,rfl⟩,p⟩ := r
      simp only [List.mem_singleton]
      exact ⟨fun z => ⟨z,x,p⟩,And.left⟩
    rename_i r
    simp only [List.any_eq_true,valuesLaw,bne_iff_ne] at r
    exact ⟨fun m => (List.not_mem_nil m).elim,fun ⟨_,x,p⟩ => (r ⟨_,⟨x,rfl⟩,p⟩).elim⟩
  simp;grind

theorem coverLaw : Covers (edges t ss) D ↔ Quadratic (energy t ss) D := by
  rw [hitLaw (energySupport t ss)]
  constructor
  · intro h i a j b k c p q r x
    apply Classical.byContradiction
    intro z
    obtain ⟨l,m,n,u,w,y,e,d,g⟩ := canonical (P:=fun i => i∈ss.map Site.i ∧ i∉D)
      ⟨a,p⟩ ⟨b,q⟩ ⟨c,r⟩ z
    obtain ⟨v,s,t⟩ := h _ (edgesLaw.mpr ⟨l,u.1,m,w.1,n,y.1,e,d,rfl,x,g⟩)
    simp only [List.mem_cons,List.not_mem_nil,or_false] at s
    rcases s with rfl|rfl|rfl
    · exact u.2 t
    · exact w.2 t
    exact y.2 t
  intro h e m
  obtain ⟨i,u,j,w,k,y,_,_,rfl,x,g⟩ := edgesLaw.mp m
  by_cases p : i∈D
  · exact ⟨_,by simp,p⟩
  by_cases q : j∈D
  · exact ⟨_,by simp,q⟩
  by_cases r : k∈D
  · exact ⟨_,by simp,r⟩
  exact (g (h i u j w k y p q r x)).elim

#print axioms coverLaw
end Triples
end PairwiseCost
end Residual
end Alignment
end CutModel
