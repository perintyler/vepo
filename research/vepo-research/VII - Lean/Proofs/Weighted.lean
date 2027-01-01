import Balance
namespace Menus
namespace Orbit
open Shared
variable {I J A X Y : Type} {k : Nat}

open Classical

def samples (fs : List (X → Y)) (x : X) := fs.map (fun f => f x)
def sameAt (F : Family Y) (fs gs : List (X → Y)) (x : X) :=
  ∀ p, F p → tally (samples fs x) p * gs.length=tally (samples gs x) p * fs.length

def Narrow (k : Nat) (F : Family Y) (fs : List ((I → A) → Y)) :=
  ∀ f∈fs, ∀ p, F p → ∃ js : List I, js.length≤k ∧
    ∀ x y, (∀ i∈js, x i=y i) → (p (f x) ↔ p (f y))

variable {fs gs : List ((I → A) → Y)} {F : Family Y}
theorem score (n : Narrow k F fs) {p} (e : F p) (m : Nat) :
    Span k (fun x => (↑(tally (samples fs x) p * m) : Int)) := by
  induction fs with
  | nil =>
    apply Span.term (js:=[]) (by simp)
    exact fun _ _ _ => rfl
  | cons f fs ih =>
    obtain ⟨js,l,v⟩ := n f (by simp) p e
    have t : Span k (fun x => if p (f x) then (m : Int) else 0) := by
      apply Span.term l
      intro x y h
      simp only [v x y h]
    have u := ih (fun g z => n g (by simp [z]))
    have eq : (fun x => (↑(tally (samples (f::fs) x) p * m) : Int))=
        fun x => (if p (f x) then (m : Int) else 0) + ↑(tally (samples fs x) p * m) := by
      funext x
      by_cases h : p (f x) <;> simp [tally,samples,h,Nat.succ_mul,Int.add_comm]
    rw [eq]
    exact .plus t u

theorem sparseLaw (a : A) (n : Narrow k F fs) (m : Narrow k F gs) :
    (∀ x, Sparse a k x → sameAt F fs gs x) ↔ ∀ x, sameAt F fs gs x := by
  refine ⟨?_,fun h x _ => h x⟩
  intro h x p e
  have t := Span.minus (score n e gs.length) (score m e fs.length)
  have w := interpolation (a:=a) t (fun y q => by simp [h y q p e]) x
  omega

def routes (rs : List (Route I J A)) := rs.map applyRoute

theorem narrowRoutes (rs : List (Route I J A)) (k : Nat) :
    Narrow k (Views J A k) (routes rs) := by
  rintro f m _ ⟨js,h,z,rfl⟩
  obtain ⟨r,_,rfl⟩ := List.mem_map.mp m
  obtain ⟨l,v⟩ := support r js
  exact ⟨_,Nat.le_trans l h,fun x y e => by simp only [v x y e]⟩

theorem routeLaw (a : A) (rs ts : List (Route I J A)) (k : Nat) :
    (∀ x, Sparse a k x → sameAt (Views J A k) (routes rs) (routes ts) x) ↔
    ∀ x, sameAt (Views J A k) (routes rs) (routes ts) x :=
  sparseLaw a (narrowRoutes rs k) (narrowRoutes ts k)

#print axioms sparseLaw
#print axioms routeLaw
end Orbit
end Menus

