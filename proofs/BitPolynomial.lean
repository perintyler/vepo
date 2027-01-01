import ComparatorLayout
namespace Multilinear
abbrev Word := List Bool
abbrev Signal := Word → Rat

variable {m n b k : Nat} {f g : Signal} {x y : Word}

def branch (f : Signal) (b : Bool) : Signal := fun x => f (b::x)
def delta (f : Signal) : Signal := fun x => f (true::x) - f (false::x)

def coeff (f : Signal) : Word → Rat
  | [] => f []
  | false::s => coeff (branch f false) s
  | true::s => coeff (delta f) s

def evaluate (c : Signal) : Word → Rat
  | [] => c []
  | false::x => evaluate (branch c false) x
  | true::x => evaluate (branch c false) x + evaluate (branch c true) x

theorem reconstruct (f : Signal) (x : Word) : evaluate (coeff f) x=f x := by
  induction x generalizing f with
  | nil => rfl
  | cons b x ih =>
    cases b
    · exact ih (branch f false)
    change evaluate (coeff (branch f false)) x + evaluate (coeff (delta f)) x=_
    rw [ih,ih,branch,delta]
    grind

theorem unique (c : Signal) (s : Word) : coeff (evaluate c) s=c s := by
  induction s generalizing c with
  | nil => rfl
  | cons b s ih =>
    cases b
    · exact ih (branch c false)
    have e : delta (evaluate c)=evaluate (branch c true) := by
      funext x
      rw [delta,evaluate,evaluate]
      grind
    rw [coeff,e,ih]
    rfl

theorem agree (x : Word) (h : ∀ z, z.length=x.length → f z=g z) : coeff f x=coeff g x := by
  induction x generalizing f g with
  | nil => exact h _ rfl
  | cons b x ih =>
    cases b
    · apply ih (f:=branch f false) (g:=branch g false)
      exact fun z m => h _ (by simp [m])
    apply ih (f:=delta f) (g:=delta g)
    intro z m
    rw [delta,delta,h _ (by simp [m]),h _ (by simp [m])]

def degreeLE (n d : Nat) (f : Signal) :=
  ∃ c, (∀ x, x.length=n → evaluate c x=f x) ∧
    ∀ s, s.length=n → d<s.count true → c s=0

def top (n : Nat) (f : Signal) := coeff f (List.replicate n true)

theorem degreeLaw (n d : Nat) (f : Signal) : degreeLE n d f ↔
    ∀ s, s.length=n → d<s.count true → coeff f s=0 := by
  constructor
  · rintro ⟨c,h,p⟩ s m w
    rw [← agree (f:=evaluate c) s (fun z l => h z (l.trans m)),unique,p s m w]
  exact fun h => ⟨coeff f,fun x _ => reconstruct _ _,h⟩

theorem full (n : Nat) (f : Signal) : ¬degreeLE (n+1) n f ↔ top (n+1) f≠0 := by
  rw [degreeLaw]
  constructor
  · intro h v
    apply h
    intro s m g
    have p : s.count true=s.length := by have := List.count_le_length (a:=true) (l:=s);omega
    have e := List.count_eq_length.mp p
    have eq : s=List.replicate (n+1) true := by
      rw [← m]
      exact List.eq_replicate_of_mem (fun x k => (e x k).symm)
    rw [eq]
    exact v
  exact fun h p => h (p _ (List.length_replicate) (by simp))

#print axioms reconstruct
#print axioms unique
#print axioms full
end Multilinear
