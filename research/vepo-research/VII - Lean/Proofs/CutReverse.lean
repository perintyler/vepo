import CutFrontier
namespace CutModel
namespace Flow

inductive Result where
  | close (x h : Bits)
  | push (p : Pin) (es : Edges)

def flag (b : Bool) : Int := if b then 1 else 0

def Valid (s : Seen) (es : Edges) : Result → Prop
  | .close x h => (∀ p, s p=true → side x h p=true) ∧ cost x h es=0
  | .push p fs => s p=true ∧ ∀ x h, cost x h es=cost x h fs + flag (side x h p)

def mark (s : Seen) (p : Pin) : Seen := fun q => if q=p then true else s q

def send (e : Arc) (fs : Edges) : Edges :=
  ⟨e.a,e.b,e.w-1⟩::⟨e.b,e.a,1⟩::fs

def rewind (e : Arc) : Result → Result
  | .close x h => .close x h
  | .push p fs => if p=e.b then .push e.a (send e fs) else .push p (e::fs)

theorem reverseFee (a b : Bool) (w : Nat) (h : 0<w) :
    fee a b w+flag b=fee a b (w-1)+fee b a 1+flag a := by
  cases a <;> cases b <;> simp [fee,flag] <;> omega

variable {s : Seen} {es fs : Edges} {e : Arc} {r : Result}

theorem rewindLaw (a : pick s es=some (e,fs)) (v : Valid (mark s e.b) fs r) :
    Valid s es (rewind e r) := by
  obtain ⟨u,_,z⟩ := takeOne a
  simp only [crosses,Bool.and_eq_true,decide_eq_true_eq] at u
  cases r with
  | close x h =>
    obtain ⟨p,q⟩ := v
    have keep (i : Pin) (b : s i=true) : side x h i=true :=
      p i (by simp [mark,b])
    have k := p e.b (by simp [mark])
    refine ⟨keep,?_⟩
    rw [z x h,cost,q,fee,keep _ u.1.1,k]
    rfl
  | push p gs =>
    obtain ⟨m,q⟩ := v
    rw [rewind]
    split
    · rename_i t
      subst p
      refine ⟨u.1.1,?_⟩
      intro x h
      have := reverseFee (side x h e.a) (side x h e.b) e.w u.2
      rw [z x h,cost,q,send,cost,cost]
      simp only
      omega
    rename_i t
    refine ⟨by simpa [mark,t] using m,?_⟩
    intro x h
    rw [z x h,cost,cost,q]
    omega

#print axioms rewindLaw
end Flow
end CutModel
