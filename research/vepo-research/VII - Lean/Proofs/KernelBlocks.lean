import SignColumns
namespace Envelope
namespace Kernel
open Copies Binary Length
variable {w : Word} {i j x y z c d m n k : Nat}

variable {A : Matrix} {X Y : Nat → Int}

def forward (A : Matrix) (n : Nat) (X : Nat → Int) (r : Nat) :=
  sigma n fun i => A r i * X i

def back (A : Matrix) (n : Nat) (Y : Nat → Int) (i : Nat) :=
  sigma n fun r => A r i * Y r

theorem inverse (o : Orthogonal A n) (h : i<n) (X : Nat → Int) :
    back A n (forward A n X) i = n * X i := by
  have e (r) : A r i * forward A n X r =
      sigma n (fun j => A r i * A r j * X j) := by
    unfold forward
    rw [← times]
    exact congr (fun _ _ => (Int.mul_assoc ..).symm)
  unfold back
  rw [congr (n:=n) (fun r _ => e r),flip n n (fun r j => A r i * A r j * X j)]
  calc
    _ = sigma n (fun j => if j=i then (n : Int)*X j else 0) := by
      apply congr
      intro j l
      rw [timesR,o.inner i h j l]
      split <;> split <;> grind
    _ = _ := by rw [single n i (fun j => (n : Int)*X j),ite_eq_left h]

theorem mass (o : Orthogonal A n) (l : 0<n) (X : Nat → Int) :
    sigma n (forward A n X) = n * X (n-1) := by
  rw [← inverse o (by omega) X]
  apply congr
  intro i a
  simp [o.last i a]

def block (A : Matrix) (n : Nat) : Matrix := fun i j =>
  if i<n then
    if j<n then A i j else if j-n=i then -1 else 0
  else
    if j<n then (if j=i-n+1 then -1 else 0) else A (j-n) (i-n)

def height (n : Nat) := n+(n-1)

theorem ternary (o : Orthogonal A n) : Ternary (block A n) (height n) (n+n) := by
  intro i a j b
  have := o.sign
  unfold height at a
  unfold block
  split <;> split <;> grind

def left (w : Word) (i : Nat) : Int := w.count i
def right (w : Word) (n i : Nat) : Int := w.count (n+i)

theorem subtractOne (F : Nat → Int) (h : i<n) :
    sigma n (fun j => (if j=i then -1 else 0) * F j) = -F i := by
  rw [← ite_eq_left (t:= -F i) (e:=(0 : Int)) h,← single n i (fun j => -F j)]
  apply congr
  intro j _
  split <;> simp

theorem firstBlock (A : Matrix) (o : Over (· < n+n) w) (h : i<n) :
    (w.map (block A n i)).sum = forward A n (left w) i - right w n i := by
  rw [counted o,segment]
  have f : sigma n (fun j => block A n i j * (w.count j : Int)) =
      forward A n (left w) i := by
    apply congr
    intro j l
    simp [block,h,l,left]
  rw [f,Int.sub_eq_add_neg,← subtractOne (right w n) h]
  apply congrArg
  apply congr
  intro j _
  simp [block,h,right,show ¬n+j<n by omega]

theorem secondBlock (A : Matrix) (o : Over (· < n+n) w) (h : i+1<n) :
    (w.map (block A n (n+i))).sum = -left w (i+1) + back A n (right w n) i := by
  rw [counted o,segment,← subtractOne (left w) h]
  congr 1
  · apply congr
    intro j l
    simp [block,l,left,show ¬n+i<n by omega]
  apply congr
  intro j _
  simp [block,right,show ¬n+i<n by omega,show ¬n+j<n by omega]

#print axioms inverse
#print axioms mass

end Kernel
end Envelope
