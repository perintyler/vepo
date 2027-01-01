import RecordPriceInterval
namespace CutModel
namespace Alignment
open Records

def cells (f : Scores) : Word → List Nat
  | [] => [f []]
  | d::ds => f (d::ds)::cells f ds

def row (c : Letter) : Word → List Nat → List Nat
  | [], _ => [0]
  | _::_, [] => []
  | d::ds, v::vs =>
    let rest := row c ds vs
    max v (max (rest.headD 0) (if c=d then vs.headD 0+1 else 0))::rest

def table (w : Word) : Word → List Nat
  | [] => List.replicate (w.length+1) 0
  | c::cs => row c w (table w cs)

def fast (t w : Word) := (table w t).headD 0

theorem front (f : Scores) (w : Word) : (cells f w).headD 0=f w := by cases w <;> rfl

theorem step (c : Letter) (f : Scores) (w : Word) :
    row c w (cells f w)=cells (push c f) w := by
  induction w with
  | nil => rfl
  | cons d ds ih =>
    simp only [cells,row,ih,front,push]

theorem runTable (t w : Word) : table w t=cells (score t) w := by
  induction t with
  | nil =>
    rw [table]
    induction w with
    | nil => rfl
    | cons d ds ih =>
      rw [List.length_cons,List.replicate_succ,cells,ih]
      rfl
  | cons c cs ih => rw [table,ih,step,score]

theorem fastLaw (t w : Word) : fast t w=score t w := by rw [fast,runTable,front]

def rapid (t l a p w b q r : Word) : Int :=
  -2*((fast t ((l++a)++(w++(b++r))) : Int)+fast t ((l++p)++(w++(q++r)))-
    fast t ((l++a)++(w++(q++r)))-fast t ((l++p)++(w++(b++r))))

theorem rapidLaw (t l a p w b q r : Word) :
    rapid t l a p w b q r=outerDelta t l a p w b q r := by
  simp only [rapid,fastLaw,outerLaw,advantage]

#print axioms fastLaw
#print axioms rapidLaw
end Alignment
end CutModel
