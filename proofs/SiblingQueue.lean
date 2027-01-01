import BinaryPrefix
namespace Siblings
variable {V E I A O X : Type}

structure Task (X : Type) where
  anchor : X
  depth : Nat

structure Offer (X : Type) where
  size : Nat
  pick : Nat → Option X

def Valid (key : X → List Bool) (x : X) (f : Offer X) :=
  f.size=(key x).length ∧ ∀ r<f.size,
    match f.pick r with
    | none => ∀ y, common (key x) (key y)≠r
    | some y => common (key x) (key y)=r

def live (key : X → List Bool) (p : Task X) (z : X) :=
  p.depth ≤ common (key p.anchor) (key z)

def load (key : X → List Bool) (z : X) : List (Task X) → Nat
  | [] => 0
  | p::ps => (if p.depth≤common (key p.anchor) (key z) then 1 else 0)+load key z ps

def children (p : Task X) (f : Offer X) : Nat → List (Task X)
  | 0 => []
  | r+1 =>
    let prev := children p f r
    if p.depth≤r then
      match f.pick r with
      | none => prev
      | some y => ⟨y,r+1⟩::prev
    else prev

variable {key : X → List Bool} {p : Task X} {f : Offer X}

theorem childLoad (h : Rigid key) (v : Valid key p.anchor f)
    (z : X) (n : Nat) (b : n≤f.size) :
    load key z (children p f n)=
    if p.depth≤common (key p.anchor) (key z) ∧ common (key p.anchor) (key z)<n
      then 1 else 0 := by
  induction n with
  | zero => simp [children,load]
  | succ r ih =>
    have t := ih (by omega)
    have a := v.2 r b
    have l : r<(key p.anchor).length := v.1 ▸ b
    rw [children]
    dsimp only
    split
    · cases e : f.pick r with
      | none =>
        rw [e] at a
        have := a z
        dsimp only
        rw [t]
        split <;> split <;> omega
      | some y =>
        rw [e] at a
        have g := child h (x:=p.anchor) (y:=y) l a z
        simp only [load,t,g]
        split <;> split <;> split <;> omega
    · rw [t]
      split <;> split <;> omega

theorem loadAppend (key : X → List Bool) (z : X) (as bs : List (Task X)) :
    load key z (as++bs)=load key z as+load key z bs := by
  induction as <;> simp_all [load,Nat.add_assoc]

def expand (p : Task X) (f : Offer X) (ps : List (Task X)) := children p f f.size++ps

def hit (key : X → List Bool) (z x : X) := if key x=key z then 1 else 0

theorem release (h : Rigid key) (v : Valid key p.anchor f)
    (u : p.depth≤(key p.anchor).length) (z : X) (ps : List (Task X)) :
    hit key z p.anchor+load key z (expand p f ps)=load key z (p::ps) := by
  unfold expand hit
  rw [loadAppend,childLoad h v z _ (Nat.le_refl _),load,v.1]
  simp only [← h p.anchor z]
  have := bound (key p.anchor) (key z)
  split <;> split <;> split <;> omega
#print axioms release
end Siblings
