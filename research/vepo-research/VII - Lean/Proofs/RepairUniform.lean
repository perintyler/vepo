import RepairPeak
namespace Shared
namespace Schedule
namespace Repair
open Profiles.Linear Deficit
open scoped Classical
variable {X S : Type} {fs gs : List (Feature X)} {p q t : X → Prop} {x : X} {xs : List X} {k : Nat}

variable {F : List (Feature X) → Prop}

theorem simultaneous (d : directed F) (p q : X → Prop) (k : Nat) :
    (∃ xs, allowed q xs ∧ xs.length≤k ∧ uniform F (addRows p xs)) ↔
      uniform F (unionRows p q) ∧ ∀ fs, F fs → gap p fs≤k := by
  constructor
  · rintro ⟨xs,a,n,u⟩
    have h (fs) (m : F fs) := (bound fs p q k).mp ⟨_,a,n,u _ m⟩
    exact ⟨fun _ m => (h _ m).1,fun _ m => (h _ m).2⟩
  rintro ⟨u,l⟩
  by_cases e : ∃ fs, F fs
  · obtain ⟨fs,m⟩ := peak e l
    obtain ⟨xs,a,n,b⟩ := (bound fs p q k).mpr ⟨u _ m.1,l _ m.1⟩
    exact ⟨_,a,n,(transfer d m (fun _ h => Or.inl h)).mpr b⟩
  exact ⟨[],by simp [allowed],Nat.zero_le _,fun _ m => False.elim (e ⟨_,m⟩)⟩

theorem optimal (d : directed F) (m : maximumAt F p fs) (a : uniform F (unionRows p q)) :
    ∃ xs, allowed q xs ∧ greedy fs p xs ∧ uniform F (addRows p xs) ∧
      xs.length=gap p fs := by
  obtain ⟨xs,b,g,h⟩ := saturate fs p q
  have e := (minimal h).2.mpr g
  have v := (restrictLaw _ _).mpr (a _ m.1)
  unfold enough at h
  unfold need at e
  rw [v] at h e
  exact ⟨_,b,g,(transfer d m (fun _ w => Or.inl w)).mpr ((restrictLaw _ _).mp h),e⟩

#print axioms simultaneous
#print axioms optimal
end Repair
end Schedule
end Shared
