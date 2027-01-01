import GateRoot
namespace Envelope
namespace ForkGate
open RankedFork AuditWalk Leaves ForkClass
variable {ids w u v : Word} {es : Edges} {I : Nat → Prop} {H : Row} {x y z a b c d i j k m n δ T : Nat}

theorem oldTail (h : Bound I H T) (o : Over I w) (f : c<T) (e : w=u++v) :
    Sum (Path (build T δ w) H) (List.range' (base T δ+u.length) v.length) c n ↔
      ∃ m, Sum H v c m ∧ n=m+v.length := by
  induction v generalizing u n with
  | nil => simp [Sum]
  | cons a v ih =>
    have l : u.length<w.length := by simp [e]
    have r : w[u.length]=a := by
      subst w
      rw [List.getElem_append_right (Nat.le_refl _)]
      simp
    have g := fun n => ih (u:=u++[a]) (n:=n) (by simp [e])
    simp only [List.length_append,List.length_cons,List.length_nil,Nat.zero_add,←Nat.add_assoc] at g
    rw [List.length_cons,List.range'_succ,Sum]
    simp only [viaOld h o l f,r,g]
    constructor
    · rintro ⟨_,_,⟨p,j,_⟩,⟨q,b,_⟩,_⟩
      exact ⟨p+q,⟨_,_,j,b,rfl⟩,by omega⟩
    rintro ⟨_,⟨p,q,j,b,_⟩,_⟩
    exact ⟨p+1,q+v.length,⟨_,j,rfl⟩,⟨_,b,rfl⟩,by omega⟩

theorem oldCost (h : Bound I H T) (o : Over I w) (f : c<T) :
    Sum (Path (build T δ w) H) (ports T δ w) c n ↔ ∃ m, Sum H w c m ∧ n=m+w.length :=
  oldTail h o f (u:=[]) (v:=w) rfl

theorem ordinary (h : Bound I H T) (o : Over I w) (l : 2≤j) (b : j+k≤w.length) :
    Sum (Path (build T δ w) H) (List.range' (base T δ+j) k) T n ↔ n=2*k := by
  induction k generalizing n j with
  | zero => simp [Sum]
  | succ k ih =>
    have g := fun m => ih (j:=j+1) (n:=m) (by omega) (by omega)
    rw [List.range'_succ,Sum,Nat.add_assoc]
    simp only [viaRoot h o (show j<w.length by omega),g,
      show arm δ j=1 by unfold arm;grind]
    constructor
    · rintro ⟨_,_,_,_,_⟩;omega
    intro t
    exact ⟨2,2*k,rfl,rfl,by omega⟩

theorem rootCost (h : Bound I H T) (o : Over I w) (t : 2≤w.length) :
    Sum (Path (build T δ w) H) (ports T δ w) T n ↔ n=2*w.length+δ := by
  have a := fun n => viaRoot (n:=n) (δ:=δ) h o (show 0<w.length by omega)
  have b := fun n => viaRoot (n:=n) (δ:=δ) h o (show 1<w.length by omega)
  unfold ports tips
  rw [show w.length=w.length-2+1+1 by omega,List.range'_succ,List.range'_succ,
    Sum,show base T δ+1+1=base T δ+2 by omega]
  simp only [Nat.add_zero] at a
  simp only [Sum,a,b,ordinary h o (Nat.le_refl 2) (show 2+(w.length-2)≤w.length by omega)]
  simp [arm]
  omega

#print axioms oldCost
#print axioms rootCost
end ForkGate
end Envelope
