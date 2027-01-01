import FiberRank
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

open scoped Classical
variable {Y : Type} {h : Y → X} {u : Feature Y}

variable {ms : List (Feature S)} {r : X × S → Prop} {x : X}

def locally (r : X × S → Prop) (ms : List (Feature S)) :=
  ∀ x, separates (fun s => r (x,s)) ms

theorem localEnough (q : locally r (masks bs)) : separates r (pack bs) := by
  intro f p g z
  exact q z.1 _ (sectionSpan p z.1) (fun _ m => g _ m) z.2

theorem shared (p : Span ms a) (v : ∀ b∈ms, Span (pack bs) (tensor b f)) :
    Span (pack bs) (tensor a f) := by
  apply pass _ (scaleRight f p)
  intro g m
  obtain ⟨_,n,rfl⟩ := List.mem_map.mp m
  exact v _ n

theorem localNeed (p : separates r (pack (paint ms (atom x)))) :
    separates (fun s => r (x,s)) ms := by
  intro a h v s
  have b := shared (bs:=paint ms (atom x)) (f:=test (atom x)) h (by
    intro c l
    apply Span.feature
    exact List.mem_flatMap.mpr ⟨_,List.mem_map.mpr ⟨_,l,rfl⟩,List.mem_map_of_mem
      (show test (atom x)∈pairTest (atom x) by simp [pairTest])⟩)
  have w : ∀ z, r z → tensor a (test (atom x)) z=0 := by
    rintro ⟨y,t⟩ m
    by_cases e : y=x
    · subst y;simp [tensor,v _ m,Rat.zero_mul]
    simp [tensor,test,atom,bit,e,Rat.mul_zero]
  simpa [tensor,test,atom,bit,Rat.mul_one] using p _ b w (x,s)

theorem fiberLaw :
    (∀ bs : List (Block X S), masks bs=ms → onRows r (pack bs)=rank (pack bs)) ↔
    locally r ms := by
  constructor
  · intro p x
    apply localNeed
    exact (restrictLaw _ _).mp (p _ (by simp [masks,paint,Function.comp_def]))
  rintro q bs rfl
  exact (restrictLaw _ _).mpr (localEnough q)

#print axioms fiberLaw
end Schedule
end Shared
