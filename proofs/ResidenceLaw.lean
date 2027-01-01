import ResidenceThin
import ResidenceFirst
namespace Envelope
namespace HistoryResidence
open HistoryFrontierTags Cache Cache.Residence
variable {X K E : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {I : Nat → Prop} {B : Nat} {Y Z : Type} (P : Panel I B X Y Z)
  {L : List (Joint.History I B)} {n : Nat}

def Window (n : Nat) (E : Type) (s : Cap (HistoryFrontierTags.Entry L)) (d : Cap (Joint.Code X Y Z)) :=
  ∀ t : List (Event (HistoryFrontierTags.Entry L) E), t.length≤n → Plan s [] t →
    Plan d [] (t.map (Cache.encode (encodeEntry P))) ∧
    ∀ q, (t.map (Cache.encode (encodeEntry P))).map (value (answerCode P) q) =
      t.map (value (askEntry P) q)

variable {s : Cap (HistoryFrontierTags.Entry L)} {d : Cap (Joint.Code X Y Z)}

theorem factor (b : 1≤n) :
    Window P n E s d ↔ Recognizes P L ∧ Short n s d (encodeEntry P) := by
  constructor
  · intro h
    refine ⟨?_,necessary (E:=E) (fun t l v => (h t l v).1)⟩
    intro a v
    let x : HistoryFrontierTags.Entry L := ⟨a,v⟩
    let t : List (Event (HistoryFrontierTags.Entry L) E) := [(.ok x,false)]
    have r : Plan s [] t := by
      apply Plan.step (post:=[])
      · exact True.intro
      · simp [Cache.Allowed]
      · simp [Cache.Fits]
      exact .stop
    have e := (h t b r).2 none
    simp only [t,List.map_cons,List.map_nil,Cache.encode,value,answerCode,askEntry,
      List.cons.injEq,Except.ok.injEq,Sum.inl.injEq,and_true] at e
    exact Iff.of_eq e
  rintro ⟨h,k⟩ t l r
  refine ⟨horizon.mpr k _ l r,?_⟩
  intro q
  apply Cache.replay
  intro x i
  cases i with
  | none => exact congrArg Sum.inl (propext (h x.val x.property))
  | some y => exact congrArg Sum.inr (Joint.correct (contract P) x.val y)

theorem bounded (b : 1≤n) (m : ∀ a∈L, Bad P a → Earlier P.base a) :
    Window P n E s d ↔ Covers P L ∧ Short n s d (encodeEntry P) := by
  rw [HistoryResidence.factor P b,HistoryFrontierTags.law P m]

theorem law (m : ∀ a∈L, Bad P a → Earlier P.base a) :
    Replay P E s d ↔ Covers P L ∧ Budget s d (encodeEntry P) := by
  constructor
  · intro h
    have w : Window P 1 E s d := fun t _ => h t
    exact ⟨((bounded P (by decide) m).mp w).1,
      (Cache.Residence.law (E:=E)).mp (fun t v => (h t v).1)⟩
  rintro ⟨c,k⟩ t v
  exact (bounded P (n:=t.length+1) (by omega) m).mpr
    ⟨c,fun l a _ => k l a⟩ t (by omega) v

#print axioms factor
#print axioms bounded
#print axioms law
end HistoryResidence
end Envelope
