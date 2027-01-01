import FiberCodes
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

open scoped Classical
variable {Y : Type} {h : Y → X} {u : Feature Y}

variable {ms : List (Feature S)} {r : X × S → Prop} {x : X}

variable {bits : List (S → Bool)} {ts : List (X → Bool)} {groups : List (Group X S)}

noncomputable def pickCode (r : X × S → Prop) (bits : List (S → Bool)) (w : List Bool)
    (x : X) := decide (code r bits x=w)

noncomputable def selectors (r : X × S → Prop) (bits : List (S → Bool)) :=
  (codes bits).map (pickCode r bits)

theorem chooseOne (p : locally r (bits.map test)) (h : ¬anchor r (bits.map test)) (w : List Bool) :
    ∃ a, Span (bits.map test) a ∧ ∀ x s, code r bits x=w → r (x,s) → a s=1 := by
  by_cases u : ∃ x, code r bits x=w
  · obtain ⟨x,rfl⟩ := u
    obtain ⟨a,v,g⟩ := representOne (p x) (fun e => h ⟨_,e⟩)
    exact ⟨_,v,fun _ _ e => transportOne e.symm v g _⟩
  exact ⟨_,.zero,fun x _ e => False.elim (u ⟨x,e⟩)⟩

theorem assemble (p : locally r (bits.map test)) (h : ¬anchor r (bits.map test))
    {ws : List (List Bool)} (d : ws.Nodup) (n : ∀ w∈ws, w∈codes bits) :
    ∃ f, Span (pack ((boards bits (selectors r bits)).map liftGroup)) f ∧
      ∀ z, r z → f z=if code r bits z.1∈ws then 1 else 0 := by
  induction ws with
  | nil => exact ⟨_,.zero,fun z _ => by simp⟩
  | cons w ws ih =>
    obtain ⟨u,l⟩ := List.nodup_cons.mp d
    obtain ⟨f,g,e⟩ := ih l (fun _ m => n _ (List.mem_cons_of_mem _ m))
    obtain ⟨a,v,k⟩ := chooseOne p h w
    have b : pickCode r bits w∈selectors r bits :=
      List.mem_map_of_mem (n _ List.mem_cons_self)
    refine ⟨_,.add (transferSpan v b) g,?_⟩
    rintro ⟨x,s⟩ m
    have y := e (x,s) m
    by_cases j : code r bits x=w
    · simp [tensor,test,pickCode,bit,j,k x s j m,y,u,Rat.add_zero]
    simp [tensor,test,pickCode,bit,j,y,Rat.mul_zero,Rat.zero_add]

#print axioms assemble
end Schedule
end Shared
