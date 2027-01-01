import CopyNetwork
namespace CutModel
namespace Transport
open Allocation

structure Answer where
  x : Bits
  y : Bits
  margin : Int

def test (vs : List Nat) (es : List Ticket) (s t : Volume) : Answer :=
  let g := network vs es s t
  let r := Flow.solve g.arcs
  ⟨r.x,r.h,g.offset+r.steps⟩

theorem strongest (vs : List Nat) (es : List Ticket) (s t : Volume) :
    let r := test vs es s t
    slack vs es s t r.x r.y=r.margin ∧ ∀ x y, r.margin≤slack vs es s t x y := by
  obtain ⟨a,b⟩ := Flow.optimum (network vs es s t)
  simp only [priceLaw] at a b
  exact ⟨a,fun x y => Int.le_trans (Int.le_of_eq a.symm) (b x y).2⟩

theorem splitLaw (vs : List Nat) (es : List Ticket) (s t : Volume)
    (a : vs.Nodup) (b : covers vs es) (c : outside vs s t) :
    split es s t ↔ 0≤(test vs es s t).margin := by
  obtain ⟨e,f⟩ := strongest vs es s t
  constructor
  · intro p
    rw [← e]
    exact cuts a b p _ _
  intro h
  exact restore a b c (fun x y => Int.le_trans h (f x y))

#print axioms strongest
#print axioms splitLaw
end Transport
end CutModel
