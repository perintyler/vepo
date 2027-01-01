import LocalInfinite
namespace Shared
namespace Schedule
namespace Repair
open Profiles.Linear Deficit
open scoped Classical
variable {X S : Type} {fs gs : List (Feature X)} {p q t : X → Prop} {x : X} {xs : List X} {k : Nat}

variable {F : List (Feature X) → Prop}

variable {bits : List (S → Bool)} {r s : X × S → Prop} {ts : List (X → Bool)} {groups : List (Group X S)}

namespace Local
variable {A B : X → List (Feature S)} {zs : List (X × S)}

theorem maxCost (l : bits≠[]) (d : xs.Nodup)
    (p : supported r (fun _ => bits.map test) xs) :
    ∃ fs, maximumAt (family X bits) r fs ∧
      gap r fs=cost r (fun _ => bits.map test) xs+toll r (bits.map test) := by
  let u := fun _ : X × S => True
  have v : noLoss (unionRows r u) bits :=
    fun _ _ _ => (restrictLaw _ _).mpr (fun _ _ h z => h z (Or.inr trivial))
  let k := cost r (fun _ => bits.map test) xs+toll r (bits.map test)
  have h : affordable r u bits k := (exactCost l d p).mpr ⟨v,Nat.le_refl _⟩
  have b : ∀ fs, family X bits fs → gap r fs≤k := by
    rintro _ ⟨_,m,a,rfl⟩
    exact (globalPrice.mp h).2 _ m a
  obtain ⟨m,a⟩ := boardLaw l (show [fun _ : X => true]≠[] by simp)
  obtain ⟨fs,f⟩ := peak (F:=family X bits) ⟨_,_,m,a,rfl⟩ b
  have j : affordable r u bits (gap r fs) :=
    globalPrice.mpr ⟨v,fun _ n t => f.2 _ ⟨_,n,t,rfl⟩⟩
  exact ⟨_,f,Nat.le_antisymm (b _ f.1) ((exactCost l d p).mp j).2⟩

#print axioms maxCost
end Local
end Repair
end Schedule
end Shared
