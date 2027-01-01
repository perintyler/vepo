import TagOne
namespace EndTrim
namespace Layers
open scoped Classical
variable {X I : Type} {xs : List X} {A : X → Prop} {F : I → X → Prop}
variable {i : I} {is js : List I} {n d k q g : Nat} {ms : Word}

def picks : Nat → List I → List (List I)
  | 0,_ => [[]]
  | _+1,[] => []
  | n+1,i::is => picks (n+1) is ++ (picks n is).map (i::·)

theorem lengthPick (h : js∈picks n is) : js.length=n := by
  induction is generalizing js n with
  | nil => cases n <;> simp [picks] at h;subst js;rfl
  | cons i is ih =>
    cases n with
    | zero => simp [picks] at h;subst js;rfl
    | succ n =>
      rw [picks,List.mem_append] at h
      rcases h with h|h
      · exact ih h
      obtain ⟨ks,t,rfl⟩ := List.mem_map.mp h
      exact congrArg Nat.succ (ih t)

noncomputable def weight (xs : List X) (A : X → Prop) (F : I → X → Prop) (js : List I) :=
  hits xs (fun x => A x ∧ ∀ i∈js, F i x)

noncomputable def layer (xs : List X) (A : X → Prop) (F : I → X → Prop)
    (is : List I) (n : Nat) := ((picks n is).map (weight xs A F)).sum

noncomputable def avoid (xs : List X) (A : X → Prop) (F : I → X → Prop) (is : List I) :=
  hits xs (fun x => A x ∧ ∀ i∈is, ¬F i x)

theorem zeroLayer : layer xs A F is 0=hits xs A := by simp [layer,picks,weight]

theorem push : layer xs A F (i::is) (n+1)=
    layer xs A F is (n+1)+layer xs (fun x => A x ∧ F i x) F is n := by
  have e : (weight xs A F) ∘ (i::·)=weight xs (fun x => A x ∧ F i x) F := by
    funext js
    unfold Function.comp weight
    simp [and_assoc]
  rw [layer,picks,List.map_append,List.map_map,e,List.sum_append]
  rfl

#print axioms push
end Layers
end EndTrim
