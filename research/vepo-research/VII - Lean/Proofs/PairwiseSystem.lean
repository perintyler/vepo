import PairwiseSwitch
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

def system (t : Word) (ss : List Site) : List Equation :=
  let vs := (ss.map Site.i).eraseDups
  vs.flatMap fun i => vs.flatMap fun j =>
    ((interactions t ss i j).filter (fun d => decide (d≠0))).map
      (fun d => ⟨i,j,decide (0<d)⟩)

theorem systemLaw {b : Bool} :
    Equation.mk i j b∈system t ss ↔ required (ss.map Site.i) (energy t ss) i j b := by
  simp only [system,required,List.mem_flatMap,List.mem_map,List.mem_filter,List.mem_eraseDups,
    decide_eq_true_eq,interactionsLaw,Equation.mk.injEq]
  constructor
  · rintro ⟨l,m,r,n,d,⟨⟨x,rfl⟩,z⟩,rfl,rfl,rfl⟩
    exact ⟨m,n,x,z,rfl⟩
  rintro ⟨m,n,x,z,rfl⟩
  exact ⟨i,m,j,n,_,⟨⟨x,rfl⟩,z⟩,rfl,rfl,rfl⟩

theorem rangeLaw {s : Bits} :
    Range (resolve (system t ss)) s ↔ Submod (recode (energy t ss) s) := by
  rw [resolveLaw,colorsLaw (energySupport t ss)]
  constructor
  · exact fun h i j b m => h _ (systemLaw.mpr m)
  rintro h ⟨i,j,b⟩ m
  exact h i j b (systemLaw.mp m)

def findFlip (t : Word) (ss : List Site) :=
  (resolve (system t ss)).map fun u => CutModel.run u base

theorem found {s : Bits} (h : findFlip t ss=some s) :
    Submod (recode (energy t ss) s) := by
  obtain ⟨u,m,rfl⟩ := Option.map_eq_some_iff.mp h
  exact rangeLaw.mp ⟨u,base,m,rfl⟩

theorem succeeds : (findFlip t ss).isSome=true ↔ CanFlip (energy t ss) := by
  constructor
  · intro h
    obtain ⟨s,m⟩ := Option.isSome_iff_exists.mp h
    exact ⟨s,found m⟩
  rintro ⟨s,p⟩
  obtain ⟨u,x,m,_⟩ := rangeLaw.mpr p
  simp [findFlip,m]

#print axioms found
#print axioms succeeds
end PairwiseCost
end Residual
end Alignment
end CutModel
