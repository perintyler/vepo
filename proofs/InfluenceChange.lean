import CutPascal
namespace Multilinear
namespace Influence
variable {i j n k d p q : Nat} {f g : Signal} {x s : Word}

def change : Nat → Signal → Signal
  | 0,f => delta f
  | i+1,f => fun x => match x with
    | [] => 0
    | b::t => change i (branch f b) t

def insert : Nat → Word → Word
  | 0,x => true::x
  | _+1,[] => [true]
  | i+1,b::x => b::insert i x

theorem inserted (i : Nat) (x : Word) :
    (insert i x).length=x.length+1 ∧ (insert i x).count true=x.count true+1 := by
  induction i generalizing x with
  | zero => simp [insert]
  | succ i ih =>
    cases x with
    | nil => simp [insert]
    | cons b t => cases b <;> simp [insert,ih]

theorem subtract (i : Nat) (f g : Signal) :
    change i (fun x => f x-g x)=fun x => change i f x-change i g x := by
  induction i generalizing f g with
  | zero =>
    funext x
    simp only [change,delta]
    grind
  | succ i ih =>
    funext x
    cases x with
    | nil => simp [change,Rat.sub_self]
    | cons b t => exact congrFun (ih (branch f b) (branch g b)) t

theorem project (f : Signal) (i : Nat) (s : Word) (p : i≤s.length) :
    coeff (change i f) s=coeff f (insert i s) := by
  induction i generalizing f s with
  | zero => rfl
  | succ i ih =>
    cases s with
    | nil => simp at p
    | cons b s =>
      have v : i≤s.length := by simpa using p
      cases b
      · exact ih (branch f false) s v
      have e : delta (change (i+1) f)=change i (delta f) :=
        (subtract i (branch f true) (branch f false)).symm
      rw [coeff,e,ih _ s v]
      rfl

theorem reduce (a : degreeLE (n+1) (d+1) f) (p : i≤n) :
    degreeLE n d (change i f) := by
  apply (degreeLaw _ _ _).mpr
  intro s m g
  rw [project _ _ _ (by omega)]
  exact (degreeLaw _ _ _).mp a _ (by rw [(inserted _ _).1,m])
    (by rw [(inserted _ _).2];omega)

theorem low (a : degreeLE (n+1) d f) : degreeLE n d (branch f false) := by
  apply (degreeLaw _ _ _).mpr
  intro s m g
  exact (degreeLaw _ _ _).mp a (false::s) (by simp [m]) (by simp [g])

theorem total (a : degreeLE (n+1) d f) :
    degreeLE n d (fun x => branch f false x+branch f true x) := by
  apply (degreeLaw _ _ _).mpr
  intro s m g
  have p := (degreeLaw _ _ _).mp (low a) s m g
  have q : coeff (delta f) s=0 :=
    (degreeLaw _ _ _).mp a (true::s) (by simp [m]) (by simp;omega)
  have e : branch f true=(fun x => delta f x+branch f false x) := by
    funext x
    simp only [delta,branch,Rat.sub_add_cancel]
  simp only [e,Cut.coeffLinear.2.1,p,q]
  grind

#print axioms project
#print axioms total
end Influence
end Multilinear
