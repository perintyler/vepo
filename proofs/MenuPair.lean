import MenuSingle
namespace Envelope
namespace LiteralTest
namespace Menus
namespace Sharp
variable {p q i c n : Nat} {ts : List Item}

def test : List Item := [.old 0,.site ⟨0,0⟩ ⟨3,0⟩]

theorem alternatives (p c n : Nat) :
    total V (table p) test c n ↔
    (c=1 ∧ (n=7 ∨ n=5+p)) ∨ (c=2 ∧ (n=5 ∨ n=9+p)) := by
  simp [test,total,fare,route,closed,table,V]
  constructor
  · rintro ⟨a,b,s,t,r⟩
    rcases t with ⟨k,m,u⟩|⟨k,m,u⟩ <;> omega
  rintro (⟨rfl,rfl|rfl⟩|⟨rfl,rfl|rfl⟩)
  · exact ⟨3,by simp,4,Or.inl ⟨3,by simp⟩,rfl⟩
  · exact ⟨3,by simp,2+p,Or.inr ⟨1+p,by simp;omega⟩,by omega⟩
  · exact ⟨2,by simp,3,Or.inl ⟨2,by simp⟩,rfl⟩
  · exact ⟨2,by simp,7+p,Or.inr ⟨6+p,by simp;omega⟩,by omega⟩

theorem two : win V (table 0) test 1 ∧ win V (table 5) test 2 ∧ ¬win V (table 5) test 1 := by
  simp only [win,alternatives,Before]
  refine ⟨⟨by decide,5,by decide,?_⟩,⟨by decide,5,by decide,?_⟩,?_⟩
  · intro d m t;omega
  · intro d m t;omega
  rintro ⟨_,n,u,b⟩
  have := b 2 5 (by omega)
  omega

theorem sharp : Off V (table 0) (table 5) ∧
    Pure V (closed V (table 0)) (closed V (table 5)) ∧
    (∀ ts, (∀ t∈ts, solo t) → ∀ c, win V (table 0) ts c ↔ win V (table 5) ts c) ∧
    ¬Equivalent V (table 0) (table 5) := by
  refine ⟨off _ _,pureSame _ _,singles _ _,?_⟩
  intro e
  have g := ((law (bounded _) (bounded _)).mp e).2.2
  have v : ok V test := by simp [ok,test,valid,V]
  exact two.2.2 ((g test v ⟨0,by simp [test]⟩ 1).mp two.1)

#print axioms sharp
end Sharp
end Menus
end LiteralTest
end Envelope
