import TripleBudget
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

variable {D : SetList} {v s : Bits}

namespace Triples
variable {k n : Nat} {us : List Nat} {g : Energy}

variable {es : Graph} {A B e : SetList}

def solve (t : Word) (ss : List Site) (us : SetList) : Option (SetList × Bits) :=
  let es := edges t ss
  let search := fun n => (front es us n []).findSome? (finish t ss us n)
  do
    let A ← (List.range (us.length+1)).findSome? search
    let x ← solveFile t ss A
    pure (A,x)

theorem solveLaw (p : solve t ss us=some (A,x)) :
    A⊆us ∧ A.Nodup ∧ All (energy t ss) A ∧
    (∀ B, B⊆us → All (energy t ss) B → A.length≤B.length) ∧ Best (energy t ss) x := by
  change ((least t ss us).bind (fun D => (solveFile t ss D).bind (fun y => some (D,y))))=_ at p
  simp only [Option.bind_eq_some_iff,Option.some.injEq,Prod.mk.injEq] at p
  obtain ⟨_,e,_,q,rfl,rfl⟩ := p
  obtain ⟨m,d,a,h⟩ := leastLaw e
  exact ⟨m,d,a,h,solveFileBest q⟩

theorem solveIff : (solve t ss us).isSome=true ↔ All (energy t ss) us := by
  change ((least t ss us).bind (fun D => (solveFile t ss D).bind (fun y => some (D,y)))).isSome=true ↔ _
  rw [← feasible]
  cases e : least t ss us with
  | none => simp
  | some A =>
    obtain ⟨x,m⟩ := Option.isSome_iff_exists.mp (solveFileLaw.mpr (leastLaw e).2.2.1)
    simp [m]

theorem total (t : Word) (ss : List Site) : (solve t ss (ss.map Site.i)).isSome=true :=
  solveIff.mpr allBits

#print axioms solveLaw
#print axioms total
end Triples
end PairwiseCost
end Residual
end Alignment
end CutModel
