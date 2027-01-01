import OneTips
namespace Envelope
namespace ForkOne
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

theorem shift {f : Nat → Nat}
    (a : ∀ x∈u, ∀ n, H (f x) c n ↔ ∃ j, G x c j ∧ n=j+1) :
    Sum H (u.map f) c n ↔ ∃ m, Sum G u c m ∧ n=m+u.length := by
  induction u generalizing n with
  | nil => simp [Sum]
  | cons x u ih =>
    have g := fun n => ih (n:=n) (fun _ h => a _ (List.mem_cons_of_mem _ h))
    rw [List.map_cons,Sum]
    simp only [a _ List.mem_cons_self,g,List.length_cons]
    constructor
    · rintro ⟨_,_,⟨p,j,_⟩,⟨q,k,_⟩,_⟩
      exact ⟨p+q,⟨_,_,j,k,rfl⟩,by omega⟩
    rintro ⟨_,⟨p,q,j,k,_⟩,_⟩
    exact ⟨p+1,q+u.length,⟨_,j,rfl⟩,⟨_,k,rfl⟩,by omega⟩

theorem old (g : Bound (visible ids) H T) (b : c<T) :
    Sum (Path (build ids w T) H) (tips ids w T) c n ↔
      ∃ m, cost ids w H c m ∧ n=m+(ids.length+w.length) := by
  have a : ∀ x∈ids, ∀ n, Path (build ids w T) H (src T x) c n ↔
      ∃ m, fallback ids H x c m ∧ n=m+1 := by
    intro x p n
    rw [viaSrc g p]
    unfold src
    rw [or_iff_right (by omega),or_iff_right (by omega),or_iff_right (by omega)]
  have d : ∀ x∈w, ∀ n, Path (build ids w T) H (skipID T x) c n ↔
      ∃ m, avoid ids H x c m ∧ n=m+1 := by
    intro x p n
    rw [viaSkip g p]
    unfold skipID
    rw [or_iff_right (by omega),or_iff_right (by omega),or_iff_right (by omega)]
  rw [tips,Residual.sumAppend]
  simp only [shift a,shift d]
  constructor
  · rintro ⟨_,_,⟨p,j,_⟩,⟨q,k,_⟩,_⟩
    exact ⟨p+q,⟨_,_,j,k,rfl⟩,by omega⟩
  rintro ⟨_,⟨p,q,j,k,_⟩,_⟩
  exact ⟨p+ids.length,q+w.length,⟨_,j,rfl⟩,⟨_,k,rfl⟩,by omega⟩

#print axioms old
end ForkOne
end Envelope
