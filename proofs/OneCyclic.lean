import OneCheck
namespace Envelope
namespace ForkOne
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

def allowed (ids : Word) (es : Edges) (i h T : Nat) :=
  Bound (visible ids) (expose ids es) T ∧
  ∃ hs : Word, hs.length<h ∧ Covers ids es (i::hs)

def completeAll (ids : Word) (B i h T : Nat) (qs : List (Question ids T)) :=
  ∀ es gs, allowed ids es i h T → allowed ids gs i h T →
    (∀ q∈qs, same q es gs) → (InClass ids B i es ↔ InClass ids B i gs)

theorem includes (a : admissible ids i h T es) : allowed ids es i h T := by
  obtain ⟨_,hs,l,p,_⟩ := a.1
  exact ⟨a.2,hs,l,p⟩

def cyclicQ (s : Domain ids B i h) (_l : B≤T) : Question ids T := by
  let w := tags ids T (h+1)
  refine ⟨build ids w T,tips ids w T,legal,late,fun _ e => .inr (List.mem_append_right _ e),?_⟩
  have := ForkPool.many s.many
  simp [tips]
  omega

def plan (s : Domain ids B i h) (l : B≤T) :=
  if hard ids i h then [directQ s l,poolQ ids T (h+1) (by omega)]
  else [cyclicQ s l]

theorem correct (s : Domain ids B i h) (l : B≤T) (a : allowed ids es i h T) :
    (∀ q∈plan s l, yes es i q) ↔ InClass ids B i es := by
  obtain ⟨g,hs,v,p⟩ := a
  have b := Nat.lt_of_lt_of_le s.pos l
  unfold plan
  split
  · simp
    exact cycles s (List.length_cons ▸ v) p g b
  rename_i d
  simp
  exact more s (fun q => d ((hardLaw s).mpr q)) v p g b

theorem cyclicOptimal (s : Domain ids B i h) (l : B≤T) :
    (∃ qs : List (Question ids T), qs.length≤k ∧ completeAll ids B i h T qs) ↔
      price ids i h≤k := by
  constructor
  · rintro ⟨qs,t,p⟩
    exact (optimalPrice s l).mp ⟨qs,t,fun _ _ a b => p _ _ (includes a) (includes b)⟩
  intro e
  have t : (plan s l).length=price ids i h := by unfold plan price;split <;> rfl
  refine ⟨plan s l,t ▸ e,?_⟩
  intro es gs a b p
  rw [←correct s l a,←correct s l b]
  exact forall_congr' fun q => forall_congr' fun m =>
    and_congr Iff.rfl (exists_congr fun _ => p q m _ _)

#print axioms optimalPrice
#print axioms cyclicOptimal
end ForkOne
end Envelope
