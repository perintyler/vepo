import CutParity
namespace CutModel

def flipBits (s x : Bits) : Bits := fun i => s i ^^ x i
def recode (f : Energy) (s : Bits) : Energy := fun x => f (flipBits s x)
def switched (F : Pair → Table) (s : Bits) (p : Pair) : Table :=
  fun a b => F p (s p.1 ^^ a) (s p.2 ^^ b)

def signs (fs : List File) : Signs := fun i j b =>
  (i,j)∈keys fs ∧ i≠j ∧ delta (group fs (i,j))≠0 ∧ b=decide (0<delta (group fs (i,j)))

def Switchable (f : Energy) := ∃ s, Cuts (recode f s)

theorem invert (s x : Bits) : flipBits s (flipBits s x)=x := by
  funext i
  simp [flipBits]

theorem twist (F : Pair → Table) (s : Bits) (p : Pair) :
    delta (switched F s p)=if s p.1 ^^ s p.2 then -delta (F p) else delta (F p) := by
  unfold delta switched
  cases s p.1 <;> cases s p.2 <;> simp <;> omega

theorem switchPairs (ks : List Pair) (F : Pair → Table) (s x : Bits) :
    evalPairs ks (switched F s) x=evalPairs ks F (flipBits s x) := by
  induction ks with
  | nil => rfl
  | cons p ps ih => rw [evalPairs,evalPairs,ih];rfl

theorem recoding (fs : List File) (s : Bits) :
    recode (price fs) s=evalPairs (keys fs) (switched (group fs) s) := by
  funext x
  rw [switchPairs,grouped]
  rfl

theorem gains (d : Int) (b : Bool) :
    (if b then -d else d) ≤ 0 ↔ (d≠0 → b=decide (0<d)) := by
  cases b <;> simp <;> omega

theorem flipLaw (fs : List File) (s : Bits) :
    Cuts (recode (price fs) s) ↔ Colors (signs fs) s := by
  rw [recoding,cutLaw]
  constructor
  · rintro a i j b ⟨h,n,z,rfl⟩
    have u := a (i,j) h n
    rw [twist,gains] at u
    exact u z
  rintro a ⟨i,j⟩ h n
  rw [twist,gains]
  exact fun z => a i j _ ⟨h,n,z,rfl⟩

theorem switchLaw (fs : List File) : Switchable (price fs) ↔ Balanced (signs fs) := by
  simp only [Switchable,flipLaw,balance]

#print axioms switchLaw
end CutModel
