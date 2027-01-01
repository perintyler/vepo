import PivotSuffix
namespace Envelope
namespace Residual
open Prefix MaxKey Copies
variable {H : Row} {I : Nat → Prop} {u v w z : Word} {x y i j k B : Nat}

theorem both (p : Picks H u i) (q : Picks H v i) : Picks H (u++v) i := by
  have l := p.1
  obtain ⟨a,b⟩ := (pick l).mp p
  obtain ⟨c,d⟩ := (pick q.1).mp q
  rw [pick (by simp;omega)]
  refine ⟨join.mpr ⟨a,c⟩,?_⟩
  intro j t
  obtain ⟨s,g⟩ := join.mp t
  have := b j s
  have := d j g
  rw [added,added]
  unfold Before at *
  omega

theorem pad (a : Over I u) (b : Over I w) (p : Picks H (u++w) i) (k : Nat) :
    ∃ z, Over I z ∧ Picks H (u++z) i ∧ (u++z).length = (u++w).length*(k+1) := by
  induction k with
  | zero => exact ⟨_,b,p,by simp⟩
  | succ k ih =>
    obtain ⟨z,t,r,e⟩ := ih
    refine ⟨z++(u++w),overAppend t (overAppend a b),?_,?_⟩
    · rw [← List.append_assoc]
      exact both r p
    rw [← List.append_assoc,List.length_append,e,Nat.mul_succ _ (k+1)]

theorem necessary (h : Bound I H B) (t : Raw H I u v Simple)
    (a : Over I u) (b : Over I v) (l : 2 ≤ u.length) (g : 2 ≤ v.length) :
    Match H I u v := by
  constructor
  · intro c
    exact ⟨fun ⟨w,o,p⟩ => ⟨w,o,(pure h t o c).mp p⟩,
      fun ⟨w,o,p⟩ => ⟨w,o,(pure h t o c).mpr p⟩⟩
  rintro i j ⟨w,o,p⟩ ⟨z,r,q⟩
  obtain ⟨w',a',p',e⟩ := pad a o p ((u++z).length-1)
  obtain ⟨z',b',q',f⟩ := pad a r q ((u++w).length-1)
  have len : w'.length=z'.length := by
    rw [Nat.sub_add_cancel (show 1 ≤ (u++z).length by simp;omega)] at e
    rw [Nat.sub_add_cancel (show 1 ≤ (u++w).length by simp;omega),Nat.mul_comm] at f
    rw [List.length_append] at e f
    omega
  exact sameLength h t a b l g a' b' len p' q'

theorem rawLaw {ok : Extension → Prop} (allow : ∀ E, Simple E → ok E)
    (h : Bound I H B) (a : Over I u) (b : Over I v)
    (l : 2 ≤ u.length) (g : 2 ≤ v.length) :
    Raw H I u v ok ↔ Match H I u v := by
  exact ⟨fun t => necessary h (fun E y s m => t E y s (allow _ m)) a b l g,
    fun r => sound a b l g r ok⟩

theorem fullLaw {ok : Extension → Prop} (allow : ∀ E, Simple E → ok E)
    (h : Bound I H B) (s : Strict H I) (a : Over I u) (b : Over I v)
    (l : 2 ≤ u.length) (g : 2 ≤ v.length) :
    Full H I u v ok ↔ maxima H u = maxima H v ∧ Match H I u v := by
  constructor
  · intro t
    have p := emptyLegal (n:=0) I
    have emp : Simple Prefix.empty := ⟨p.2.2,[],by simp,fun _ f => False.elim f⟩
    have eq := t _ p.1 (emptyApart h) (allow _ emp) [] (by simp [Over])
    rw [bare,List.append_nil,List.append_nil] at eq
    exact ⟨congrArg Prod.fst eq,(rawLaw allow h a b l g).mp (rawOfFull t)⟩
  rintro ⟨e,f⟩ E y z m w o
  have mx := incremental z a s o
  rw [e,← incremental z b s o] at mx
  have eq : Picks (Path E H) (u++w) = Picks (Path E H) (v++w) :=
    funext fun c => propext (sound a b l g f ok E y z m w o c)
  unfold answer
  rw [mx,eq]

#print axioms necessary
#print axioms rawLaw
#print axioms fullLaw
end Residual
end Envelope
