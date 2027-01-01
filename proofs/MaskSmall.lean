import MaskVary
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

open scoped Classical
variable {ms : List (Feature S)}

def flat (fs : List (Feature X)) := ∀ f∈fs, ∀ x y, f x=f y

theorem constants (u : unital bs) (l : flat fs) (x : X) :
    covers (eligible bs fs) (masks bs) := by
  apply includeAll
  intro c m
  obtain ⟨b,n,rfl⟩ := List.mem_map.mp m
  have h : covers b.2 fs := by
    intro f p
    rw [show f=(fun y => f x*ones X y) by
      funext y;rw [ones,Rat.mul_one];exact l f p y x]
    exact .scale _ (u b n)
  exact List.mem_map.mpr ⟨_,List.mem_filter.mpr ⟨n,decide_eq_true h⟩,rfl⟩

theorem constantCase (u : unital bs) (l : flat fs) (h : given bs a fs) :
    (∀ f∈fs, ∀ x, f x=0) ∨ Span (eligible bs fs) a := by
  by_cases v : ∀ f∈fs, ∀ x, f x=0
  · exact Or.inl v
  simp only [Classical.not_forall] at v
  obtain ⟨f,m,x,q⟩ := v
  exact Or.inr (pass (constants u l x) (recoverMask (h _ m) q))

theorem smallCase (w : tiny X) (u : unital bs) (h : given bs a fs) :
    (∀ f∈fs, ∀ x, f x=0) ∨ Span (eligible bs fs) a := by
  by_cases l : flat fs
  · exact constantCase u l h
  simp only [flat,Classical.not_forall] at l
  obtain ⟨f,m,x,y,v⟩ := l
  exact Or.inr (varying (h _ m) v
    (fun _ n _ r q g _ => interpolate w (u _ n) r q g))

#print axioms smallCase
end Schedule
end Shared
