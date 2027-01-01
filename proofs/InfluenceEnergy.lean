import InfluenceChange
namespace Multilinear
namespace Influence
variable {i j n k d p q : Nat} {f g : Signal} {x s : Word}

def energy : Nat → Signal → Rat
  | 0,f => f []*f []
  | n+1,f => energy n (branch f false)+energy n (branch f true)

def effort : Nat → Signal → Rat
  | 0,_ => 0
  | n+1,f => energy n (delta f)+effort n (branch f false)+effort n (branch f true)

theorem quad (a b : Rat) : (a+b)*(a+b)+(a-b)*(a-b)=2*(a*a)+2*(b*b) := by grind

theorem combine {a b c d e f g h : Rat} (l : a+b=2*c+2*d) (r : e+f=2*g+2*h) :
    (a+e)+(b+f)=2*(c+g)+2*(d+h) := by grind

theorem squareLaw (n : Nat) (f g : Signal) :
    energy n (fun x => f x+g x)+energy n (fun x => f x-g x)=
      2*energy n f+2*energy n g := by
  induction n generalizing f g with
  | zero => exact quad _ _
  | succ n ih =>
    have l := ih (branch f false) (branch g false)
    have r := ih (branch f true) (branch g true)
    exact combine l r

theorem effortLaw (n : Nat) (f g : Signal) :
    effort n (fun x => f x+g x)+effort n (fun x => f x-g x)=
      2*effort n f+2*effort n g := by
  induction n generalizing f g with
  | zero => simp only [effort];grind
  | succ n ih =>
    have l := ih (branch f false) (branch g false)
    have r := ih (branch f true) (branch g true)
    have u := squareLaw n (delta f) (delta g)
    have a : delta (fun x => f x+g x)=(fun x => delta f x+delta g x) := by
      funext x;simp only [delta];grind
    have b : delta (fun x => f x-g x)=(fun x => delta f x-delta g x) := by
      funext x;simp only [delta];grind
    rw [effort,effort,effort,effort,a,b]
    exact combine (combine u l) r

theorem zero (h : ∀ x : Word, x.length=n → f x=0) :
    energy n f=0 ∧ effort n f=0 := by
  induction n generalizing f with
  | zero => simp [energy,effort,h [] rfl]
  | succ n ih =>
    obtain ⟨a,b⟩ := ih (f:=branch f false) (fun x p => h _ (by simp [p]))
    obtain ⟨c,d⟩ := ih (f:=branch f true) (fun x p => h _ (by simp [p]))
    have g := (ih (f:=delta f) (by
      intro x p
      rw [delta,h _ (by simp [p]),h _ (by simp [p]),Rat.sub_self])).1
    simp [energy,effort,a,b,c,d,g,Rat.add_zero]

theorem vanishes (h : ∀ s : Word, s.length=n → coeff f s=0) (x : Word)
    (m : x.length=n) : f x=0 := by
  rw [← reconstruct f x,Cut.evalAgree (g:=fun _ => 0) x (fun s p => h s (p.trans m)),
    Cut.evalLinear.1]

theorem nothing (a : degreeLE (n+1) 0 f) : ∀ x : Word, x.length=n → delta f x=0 :=
  vanishes (f:=delta f) (fun s m => (degreeLaw _ _ _).mp a (true::s)
    (by simp [m]) (by simp))


end Influence
end Multilinear
