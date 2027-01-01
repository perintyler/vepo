import Std
namespace Siblings
variable {V E I A O X : Type}

structure Graph (V E : Type) where
  edge : V → E → V → Prop

inductive Walk (g : Graph V E) : V → List E → V → Prop where
  | nil (u : V) : Walk g u [] u
  | cons {u v w e es} : g.edge u e v → Walk g v es w → Walk g u (e::es) w

def Safe (weight : E → Nat) (r : Nat) (es : List E) := ∀ e∈es, r≤weight e
def Attained (weight : E → Nat) (r : Nat) (es : List E) :=
  Safe weight r es ∧ ∃ e∈es, weight e=r

def Possible (g : Graph V E) (s t : V) (w : E → Nat) (r : Nat) :=
  ∃ es, Walk g s es t ∧ Safe w r es

variable {g : Graph V E} {s t u : V} {es fs : List E} {w : E → Nat} {r : Nat}

theorem join (a : Walk g s es t) (b : Walk g t fs u) : Walk g s (es++fs) u := by
  induction a with
  | nil => exact b
  | cons h _ ih => exact .cons h (ih b)

def Visible (g : Graph V E) (s t : V) (w : E → Nat) (r : Nat) :=
  ∃ u v e, g.edge u e v ∧ w e=r ∧ Possible g s u w r ∧ Possible g v t w r

theorem cut (a : Walk g s es t) (b : Attained w r es) : Visible g s t w r := by
  induction a with
  | nil => simp [Attained] at b
  | @cons u v t e es h p ih =>
    obtain ⟨d,x,m,l⟩ := b
    have z : Safe w r es := fun _ n => d _ (List.mem_cons_of_mem _ n)
    rcases List.mem_cons.mp m with rfl|n
    · exact ⟨_,_,_,h,l,⟨[],.nil _,by simp [Safe]⟩,es,p,z⟩
    obtain ⟨j,k,y,q,g,⟨ls,c,i⟩,f⟩ := ih ⟨z,x,n,l⟩
    exact ⟨_,_,_,q,g,⟨_,.cons h c,List.forall_mem_cons.mpr ⟨d _ (by simp),i⟩⟩,f⟩

theorem bottleneck :
    (∃ es, Walk g s es t ∧ Attained w r es) ↔ Visible g s t w r := by
  constructor
  · exact fun ⟨_,a,b⟩ => cut a b
  · rintro ⟨u,v,e,a,d,⟨ls,p,h⟩,⟨rs,q,k⟩⟩
    refine ⟨_,join p (.cons a q),?_,e,by simp,d⟩
    intro x m
    rcases List.mem_append.mp m with l|l
    · exact h x l
    rcases List.mem_cons.mp l with rfl|l
    · exact Nat.le_of_eq d.symm
    · exact k x l

def Opt (g : Graph V E) (s t : V) (w : E → Nat) (q : Nat) (out : Option Nat) :=
  (∀ k, out=some k → k≤q) ∧ ∀ r≤q, Possible g s t w r ↔ ∃ k, out=some k ∧ r≤k

theorem optimum (g : Graph V E) (s t : V) (w : E → Nat) (q : Nat) :
    ∃ out, Opt g s t w q out := by
  classical
  induction q with
  | zero =>
    by_cases p : Possible g s t w 0
    · exact ⟨some 0,by simp [Opt,p]⟩
    · exact ⟨none,by simp [Opt,p]⟩
  | succ q ih =>
    by_cases p : Possible g s t w (q+1)
    · obtain ⟨es,a,b⟩ := p
      refine ⟨some (q+1),by simp,fun r l => ⟨fun _ => ⟨_,rfl,l⟩,fun _ => ?_⟩⟩
      exact ⟨es,a,fun e m => Nat.le_trans l (b e m)⟩
    obtain ⟨o,u,h⟩ := ih
    refine ⟨o,fun k z => Nat.le_succ_of_le (u k z),fun r l => ?_⟩
    by_cases n : r≤q
    · exact h r n
    have e : r=q+1 := by omega
    subst r
    refine ⟨fun t => False.elim (p t),?_⟩
    rintro ⟨k,z,b⟩
    have := u k z
    omega
#print axioms bottleneck
end Siblings
