import MenuMap
import Verifier
namespace Menus
open Shared
variable {X Y Z I J H A B V : Type} {k l n : Nat}
open Trace

def exactOutputs (Y : Type) : Family Y := fun p => ∃ y, p=Eq y

def functional (f : X → Y) (x : X) (y : Y) := f x=y

theorem deterministic {D : Mask (I → A)} {f : (I → A) → Y} :
    Pulls D (Views I A k) (exactOutputs Y) (functional f) ↔
    ∀ x, D x → ∃ js : List I, js.length≤k ∧
      ∀ y, D y → (∀ i∈js, x i=y i) → f x=f y := by
  constructor
  · intro h x a
    have m := h (Eq (f x)) ⟨_,rfl⟩
    obtain ⟨js,b,r⟩ := cylinders.mpr m x a ⟨f x,rfl,rfl⟩
    refine ⟨js,b,?_⟩
    intro y c e
    obtain ⟨z,u,v⟩ := r y c e
    exact Eq.trans v (Eq.symm u)
  · rintro h _ ⟨_,rfl⟩
    apply cylinders.mp
    rintro x a ⟨z,u,rfl⟩
    obtain ⟨js,b,r⟩ := h x a
    exact ⟨js,b,fun y c e => ⟨f y,rfl,(Eq.symm u).trans (r y c e)⟩⟩

theorem logs [DecidableEq V] [DecidableEq B] {is : List I} (all : ∀ i, i∈is)
    (D : Mask (Input I V)) (m : Observer I V B A) :
    Preserves D (Views I V k) (exactOutputs (List B)) (functional (fun x => log x m)) ↔
      ∀ x, D x → ∃ test, Checks D x m test ∧ (reads x test).length≤k := by
  rw [finiteMap all,deterministic]
  constructor
  · intro h x a
    obtain ⟨js,b,c⟩ := h x a
    obtain ⟨t,e,r⟩ := (attainable (m:=m) a js).mpr c
    exact ⟨t,e,r.symm ▸ b⟩
  · intro h x a
    obtain ⟨t,e,r⟩ := h x a
    exact ⟨reads x t,r,accepting a e⟩
#print axioms logs
end Menus
