import MaskSmall
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

open scoped Classical
variable {ms : List (Feature S)}

noncomputable def atom (x : X) (t : X) := decide (t=x)
noncomputable def either (x y : X) (t : X) := atom x t || atom y t

def pairTest (t : X → Bool) := [ones X,test t]

theorem agrees {x y : X} (l : ∀ h∈fs, h x=h y) (p : Span fs f) : f x=f y := by
  induction p with
  | zero => rfl
  | feature m => exact l _ m
  | add _ _ u v => simp [u,v]
  | scale _ _ u => simp [u]

theorem unfit {x y z : X} (u : x≠y) (v : x≠z) (w : y≠z) :
    ¬covers (pairTest (atom x)) (pairTest (either x y)) ∧
    ¬covers (pairTest (atom y)) (pairTest (either x y)) ∧
    test (either x y) x≠0 := by
  have t : test (either x y)∈pairTest (either x y) := by simp [pairTest]
  refine ⟨fun p => ?_,fun p => ?_,by simp [test,either,atom,bit]⟩
  · have e := agrees (x:=y) (y:=z) (by simp [ones,pairTest,test,atom,bit,u.symm,v.symm]) (p _ t)
    simp [test,either,atom,bit,v.symm,w.symm] at e
  have e := agrees (x:=x) (y:=z) (by simp [ones,pairTest,test,atom,bit,u,w.symm]) (p _ t)
  simp [test,either,atom,bit,v.symm,w.symm] at e

theorem unionTest {x y : X} (u : x≠y) :
    test (either x y)=(fun t => test (atom x) t+test (atom y) t) := by
  funext t
  by_cases h : t=x
  · subst t;simp [test,either,atom,bit,u,Rat.add_zero]
  by_cases w : t=y
  · subst t;simp [test,either,atom,bit,h,Rat.zero_add]
  simp [test,either,atom,bit,h,w,Rat.add_zero]

def paint (ms : List (Feature S)) (t : X → Bool) := ms.map (fun b => (b,pairTest t))

noncomputable def board (ls : List (Feature S)) (a : Feature S) (rs : List (Feature S))
    (x y : X) := paint ls (atom y) ++ (a,pairTest (atom x))::paint rs (atom y)

theorem boardMasks (ls : List (Feature S)) (a : Feature S) (rs : List (Feature S)) (x y : X) :
    masks (board ls a rs x y)=ls++a::rs := by simp [board,masks,paint,Function.comp_def]

theorem boardUnit (ls : List (Feature S)) (a : Feature S) (rs : List (Feature S)) (x y : X) :
    unital (board ls a rs x y) := by
  intro b m
  apply Span.feature
  simp only [board,paint,List.mem_append,List.mem_cons,List.mem_map] at m
  rcases m with ⟨_,_,rfl⟩|rfl|⟨_,_,rfl⟩ <;> simp [pairTest]

#print axioms unfit
end Schedule
end Shared
