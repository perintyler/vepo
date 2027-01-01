import PrefixKey
import PrefixLimits
namespace Envelope
namespace Residual
open Prefix MaxKey Copies
variable {H : Row} {I : Nat → Prop} {u v w : Word} {E : Extension} {x c i j n : Nat}

def Live (H : Row) (I : Nat → Prop) (u : Word) (c : Nat) :=
  ∃ w, Over I w ∧ Picks H (u++w) c

def Match (H : Row) (I : Nat → Prop) (u v : Word) :=
  (∀ i, Live H I u i ↔ Live H I v i) ∧
  ∀ i j, Live H I u i → Live H I u j →
    cost H u i + cost H v j = cost H v i + cost H u j

theorem rawCost (p : Picks H u c) : Best H u c (cost H u c) := by
  obtain ⟨a,b⟩ := (pick p.1).mp p
  refine ⟨realize a,fun j m t => ?_⟩
  have := b j (common t)
  have := lower t
  unfold Before at *
  omega

theorem sumAppend : Sum H (u++w) c n ↔
    ∃ a b, Sum H u c a ∧ Sum H w c b ∧ n=a+b := by
  induction u generalizing n with
  | nil => simp [Sum]
  | cons x u ih =>
    constructor
    · rintro ⟨i,j,p,s,rfl⟩
      obtain ⟨a,b,f,g,rfl⟩ := ih.mp s
      exact ⟨_,b,⟨i,a,p,f,rfl⟩,g,by omega⟩
    rintro ⟨a,b,⟨i,j,p,q,rfl⟩,f,rfl⟩
    exact ⟨i,_,p,ih.mpr ⟨j,b,q,f,rfl⟩,by omega⟩

theorem oldSum (s : Separate I H E) (o : Over I u) :
    Sum (Path E H) u c n ↔ Sum H u c n := by
  induction u generalizing n with
  | nil => rfl
  | cons x u ih =>
    have i := o x (by simp)
    have b : Over I u := fun _ a => o _ (List.mem_cons_of_mem _ a)
    simp only [Sum,fromOld s i,ih b]

theorem projected (s : Separate I H E) (o : Over I u) (l : 2 ≤ u.length)
    (p : Picks (Path E H) (u++w) c) : Live H I u c := by
  obtain ⟨_,_,t,q⟩ := p
  obtain ⟨a,b,f,g,rfl⟩ := sumAppend.mp t
  have h := (oldSum s o).mp f
  obtain ⟨x,m⟩ := List.exists_mem_of_ne_nil u (by intro e;subst u;simp at l)
  obtain ⟨_,z⟩ := common h x m
  obtain ⟨v,k,j,y,_,lift,b',rfl⟩ := splitSum s (s.2 _ _ _ z).2 g
  refine ⟨v,y,by simp;omega,a+j,sumAppend.mpr ⟨a,j,h,b',rfl⟩,?_⟩
  intro d n h'
  obtain ⟨i,u',t',g',rfl⟩ := sumAppend.mp h'
  have := q d _ (sumAppend.mpr ⟨i,_,(oldSum s o).mpr t',lift _ _ _ g',rfl⟩)
  unfold Before at *
  omega

theorem feasible (a : Live H I u c) : Common H u c := by
  obtain ⟨_,_,p⟩ := a
  exact (join.mp ((pick p.1).mp p).1).1

theorem forward (s : Separate I H E) (a : Over I u) (b : Over I v)
    (l : 2 ≤ u.length) (g : 2 ≤ v.length) (h : Match H I u v)
    (p : Picks (Path E H) (u++w) c) : Picks (Path E H) (v++w) c := by
  have f := projected s a l p
  obtain ⟨ac,t⟩ := (pick p.1).mp p
  have bc := join.mpr ⟨(oldCommon s b).mpr (feasible ((h.1 _).mp f)),(join.mp ac).2⟩
  obtain ⟨i,n,d⟩ := attain (realize bc)
  have z : Picks (Path E H) (v++w) i := ⟨by simp;omega,n,d⟩
  have r := (h.1 i).mpr (projected s b g z)
  have y := t i (join.mpr ⟨(oldCommon s a).mpr (feasible r),
    (join.mp (common d.1)).2⟩)
  have q := ((pick z.1).mp z).2 _ bc
  have eq := h.2 _ _ f r
  rw [added,added,oldCost s a,oldCost s a] at y
  rw [added,added,oldCost s b,oldCost s b] at q
  unfold Before at y q
  have e : i=c := by omega
  exact e ▸ z

theorem sound (a : Over I u) (b : Over I v) (l : 2 ≤ u.length)
    (g : 2 ≤ v.length) (h : Match H I u v) (ok : Extension → Prop) :
    Raw H I u v ok := by
  have rev : Match H I v u := by
    refine ⟨fun i => (h.1 i).symm,?_⟩
    intro i j f r
    exact (h.2 _ _ ((h.1 _).mpr f) ((h.1 _).mpr r)).symm
  exact fun _ _ s _ _ _ _ => ⟨forward s a b l g h,forward s b a g l rev⟩

#print axioms projected
#print axioms sound
end Residual
end Envelope
