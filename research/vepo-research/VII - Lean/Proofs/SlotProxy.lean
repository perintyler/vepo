import SlotAlt
namespace Envelope
namespace ForkSlots
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}

variable (r : Route ids hs B i h T x y)
include r

theorem via (d : c≠y) (p : alt q hs B i x y a c n) :
    ∃ m, ForkExit.base q B i a (proxy hs x c) m ∧ m+deduct hs c≤n := by
  induction p with
  | old v =>
    obtain ⟨m,g,t⟩ := old r d v
    exact ⟨m,.old g,t⟩
  | @self a f =>
    have v : a∉hs := fun e => Nat.not_le_of_gt (atRank.mp (r.available e)).1 (q.later _ f)
    simp only [proxy,deduct,ite_eq_right v]
    exact ⟨0,.self f,by omega⟩
  | step f u _ ih =>
    obtain ⟨m,g,t⟩ := ih d
    exact ⟨m+1,.step f u g,by omega⟩

theorem cheaper (d : c≠y) (p : Sum (alt q hs B i x y) w c n) :
    ∃ m, Sum (ForkExit.base q B i) w (proxy hs x c) m ∧ m+w.length*deduct hs c≤n := by
  induction w generalizing n with
  | nil => exact ⟨n,p,by simp⟩
  | cons a w ih =>
    obtain ⟨b,t,v,g,rfl⟩ := p
    obtain ⟨f,u,l⟩ := via r d v
    obtain ⟨z,e,m⟩ := ih g
    exact ⟨f+z,⟨f,z,u,e,rfl⟩,by rw [List.length_cons,Nat.succ_mul];omega⟩

theorem endpoint (s : Domain ids B i h)
    (e : ¬Exact (ForkExit.base q B i) (alt q hs B i x y) w) :
    ∃ n, Best (alt q hs B i x y) w y n ∧ ¬Sum (ForkExit.base q B i) w y n := by
  have f : ¬Exact (alt q hs B i x y) (ForkExit.base q B i) w :=
    fun v => e fun a m => (v a m).symm
  have a := greater (q:=q) r s
  obtain ⟨c,n,b⟩ := forced a f
  have t : ¬Sum (ForkExit.base q B i) w c n := fun p => f (preserve a b p)
  by_cases d : c=y
  · subst c
    exact ⟨n,b,t⟩
  obtain ⟨m,p,u⟩ := cheaper r d b.1
  have v := b.2 _ _ (sumCol (a _) p)
  unfold Before at v
  by_cases h : c∈hs
  · simp [deduct,h] at u
    have o : w=[] := List.length_eq_zero_iff.mp (by omega)
    subst w
    exact (t b.1).elim
  simp [deduct,h] at u
  simp only [proxy,ite_eq_right h] at p
  exact (t ((show m=n by omega) ▸ p)).elim

#print axioms cheaper
#print axioms endpoint
end ForkSlots
end Envelope
