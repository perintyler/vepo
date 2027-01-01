import CutPrepare
namespace CutModel

abbrev SetList := List Nat

def force (D : SetList) (v x : Bits) : Bits := fun i => if i∈D then v i else x i
def residual (f : Energy) (D : SetList) (v : Bits) : Energy := fun x => f (force D v x)

def takeBit (D : SetList) (v : Bits) (i : Nat) (a : Bool) :=
  if i∈D then v i else a

def clamp (D : SetList) (v : Bits) (f : File) : File :=
  ⟨f.i,f.j,fun a b => f.tab (takeBit D v f.i a) (takeBit D v f.j b)⟩

def restrict (fs : List File) (D : SetList) (v : Bits) := fs.map (clamp D v)

def delete (E : Signs) (D : SetList) : Signs := fun i j b => i∉D ∧ j∉D ∧ E i j b

theorem restrictLaw (fs : List File) (D : SetList) (v : Bits) :
    price (restrict fs D v)=residual (price fs) D v := by
  funext x
  unfold residual restrict
  induction fs with
  | nil => rfl
  | cons f fs ih => rw [List.map_cons,price,price,ih];rfl

theorem keepKeys (fs : List File) (D : SetList) (v : Bits) :
    keys (restrict fs D v)=keys fs := by
  unfold keys restrict
  rw [List.map_map]
  rfl

theorem keepTable (fs : List File) (D : SetList) (v : Bits) (p : Pair) (x y : Bool) :
    group (restrict fs D v) p x y =
    group fs p (takeBit D v p.1 x) (takeBit D v p.2 y) := by
  induction fs with
  | nil => rfl
  | cons f fs ih =>
    rw [show restrict (f::fs) D v=clamp D v f::restrict fs D v from rfl,group,group,ih]
    rw [show key (clamp D v f)=key f from rfl]
    by_cases e : key f=p
    · subst p
      by_cases h : f.i≤f.j
      · simp [atKey,clamp,key,h,Nat.min_eq_left h,Nat.max_eq_right h]
      have l : f.j≤f.i := by omega
      simp [atKey,clamp,key,h,Nat.min_eq_right l,Nat.max_eq_left l]
    simp [e]

theorem survive (fs : List File) (D : SetList) (v : Bits) :
    signs (restrict fs D v)=delete (signs fs) D := by
  funext i j b
  apply propext
  have h : delta (group (restrict fs D v) (i,j)) =
      if i∈D ∨ j∈D then 0 else delta (group fs (i,j)) := by
    unfold delta
    simp only [keepTable,takeBit]
    by_cases a : i∈D <;> by_cases c : j∈D <;> simp [a,c] <;> omega
  simp only [signs,delete,h,keepKeys]
  by_cases a : i∈D <;> by_cases c : j∈D <;> simp [a,c]

theorem pinLaw (fs : List File) (D : SetList) (v : Bits) :
    Switchable (residual (price fs) D v) ↔ Balanced (delete (signs fs) D) := by
  rw [← restrictLaw,switchLaw,survive]

#print axioms pinLaw
end CutModel
