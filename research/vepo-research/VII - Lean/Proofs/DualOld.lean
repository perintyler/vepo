import DualCosts
namespace Envelope
namespace ForkDual
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

theorem shift {f : Nat → Nat}
    (a : ∀ x∈u, ∀ n, H (f x) c n ↔ ∃ j, G x c j ∧ n=j+k) :
    Sum H (u.map f) c n ↔ ∃ m, Sum G u c m ∧ n=m+u.length*k := by
  induction u generalizing n with
  | nil => simp [Sum]
  | cons x u ih =>
    have g := fun n => ih (n:=n) (fun _ h => a _ (List.mem_cons_of_mem _ h))
    rw [List.map_cons,Sum]
    simp only [a _ List.mem_cons_self,g,List.length_cons,Nat.succ_mul]
    constructor
    · rintro ⟨_,_,⟨p,j,_⟩,⟨q,l,_⟩,_⟩
      exact ⟨p+q,⟨_,_,j,l,rfl⟩,by omega⟩
    rintro ⟨_,⟨p,q,j,l,_⟩,_⟩
    exact ⟨p+k,q+u.length*k,⟨_,j,rfl⟩,⟨_,l,rfl⟩,by omega⟩

theorem upperOld (g : Bound (visible ids) H T) (b : c<T) :
    Sum (Path (build ids w T) H) (upper w T) c n ↔
      ∃ m, Sum (avoid ids H) w c m ∧ n=m+w.length*2 :=
  shift (fun _ p _ => oldTop g p b)

theorem midOld (g : Bound (visible ids) H T) (b : c<T) :
    Sum (Path (build ids w T) H) (ids.map (mid T)) c n ↔
      ∃ m, Sum H ids c m ∧ n=m+ids.length :=
  ForkOne.shift (fun _ p _ => oldMid g p b)

#print axioms upperOld
end ForkDual
end Envelope
