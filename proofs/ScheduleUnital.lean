import ScheduleDirect
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

def ones (X : Type) : Feature X := fun _ => 1
def unital (bs : List (Block X S)) := ∀ b∈bs, Span b.2 (ones X)

theorem liftOnes (u : unital bs) (h : Span (masks bs) a) :
    Span (pack bs) (tensor a (ones X)) := by
  apply pass _ (scaleRight (ones X) h)
  intro t m
  obtain ⟨c,n,rfl⟩ := List.mem_map.mp m
  obtain ⟨⟨d,gs⟩,w,rfl⟩ := List.mem_map.mp n
  apply pass _ (scaleLeft d (u _ w))
  exact includeAll (fun _ e => List.mem_flatMap.mpr ⟨_,w,e⟩)

theorem necessity [Nonempty X] (h : free (pack bs)) (u : unital bs) : free (masks bs) := by
  induction bs with
  | nil => trivial
  | cons b bs ih =>
    obtain ⟨a,fs⟩ := b
    rw [packStep] at h
    have z : unital bs := fun _ p => u _ (List.mem_cons_of_mem _ p)
    have m : Span fs (ones X) := u (a,fs) (by simp)
    refine ⟨fun p => ?_,ih (finalFree h) z⟩
    have e := disjoint h (scaleLeft a m) (liftOnes z p)
    obtain ⟨x⟩ := ‹Nonempty X›
    have v : a=(fun _ => 0) := by
      funext s
      simpa only [tensor,ones,Rat.mul_one] using congrFun e (x,s)
    cases fs with
    | nil =>
      obtain ⟨_,l,_⟩ := nonzero m (show ones X x≠0 by unfold ones;grind)
      cases l
    | cons f fs =>
      apply h.1
      rw [v,show tensor (fun _ : S => 0) f=(fun _ => 0) by funext t;simp [tensor,Rat.zero_mul]]
      exact .zero

theorem sufficesFree (w : ∀ b∈bs, free b.2) (h : free (masks bs)) : free (pack bs) := by
  induction bs with
  | nil => trivial
  | cons b bs ih =>
    obtain ⟨a,fs⟩ := b
    exact direct (w (a,fs) (by simp)) h.1 (ih (fun _ m => w _ (List.mem_cons_of_mem _ m)) h.2)

#print axioms necessity
#print axioms sufficesFree
end Schedule
end Shared
