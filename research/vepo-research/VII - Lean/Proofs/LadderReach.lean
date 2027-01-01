import LadderOrder
namespace Envelope
namespace ForkLadder
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open Label
variable {r : Label}

abbrev J (ids w : Word) (T : Nat) (H : Row) := Path (make ids w T) H

theorem step (f : r∈labels ids w) (m : y∈parents ids w T r) (p : J ids w T H y c n) :
    J ids w T H (code T r) c (n+1) :=
  .step (existsLabel.mpr f) (by rwa [rowLaw]) p

theorem age (g : Bound (visible ids) H T) {t : Label}
    (p : J ids w T H (code T r) (code T t) n) :
    r=t ∨ level w t < level w r := by
  suffices aux : ∀ a c k, J ids w T H a c k → ∀ b d : Label, a=code T b → c=code T d →
      b=d ∨ level w d < level w b from aux _ _ _ p _ _ rfl rfl
  intro a c k h
  induction h with
  | old h =>
    rintro b d _ rfl
    exact (Nat.not_le_of_gt (g.row _ _ _ h).2 (tall _ _)).elim
  | self =>
    intro b d a c
    exact .inl (inj.mp (a.symm.trans c))
  | step f m p ih =>
    rintro b d rfl rfl
    rw [rowLaw] at m
    rcases parentLaw (existsLabel.mp f) m with u|⟨t,_,rfl,r⟩
    · have h := (fromOld (sep g late) u).mp p
      exact (Nat.not_le_of_gt (g.row _ _ _ h).2 (tall _ _)).elim
    right
    rcases ih _ _ rfl rfl with rfl|v
    · exact r
    omega

theorem climb (p : x∈ids) (l : n≤w.length) :
    J ids w T H (code T (rail n)) (code T (mid x)) (n+1) := by
  induction n with
  | zero =>
    exact step (by simp [labels]) (List.mem_map.mpr ⟨x,p,rfl⟩)
      (.self (existsLabel.mpr (by simp [labels,p])))
  | succ n ih =>
    exact step (by simp [labels];omega) (List.mem_singleton.mpr rfl) (ih (by omega))

theorem reaches (p : x∈ids) (u : y∈w) :
    J ids w T H (code T (tip y)) (code T (mid x)) (w.length+3) :=
  step (by simp [labels,u]) List.mem_cons_self
    (step (by simp [labels,u]) (by simp [parents]) (climb p (Nat.le_refl _)))

#print axioms age
#print axioms reaches
end ForkLadder
end Envelope
