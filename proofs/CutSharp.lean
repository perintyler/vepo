import CutRequired
namespace CutModel
namespace Selector
open Residue

def Simple (D : SetList) (f : File) := f.j∈D ∨ delta f.tab≤0

theorem simpleNet (fs : List File) (D : SetList) (z : Bits)
    (a : ∀ f∈fs, Simple D f) :
    ∃ g, ∀ x h, value g x h=price (restrict fs D z) x := by
  induction fs with
  | nil => exact ⟨⟨0,[]⟩,fun _ _ => rfl⟩
  | cons f fs ih =>
    obtain ⟨g,b⟩ := ih (fun r m => a _ (by simp [m]))
    let F := clamp D z f
    have e : delta F.tab≤0 := by
      have c := a f (by simp)
      unfold Simple at c
      by_cases u : f.i∈D <;> by_cases v : f.j∈D
      all_goals simp [F,clamp,takeBit,u,v,delta] at c ⊢ <;> omega
    refine ⟨merge (pairNet (F.i,F.j) F.tab) g,?_⟩
    intro x h
    rw [combine,pair _ _ _ _ (fun _ => e),b]
    rfl

theorem allSimple (k : Nat) : ∀ f∈files k, Simple (List.range k) f := by
  intro f m
  obtain ⟨j,_,p⟩ := List.mem_flatMap.mp m
  rcases List.mem_append.mp p with r|r
  · simp only [base,List.mem_cons,List.not_mem_nil,or_false] at r
    rcases r with rfl|rfl|rfl <;> right <;> simp [delta,bit]
  obtain ⟨i,a,t⟩ := List.mem_flatMap.mp r
  simp only [links,List.mem_cons,List.not_mem_nil,or_false] at t
  rcases t with rfl|rfl <;> exact .inl a

theorem balancePins (k : Nat) : Balanced (delete (signs (files k)) (List.range k)) := by
  let z := Flow.probe
  apply (pinLaw _ _ z).mp
  obtain ⟨g,h⟩ := simpleNet _ _ z (allSimple k)
  refine ⟨z,g,?_⟩
  intro x
  have t (y : Bits) : value g x y=recode (CutModel.residual (price (files k)) (List.range k) z) z x := by
    rw [h,restrictLaw,recode]
    have s : flipBits z x=x := by funext i;simp [flipBits,z,Flow.probe]
    rw [s]
  exact ⟨⟨z,t z⟩,fun y => by simp [t]⟩

theorem sharp (k : Nat) :
    Minimum (signs (files k)) (List.range k) ∧
    ∀ w, Width (Best (price (files k))) w ↔ 2^(k+1)≤w := by
  have a := balancePins k
  constructor
  · refine ⟨List.nodup_range,a,?_⟩
    intro D _ t
    have u := needed (bound t)
    rw [List.length_range]
    exact Nat.le_of_not_gt (fun h => (Nat.not_lt_of_le u)
      (Nat.pow_lt_pow_right (by decide) (by omega)))
  intro w
  refine ⟨needed,?_⟩
  intro l A p
  obtain ⟨m,t,s,g⟩ := bound a A p
  rw [List.length_range] at t
  exact ⟨m,Nat.le_trans t l,s,g⟩

#print axioms sharp
end Selector
end CutModel
