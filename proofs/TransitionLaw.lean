import TransitionUpper
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Transition
open Mean.Ratio
variable {m d j i : Nat} {us vs : List Nat}

def successful (us : List Nat) (b n : Nat) (seeds : List Z)
    (est : List (Record Nat) → Z → Int × Int) :=
  succeeds (report us) n seeds est (gain us b)

theorem scaleLaw (t : 64≤T) (b : Nat) :
    ∃ us vs, side T us vs ∧ ∀ (Z : Type) (seeds : List Z) (n : Nat)
      (est : List (Record Nat) → Z → Int × Int),
      0<seeds.length → successful us b n seeds est → successful vs b n seeds est →
      level T b≤16777216+240*n := by
  by_cases w : late T b
  · obtain ⟨us,vs,a,g⟩ := obstruction t w
    refine ⟨_,_,a,?_⟩
    intro Z seeds n est h p q
    have := scaleLower t (g Z seeds n est h p q)
    omega
  have h : level T b≤16777216 := rate t (early t w)
  obtain ⟨m,j,p,_,e⟩ := fill T (by omega)
  have a := identity (d:=0) p (by simpa using e : 4*m+3*j+10*0=T)
  exact ⟨_,_,a,fun _ _ _ _ _ _ _ => by omega⟩

#print axioms scaleLaw
end Transition
end Marginal
end Occupancy
