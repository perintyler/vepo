import UnaryProfile
namespace Envelope
namespace HistoryUnarySolve
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases
variable {F f : Nat → Nat} {A C D : Word}

def same (v w : Word) := HistorySolver.supplies v w && HistorySolver.supplies w v

theorem sameLaw (m : Mixed v) (a : Mixed w) : same v w=true ↔ Profile v w := by
  rw [same,Bool.and_eq_true,suppliesLaw a,suppliesLaw m,HistoryIso.bothWays m a]

def thin : List Word → List Word
  | [] => []
  | w::S =>
    let rest := thin S
    if rest.any (fun v => same v w) then rest else w::rest

theorem part (S : List Word) : thin S ⊆ S := by
  induction S with
  | nil => exact List.Subset.refl _
  | cons w S ih =>
    rw [thin]
    dsimp only
    split
    · exact fun _ p => List.mem_cons_of_mem _ (ih p)
    intro x p
    exact List.mem_cons.mpr ((List.mem_cons.mp p).imp_right fun q => ih q)

theorem cover (p : w∈S) (m : Part S Mixed) : ∃ v∈thin S, Profile v w := by
  induction S with
  | nil => simp at p
  | cons x S ih =>
    have a := m w p
    have b : Part S Mixed := fun _ t => m _ (List.mem_cons_of_mem _ t)
    rw [thin]
    dsimp only
    rcases List.mem_cons.mp p with rfl|p
    · split
      · next h =>
        obtain ⟨v,q,e⟩ := List.any_eq_true.mp h
        exact ⟨v,q,(sameLaw (b _ (part S q)) a).mp e⟩
      exact ⟨_,List.mem_cons_self, id,fun _ _ _ _ e => e,by rw [List.map_id];intro;rfl⟩
    obtain ⟨v,q,e⟩ := ih p b
    exact ⟨v,by split <;> simp [q],e⟩

def compact (d k : Nat) (T S : List Word) :=
  (thin (HistorySolver.project k S)).all fun w => T.any fun u => candidate d u w

theorem compactLaw : compact d k T S=true ↔ Transfer d k 1 1 (listed T) (listed S) := by
  rw [← HistoryUnarySolve.law,compact,check,List.all_eq_true,List.all_eq_true]
  have m : Part (HistorySolver.project k S) Mixed := fun _ t => (HistorySolver.member t).1
  constructor
  · intro h w p
    obtain ⟨v,q,r⟩ := cover p m
    have a := m _ (part _ q)
    obtain ⟨u,t,b⟩ := List.any_eq_true.mp (h _ q)
    exact List.any_eq_true.mpr ⟨u,t,(candidateLaw (m _ p)).mpr
      (HistoryUnarySolve.transport a (m _ p) r ((candidateLaw a).mp b))⟩
  exact fun h _ q => h _ (part _ q)

#print axioms sameLaw
#print axioms part
#print axioms cover
#print axioms compactLaw
end HistoryUnarySolve
end Envelope
