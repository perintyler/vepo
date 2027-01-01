import RecordMonge
namespace CutModel
namespace Alignment
open Records

theorem ordered (s h r a b p q w : Word) :
    score s a+score (h++r) (w++b)+(score (s++h) p+score r (w++q)) ≤
      score (s++(h++r)) (a++(w++q))+score (s++(h++r)) (p++(w++b))+min b.length p.length := by
  have d := join s (h++r) a (w++q)
  have e := join (s++h) r p (w++b)
  rw [List.append_assoc] at e
  have f := join s (h++r) p (w++b)
  have g := mono (List.sublist_append_right h r) (w++q)
  have k := fit (s++h) p
  have l := cap (h++r) w b
  have m := fit (h++r) b
  have n := more r (List.sublist_append_left w b)
  have z := monge w q h r
  omega

def limit (a b p q : Word) := max (min b.length p.length) (min q.length a.length)

theorem rectangle (t w a b p q : Word) :
    score t (a++(w++b))+score t (p++(w++q)) ≤
      score t (a++(w++q))+score t (p++(w++b))+limit a b p q := by
  obtain ⟨s,r,rfl,e⟩ := splitCost t a (w++b)
  obtain ⟨u,v,h,d⟩ := splitCost (s++r) p (w++q)
  unfold limit
  rcases List.append_eq_append_iff.mp h with ⟨l,rfl,rfl⟩|⟨l,rfl,rfl⟩
  · have := ordered s l v a b p q w
    omega
  have := ordered u l r p q a b w
  rw [h] at e d ⊢
  omega

#print axioms rectangle
end Alignment
end CutModel
