import PosteriorTest
namespace Occupancy
namespace Posterior
open Hall Hall.Seed Hall.Seed.Anonymous Batch Marginal Marginal.Stop Marginal.Stop.Many
open scoped Classical
variable {I X Y Z K : Type} {is js : List I} {obs : I → List X} {key : X → K}
variable {accept : I → Y → Prop} {choices : List Y} {n : Nat} {f g : Int}

variable {i j : I} {x y : X}

def safe (is : List I) (obs : I → List X) (key : X → K) :=
  ∀ i∈is, ∀ j∈is, ∀ (loss : I → Bool → Int) (t : X → Bool), ∃ u : K → Bool,
    risk obs [i,j] loss (u ∘ key)≤risk obs [i,j] loss t

theorem strictOne {us : List X} {A B : X → Int} (m : x∈us)
    (p : ∀ z∈us, A z≤B z) (h : A x<B x) : add us A<add us B := by
  induction us with
  | nil => contradiction
  | cons y us ih =>
    have a := p y List.mem_cons_self
    have b := fun z (t : z∈us) => p z (List.mem_cons_of_mem y t)
    rw [add,add]
    rcases List.mem_cons.mp m with rfl|m
    · have := weaker b
      omega
    have := ih m b
    omega

theorem optimum {us : List X} {A B : X → Int} (m : x∈us) (r : y∈us)
    (p : A x<B x) (q : B y<A y) (e : key x=key y) (u : K → Bool) :
    add us (fun z => if A z<B z then A z else B z)<
    add us (fun z => if u (key z) then A z else B z) := by
  have l (z : X) (_ : z∈us) : (if A z<B z then A z else B z)≤
      (if u (key z) then A z else B z) := by split <;> split <;> omega
  cases t : u (key y)
  · exact strictOne m l (by simp [e,t,p])
  exact strictOne r l (by simp [t,Int.not_lt.mpr (Int.le_of_lt q),q])

#print axioms optimum
end Posterior
end Occupancy
