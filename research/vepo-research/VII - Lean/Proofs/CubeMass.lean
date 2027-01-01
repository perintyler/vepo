import Volume
namespace Atlas
variable {n : Nat}

abbrev Cube (n : Nat) := Fin n → Option Bool
def Fits (c : Cube n) (x : Point n) := ∀ i, c i=none ∨ c i=some (x i)
def ok (b : Bool) (c : Cube (n+1)) := (c 0 == none || c 0 == some b)
def rest (c : Cube (n+1)) : Cube n := c ∘ Fin.succ

theorem fitsStep (c : Cube (n+1)) (b : Bool) (x : Point n) :
    Fits c (put b x) ↔ ok b c ∧ Fits (rest c) x := by
  simp only [ok,Bool.or_eq_true,beq_iff_eq]
  constructor
  · exact fun h => ⟨h 0,fun i => h i.succ⟩
  · rintro ⟨a,p⟩ i
    cases i using Fin.cases with
    | zero => exact a
    | succ j => exact p j

def bit : {n : Nat} → Cube n → Load n
  | 0,_,_ => 1
  | _+1,c,x => if ok (x 0) c then bit (rest c) (tail x) else 0

theorem isBit (c : Cube n) (x : Point n) :
    (bit c x=1 ∧ Fits c x) ∨ (bit c x=0 ∧ ¬Fits c x) := by
  induction n with
  | zero => exact .inl ⟨rfl,fun i => Fin.elim0 i⟩
  | succ n ih =>
    have p := ih (rest c) (tail x)
    have f := fitsStep c (x 0) (tail x)
    rw [eta] at f
    rw [bit,f]
    split <;> grind

theorem branchBit (c : Cube (n+1)) (b : Bool) :
    branch b (bit c)=if ok b c then bit (rest c) else (fun _ => 0) := by
  funext x
  cases e : ok b c <;> simp [branch,bit,put,tail,e,Function.comp_def]

def literals : {n : Nat} → Cube n → Nat
  | 0,_ => 0
  | _+1,c => literals (rest c) + if (c 0).isSome then 1 else 0

def weight (c : Cube n) := 2^(n-literals c)

theorem volume (c : Cube n) : literals c≤n ∧ total (bit c)=weight c := by
  induction n with
  | zero => exact ⟨Nat.zero_le _,rfl⟩
  | succ n ih =>
    obtain ⟨l,p⟩ := ih (rest c)
    unfold weight at *
    rw [literals,total,branchBit,branchBit]
    cases e : c 0 with
    | none =>
      simp [ok,e,p,show n+1-literals (rest c)=n-literals (rest c)+1 by omega,
        Nat.pow_succ,Nat.mul_two]
      omega
    | some b =>
      cases b <;> simp [ok,e,p,flat,l]

def tally : List (Cube n) → Load n
  | [] => fun _ => 0
  | c::cs => fun x => bit c x + tally cs x

def mass (cs : List (Cube n)) := (cs.map weight).sum

theorem exactMass (cs : List (Cube n)) : total (tally cs)=mass cs := by
  induction cs with
  | nil => simp [tally,mass,flat]
  | cons c cs ih => rw [tally,linear,ih,(volume c).2]; simp [mass]
#print axioms exactMass
end Atlas
