import RayGuard
namespace Envelope
namespace LiteralTest
namespace Rays
open Menus Winners Copies
variable {I : Nat → Prop} {H G : Row} {T U : Table} {i j n m c D : Nat} {ts : List Item}

variable {xs ys : List Token} {t : Token}

def absorb (D i : Nat) : List Token → List Token
  | [] => []
  | .pair a b n::ts =>
    if i=a ∧ D≤n then .pair a b (n+1)::ts else .pair a b n::absorb D i ts
  | t::ts => t::absorb D i ts

theorem absorbLaw (h : short T D) (r : ready D i xs) :
    bill (price T) (absorb D i xs) c=add (price T (.tick i) c) (bill (price T) xs c) := by
  induction xs with
  | nil => simp [ready] at r
  | cons t xs ih =>
    by_cases u : ∃ j n, D≤n ∧ t=.pair i j n
    · obtain ⟨j,n,a,rfl⟩ := u
      simp only [absorb,a,true_and,ite_true,bill,step h a,assoc]
    obtain ⟨j,n,a,m⟩ := r
    have k : ready D i xs :=
      ⟨j,n,a,(List.mem_cons.mp m).resolve_left (fun e => u ⟨j,n,a,e.symm⟩)⟩
    have z : absorb D i (t::xs)=t::absorb D i xs := by
      cases t with
      | pair x y b =>
        have p : ¬(i=x ∧ D≤b) := by
          rintro ⟨rfl,l⟩
          exact u ⟨y,b,l,rfl⟩
        simp [absorb,p]
      | old _ | tick _ => rfl
    rw [z,bill,ih k,bill,left]

def preserves (I : Nat → Prop) (D : Nat) (xs ys : List Token) :=
  plain I ys ∧ xs.length=ys.length ∧ (hasOld xs → hasOld ys) ∧
    ∀ j, ready D j xs → ready D j ys

theorem stay (v : plain I xs) : preserves I D xs (absorb D i xs) := by
  have grow (t u : Token) (xs ys : List Token) (a : preserves I D xs ys)
      (b : basic I u) (g : ∀ j, t=.old j → u=.old j)
      (k : ∀ j y n, D≤n → t=.pair j y n → ready D j [u]) :
      preserves I D (t::xs) (u::ys) := by
    refine ⟨?_,by simp [a.2.1],?_,?_⟩
    · intro z m
      rcases List.mem_cons.mp m with rfl|e
      · exact b
      exact a.1 _ e
    · rintro ⟨j,m⟩
      rcases List.mem_cons.mp m with e|e
      · exact ⟨j,by simp [g _ e.symm]⟩
      obtain ⟨l,p⟩ := a.2.2.1 ⟨j,e⟩
      exact ⟨l,List.mem_cons_of_mem _ p⟩
    rintro j ⟨y,n,f,m⟩
    apply (readyPlus (xs:=[u]) (ys:=ys)).mpr
    rcases List.mem_cons.mp m with e|e
    · exact Or.inl (k _ _ _ f e.symm)
    exact Or.inr (a.2.2.2 _ ⟨y,n,f,e⟩)
  induction xs with
  | nil => exact ⟨v,rfl,id,fun _ => id⟩
  | cons t xs ih =>
    have p : plain I xs := fun _ m => v _ (by simp [m])
    have a := v t (by simp)
    by_cases e : absorb D i (t::xs)=t::absorb D i xs
    · rw [e]
      exact grow _ _ _ _ (ih p) a (fun _ => id) (fun _ y n l b => ⟨y,n,l,by simp [b]⟩)
    cases t with
    | old _ | tick _ => exact False.elim (e rfl)
    | pair x y n =>
      rw [absorb] at e ⊢
      split
      · refine grow _ _ _ _ ⟨p,rfl,id,fun _ => id⟩ a (by simp) ?_
        rintro j k l b r
        cases r
        exact ⟨y,n+1,by omega,by simp⟩
      exact False.elim (e (by simp_all))

#print axioms absorbLaw
end Rays
end LiteralTest
end Envelope
