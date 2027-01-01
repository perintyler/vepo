import DeficitRare
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

open scoped Classical
variable {Y : Type} {h : Y → X} {u : Feature Y}

variable {ms : List (Feature S)} {r : X × S → Prop} {x : X}

variable {bits : List (S → Bool)} {ts : List (X → Bool)} {groups : List (Group X S)}

namespace Deficit

variable {xs : List X}

theorem rareSum (x : X) (d : xs.Nodup) :
    subtotal (rare x) xs [test gate]=(if x∈xs then 1 else 0) := by
  induction xs with
  | nil => simp [subtotal]
  | cons y ys ih =>
    obtain ⟨u,v⟩ := List.nodup_cons.mp d
    have w := ih v
    unfold subtotal at w ⊢
    rw [List.map_cons,List.sum_cons,rarePrice,w]
    by_cases h : y=x
    · subst y; simp [u]
    simp [h,Ne.symm h]

theorem totalSum (xs : List X) :
    subtotal (fun _ => True) xs [test gate]=xs.length := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    unfold subtotal at ih ⊢
    rw [List.map_cons,List.sum_cons,ih]
    have k : onRows (sectionAt (fun _ => True) x) [test gate]=1 :=
      (allRows _).trans gatePrice
    rw [k,List.length_cons,Nat.add_comm]

theorem rareWorst (x : X) (d : xs.Nodup) (c : ∀ x, x∈xs) :
    worst (rare x) xs [gate]=xs.length-1 := by
  change value (fun _ => True) xs [test gate]-value (rare x) xs [test gate]=_
  unfold value
  rw [totalSum,rareSum x d,ite_eq_left (c x),extraGate (x:=x) _ trivial,
    extraGate (x:=x) _ (Or.inl rfl)]
  omega

theorem nonzeroRank {x : X} (v : f x≠0) : rank [f]=1 := by
  apply (full (fs:=[f])).mpr
  refine ⟨fun p => ?_,trivial⟩
  obtain ⟨_,m,_⟩ := nonzero p v
  cases m

#print axioms rareWorst
end Deficit
end Schedule
end Shared
