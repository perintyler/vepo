import GatePath
namespace Envelope
namespace ForkGate
open RankedFork AuditWalk Leaves ForkClass
variable {ids w u v : Word} {es : Edges} {I : Nat → Prop} {H : Row} {x y z a b c d i j k m n δ T : Nat}

theorem viaOld (h : Bound I H T) (o : Over I w) (l : j<w.length) (f : c<T) :
    Path (build T δ w) H (base T δ+j) c n ↔ ∃ m, H w[j] c m ∧ n=m+1 := by
  rw [fromTip h o l]
  have a : T<base T δ := by unfold base;omega
  simp only [show c≠base T δ+j by omega,show ¬T≤c by omega,false_and,false_or,or_false]

theorem viaRoot (h : Bound I H T) (o : Over I w) (l : j<w.length) :
    Path (build T δ w) H (base T δ+j) T n ↔ n=arm δ j+1 := by
  rw [fromTip h o l]
  have a : T<base T δ := by unfold base;omega
  have z : ¬∃ m, H w[j] T m ∧ n=m+1 := by
    rintro ⟨m,p,_⟩
    exact Nat.lt_irrefl _ (h.row _ _ _ p).2
  rw [or_iff_right z]
  omega

theorem onlyRoot (h : Bound I H T) (o : Over I w) (l : 2≤w.length) (f : T≤c)
    (p : Sum (Path (build T δ w) H) (ports T δ w) c n) : c=T := by
  have path : ∀ j, j<w.length → c=base T δ+j ∨ c≤T+arm δ j := by
    intro j t
    obtain ⟨_,q,_⟩ := entry p (show base T δ+j∈ports T δ w from index.mpr ⟨_,t,rfl⟩)
    rcases (fromTip h o t).mp q with r|⟨m,r,_⟩|r
    · exact .inl r.1
    · have := (h.row _ _ _ r).2
      omega
    exact .inr r.2.1
  have a := path 0 (by omega)
  have b := path 1 (by omega)
  have := before (T:=T) (δ:=δ) 1
  simp only [arm,ite_true] at a
  omega

#print axioms viaRoot
#print axioms onlyRoot
end ForkGate
end Envelope
