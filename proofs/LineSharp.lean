import LineZero
namespace Envelope
namespace HistoryLine
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule

open CoverDAG

/-- Only target observations are restricted. -/
def Restricted (k n : Nat) (Q P : Policy) :=
  ∀ (I : Nat → Prop) H G B, Fits k I → Bound I H B → Bound I G B →
    UnitRows I H → UnitRows I G → Agree Q I H G →
    ∀ w, P w → ∀ E, Legal I E → Separate I H E → Separate I G E → Limit E n →
    ∀ f, Named w f → Over (fun i => I i ∨ E.fresh i) (w.map f) →
      Same (Path E H) (Path E G) (w.map f)

theorem universal (l : 1≤n) : Restricted k n Q P ↔ Within k Q P := by
  constructor
  · intro r
    apply bySize.mpr
    intro v t
    apply Nat.lt_of_not_ge
    intro z
    have m := t.1.1
    have q := (exampleOf t).2.2.2.2.2.2.1
    obtain ⟨u,⟨_,w,p,y⟩,f,e⟩ := t.1.2.2
    let o : Origin := ⟨w,u,f⟩
    have h : Valid [w] v o := ⟨by simp [o],y,e⟩
    have g : Legal (members v) (next o v) := by
      apply legal (subset h.2.1) (u:=v) (oldBound v true).visible
      · rw [h.2.2]
        exact List.Subset.refl _
      · exact fun _ b => b
      exact picked (mixedFace h m)
    apply change h m
    apply r _ _ _ _ (HistoryInterface.capLaw.mpr z) (oldBound v true) (oldBound v false)
      (Rewire.units _ _) (Rewire.units _ _) q w p _ g (sep (oldBound v true))
      (sep (oldBound v false)) (fun i _ => by rw [next,unary];exact l)
      (tip (ceiling v) 0) (HistoryShape.distinct _ _ _)
    intro i b
    obtain ⟨j,d,rfl⟩ := List.mem_map.mp b
    exact .inr ⟨j,d,rfl⟩
  intro h I H G B a b c d e q w p E g s r _
  exact h I H G B a b c d e q w p E g s r

theorem zero : Restricted 2 0 (listed [[0,1]]) (listed [[0,1,2]]) := by
  intro I H G B a b c _ _ q w p E _ s r d f t o
  have h := HistoryShape.reach b c (w:=[0,1]) (mixedLaw.mp (by decide))
    (q _ (by simp [listed]))
  have e : w=[0,1,2] := by simpa [listed] using p
  have l : 2<width (w.map f) := by
    rw [width,ordered t,List.length_map,e]
    decide
  exact tooWide s r d a l (mixedLaw.mp (by exact Nat.le_of_lt l)) o h

theorem sharp : Restricted 2 n (listed [[0,1]]) (listed [[0,1,2]]) ↔ n=0 := by
  by_cases h : n=0
  · subst n;exact iff_of_true zero rfl
  rw [universal (by omega : 1≤n),← acceptLaw]
  exact iff_of_false (by decide +kernel) h

#print axioms universal
#print axioms zero
#print axioms sharp
end HistoryLine
end Envelope
