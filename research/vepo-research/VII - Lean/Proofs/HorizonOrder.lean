import HorizonOne
namespace Envelope
namespace HistoryHorizon
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry
variable {on detour : Bool}

def Short (d : Nat) (Q : Policy) : Policy := fun w => Q w ∧ width w≤d

theorem subset (a : 1≤m) (s : Tests k 1 n (Short d Q) P) :
    Transfer d k m n Q P := by
  intro I H G B x h g r t q
  apply s _ _ _ _ x h g r t
  rintro w ⟨p,l⟩
  exact (pairOne h g l).mp (lower a (q _ p))

theorem reduce (a : 1≤m) (b : n≤1) :
    Tests k m n Q P ↔ Tests k 1 n Q P := by
  rw [HistoryDirect.law,HistoryDirect.law]
  simp [Criterion,show m≠0 by omega,show ¬2≤n by omega]

theorem positive (a : 1≤m) (b : n≤1) (l : ∀ w, Q w → Mixed w → width w≤d) :
    Transfer d k m n Q P ↔ Tests k m n Q P := by
  refine ⟨ordinary,fun t => subset a ?_⟩
  intro I H G B x h g r s q
  apply (reduce a b).mp t _ _ _ _ x h g r s
  intro w p
  by_cases z : Mixed w
  · exact q _ ⟨p,l _ p z⟩
  exact (HistoryBoth.alone h g z).mpr (units r s)

def budget : List Word → Nat
  | [] => 0
  | v::T => max (width v) (budget T)

theorem covers (p : listed T w) : width w≤budget T := by
  change w∈T at p
  induction T with
  | nil => simp at p
  | cons u T ih =>
    rw [budget]
    rcases List.mem_cons.mp p with rfl|t
    · exact Nat.le_max_left ..
    exact Nat.le_trans (ih t) (Nat.le_max_right ..)

theorem finite (b : n≤1) :
    Transfer (budget T) k m n (listed T) P ↔ Tests k m n (listed T) P := by
  by_cases a : 1≤m
  · exact positive a b (fun _ p _ => covers p)
  rw [show m=0 by omega,zero]
  refine ⟨And.left,fun t => ⟨t,?_⟩⟩
  intro j y
  obtain ⟨w,p,z⟩ := needed t j y
  exact ⟨w,p,z,Nat.le_trans (covers p) (by omega)⟩

#print axioms subset
#print axioms reduce
#print axioms positive
#print axioms covers
#print axioms finite
end HistoryHorizon
end Envelope
