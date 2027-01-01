import TraceMenu
namespace Menus
open Shared
variable {X Y Z I J H A B V : Type} {k l n : Nat}

def Unary (f : (I → A) → B) :=
  (∀ x y, f x=f y) ∨ ∃ i, ∀ x y, x i=y i → f x=f y

def determined (f : (I → A) → B) (x : I → A) (i : I) :=
  ∀ y, x i=y i → f x=f y

theorem pin {f : (I → A) → B} {x y} {i j : I}
    (a : determined f x i) (b : determined f y j) (e : f x≠f y) : i=j := by
  classical
  by_cases same : i=j
  · exact same
  let w (l : I) := if l=i then x l else y l
  have u := a w (by simp [w])
  have v := b w (by simp [w,Ne.symm same])
  exact False.elim (e (u.trans v.symm))

theorem elementary (f : (I → A) → B) :
    Pulls (fun _ => True) (Views I A 1) (exactOutputs B) (functional f) ↔ Unary f := by
  rw [deterministic]
  constructor
  · intro h
    by_cases z : ∀ x y, f x=f y
    · exact .inl z
    have witness : ∃ x y, f x≠f y := by
      apply Classical.byContradiction
      exact fun e => z (fun x y => Classical.byContradiction (fun w => e ⟨x,y,w⟩))
    obtain ⟨x,y,r⟩ := witness
    have pick (w : I → A) : ∃ i, determined f w i := by
      obtain ⟨js,l,v⟩ := h w trivial
      cases js with
      | nil =>
        exact False.elim (r ((v x trivial (by simp)).symm.trans (v y trivial (by simp))))
      | cons i is =>
        have : is=[] := by simpa using l
        subst is
        exact ⟨i,fun m e => v m trivial (by simpa using e)⟩
    obtain ⟨i,a⟩ := pick x
    obtain ⟨j,b⟩ := pick y
    have eq := pin a b r
    subst j
    refine .inr ⟨i,?_⟩
    intro w t p
    obtain ⟨s,u⟩ := pick w
    have l : s=i := by
      by_cases c : f w=f x
      · exact pin u b (fun d => r (c.symm.trans d))
      exact pin u a c
    subst s
    exact u t p
  · rintro (a|⟨i,h⟩) x _
    · exact ⟨[],by simp,fun y _ _ => a x y⟩
    · exact ⟨[i],by simp,fun y _ e => h x y (e i (by simp))⟩

theorem unaryLaw {is : List I} (all : ∀ i, i∈is) (f : (I → A) → B) :
    Preserves (fun _ => True) (Views I A 1) (exactOutputs B) (functional f) ↔ Unary f :=
  (finiteMap all).trans (elementary f)

def mux (x : Fin 3 → Bool) := if x 0 then x 1 else x 2

theorem adaptiveSupport :
    Pulls (fun _ => True) (Views (Fin 3) Bool 2) (exactOutputs Bool) (functional mux) ∧
    ¬∃ i j, ∀ x y, x i=y i → x j=y j → mux x=mux y := by
  constructor
  · rw [deterministic]
    intro x _
    refine ⟨[0,if x 0 then 1 else 2],by simp,?_⟩
    intro y _ p
    have a := p 0 (by simp)
    have b := p _ (List.mem_cons_of_mem _ List.mem_cons_self)
    cases e : x 0 <;> simp [mux,e,← a] at b ⊢ <;> exact b
  · rintro ⟨i,j,h⟩
    let t (x : Fin 3 → Bool) := x
    have z : ∀ i j : Fin 3, ∃ a b c d e f : Bool,
        let x := t (Fin.cases a (Fin.cases b (fun _ => c)))
        let y := t (Fin.cases d (Fin.cases e (fun _ => f)))
        x i=y i ∧ x j=y j ∧ mux x≠mux y := by unfold t; decide +kernel
    obtain ⟨_,_,_,_,_,_,a,b,c⟩ := z i j
    exact c (h _ _ a b)
#print axioms unaryLaw
#print axioms adaptiveSupport
end Menus
