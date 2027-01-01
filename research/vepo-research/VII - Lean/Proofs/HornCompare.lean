import HornWitness
namespace Envelope
namespace Support
open Copies Binary Winners
variable {H G : Row} {I : Nat → Prop} {w v s ids ls rs : Word}
  {i j x n k B : Nat} {T U : Table}

theorem disparity (d : Separates I H G w i) : ¬ Exact H G w := by
  intro t
  obtain ⟨j,f,p⟩ := matchAt t d.2.2.1
  exact d.2.2.2 j f p

theorem greatest (a : Flat I H) (b : Flat I G) (h : Valid H I T) (g : Valid G I U)
    (l : Listed I H ids ls) (r : Listed I G ids rs) :
    Mixed (core T U ids rs i) ↔ ∃ w, Separates I H G w i := by
  refine ⟨fun m => ⟨_,(sound a b h g l r rfl m).1⟩,?_⟩
  rintro ⟨v,o,m,c,d⟩
  exact mixedUp m (contains h g l o c d)

def search (T U : Table) (ids ls rs : Word) : Option Word :=
  (ls.find? fun i => mixed (core T U ids rs i)).map fun i => weight T (core T U ids rs i) i

def compare (T U : Table) (ids ls rs : Word) : Option Word :=
  (search T U ids ls rs).orElse (fun _ => search U T ids rs ls)

theorem oneWay (a : Flat I H) (b : Flat I G) (h : Valid H I T) (g : Valid G I U)
    (l : Listed I H ids ls) (e : search T U ids ls rs = none)
    (o : Over I w) (len : 2 ≤ w.length) : Improves H G w := by
  by_cases m : Mixed w
  · intro i n z
    have c := common z
    have t := l.covers _ o len i c
    apply Classical.byContradiction
    intro no
    have d : Denies H G w i := fun _ f y => no (liftAt z f y)
    have wsub : w ⊆ core T U ids rs i := contains h g l o c d
    rw [search,Option.map_eq_none_iff,List.find?_eq_none] at e
    exact e i t (mixedIff.mpr (mixedUp m wsub))
  exact monoImprove a.diag b.diag o len m

def Fault (I : Nat → Prop) (H G : Row) (n : Nat) (w : Word) :=
  Over I w ∧ Mixed w ∧ w.length ≤ limit n ∧ ¬ Exact H G w

theorem certified (a : Flat I H) (b : Flat I G) (h : Valid H I T) (g : Valid G I U)
    (l : Listed I H ids ls) (r : Listed I G ids rs) (e : search T U ids ls rs = some w) :
    Fault I H G ids.length w := by
  obtain ⟨i,y,rfl⟩ := Option.map_eq_some_iff.mp e
  have z₁ := List.find?_some y
  have m := mixedIff.mp z₁
  obtain ⟨d,z,_⟩ := sound a b h g l r rfl m
  exact ⟨d.1,d.2.1,z,disparity d⟩

theorem compareSome (a : Flat I H) (b : Flat I G) (h : Valid H I T) (g : Valid G I U)
    (l : Listed I H ids ls) (r : Listed I G ids rs)
    (e : compare T U ids ls rs = some w) : Fault I H G ids.length w := by
  unfold compare at e
  cases z : search T U ids ls rs with
  | some u =>
    rw [z] at e
    cases e
    exact certified a b h g l r z
  | none =>
    rw [z] at e
    obtain ⟨o,m,f,t⟩ := certified b a g h r l e
    exact ⟨o,m,f,fun u => t (fun c k => (u c k).symm)⟩

theorem compareNone (a : Flat I H) (b : Flat I G) (h : Valid H I T) (g : Valid G I U)
    (l : Listed I H ids ls) (r : Listed I G ids rs) :
    compare T U ids ls rs = none ↔ Pure I H G := by
  constructor
  · intro e v o len i n
    unfold compare at e
    cases z : search T U ids ls rs with
    | some _ => rw [z] at e;contradiction
    | none =>
      rw [z] at e
      have f := oneWay a b h g l z o len
      have t := oneWay b a g h r e o len
      exact ⟨transfer f t,transfer t f⟩
  intro y
  cases e : compare T U ids ls rs with
  | none => rfl
  | some v =>
    obtain ⟨o,m,_,d⟩ := compareSome a b h g l r e
    exact False.elim (d (y v o (size m)))

#print axioms greatest
#print axioms compareNone
#print axioms compareSome

end Support
end Envelope
