import PatternLaw
namespace Occupancy
namespace Posterior
open Hall Hall.Seed Hall.Seed.Anonymous Batch Marginal Marginal.Stop Marginal.Stop.Many
open scoped Classical
variable {I X Y Z K : Type} {is js : List I} {obs : I → List X} {key : X → K}
variable {accept : I → Y → Prop} {choices : List Y} {n : Nat} {f g : Int}

variable [DecidableEq X]
open Powers

theorem withinSum (us xs : List X) (F : X → Int) :
    add (cap us xs) F=add us (fun x => if x∈xs then F x else 0) := by
  induction us with
  | nil => rfl
  | cons x us ih => by_cases m : x∈xs <;> simp [cap,add,m] at ih ⊢ <;> rw [ih]

theorem weighted (us xs : List X) (n : Nat) (F : List X → Int) :
    add (draws (cap us xs) n) F=
    add (draws us n) (fun l => if l∈draws xs n then F l else 0) := by
  induction n generalizing F with
  | zero => simp [draws,add]
  | succ n ih =>
    rw [factor,factor,withinSum]
    apply addExt
    intro x _
    rw [ih]
    by_cases m : x∈xs
    · rw [ite_eq_left m]
      apply addExt
      intro l _
      simp [drawn,List.cons_subset,m]
    rw [ite_eq_right m]
    have e (l : List X) : x::l∉draws xs (n+1) := by simp [drawn,List.cons_subset,m]
    simp [e,constant]

def tally (obs : I → List X) (n : Nat) :
    List I → List X → (List I → Int) → Int
  | [],us,F => ((us.length:Int)^n)*F []
  | i::is,us,F =>
    tally obs n is us F +
    tally obs n is (cap us (obs i)) (fun s => F (i::s)-F s)

theorem tallyLaw (obs : I → List X) (n : Nat) (is : List I)
    (us : List X) (F : List I → Int) :
    tally obs n is us F=add (draws us n)
      (fun x => F (pattern is (words obs n) x)) := by
  induction is generalizing us F with
  | nil => simp [tally,pattern,constant,Mean.count]
  | cons i is ih =>
    rw [tally,ih,ih,weighted,← addBoth]
    apply addExt
    intro x _
    by_cases h : x∈draws (obs i) n <;> simp [pattern,words,h] <;> omega

#print axioms tallyLaw
end Posterior
end Occupancy
