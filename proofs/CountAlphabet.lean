import ExpandCounts
namespace Counts
namespace Alphabet
open Envelope Winners
variable {α : Type} {xs w v : List α} {xs' ys : List Nat} {p : Rule α} {cs : Formula α}

def met (w : List α) (p : Rule α) := (p.demand : Int) ≤ (w.map p.coeff).sum
def accepts (w : List α) (cs : Formula α) := ∀ s∈cs, ∃ p∈s, met w p

def pull (f : Nat → α) (p : Rule α) : Rule Nat := ⟨p.coeff ∘ f,p.demand⟩
def translate (f : Nat → α) (cs : Formula α) := cs.map (List.map (pull f))

theorem translateLaw (f : Nat → α) :
    Models xs' ys (translate f cs) ↔ accepts ((expand xs' ys).map f) cs := by
  simp [Models,translate,Holds,dotExpand,accepts,met,pull,List.map_map]
  constructor
  · intro h s u
    obtain ⟨_,⟨p,a,rfl⟩,z⟩ := h s u
    exact ⟨p,a,z⟩
  intro h s u
  obtain ⟨p,a,z⟩ := h s u
  exact ⟨_,⟨_,a,rfl⟩,z⟩

theorem stable (e : v.Perm w) : accepts v cs ↔ accepts w cs := by
  have k (p : Rule α) : met v p ↔ met w p := by
    unfold met
    have a : (v.map p.coeff).sum=(w.map p.coeff).sum := by
      induction e with
      | nil => rfl
      | cons _ _ ih => simp [ih]
      | swap => simp;omega
      | trans _ _ ih gh => exact ih.trans gh
    rw [a]
  simp only [accepts,k]

variable [Inhabited α]

def symbol (xs : List α) (i : Nat) := xs[i]?.getD default
def columns (xs : List α) := List.range xs.length
def read (xs : List α) (ys : List Nat) := (expand (columns xs) ys).map (symbol xs)
def solveWord (xs : List α) (cs : Formula α) :=
  (search (columns xs) (translate (symbol xs) cs)).map (read xs)

theorem only : read xs ys ⊆ xs := by
  intro z m
  obtain ⟨i,b,rfl⟩ := List.mem_map.mp m
  have e := List.mem_range.mp (sub b)
  simp [symbol,List.getElem?_eq_getElem e,List.getElem_mem]

theorem foundWord (e : solveWord xs cs=some w) : w⊆xs ∧ accepts w cs := by
  obtain ⟨ys,h,rfl⟩ := Option.map_eq_some_iff.mp e
  exact ⟨only,(translateLaw _).mp (found h).1⟩

theorem represent [DecidableEq α] (u : w⊆xs) :
    ∃ ys, (read xs ys).Perm w := by
  have d : w.map (fun t => xs.idxOf t) ⊆ columns xs := by
    intro i m
    obtain ⟨t,b,rfl⟩ := List.mem_map.mp m
    exact List.mem_range.mpr (List.idxOf_lt_length_iff.mpr (u b))
  obtain ⟨ys,h⟩ := encode d
  refine ⟨ys,(h.map (symbol xs)).trans ?_⟩
  rw [List.map_map]
  suffices e : (w.map (symbol xs ∘ fun t => xs.idxOf t))=w by rw [e]
  refine (List.map_congr_left (g:=id) ?_).trans (List.map_id _)
  intro x m
  have a := List.idxOf_lt_length_iff.mpr (u m)
  simp [symbol,List.getElem?_eq_getElem a,List.getElem_idxOf]

theorem absence [DecidableEq α] :
    solveWord xs cs=none ↔ ∀ w, w⊆xs → ¬accepts w cs := by
  rw [solveWord,Option.map_eq_none_iff,missing]
  constructor
  · intro a w b r
    obtain ⟨ys,h⟩ := represent b
    exact a ys ((translateLaw _).mpr ((stable h).mpr r))
  intro a ys r
  exact a _ only ((translateLaw _).mp r)

#print axioms absence
end Alphabet
end Counts
