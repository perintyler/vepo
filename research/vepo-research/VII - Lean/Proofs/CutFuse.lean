import CutSwitch
namespace CutModel

structure Equation where
  i : Nat
  j : Nat
  b : Bool

def Fits (e : Equation) (x : Bits) := (x e.i ^^ x e.j)=e.b
def Solves (es : List Equation) (x : Bits) := ∀ e∈es, Fits e x

structure State where
  id : Nat → Nat
  phase : Bits

def run (u : State) (x : Bits) : Bits := fun i => u.phase i ^^ x (u.id i)

def Range (v : Option State) (s : Bits) := ∃ u x, v=some u ∧ run u x=s

def demand (u : State) (e : Equation) : Bool := (u.phase e.i ^^ u.phase e.j) ^^ e.b

def fuse (u : State) (e : Equation) : State :=
  ⟨fun i => if u.id i=u.id e.j then u.id e.i else u.id i,
   fun i => if u.id i=u.id e.j then u.phase i ^^ demand u e else u.phase i⟩

def plug (u : State) (e : Equation) (x : Bits) : Bits := fun i =>
  if i=u.id e.j then demand u e ^^ x (u.id e.i) else x i

def step (u : State) (e : Equation) : Option State :=
  if u.id e.i=u.id e.j then (if demand u e then none else some u)
  else some (fuse u e)

theorem demandLaw (u : State) (x : Bits) (e : Equation) :
    Fits e (run u x) ↔ (x (u.id e.i) ^^ x (u.id e.j))=demand u e := by
  unfold Fits run demand
  cases u.phase e.i <;> cases u.phase e.j <;> cases x (u.id e.i) <;>
    cases x (u.id e.j) <;> simp

theorem fusion (u : State) (x : Bits) (e : Equation) :
    run (fuse u e) x=run u (plug u e x) := by
  funext i
  simp only [run,fuse,plug]
  split <;> simp

theorem stepLaw (u : State) (e : Equation) (s : Bits) :
    Range (step u e) s ↔ Range (some u) s ∧ Fits e s := by
  unfold step
  by_cases h : u.id e.i=u.id e.j
  · rw [ite_eq_left h]
    constructor
    · split
      · simp [Range]
      rename_i d
      intro r
      refine ⟨r,?_⟩
      obtain ⟨v,x,a,rfl⟩ := r
      cases a
      simp [demandLaw,h,Bool.eq_false_iff.mpr d]
    rintro ⟨r,p⟩
    obtain ⟨v,x,a,rfl⟩ := r
    cases a
    rw [demandLaw,h,Bool.xor_self] at p
    simp [← p,Range]
  rw [ite_eq_right h]
  constructor
  · rintro ⟨v,x,a,rfl⟩
    cases a
    rw [fusion]
    refine ⟨⟨_,_,rfl,rfl⟩,?_⟩
    rw [demandLaw]
    simp [plug,h,Bool.xor_left_comm]
  rintro ⟨⟨v,x,a,rfl⟩,p⟩
  cases a
  have z := (demandLaw _ _ _).mp p
  refine ⟨_,x,rfl,?_⟩
  rw [fusion]
  have r : plug u e x=x := by
    funext i
    unfold plug
    split
    · rename_i t
      rw [t,← z]
      cases x (u.id e.i) <;> cases x (u.id e.j) <;> rfl
    rfl
  rw [r]

#print axioms stepLaw
end CutModel
