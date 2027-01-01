import DeficitStep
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

def hidden (h : Y → X) (gs fs : List (Feature X)) :=
  ∀ g, Span gs g → (∀ y, g (h y)=0) → Span fs g

theorem transportLoss (h : Y → X) (l : covers gs fs) (m : covers fs gs) :
    loss h gs=loss h fs := by
  unfold loss
  rw [same l m,same (imageCover h l) (imageCover h m)]

theorem grow (h : Y → X) (l : covers gs fs) : loss h fs ≤ loss h gs := by
  have e : loss h gs=loss h (gs++fs) := by
    apply transportLoss
    · intro u m
      rcases List.mem_append.mp m with n|n
      · exact .feature n
      exact l _ n
    exact includeAll (fun _ n => List.mem_append_left _ n)
  rw [e]
  clear e l
  induction gs with
  | nil => exact Nat.le_refl _
  | cons g gs ih => exact Nat.le_trans ih (step h g _).1

theorem stay (p : hidden h (gs++fs) fs) : loss h (gs++fs)=loss h fs := by
  induction gs with
  | nil => rfl
  | cons g gs ih =>
    have e := ih (fun _ v => p _ (more v g))
    refine Eq.trans ((step h g (gs++fs)).2.mpr ?_) e
    intro v
    obtain ⟨u,m,t⟩ := liftAlong v
    have a : Span fs (fun x => g x-u x) :=
      p _ (subtract (.feature List.mem_cons_self) (more m _)) (fun y => by
        change g (h y)-u (h y)=0
        rw [show u (h y)=g (h y) from congrFun t y,Rat.sub_self])
    have b := Span.add (pass (includeAll (fun _ n => List.mem_append_right gs n)) a) m
    simpa only [Rat.sub_add_cancel] using b

#print axioms grow
#print axioms stay
end Deficit
end Schedule
end Shared
