import GuardedHistory
import DecideFull
namespace Envelope
namespace Guarded
open Counts Winners Support
variable {H G : Row} {I : Nat → Prop} {w v s ids ls rs u xs ys : Word}
  {i j x n k B : Nat} {T U : Table}

variable {q : Query}

theorem equalCan (a : Correct q) : possible q = can := by
  funext t d l r i
  apply Bool.eq_iff_iff.mpr
  rw [same a]
  simp [findWord,can]

abbrev Check := Table → Word → Word → Word → Nat → Bool

def reuse (f : Check) (fork : Bool) (T : Table) (ids ls u v : Word) :=
  let one := fun (w : Word) i j => w.all (fun x => (T x j).isSome) && f T (cut T j ids) ls w i
  let pair := fun w i j => one w i j && one w j i
  let need := fun i j =>
    if fork then f T ids ls u i && f T ids ls u j
    else pair u i j || pair v i j
  (ls.all fun i => f T ids ls u i == f T ids ls v i) &&
    ls.all fun i => ls.all fun j => gap T u v i j || !(need i j)

def reusable (q : Query) (fork : Bool) (T : Table) (ids ls u v : Word) :=
  maximal T u == maximal T v && reuse (possible q) fork T ids ls u v

open Copies Residual Prefix MaxKey

theorem raw (c : Correct q) (fork : Bool) (h : Valid H I T)
    (a : Listed I H ids ls) (o : Over I u) (r : Over I v)
    (l : 2 ≤ u.length) (g : 2 ≤ v.length) (b : Bound I H B) :
    reuse (possible q) fork T ids ls u v = true ↔
      Raw H I u v (if fork then fun _ => True else NoFork) := by
  rw [equalCan c]
  exact decideRaw fork h a o r l g b

theorem fullReuse (c : Correct q) (fork : Bool) (h : Valid H I T)
    (a : Listed I H ids ls) (o : Over I u) (r : Over I v)
    (l : 2 ≤ u.length) (g : 2 ≤ v.length) (b : Bound I H B) (e : Strict H I) :
    reusable q fork T ids ls u v = true ↔
      Full H I u v (if fork then fun _ => True else NoFork) := by
  rw [reusable,equalCan c]
  exact decideFull fork h a o r l g b e

#print axioms raw
#print axioms fullReuse

end Guarded
end Envelope
