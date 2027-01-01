import RecordSplit
namespace CutModel
namespace Alignment
open Records

theorem monge (w q h r : Word) :
    score (h++r) w+score r (w++q)≤score (h++r) (w++q)+score r w := by
  induction w generalizing h r with
  | nil =>
    have := mono (List.sublist_append_right h r) q
    have c := fit (h++r) []
    simp at c ⊢
    omega
  | cons a w ih =>
    obtain ⟨z,y,m,n⟩ := splitCost r [a] (w++q)
    have f := join z y [a] w
    have i := ih z y
    rw [← m] at f i
    change score r (a::w++q)=_ at n
    change _≤score r (a::w) at f
    have d : score r (a::w++q)+score r w≤score r (a::w)+score r (w++q) := by omega
    obtain ⟨p,s,b,e⟩ := splitCost (h++r) [a] w
    change score (h++r) (a::w)=_ at e
    have j (u v : Word) (t : h++r=u++v) (k : ∃ l, v=l++r)
        (g : score (h++r) (a::w)≤score u [a]+score v w) :
        score (h++r) (a::w)+score r (a::w++q)≤score (h++r) (a::w++q)+score r (a::w) := by
      obtain ⟨l,o⟩ := k
      have c := ih l r
      rw [← o] at c
      have x := join u v [a] (w++q)
      rw [← t] at x
      change _≤score (h++r) (a::w++q) at x
      omega
    rcases List.append_eq_append_iff.mp b with ⟨l,rfl,rfl⟩|⟨l,rfl,rfl⟩
    · have c := fit (h++l) [a]
      simp only [List.length_cons,List.length_nil] at c
      have x := cap [a] h l
      have sym (u v : Word) : score u v≤score v u := by
        obtain ⟨t,⟨o,k⟩,m⟩ := achieve u v
        rw [← m]
        exact bound _ _ _ ⟨k,o⟩
      have x1 := sym (h++l) [a]
      have x2 := sym [a] h
      have x3 := sym [a] l
      have x4 := mono (List.sublist_append_right l s) w
      have x5 := join l s [a] w
      change _≤score (l++s) (a::w) at x5
      have x6 := mono (List.sublist_append_right h (l++s)) (a::w++q)
      by_cases o : score (h++l) [a]≤score h [a]
      · exact j h (l++s) rfl ⟨[],rfl⟩ (by omega)
      omega
    exact j p (l++r) b ⟨l,rfl⟩ (by omega)

#print axioms monge
end Alignment
end CutModel
