import CutDistinguish
namespace CutModel
namespace Cached

abbrev Label := Nat × Bool

structure Binding where
  fromID : Nat
  toID : Nat
  shift : Bool

abbrev Book := List Binding

def applyOne (b : Binding) (p : Label) : Label :=
  if p.1=b.fromID then (b.toID,p.2 ^^ b.shift) else p

def lookup : Book → Nat → Label
  | [],i => (i,false)
  | b::bs,i => applyOne b (lookup bs i)

def state (bs : Book) : State :=
  ⟨fun i => (lookup bs i).1,fun i => (lookup bs i).2⟩

def join (bs : Book) (e : Equation) : Option Book :=
  let x := lookup bs e.i
  let y := lookup bs e.j
  let d := (x.2 ^^ y.2) ^^ e.b
  if x.1=y.1 then (if d then none else some bs)
  else some (⟨y.1,x.1,d⟩::bs)

def build : List Equation → Option Book
  | [] => some []
  | e::es => (build es).bind fun bs => join bs e

theorem boundState (bs : Book) (i j : Nat) (d : Bool) :
    state (⟨j,i,d⟩::bs)=
      ⟨fun k => if (state bs).id k=j then i else (state bs).id k,
       fun k => if (state bs).id k=j then (state bs).phase k ^^ d else (state bs).phase k⟩ := by
  unfold state
  congr 1 <;> funext k <;> rw [lookup,applyOne] <;> split <;> rfl

theorem joinLaw (bs : Book) (e : Equation) :
    (join bs e).map state=step (state bs) e := by
  simp only [join,step,state,demand]
  by_cases h : (lookup bs e.i).1=(lookup bs e.j).1
  · by_cases d : ((lookup bs e.i).2 ^^ (lookup bs e.j).2 ^^ e.b)=true <;>
      simp [h,d] <;> rfl
  simp only [h,ite_false]
  exact congrArg some (boundState bs ((state bs).id e.i) ((state bs).id e.j) (demand (state bs) e))

theorem buildLaw (es : List Equation) :
    (build es).map state=resolve es := by
  induction es with
  | nil => rfl
  | cons e es ih =>
    rw [build,resolve,← ih]
    cases build es with
    | none => rfl
    | some bs => exact joinLaw bs e

#print axioms buildLaw
end Cached
end CutModel
