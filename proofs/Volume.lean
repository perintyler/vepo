import Std
namespace Atlas
variable {n : Nat}

abbrev Point (n : Nat) := Fin n → Bool
abbrev Load (n : Nat) := Point n → Nat

def put (b : Bool) (x : Point n) : Point (n+1) := Fin.cases b x
def tail (x : Point (n+1)) : Point n := x ∘ Fin.succ
def unit : Point 0 := Fin.elim0

theorem unique (x : Point 0) : x=unit := funext fun i => Fin.elim0 i
theorem eta (x : Point (n+1)) : put (x 0) (tail x)=x := by
  funext i; cases i using Fin.cases <;> rfl

def branch (b : Bool) (f : Load (n+1)) : Load n := fun x => f (put b x)

def total : {n : Nat} → Load n → Nat
  | 0,f => f unit
  | _+1,f => total (branch false f)+total (branch true f)

theorem flat (n a : Nat) : total (n:=n) (fun _ => a)=2^n*a := by
  induction n with
  | zero => simp [total]
  | succ n ih =>
    rw [total]
    unfold branch
    simp only [ih,Nat.pow_succ,Nat.mul_assoc,Nat.two_mul,Nat.mul_add]

theorem linear (f g : Load n) :
    total (fun x => f x+g x)=total f+total g := by
  induction n with
  | zero => rfl
  | succ n ih =>
    simp only [total]
    have p := ih (branch false f) (branch false g)
    have q := ih (branch true f) (branch true g)
    unfold branch at *
    dsimp only
    omega

theorem zero {f : Load n} : total f=0 ↔ ∀ x, f x=0 := by
  induction n with
  | zero => exact ⟨fun h x => by rw [unique x]; exact h,fun h => h _⟩
  | succ n ih =>
    rw [total,Nat.add_eq_zero_iff,ih,ih]
    constructor
    · rintro ⟨a,b⟩ x
      rw [← eta x]
      cases x 0
      · exact a _
      · exact b _
    · exact fun h => ⟨fun _ => h _,fun _ => h _⟩

def holes (cap used : Load n) := total (fun x => cap x-used x)
def excess (cap used : Load n) := holes used cap

theorem balance (cap used : Load n) :
    total used + holes cap used=total cap + excess cap used := by
  unfold excess holes
  rw [← linear,← linear]
  apply congrArg total
  funext x
  omega

def Covered (cap used : Load n) := ∀ x, cap x ≤ used x
def Clean (cap used : Load n) := ∀ x, used x ≤ cap x
theorem noHoles (cap used : Load n) : holes cap used=0 ↔ Covered cap used := by
  simp [holes,zero,Covered,Nat.sub_eq_zero_iff_le]

theorem atEquality (cap used : Load n) (e : total used=total cap) :
    Covered cap used ↔ Clean cap used := by
  have h := balance cap used
  rw [← noHoles]
  change holes cap used=0 ↔ Covered used cap
  rw [← noHoles]
  unfold excess at h
  omega

theorem sound (cap used : Load n) (p : Clean cap used) :
    total used≤total cap ∧ (total used=total cap ↔ Covered cap used) := by
  have h := balance cap used
  have z := (noHoles used cap).mpr p
  unfold excess at h
  rw [← noHoles]
  omega

def better (c u : Load (n+1)) :=
  decide (total (branch false c)+total (branch true u) <
    total (branch true c)+total (branch false u))

def choose : {n : Nat} → Load n → Load n → Point n
  | 0,_,_ => unit
  | _+1,c,u =>
    let b := better c u
    put b (choose (branch b c) (branch b u))

theorem descend (c u : Load n) (h : total u<total c) : u (choose c u)<c (choose c u) := by
  induction n with
  | zero => exact h
  | succ n ih =>
    rw [total,total] at h
    rw [choose]
    apply ih (branch (better c u) c) (branch (better c u) u)
    cases e : better c u <;> simp [better] at e <;> omega

#print axioms atEquality
#print axioms descend
end Atlas
