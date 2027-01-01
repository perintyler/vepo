import TollEndpoint
namespace Envelope
namespace ForkToll
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkExit
variable {A : Row} {q : Question ids T}

open Classical in
noncomputable def misses (H : Row) (i y : Nat) (w : Word) :=
  w.filter fun a => decide (¬ForkExit.hit H i a y)

theorem vote (s : Space ids B i h z j) (g : Setup ids x y i B) (l : B+k≤T)
    (r : wide q x y B i k a y n) :
    ∃ m, ForkExit.base q B i a i m ∧ m+(misses (ForkExit.base q B i) i y [a]).length≤n+1 ∧
      (ForkExit.base q B i a y n ∨ m+k≤n) := by
  have t : (misses (ForkExit.base q B i) i y [a]).length≤1 := List.length_filter_le ..
  rcases lastJump g l rfl r with b|⟨m,v,d⟩
  · have h := toTarget s (show B≤T by omega) g.right b
    by_cases u : ForkExit.hit (ForkExit.base q B i) i a y
    · exact ⟨n+1,h,by simp [misses,u],.inl b⟩
    have e : ∃ m, ForkExit.base q B i a i m ∧ m≤n := by
      apply Classical.byContradiction
      intro f
      exact u ⟨n,b,h,fun m p => Nat.lt_of_not_ge fun v => f ⟨m,p,v⟩⟩
    obtain ⟨m,p,d⟩ := e
    exact ⟨m,p,by omega,.inl b⟩
  exact ⟨m,v,by omega,.inr d⟩

theorem account (s : Space ids B i h z j) (g : Setup ids x y i B) (l : B+k≤T)
    (r : Sum (wide q x y B i k) w y n) :
    ∃ m, Sum (ForkExit.base q B i) w i m ∧
      m+(misses (ForkExit.base q B i) i y w).length≤n+w.length ∧
      (Sum (ForkExit.base q B i) w y n ∨ m+(misses (ForkExit.base q B i) i y w).length+k≤n+w.length) := by
  induction w generalizing n with
  | nil => exact ⟨n,r,by simp [misses],.inl r⟩
  | cons a w ih =>
    obtain ⟨f,t,b,u,rfl⟩ := r
    obtain ⟨m,v,d,h⟩ := vote s g l b
    obtain ⟨c,p,e,z⟩ := ih u
    have len : (misses (ForkExit.base q B i) i y (a::w)).length =
        (misses (ForkExit.base q B i) i y [a]).length+(misses (ForkExit.base q B i) i y w).length := by
      rw [show a::w=[a]++w from rfl,misses,List.filter_append,List.length_append]
      rfl
    have := List.length_cons (a:=a) (as:=w)
    refine ⟨m+c,⟨m,c,v,p,rfl⟩,by omega,?_⟩
    rcases h with h|h
    · rcases z with z|z
      · exact .inl ⟨f,t,h,z,rfl⟩
      exact .inr (by omega)
    have t : (misses (ForkExit.base q B i) i y [a]).length≤1 := List.length_filter_le ..
    exact .inr (by omega)

#print axioms vote
#print axioms account
end ForkToll
end Envelope
