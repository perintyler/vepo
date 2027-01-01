import RewireBound
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}


def Via (E : Graph) (i j n y : Nat) :=
  ∃ a b, Route E i y a ∧ Route E y j b ∧ a+b=n

theorem visits (h : Box I E B) (p : i<B) (t : Near E i j n) :
    ∃ xs : Word, xs.Nodup ∧ xs.length=n+1 ∧ ∀ x∈xs, x<B ∧ Via E i j n x := by
  induction n generalizing i with
  | zero =>
    refine ⟨[i],by simp,rfl,?_⟩
    intro x a
    obtain rfl : x=i := by simpa using a
    exact ⟨p,0,0,.self _,t.1,rfl⟩
  | succ n ih =>
    have r := t.1
    cases r with
    | @step _ y _ _ e v =>
      have tailNear : Near E y j n :=
        ⟨v,fun k z => Nat.le_of_succ_le_succ (t.2 (k+1) (.step e z))⟩
      obtain ⟨xs,d,l,a⟩ := ih (h.2 _ _ e).2 tailNear
      have u : i∉xs := by
        intro w
        obtain ⟨k,b,_,s,g⟩ := (a _ w).2
        have := t.2 _ s
        omega
      refine ⟨i::xs,List.nodup_cons.mpr ⟨u,d⟩,by simp [l],?_⟩
      intro z q
      rcases List.mem_cons.mp q with rfl|q
      · exact ⟨p,0,_,.self _,t.1,by omega⟩
      obtain ⟨w,k,b,s,g,r⟩ := a _ q
      exact ⟨w,k+1,b,.step e s,g,by omega⟩

theorem allVia (h : Box I E (n+1)) (p : i<n+1) (t : Near E i j n) (z : y<n+1) :
    Via E i j n y := by
  obtain ⟨xs,d,l,a⟩ := visits h p t
  by_cases u : y∈xs
  · exact (a _ u).2
  have r := List.nodup_cons.mpr ⟨u,d⟩
  have g := r.length_le_of_subset (show y::xs ⊆ List.range (n+1) by
    intro x v
    apply List.mem_range.mpr
    rcases List.mem_cons.mp v with rfl|v
    · exact z
    exact (a _ v).1)
  rw [List.length_cons,List.length_range,l] at g
  omega

#print axioms allVia
end Rewire
end Envelope
