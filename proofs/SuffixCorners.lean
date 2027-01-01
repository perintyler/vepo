import SuffixRows
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

def corner (i j : Nat) (a b : Bool) (x : Bits) : Bits :=
  fun k => if k=i then a else if k=j then b else x k

def mixed (f : Bits → Int) (i j : Nat) (x : Bits) :=
  f (corner i j false false x)+f (corner i j true true x)-
    f (corner i j false true x)-f (corner i j true false x)

def energy (t : Word) (ss : List Site) (x : Bits) : Int :=
  dist (render ss x) t

theorem lengths (ss : List Site) (i j : Nat) (x : Bits) :
    mixed (fun y => (render ss y).length) i j x=0 := by
  induction ss with
  | nil => rfl
  | cons s ss ih =>
    simp only [mixed,renderStep,List.length_append] at *
    have e : (s.word (corner i j false false x s.i)).length+
        (s.word (corner i j true true x s.i)).length=
        (s.word (corner i j false true x s.i)).length+
        (s.word (corner i j true false x s.i)).length := by
      simp only [corner]
      split <;> simp [Nat.add_comm]
    omega

theorem cancel (t : Word) (ss : List Site) (i j : Nat) (x : Bits) :
    mixed (energy t ss) i j x=
      -2*mixed (fun y => score (render ss y) t) i j x := by
  have e := lengths ss i j x
  simp only [mixed,energy,value] at *
  omega

abbrev Quad := List Nat × List Nat × List Nat × List Nat

def sync (t : Word) (i j : Nat) (s : Site) (b : Bool) (v : Quad) : Quad :=
  let send := fun p q => single t s (corner i j p q (fun _ => b) s.i)
  (send false false v.1,send true true v.2.1,send false true v.2.2.1,send true false v.2.2.2)

def init (t : Word) : Quad := (table t [], table t [], table t [], table t [])

def together (t : Word) (ss : List Site) (i j : Nat) (x : Bits) : Quad :=
  let u := fun p q => table t (render ss (corner i j p q x))
  (u false false,u true true,u false true,u true false)

theorem syncLaw (t : Word) (ss : List Site) (i j : Nat) (x : Bits) :
    fold (sync t i j) (init t) ss x = together t ss i j x := by
  induction ss with
  | nil => rfl
  | cons s ss ih =>
    rw [fold,ih]
    simp only [sync,together,single,extend,renderStep]
    rfl

#print axioms syncLaw
end Residual
end Alignment
end CutModel
