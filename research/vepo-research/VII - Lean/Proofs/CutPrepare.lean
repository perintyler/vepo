import CutSolve
namespace CutModel

def prepare (fs : List File) : Option (Bits × Net) :=
  (resolve (constraints fs)).map fun u =>
    let s := run u (fun _ => false)
    (s,assemble (switched (group fs) s) (keys fs))

theorem reject (fs : List File) : prepare fs=none ↔ ¬Switchable (price fs) := by
  simp only [prepare,Option.map_eq_none_iff,Switchable,← solutions,Range]
  cases resolve (constraints fs) with
  | none => simp
  | some u =>
    simp

theorem prepared {fs : List File} {s : Bits} {g : Net} (h : prepare fs=some (s,g))
    (x y : Bits) : value g x y=price fs (flipBits s x) := by
  unfold prepare at h
  cases a : resolve (constraints fs) with
  | none => simp [a] at h
  | some u =>
    rw [a] at h
    cases h
    have z := (solutions fs (run u (fun _ => false))).mp ⟨_,_,a,rfl⟩
    rw [recoding,cutLaw] at z
    rw [compileLaw z,switchPairs,grouped]

def Best (f : Energy) (x : Bits) := ∀ y, f x≤f y

theorem decode {fs : List File} {s x : Bits} {g : Net} (h : prepare fs=some (s,g))
    (y : Bits) :
    Best (price fs) (flipBits s x) ↔ ∀ z t, value g x y≤value g z t := by
  constructor
  · intro p z t
    rw [prepared h,prepared h]
    exact p _
  intro p z
  have q := p (flipBits s z) y
  rw [prepared h,prepared h,invert] at q
  exact q

#print axioms reject
#print axioms prepared
#print axioms decode
end CutModel
