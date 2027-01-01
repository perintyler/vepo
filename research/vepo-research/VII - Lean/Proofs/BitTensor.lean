import BitPolynomial
namespace Multilinear

variable {m n b k : Nat} {f g : Signal} {x y : Word}

theorem diffTop (n : Nat) (f g : Signal) :
    top n (fun x => f x-g x)=top n f-top n g := by
  induction n generalizing f g with
  | zero => rfl
  | succ n ih =>
    change top n (delta (fun x => f x-g x))=top n (delta f)-top n (delta g)
    rw [← ih]
    have h : delta (fun x => f x-g x)=(fun x => delta f x-delta g x) := by
      funext x
      simp only [delta]
      grind
    rw [h]

theorem step (n : Nat) (f : Signal) :
    top (n+1) f=top n (branch f true)-top n (branch f false) :=
  diffTop _ (branch f true) (branch f false)

theorem scalar (n : Nat) (f : Signal) (a : Rat) :
    top n (fun x => a*f x)=a*top n f := by
  induction n generalizing f with
  | zero => rfl
  | succ n ih =>
    rw [step,step n f]
    change top n (fun x => a*branch f true x)-top n (fun x => a*branch f false x)=_
    rw [ih,ih]
    grind

theorem constant (n : Nat) (a : Rat) : top (n+1) (fun _ => a)=0 := by
  rw [step]
  exact Rat.sub_self

theorem congrTop {n : Nat} (h : ∀ x, x.length=n → f x=g x) : top n f=top n g :=
  agree _ (fun z m => h z (m.trans List.length_replicate))

theorem tensor (n m : Nat) (f g : Signal) :
    top (n+m) (fun x => f (x.take n)*g (x.drop n))=top n f*top m g := by
  induction n generalizing f with
  | zero =>
    rw [Nat.zero_add]
    exact scalar m g (f [])
  | succ n ih =>
    rw [Nat.succ_add,step,step n f]
    change top (n+m) (fun x => branch f true (x.take n)*g (x.drop n))-
      top (n+m) (fun x => branch f false (x.take n)*g (x.drop n))=_
    rw [ih,ih]
    grind

#print axioms tensor
end Multilinear
