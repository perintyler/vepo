import GateBuild
namespace Envelope
namespace ForkGate
open RankedFork AuditWalk Leaves ForkClass
variable {ids w u v : Word} {es : Edges} {I : Nat → Prop} {H : Row} {x y z a b c d i j k m n δ T : Nat}

theorem chain (h : Bound I H T) (l : T≤x) (b : x<base T δ) :
    Path (build T δ w) H x c n ↔ T≤c ∧ c+n=x := by
  induction x using Nat.strongRecOn generalizing n with
  | ind x ih =>
    have f : (build T δ w).fresh x := ⟨l,by omega⟩
    rw [branch (sep h late) f]
    by_cases u : x=T
    · subst x
      simp [build]
      omega
    have e : (build T δ w).parents x=[x-1] := by simp [build,u,b]
    rw [e]
    simp only [List.mem_singleton,exists_eq_left]
    have p := fun k => ih (x-1) (by omega) (n:=k) (by omega) (by omega)
    simp only [p]
    constructor
    · rintro (⟨_,_⟩|⟨_,⟨_,_⟩,_⟩) <;> omega
    intro g
    by_cases a : n=0
    · exact .inl (by omega)
    exact .inr ⟨n-1,by omega⟩

theorem fromTip (h : Bound I H T) (o : Over I w) (l : j<w.length) :
    Path (build T δ w) H (base T δ+j) c n ↔
      (c=base T δ+j ∧ n=0) ∨ (∃ m, H w[j] c m ∧ n=m+1) ∨
        (T≤c ∧ c≤T+arm δ j ∧ c+n=T+arm δ j+1) := by
  rw [branch (sep h late) (fresh l),parents l]
  simp only [List.mem_cons,List.not_mem_nil,or_false,or_and_right,exists_or,exists_eq_left,
    fromOld (sep h late) (o _ (List.getElem_mem l)),
    chain h (Nat.le_add_right T _) (before j)]
  apply or_congr_right
  apply or_congr_right
  constructor
  · rintro ⟨m,⟨_,_⟩,_⟩
    omega
  intro a
  exact ⟨n-1,by omega⟩

#print axioms fromTip
end ForkGate
end Envelope
