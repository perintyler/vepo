import PairwiseFrozen
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

variable {D : SetList} {v s : Bits}

def pick (t : Word) (ss : List Site) (D : SetList) (v : Bits) :=
  force D v (CutModel.witness (network t (frozen ss D v)))

def solveFile (t : Word) (ss : List Site) (D : SetList) :=
  if enabled t ss D then choose (energy t ss) ((worlds D).map (pick t ss D)) else none

theorem solveFileLaw :
    (solveFile t ss D).isSome=true ↔ All (energy t ss) D := by
  rw [← readyLaw,solveFile]
  split
  · rename_i p
    rw [Option.isSome_iff_ne_none,ne_eq,noChoice]
    have a := population D
    have z : 0<(worlds D).length := a.symm ▸ Nat.two_pow_pos _
    simp [p,List.ne_nil_of_length_pos z]
  simp_all

theorem pickLaw (p : (network t ss).isSome=true) :
    Best (energy t ss) (CutModel.witness (network t ss)) := by
  have a := (switchTest.mp p).1
  have h := testLaw.mpr a
  rw [network,ite_eq_left h] at p ⊢
  have d := solved (Option.isSome_iff_ne_none.mp p)
  rw [sameCost h] at d
  exact d

theorem solveFileBest (p : solveFile t ss D=some x) : Best (energy t ss) x := by
  unfold solveFile at p
  split at p
  · rename_i h
    intro y
    obtain ⟨v,m,q⟩ := coversPins D y
    have e := pickLaw (List.all_eq_true.mp h v m)
    rw [energyLaw] at e
    have b := e y
    rw [residual,residual,show force D v y=y by
      funext k;unfold force;split
      · exact (q _ (by assumption)).symm
      rfl] at b
    exact Int.le_trans (least p _ (List.mem_map_of_mem m)) b
  contradiction

theorem allBits : All (energy t ss) (ss.map Site.i) := by
  intro v
  let fs : List File := [⟨0,0,fun _ _ => energy t ss v⟩]
  have e : residual (energy t ss) (ss.map Site.i) v=price fs := by
    funext x
    rw [residual,energySupport t ss (force _ _ _) v (fun i m => by simp [force,m])]
    simp [fs,price]
  rw [e]
  refine ⟨⟨_,rfl⟩,base,?_⟩
  rw [flipLaw]
  rintro i j b ⟨h,n,_⟩
  simp [fs,keys,key] at h
  omega

#print axioms solveFileBest
#print axioms allBits
end PairwiseCost
end Residual
end Alignment
end CutModel
