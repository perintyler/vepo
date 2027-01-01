import ShortWord
namespace Envelope
namespace Brief
open Counts Winners Duel
variable {I : Nat → Prop} {H G : Row} {T U : Table} {ids targets u w xs : Word}
  {i j k B : Nat}
variable {asrc bsrc : Word}

def winner (T U : Table) (ids a b : Word) :=
  a.findSome? fun i =>
    (word (mix T U) ids (tags a b) [] (2*i+1)).map (fun w => (i,w))

theorem unchanged :
    winner T U ids asrc bsrc = none ↔ first T U ids asrc bsrc = none := by
  simp only [winner,first,List.findSome?_eq_none_iff,Option.map_eq_none_iff,same]

theorem mixed (s : Prices T ids k) (t : Prices U ids k) : Prices (mix T U) ids k := by
  intro x m i
  unfold mix
  split
  · exact s x m _
  exact t x m _

theorem details (e : winner T U ids asrc bsrc = some (i,w)) :
    word (mix T U) ids (tags asrc bsrc) [] (2*i+1) = some w := by
  obtain ⟨_,j,_,_,t,_⟩ := List.findSome?_eq_some_iff.mp e
  obtain ⟨v,r,y⟩ := Option.map_eq_some_iff.mp t
  cases y
  exact r

theorem proof (h : Valid H I T) (g : Valid G I U)
    (a : Listed I H ids asrc) (b : Listed I G ids bsrc)
    (r : Bound I H B) (s : Bound I G B)
    (e : winner T U ids asrc bsrc = some (i,w)) :
    Distinguishes I B H G (build T i w) := by
  obtain ⟨o,_,p⟩ := correct (usable h g) (paired a b) (details e)
  exact exhibit h r s o p

def diagnose (T U : Table) (ids a b : Word) : Option Counter :=
  match mismatch T U ids with
  | some (x,y) => some (.reach x y)
  | none =>
    match winner T U ids a b with
    | some (i,w) => some (.fromLeft (build T i w))
    | none => (winner U T ids b a).map fun (j,w) => .fromRight (build U j w)

theorem shortLaw (h : Valid H I T) (g : Valid G I U)
    (a : Listed I H ids asrc) (b : Listed I G ids bsrc)
    (r : Bound I H B) (s : Bound I G B) :
    diagnose T U ids asrc bsrc = none ↔ Substitutable I H G := by
  rw [history r s,← reached h g a.sources,← pureTest h g a b]
  simp only [diagnose,sameCost,Bool.and_eq_true,Option.isNone_iff_eq_none,← unchanged]
  split <;> simp_all
  split <;> simp_all

theorem certified (h : Valid H I T) (g : Valid G I U)
    (a : Listed I H ids asrc) (b : Listed I G ids bsrc)
    (r : Bound I H B) (s : Bound I G B) {c : Counter}
    (e : diagnose T U ids asrc bsrc = some c) : Correct I B H G c := by
  unfold diagnose at e
  split at e
  · rename_i x y z
    cases e
    exact detected h g a.sources r s z
  split at e
  · rename_i i w z
    cases e
    exact proof h g a b r s z
  obtain ⟨⟨j,w⟩,z,rfl⟩ := Option.map_eq_some_iff.mp e
  exact proof g h b a s r z

#print axioms shortLaw
#print axioms certified
end Brief
end Envelope
