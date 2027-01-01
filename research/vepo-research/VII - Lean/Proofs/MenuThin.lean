import MenuRoute
namespace Envelope
namespace LiteralTest
namespace Menus
open Duel Leaves Prune
variable {I : Nat → Prop} {E F : Extension} {H G : Row} {x c n d m B K : Nat} {w : Word}

theorem thin (h : Separate I H E) (g : Separate I G E) (o : Over (Vis I E) w)
    (u : ¬E.fresh c) (v : ¬E.fresh d)
    (p : Sum (Literal I E H) w c n) (q : Sum (Literal I E G) w d m) :
    ∃ ts, ok I ts ∧ ((∃ i∈w, I i) → mixed ts) ∧ ts.length=w.length ∧
      total I H ts c n ∧ total I G ts d m ∧
      ∀ A e k, total I A ts e k → Sum (Literal I E A) w e k := by
  induction w generalizing n m with
  | nil => exact ⟨[],by simp [ok],by simp,rfl,p,q,fun _ _ _ t => t⟩
  | cons x xs ih =>
    obtain ⟨a,b,p,r,rfl⟩ := p
    obtain ⟨j,k,q,s,rfl⟩ := q
    obtain ⟨ts,z,y,l,t,b',e⟩ := ih (fun _ w => o _ (List.mem_cons_of_mem x w)) r s
    have localize : ∃ f, valid I f ∧ (I x → f=.old x) ∧ fare I H f c a ∧ fare I G f d j ∧
        ∀ A i r, fare I A f i r → Literal I E A x i r := by
      rcases o x (by simp) with i|f
      · exact ⟨.old x,i,fun _ => rfl,(original h i).mp p,(original g i).mp q,
          fun _ _ _ t => Or.inl (.old t)⟩
      obtain ⟨r,i,b1,b2⟩ := one h f u p
      obtain ⟨s,j,b3,b4⟩ := one g f v q
      refine ⟨.site r s,⟨i,j⟩,fun w => False.elim (h.1 _ w f),Or.inl b1,Or.inr b3,?_⟩
      intro A t w a
      exact Or.elim a (back f b2) (back f b4)
    obtain ⟨f,i,j',a',d',lift'⟩ := localize
    refine ⟨f::ts,?_,?_,by simp [l],⟨a,b,a',t,rfl⟩,⟨j,k,d',b',rfl⟩,?_⟩
    · intro r m
      rcases List.mem_cons.mp m with rfl|w
      · exact i
      exact z _ w
    · rintro ⟨r,m,s⟩
      rcases List.mem_cons.mp m with rfl|w
      · exact ⟨_,List.mem_cons.mpr (Or.inl (j' s).symm)⟩
      obtain ⟨t,b⟩ := y ⟨r,w,s⟩
      exact ⟨t,List.mem_cons_of_mem _ b⟩
    · rintro A i r ⟨a,b,t,u,rfl⟩
      exact ⟨a,b,lift' _ _ _ t,e _ _ _ u,rfl⟩

#print axioms thin
end Menus
end LiteralTest
end Envelope
