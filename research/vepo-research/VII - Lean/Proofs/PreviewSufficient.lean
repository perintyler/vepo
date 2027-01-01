import PreviewChoice
namespace Cache
namespace Preview
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal
variable {X K E : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n d : Nat} {k : K} {q : List (Event X E)}

theorem sufficient (s : Short n src dst f) (b : Room (n-d) src dst f) :
    Correct n d src dst f (choice n d src f (E:=E)) := by
  refine ⟨?_,fun _ _ l v => Preview.valid l v s b,?_⟩
  · intro t l v
    rw [current (by simpa)]
    split
    · simp [remember,used,pack]
    apply List.eq_nil_iff_forall_not_mem.mpr
    intro k m
    have r := seen (q:=[]) (t:=t) (f:=f) (by simpa) (pendingMem.mp m)
    simp [used] at r
  intro q e t l v
  constructor
  · obtain ⟨x,h⟩ := e
    cases h with
    | false => cases x <;> exact True.intro
    | true =>
      cases x with
      | error =>
        obtain ⟨_,_,r⟩ := Residence.cut (by simp [Fits]) v
        cases r with
        | step a _ _ _ => cases a
      | ok x =>
        apply Preview.has l v
        exact Or.inl ⟨rfl,rfl⟩
  intro k m
  rw [current (by simp;omega)] at m
  split at m
  · next h =>
    rw [current (by simpa),ite_eq_left (by simp at h;omega : q.length<n-d)]
    rw [List.map_append,List.map_singleton] at m
    exact Causal.allowed _ _ m
  rcases Preview.before (e:=Cache.encode f e) (pendingMem.mp m) with a|a
  · exact .inl (Preview.has l v a)
  exact .inr a

#print axioms sufficient
end Preview
end Cache
