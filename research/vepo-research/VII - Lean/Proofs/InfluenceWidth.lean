import InfluenceMasks
namespace Multilinear
namespace Influence
variable {i j n k d p q : Nat} {f g : Signal} {x s : Word}

open Cut Shared.Profiles.Linear

theorem projections {y : Word} (u : x.length=p) (v : y.length=q) (g : coeff f (x++y)≠0) :
    x∈masks p (active (p+q) f) ∧ y∈masks q (shift (active (p+q) f) p) := by
  constructor
  · apply allowedMem u
    rintro a b rfl
    rw [List.append_assoc,List.cons_append] at g
    exact coeffHit (by simp at u; simp;omega) g
  apply allowedMem v
  rintro a b rfl
  rw [← List.append_assoc] at g
  have e : active (p+q) f (x++a).length=true :=
    coeffHit (by simp at v; simp;omega) g
  simpa [shift,u] using e

theorem maskBudget (p q : Nat) (f : Signal) :
    Cut.width p q f (2^min (tally (active (p+q) f) p) (tally (shift (active (p+q) f) p) q)) := by
  rw [changeBasis]
  let l := masks p (active (p+q) f)
  let r := masks q (shift (active (p+q) f) p)
  by_cases h : tally (active (p+q) f) p≤tally (shift (active (p+q) f) p) q
  · rw [Nat.min_eq_left h]
    refine ⟨l.map Staircase.unit,by simp [l,maskCount],?_⟩
    intro y m
    let g (x : Word) := if x∈l then coeff f (x++y) else 0
    refine ⟨g,Staircase.supported (us:=l) _ (fun _ w => List.mem_map_of_mem w)
      (fun x w => by simp [g,w]),?_⟩
    intro x v
    by_cases a : x∈l
    · simp [g,table,a]
    have e : coeff f (x++y)=0 := Classical.byContradiction fun b =>
      a (projections (member.mp v) (member.mp m) b).1
    simp [g,table,e]
  rw [Nat.min_eq_right (by omega)]
  refine ⟨r.map (fun y x => coeff f (x++y)),by simp [r,maskCount],?_⟩
  intro y m
  by_cases a : y∈r
  · exact ⟨_,.feature (List.mem_map.mpr ⟨_,a,rfl⟩),fun _ _ => rfl⟩
  refine ⟨_,.zero,?_⟩
  intro x v
  exact Eq.symm (Classical.byContradiction fun b =>
    a (projections (member.mp v) (member.mp m) b).2)

def cap (p q d : Nat) := 2^min (min p q) (d*2^(d-1)/2)

theorem budget (a : degreeLE (p+q) d f) (h : binary (p+q) f) :
    Cut.width p q f (cap p q d) := by
  have u := junta a h
  rw [parts] at u
  obtain ⟨fs,l,v⟩ := maskBudget p q f
  refine ⟨fs,Nat.le_trans l (Nat.pow_le_pow_right (by decide) ?_),v⟩
  have := limited (active (p+q) f) p
  have := limited (shift (active (p+q) f) p) q
  omega

#print axioms maskBudget
#print axioms budget
end Influence
end Multilinear
