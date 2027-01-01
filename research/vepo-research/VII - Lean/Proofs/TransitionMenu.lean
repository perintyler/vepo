import TransitionRepresentation
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Transition
open Mean.Ratio
variable {m d j i : Nat} {us vs : List Nat}

open BinaryMenu

def challenge (T b : Nat) (xs ys : List Word) :=
  menuSide T xs ys ∧ ∀ (Z : Type) (seeds : List Z) (n : Nat)
    (est : List (Record Word) → Z → Int × Int),
    0<seeds.length → succeeds (report xs) n seeds est (gain xs b) →
    succeeds (report ys) n seeds est (gain ys b) → level T b≤16777216+240*n

theorem menuLaw (t : 64≤T) (b : Nat) :
    ∃ d, 0<d ∧ ∃ ws zs : List Word, ws.length=T ∧ zs.length=T ∧ Long ws d ∧ Long zs d ∧
      challenge T b (run ws (T+d)) (run zs (T+d)) := by
  obtain ⟨us,vs,h,c⟩ := scaleLaw t b
  obtain ⟨d,l,ws,zs,a,e,p,q,f,v,r,s⟩ := representationPair h
  refine ⟨_,l,_,_,a,e,p,q,?_⟩
  rw [r,s]
  refine ⟨mapped v h,?_⟩
  intro Z seeds n est u g y
  exact c Z seeds n (adapt f est) u (simulate v g) (simulate v y)

#print axioms menuLaw
end Transition
end Marginal
end Occupancy
