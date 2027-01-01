import WinnerSupport
import Unary
namespace Envelope
namespace Residual
open Prefix MaxKey Copies Prune
variable {H : Row} {I : Nat → Prop} {u v w : Word} {E : Extension} {i j c B : Nat}

def NoFork (E : Extension) := Arms.Forks E 0
def OldOnly (H : Row) (I : Nat → Prop) (u v : Word) :=
  ∀ w, Over I w → ∀ c, Picks H (u++w) c ↔ Picks H (v++w) c

theorem oneEntry {x a b : Nat} (g : NoFork E) (s : Separate I H E)
    (p : Entry I E x i a) (q : Entry I E x j b) : i=j := by
  induction p generalizing b with
  | stop h =>
    cases q with
    | stop => rfl
    | step f => exact False.elim (s.1 _ h f)
  | @step x y _ _ f m _ ih =>
    cases q with
    | stop h => exact False.elim (s.1 _ h f)
    | @step _ z _ _ _ n t =>
      have eq : y=z := by
        obtain ⟨xs,l,h⟩ := g
        apply Classical.byContradiction
        intro ne
        have := List.length_pos_of_mem (h x f ⟨y,m,z,n,ne⟩)
        omega
      subst z
      exact ih t

theorem oneVia (g : NoFork E) (s : Separate I H E)
    (p : Via I E w u) (q : Via I E w v) : u=v := by
  induction p generalizing v with
  | nil => cases q;rfl
  | cons a _ ih =>
    cases q with
    | cons b r => rw [oneEntry g s a b,ih r]

theorem projectVia (s : Separate I H E) (o : Over I u) (l : 2 ≤ u.length)
    (p : Picks (Path E H) (u++w) c) :
    ∃ z k, Via I E w z ∧ Over I z ∧ Lift E w z k ∧ Picks H (u++z) c := by
  obtain ⟨_,_,t,q⟩ := p
  obtain ⟨a,b,f,g,rfl⟩ := sumAppend.mp t
  have h := (oldSum s o).mp f
  obtain ⟨x,m⟩ := List.exists_mem_of_ne_nil u (by intro e;subst u;simp at l)
  obtain ⟨_,z⟩ := common h x m
  obtain ⟨v,k,j,y,d,_,lift,b',rfl⟩ := splitVia s (s.2 _ _ _ z).2 g
  refine ⟨v,k,y,d,lift,by simp;omega,a+j,sumAppend.mpr ⟨a,j,h,b',rfl⟩,?_⟩
  intro c n h'
  obtain ⟨i,u',t',g',rfl⟩ := sumAppend.mp h'
  have := q c _ (sumAppend.mpr ⟨i,_,(oldSum s o).mpr t',lift _ _ _ g',rfl⟩)
  unfold Before at *
  omega

theorem send (s : Separate I H E) (f : NoFork E)
    (a : Over I u) (b : Over I v) (l : 2 ≤ u.length) (g : 2 ≤ v.length)
    (old : OldOnly H I u v) (p : Picks (Path E H) (u++w) c) :
    Picks (Path E H) (v++w) c := by
  obtain ⟨z,k,y,d,t,q⟩ := projectVia s a l p
  have r := (old z d c).mp q
  obtain ⟨i,j,left,right,_⟩ := sumAppend.mp (rawCost r).1
  obtain ⟨m,n,h⟩ := attain (sumAppend.mpr ⟨i,_,(oldSum s b).mpr left,t _ _ _ right,rfl⟩)
  have win : Picks (Path E H) (v++w) m := ⟨by simp;omega,n,h⟩
  obtain ⟨z',_,path,_,_,v'⟩ := projectVia s b g win
  have eq := oneVia f s y path
  subst z'
  exact uniquePick v' r ▸ win

theorem unaryLaw (h : Bound I H B) (a : Over I u) (b : Over I v)
    (l : 2 ≤ u.length) (g : 2 ≤ v.length) :
    Raw H I u v NoFork ↔ OldOnly H I u v := by
  constructor
  · intro t w o c
    have emp : NoFork Prefix.empty := ⟨[],by simp,fun _ f => False.elim f⟩
    have z := t _ (emptyLegal (n:=0) I).1 (emptyApart h) emp w
      (fun _ m => .inl (o _ m)) c
    rwa [bare] at z
  intro old E _ s f w _ c
  exact ⟨send s f a b l g old,send s f b a g l (fun z y i => (old z y i).symm)⟩

#print axioms unaryLaw
end Residual
end Envelope
