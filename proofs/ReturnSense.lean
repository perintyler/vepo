import ReturnBound
namespace Envelope
namespace ForkReturn
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}
open ForkExit ForkSlots ForkWeight ForkSkew

def decideOn (F : Edges → Prop) (r : ForkDual.Sense ids T) (B i : Nat) :=
  ∀ es, F es → (r.bit es=true ↔ InClass ids B i es)

theorem long (s : Domain ids B i k) (l : B≤T) (p : ids.length<k)
    (g : Bound (visible ids) (expose ids es) T) (t : detects ids es i k) :
    ForkSkew.verdict ids (layers ids T k) T i (rounds ids k) (expose ids es) ↔
      InClass ids B i es := by
  obtain ⟨a,b,c⟩ := config s l p
  rw [chainCondition s (Nat.lt_of_lt_of_le s.pos l) g a (by omega),b]
  exact t

theorem compact (s : Domain ids B i k) (l : B≤T) (p : k≤ids.length)
    (g : Bound (visible ids) (expose ids es) T) (t : detects ids es i k) :
    ForkRepeat.verdict ids (ForkRepeat.marks ids T i k) T i (ForkRepeat.more ids i k)
      (expose ids es) ↔ InClass ids B i es := by
  obtain ⟨a,b,c⟩ := ForkRepeat.params s l
  have := ForkPool.many s.many
  rw [ForkRepeat.horizon g unit s (Nat.lt_of_lt_of_le s.pos l) a (Nat.le_of_eq b)]
  constructor
  · intro e
    obtain ⟨f,u⟩ := (ForkClass.criterion unit s.many s.invisible s.pos (by omega)).mp e
    apply ((exactCondition s).mpr t).mp
    refine ⟨f,?_⟩
    intro x y v r d n h
    have j := u _ _ v r d n h
    unfold Before at j
    omega
  exact fun v w o r _ => (member s).mp v w o r

theorem template (s : Domain ids B i k) (l : B≤T) (F : Edges → Prop)
    (p : ∀ es, F es → Bound (visible ids) (expose ids es) T ∧ detects ids es i k) :
    ∃ r : ForkDual.Sense ids T, decideOn F r B i ∧
      r.ask.word.eraseDups.length=2*ids.length ∧ r.ask.word.length=minimumLength ids i k := by
  classical
  by_cases d : ids.length<k
  · refine ⟨ForkSkew.sense s l d,?_,lengths s.clean d⟩
    intro es e
    simpa [ForkSkew.sense] using long s l d (p _ e).1 (p _ e).2
  have b := Nat.le_of_not_gt d
  obtain ⟨_,a,m⟩ := ForkRepeat.attains s l
  refine ⟨ForkRepeat.sense s l,?_,a,m.trans (matchesLength (.inl b))⟩
  intro es e
  simpa [ForkRepeat.sense] using compact s l b (p _ e).1 (p _ e).2

#print axioms template
end ForkReturn
end Envelope
