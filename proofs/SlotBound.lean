import SlotAccount
namespace Envelope
namespace ForkSlots
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}

variable (r : Route ids hs B i h T x y)
include r

open ForkExit ForkToll

theorem jump : changesOnlyAt (ForkExit.base q B i) (alt q hs B i x y) i y hs.length := by
  have no : ¬q.ext.fresh y :=
    fun f => Nat.not_le_of_gt (Nat.lt_of_lt_of_le (r.low _ r.right) r.lowT) (q.later _ f)
  intro a n t
  suffices aux : ∀ a c n, alt q hs B i x y a c n → y=c →
      ForkExit.base q B i a y n ∨ ∃ m, ForkExit.base q B i a i m ∧ m+hs.length≤n from
    aux _ _ _ t rfl
  clear t a n
  intro a c n t e
  induction t with
  | @old a b k t =>
    obtain ⟨v,p⟩ := t
    subst b
    by_cases d : a=y
    · subst a
      have f := dagRoad r _ _ p
      subst k
      exact .inl (.old ⟨v,.start⟩)
    have u := (origin r v (fun g => r.inv (g ▸ r.right)) p d).2.2 rfl
    exact .inr ⟨1,.old ⟨v,.step .start (RankedFork.edge.mpr ⟨r.lt,v,rfl⟩)⟩,by omega⟩
  | self f => exact (no (e.symm ▸ f)).elim
  | step f u _ ih =>
    rcases ih e with a|⟨m,v,h⟩
    · exact .inl (.step f u a)
    exact .inr ⟨m+1,.step f u v,by omega⟩

theorem needed (s : Space ids B i h z j)
    (e : ¬Exact (ForkExit.base q B i) (alt q hs B i x y) w) :
    (misses (ForkExit.base q B i) i y w).length+hs.length+bonus i y≤w.length := by
  obtain ⟨n,b,u⟩ := endpoint r s.toDomain e
  obtain ⟨m,v,_,d⟩ := account s r.lowT r.right (jump r) b.1
  have a := d.resolve_left u
  have t := b.2 _ _ (sumCol (greater r s.toDomain _) v)
  unfold Before at t
  unfold bonus
  split <;> omega

theorem lengthBound (s : Space ids B i h z j) (p : ForkExit.separates q B i h) :
    ids.length+max ids.length (hs.length+bonus i y)≤q.word.length := by
  obtain ⟨a,b⟩ := counts s r.lowT p
  have c := (positions s r.lowT p).2
  rcases shift r s p with e|e
  · have := needed r s e
    have := enoughRaw s r.lowT p r.right
    omega
  have := needed r s e
  have := enoughKept s r.lowT p y
  omega

#print axioms jump
#print axioms lengthBound
end ForkSlots
end Envelope
