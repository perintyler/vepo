import ReturnProxy
namespace Envelope
namespace ForkReturn
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}
open ForkExit ForkSlots ForkWeight ForkSkew

def tests (q : Question ids T) (B i h : Nat) :=
  ∀ es, allowed ids i h T es → ¬InClass ids B i es →
    ¬records (ForkExit.base q B i) (Path q.ext (expose ids es)) q.word

theorem restrict (p : tests q B i h) : ForkExit.separates q B i h :=
  fun es g => p es (includes g).1

variable (r : Route ids hs B i h T x y)
include r
open ForkToll

theorem shift (s : Space ids B i h z j) (p : tests q B i h) :
    ¬Exact (ForkExit.base q B i) (alt q hs B i i y) q.word ∨
    ¬Exact (ForkExit.base q B i) (alt q hs B i i y) (ForkExit.kept q B i) := by
  apply Classical.byContradiction
  intro a
  apply p _ (admits r) (bad r s.toDomain)
  exact ⟨(ForkToll.stable s r.lowT (restrict p) (admits r).2 (gain r s.toDomain)).symm,
    Classical.byContradiction fun d => a (.inl d),
    Classical.byContradiction fun d => a (.inr d)⟩


theorem jump : changesOnlyAt (ForkExit.base q B i) (alt q hs B i i y) i y (hs.length+1) := by
  have no : ¬q.ext.fresh y :=
    fun f => Nat.not_le_of_gt (Nat.lt_of_lt_of_le (r.low _ r.right) r.lowT) (q.later _ f)
  intro a n t
  suffices aux : ∀ a c n, alt q hs B i i y a c n → y=c →
      ForkExit.base q B i a y n ∨ ∃ m, ForkExit.base q B i a i m ∧ m+(hs.length+1)≤n from
    aux _ _ _ t rfl
  clear t a n
  intro a c n t e
  induction t with
  | @old a b k t =>
    obtain ⟨v,p⟩ := t
    subst b
    rcases arrival r v p with ⟨rfl,rfl⟩|u
    · exact .inl (.old ⟨v,.start⟩)
    exact .inr ⟨1,.old ⟨v,.step .start (RankedFork.edge.mpr ⟨r.lt,v,rfl⟩)⟩,by omega⟩
  | self f => exact (no (e.symm ▸ f)).elim
  | step f u _ ih =>
    rcases ih e with a|⟨m,v,h⟩
    · exact .inl (.step f u a)
    exact .inr ⟨m+1,.step f u v,by omega⟩

theorem needed (s : Space ids B i h z j)
    (e : ¬Exact (ForkExit.base q B i) (alt q hs B i i y) w) :
    (misses (ForkExit.base q B i) i y w).length+ (hs.length+1)+bonus i y≤w.length := by
  obtain ⟨n,b,u⟩ := endpoint r s.toDomain e
  obtain ⟨m,v,_,d⟩ := ForkSlots.account s r.lowT r.right (jump r) b.1
  have a := d.resolve_left u
  have t := b.2 _ _ (sumCol (gain r s.toDomain _) v)
  unfold Before at t
  unfold bonus
  split <;> omega

#print axioms shift
#print axioms jump
#print axioms needed
end ForkReturn
end Envelope
