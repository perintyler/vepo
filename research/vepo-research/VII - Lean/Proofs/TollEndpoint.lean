import TollReplace
namespace Envelope
namespace ForkToll
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkExit
variable {A : Row} {q : Question ids T}

theorem endpoint (s : Domain ids B i h) (g : Setup ids x y i B) (l : B+k≤T)
    (e : ¬Exact (ForkExit.base q B i) (wide q x y B i k) w) :
    ∃ n, Best (wide q x y B i k) w y n ∧ ¬Sum (ForkExit.base q B i) w y n := by
  have f : ¬Exact (wide q x y B i k) (ForkExit.base q B i) w :=
    fun v => e fun a m => (v a m).symm
  have a := greater (q:=q) (x:=x) (y:=y) (k:=k) s
  obtain ⟨c,n,b⟩ := forced a f
  have t : ¬Sum (ForkExit.base q B i) w c n := fun p => f (preserve a b p)
  by_cases d : c=y
  · subst c
    exact ⟨n,b,t⟩
  obtain ⟨m,p,r⟩ := replaceSum g l d b.1
  have v := b.2 _ _ (sumCol (a _) p)
  unfold Before at v
  have u := g.lt
  unfold proxy at *
  split at p <;> rename_i z
  · rw [ite_eq_left z] at v
    omega
  rw [ite_eq_right z] at v
  exact (t ((show m=n by omega) ▸ p)).elim

theorem lastJump (g : Setup ids x y i B) (l : B+k≤T)
    (eq : c=y) (r : wide q x y B i k a c n) :
    ForkExit.base q B i a y n ∨ ∃ m, ForkExit.base q B i a i m ∧ m+k≤n := by
  have no : ¬q.ext.fresh y :=
    fun f => Nat.not_le_of_gt (Nat.lt_of_lt_of_le (g.low _ g.right) (by omega)) (q.later _ f)
  induction r with
  | @old x' c' k' r =>
    obtain ⟨v,p⟩ := r
    subst c'
    by_cases d : x' = y
    · subst_vars
      have z := acyclic g _ _ p
      subst_vars
      exact .inl (.old ⟨v,.start⟩)
    have u := walkLower g v d p
    exact .inr ⟨1,.old ⟨v,.step .start (RankedFork.edge.mpr ⟨g.lt,v,rfl⟩)⟩,by simpa [Nat.add_comm] using u⟩
  | self f => exact (no (eq ▸ f)).elim
  | step f u _ ih =>
    rcases ih eq with a|⟨m,v,r⟩
    · exact .inl (.step f u a)
    exact .inr ⟨m+1,.step f u v,by omega⟩

#print axioms endpoint
#print axioms lastJump
end ForkToll
end Envelope
