import SingletonTraceLaw
namespace Cache
namespace SingletonTrace
open Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

variable [DecidableEq O] [DecidableEq K]
  {ts : List (List (Event X E))} {rs : List (Except E X)}

def augmented (ts : List (List (Event X E))) (rs : List (Except E X)) :=
  ts ++ rs.map (fun r => [(r,false)])

theorem extended : corpus (augmented ts rs)=plus (corpus ts) (fun r => r∈rs) := by
  funext t
  apply propext
  simp [corpus,augmented,plus,eq_comm]

def supplied (f : X → K) (r : Except E X) (k : K) :=
  match r with
  | .ok x => decide (f x=k)
  | .error _ => false

theorem supplies : supplied f r k=true ↔ (encode f (r,false)).1=.ok k := by
  cases r <;> simp [supplied,encode]

theorem held : k∈Compile.policy ts g f s ↔ Forced (Edges (corpus ts) g f) s k := by
  rw [Compile.policy,Holding.membership,Compile.edges]

def allows (ts : List (List (Event X E))) (rs : List (Except E X)) (g : Label X E O) (f : X → K) :=
  let u := Compile.policy ts g f
  rs.all fun r => (u (before g r)).isEmpty && (u (after g r)).all (supplied f r)

theorem allowsLaw : allows ts rs g f=true ↔ Guard (corpus ts) (fun r => r∈rs) g f := by
  simp only [allows,List.all_eq_true,Bool.and_eq_true,List.isEmpty_iff,
    List.eq_nil_iff_forall_not_mem,held,supplies,Guard]

theorem test : Compile.test (augmented ts rs) g f c =
    (Compile.test ts g f c && allows ts rs g f) := by
  apply Bool.eq_iff_iff.mpr
  rw [Bool.and_eq_true,Compile.law,Compile.law,extended,law,allowsLaw]

#print axioms extended
#print axioms supplies
#print axioms held
#print axioms allowsLaw
#print axioms test
end SingletonTrace
end Cache
