import RelaySwitch
namespace Envelope
namespace Arms
variable {m d M q : Nat} {F : Extension → Prop}

theorem forkLower (a : 0 < d) (h : Limited d m M q F) : 2 ≤ m ∧ EnoughF d m M q := by
  obtain ⟨E,l,f,g,_,s,t,w,o,len,no⟩ := h
  have b : 0 < d+1 := by omega
  have u := compare a l s o
  have v := compare b l t o
  have eq := maximaEq d (d+1) E w
  rw [u.1] at len
  have s' := restrictSep a s
  have t' := restrictSep b t
  subst m
  apply Classical.byContradiction
  intro fail
  apply no
  intro c
  rw [u.2.2 c,v.2.2 c]
  constructor
  · intro p
    rw [← eq]
    exact Classical.byContradiction (fun z => fail ⟨p.1,forkChange l f g s' t' a
      (Nat.le_refl _) (by omega) (freeMax _ _) p z⟩)
  intro p
  rw [eq] at fail ⊢
  exact Classical.byContradiction (fun z => fail ⟨p.1,forkChange l f g t' s' a
    (by omega) (Nat.le_refl _) (freeMax _ _) p z⟩)

theorem forkLaw (a : 0 < d) (m M q : Nat) (allows : ∀ E, Binary E → F E) :
    Limited d m M q F ↔ 2 ≤ m ∧ EnoughF d m M q := by
  refine ⟨forkLower a,?_⟩
  rintro ⟨g,h⟩
  cases m with
  | zero => omega
  | succ r =>
    obtain ⟨E,l,f,b,t,rest⟩ := forkUpper a (by omega : 0 < r) h
    exact ⟨E,l,f,b,allows E t,rest⟩

theorem oneMore (a : 0 < d) (h : Reduced d m M) : Limited d m (M+1) 1 Binary := by
  obtain ⟨len,b,t⟩ := (reducedSharp a m M).mp h
  rw [forkLaw a _ _ _ (fun _ e => e)]
  have eq : M+1-m=M-m+1 := by omega
  unfold EnoughF Enough
  rw [eq,Nat.mul_succ]
  exact ⟨len,⟨by omega,by omega⟩,by omega,fun _ => by omega⟩

theorem oneLess (a : 0 < d) (g : 3 ≤ m) (h : Limited d m (M+1) 1 F) : Reduced d m M := by
  obtain ⟨_,⟨b,t⟩,_,p⟩ := forkLower a h
  have z := p (by omega)
  have e : m ≤ M := by
    by_cases y : m ≤ M
    · exact y
    rw [show M+1-m=0 by omega,Nat.mul_zero] at t
    omega
  rw [show M+1-m=M-m+1 by omega,Nat.mul_succ] at z
  exact (reducedSharp a m M).mpr ⟨by omega,e,by omega⟩

#print axioms forkLaw
#print axioms oneMore
#print axioms oneLess
end Arms
end Envelope
