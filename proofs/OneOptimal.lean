import OnePrice
namespace Envelope
namespace ForkOne
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

theorem emptyCase (s : Domain ids B i h) (l : B≤T) :
    admissible ids i h T [] ∧ ¬InClass ids B i [] := by
  have q : ∀ x y n, Walk [] x y n → x=y ∧ n=0 := by
    intro x y n p
    cases p with
    | start => exact ⟨rfl,rfl⟩
    | step _ e => contradiction
  have b : Below (visible ids) T := fun _ v => Nat.lt_of_lt_of_le (s.low _ v) l
  refine ⟨⟨⟨fun _ _ w => (q _ _ _ w).2,[],s.slots,by simp [Covers],by simp⟩,
    ⟨b,fun x y n f => ⟨f.1,(q _ _ _ f.2).1 ▸ b x f.1⟩⟩⟩,?_⟩
  intro v
  obtain ⟨x,_,a,_,_⟩ := s.many
  have g := ((common unit s.many s.invisible s.pos).mp ((member s).mp v)).1.1 x a
  exact Nat.one_ne_zero (q _ _ _ g.2).2

theorem used (s : Domain ids B i h) (l : B≤T) {qs : List (Question ids T)}
    (a : complete ids B i h T qs) : 1≤qs.length := by
  cases qs with
  | nil =>
    obtain ⟨m,u⟩ := baseline s l
    obtain ⟨n,v⟩ := emptyCase s l
    exact (v ((a _ _ m n (by simp)).mp u)).elim
  | cons => simp

def query (s : Domain ids B i h) (_l : B≤T) : Question ids T := by
  let w := tags ids T h
  refine ⟨build ids w T,tips ids w T,legal,late,fun _ e => .inr (List.mem_append_right _ e),?_⟩
  have := ForkPool.many s.many
  simp [tips]
  omega

theorem solves (s : Domain ids B i h) (l : B≤T) (z : ¬Hard ids B i h) :
    complete ids B i h T [query s l] := by
  intro es gs a b p
  have y := Nat.lt_of_lt_of_le s.pos l
  refine (single s z (fitsOfSmall a.1) a.2 y).symm.trans (Iff.trans ?_ (single s z (fitsOfSmall b.1) b.2 y))
  exact and_congr Iff.rfl (exists_congr fun _ => p _ List.mem_cons_self _ _)

theorem optimalPrice (s : Domain ids B i h) (l : B≤T) :
    (∃ qs : List (Question ids T), qs.length≤k ∧ complete ids B i h T qs) ↔ price ids i h≤k := by
  unfold price
  split
  · rename_i a
    obtain ⟨_,_,p⟩ := (hardLaw s).mp a
    exact ForkPool.optimal p l
  rename_i a
  constructor
  · rintro ⟨_,t,p⟩
    exact Nat.le_trans (used s l p) t
  intro t
  exact ⟨[query s l],t,solves s l (fun z => a ((hardLaw s).mpr z))⟩

#print axioms used
#print axioms solves
#print axioms optimalPrice
end ForkOne
end Envelope
