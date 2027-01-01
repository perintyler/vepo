import GuardedLive
namespace Envelope
namespace Guarded
open Counts Winners Support
variable {H G : Row} {I : Nat → Prop} {w v s ids ls rs u xs ys : Word}
  {i j x n k B : Nat} {T U : Table}

open Duel
variable {q : Query}

def winsAny (q : Query) (T U : Table) (ids ls rs : Word) :=
  ls.any (fun i => possible q (mix T U) ids (tags ls rs) [] (2*i+1))

def equivalent (q : Query) (T U : Table) (ids ls rs : Word) :=
  (mismatch T U ids).isNone && !(winsAny q T U ids ls rs) && !(winsAny q U T ids rs ls)

theorem noWinner (h : Correct q) :
    (!winsAny q T U ids ls rs) = true ↔ first T U ids ls rs = none := by
  rw [Bool.not_eq_true',Bool.eq_false_iff]
  simp only [ne_eq,winsAny,List.any_eq_true,same h,first,List.findSome?_eq_none_iff,
    Option.map_eq_none_iff,not_exists,not_and,Option.not_isSome_iff_eq_none]

theorem equivalence (c : Correct q) (h : Valid H I T) (g : Valid G I U)
    (l : Listed I H ids ls) (r : Listed I G ids rs) (a : Bound I H B) (b : Bound I G B) :
    equivalent q T U ids ls rs = true ↔ Substitutable I H G := by
  rw [history a b,← reached h g l.sources,← pureTest h g l r]
  simp only [equivalent,Bool.and_eq_true,noWinner c,Option.isNone_iff_eq_none,sameCost,and_assoc]

open Duel.Data

def run (q : Query) (ids ls rs : Word) (T U : Table) :=
  equivalent q (restrict ls T) (restrict rs U) ids ls rs

theorem runLaw (h : Correct q) : run q ids ls rs T U = true ↔
    Substitutable (visible ids) (row ids ls T) (row ids rs U) :=
  equivalence h valid valid listedData listedData (bounded (.inl rfl)) (bounded (.inr rfl))

theorem localLaw : run localQuery ids ls rs T U = true ↔
    Substitutable (visible ids) (row ids ls T) (row ids rs U) :=
  runLaw verified

#print axioms equivalence
#print axioms runLaw
#print axioms localLaw

end Guarded
end Envelope
