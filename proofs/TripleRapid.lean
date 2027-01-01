import TripleSolve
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

def quick (t : Word) (ss : List Site) : Energy := fun x =>
  let w := render ss x
  (w.length+t.length-2*fast w t : Nat)

theorem quickLaw (t : Word) (ss : List Site) : quick t ss=energy t ss := by
  funext x
  simp [quick,energy,dist,fastLaw]

def buildFast (t : Word) (ss : List Site) (D : SetList) (v : Bits) :=
  tables (ss.map Site.i) (residual (quick t ss) D v)

theorem buildLaw (t : Word) (ss : List Site) (D : SetList) (v : Bits) :
    buildFast t ss D v=generated t (frozen ss D v) := by
  rw [generated,energyLaw,buildFast,quickLaw]
  have e : (frozen ss D v).map Site.i=ss.map Site.i := by
    rw [frozen,List.map_map]
    apply List.map_congr_left
    intro d _
    simp only [Function.comp_apply,hold]
    split <;> rfl
  rw [e]

def fastFinish (t : Word) (ss : List Site) (us : SetList) (n : Nat) (D : SetList) :=
  let ls := (worlds D).map (buildFast t ss D)
  Repair.seek (passes ls) us (n-D.length) D

def fastPick (t : Word) (ss : List Site) (D : SetList) (v : Bits) :=
  force D v (CutModel.witness (prepare (buildFast t ss D v)))

theorem fastPickLaw (q : All (energy t ss) D) : fastPick t ss D=pick t ss D := by
  funext v
  have m := (testLaw (t:=t) (ss:=frozen ss D v)).mpr (by rw [energyLaw];exact (q v).1)
  rw [fastPick,buildLaw,pick,network,ite_eq_left m]

def rapid (t : Word) (ss : List Site) (us : SetList) : Option (SetList × Bits) :=
  let es := edges t ss
  let search := fun n => (front es us n []).findSome? (fastFinish t ss us n)
  do
    let A ← (List.range (us.length+1)).findSome? search
    let x ← choose (quick t ss) ((worlds A).map (fastPick t ss A))
    pure (A,x)

theorem rapidLaw (t : Word) (ss : List Site) (us : SetList) :
    rapid t ss us=solve t ss us := by
  have e : fastFinish t ss us=finish t ss us := by
    funext n D
    have a : buildFast t ss D=(fun v => generated t (frozen ss D v)) := funext (buildLaw t ss D)
    rw [fastFinish,a,finish,layers]
  simp only [rapid,e,quickLaw]
  change ((least t ss us).bind _) = ((least t ss us).bind _)
  cases p : least t ss us with
  | none => rfl
  | some A =>
    have q := (leastLaw p).2.2.1
    simp only [Option.bind_some,solveFile,ite_eq_left (readyLaw.mpr q),fastPickLaw q]

#print axioms rapidLaw
end Triples
end PairwiseCost
end Residual
end Alignment
end CutModel
