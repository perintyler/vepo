import Bottleneck
namespace Siblings
variable {V E I A O X : Type}

def Best (g : Graph V E) (s t : V) (w : E → Nat) (q : Nat) (es : List E) :=
  ∀ r≤q, Possible g s t w r → Walk g s es t ∧ Safe w r es

theorem pointer (g : Graph V E) (s t : V) (w : E → Nat) (q : Nat) :
    ∃ es, Best g s t w q es := by
  obtain ⟨o,b,p⟩ := optimum g s t w q
  cases o with
  | none => exact ⟨[],fun r u v => by simpa using (p r u).mp v⟩
  | some a =>
    obtain ⟨es,h,l⟩ := (p a (b a rfl)).mpr ⟨_,rfl,Nat.le_refl _⟩
    refine ⟨es,fun r t z => ⟨h,?_⟩⟩
    obtain ⟨k,m,d⟩ := (p r t).mp z
    cases m
    exact fun e u => Nat.le_trans d (l e u)

noncomputable def best (g : Graph V E) (s t : V) (w : E → Nat) (q : Nat) :=
  Classical.choose (pointer g s t w q)

def Stitch (g : Graph V E) (s t : V) (w : E → Nat) (q r : Nat) (es : List E) :=
  ∃ u v e, g.edge u e v ∧ w e=r ∧ Possible g s u w r ∧ Possible g v t w r ∧
    es=best g s u w q ++ e::best g v t w q

variable {g : Graph V E} {s t : V} {w : E → Nat} {r q : Nat} {es : List E}

theorem accepted (l : r≤q) (a : Stitch g s t w q r es) :
    Walk g s es t ∧ Attained w r es := by
  obtain ⟨u,v,e,h,d,x,y,rfl⟩ := a
  obtain ⟨b,i⟩ := Classical.choose_spec (pointer g s u w q) r l x
  obtain ⟨c,j⟩ := Classical.choose_spec (pointer g v t w q) r l y
  refine ⟨join b (.cons h c),?_,e,by simp,d⟩
  intro f z
  rcases List.mem_append.mp z with m|m
  · exact i f m
  rcases List.mem_cons.mp m with rfl|n
  · exact Nat.le_of_eq d.symm
  exact j f n

theorem complete (q : Nat) (h : Visible g s t w r) : ∃ es, Stitch g s t w q r es := by
  obtain ⟨u,v,e,a,b,c,d⟩ := h
  exact ⟨_,u,v,e,a,b,c,d,rfl⟩
#print axioms accepted
end Siblings
