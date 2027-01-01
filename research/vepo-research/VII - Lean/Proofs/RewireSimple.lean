import RewireComponents
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}


theorem simple (h : Box I E B) (p : i<B) (t : Near E i j n) :
    ∃ xs : Word, xs.Nodup ∧ xs.length=n+1 ∧ ∀ x∈xs, x<B ∧ ∃ d≤n, Route E x j d := by
  induction n generalizing i with
  | zero =>
    refine ⟨[i],by simp,rfl,?_⟩
    intro x a
    obtain rfl : x=i := by simpa using a
    exact ⟨p,0,by omega,t.1⟩
  | succ n ih =>
    have r := t.1
    cases r with
    | @step _ y _ _ e v =>
      have tailNear : Near E y j n :=
        ⟨v,fun k z => Nat.le_of_succ_le_succ (t.2 (k+1) (.step e z))⟩
      obtain ⟨xs,d,l,a⟩ := ih (h.2 _ _ e).2 tailNear
      have u : i∉xs := by
        intro w
        obtain ⟨k,b,s⟩ := (a _ w).2
        have := t.2 _ s
        omega
      refine ⟨i::xs,List.nodup_cons.mpr ⟨u,d⟩,by simp [l],?_⟩
      intro z q
      rcases List.mem_cons.mp q with rfl|q
      · exact ⟨p,_,Nat.le_refl _,t.1⟩
      obtain ⟨w,k,b,s⟩ := a _ q
      exact ⟨w,k,by omega,s⟩

theorem short (h : Box I E B) (p : i<B) (t : Near E i j n) : n<B := by
  obtain ⟨xs,d,l,a⟩ := simple h p t
  have g := d.length_le_of_subset (show xs ⊆ List.range B from
    fun {_} r => List.mem_range.mpr (a _ r).1)
  rw [List.length_range,l] at g
  exact g

#print axioms short
end Rewire
end Envelope
