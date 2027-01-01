import UnknownCut
namespace Envelope
namespace HistoryUnknown
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

def Sweep (d B : Nat) (I : Nat → Prop) (H G : Row) :=
  ∀ x y, I x → I y → SameChain d B H G x y

def Covered (d : Nat) (I : Nat → Prop) (H : Row) :=
  ∀ x y, I x → I y → x≠y → ∀ c n, Best H [x,y] c n → Shows d x c n ∨ Shows d y c n

theorem readAll (h : Bound I H B) (g : Bound I G B) (u : UnitRows I H) (v : UnitRows I G)
    (l : Covered d I H) (a : Sweep d B I H G) (p : I x) (q : I y)
    (b : Best H [x,y] c n) : Best G [x,y] c n := by
  by_cases z : x=y
  · subst y
    obtain ⟨rfl,rfl⟩ := unique b (HistoryPairProbe.self u p)
    exact HistoryPairProbe.self v p
  rcases l x y p q z c n b with r|r
  · exact readOne h g u v p q (a x y p q) r b
  exact HistoryPairProbe.reverse (readOne h g u v q p (a y x q p) r (HistoryPairProbe.reverse b))

theorem key (h : Bound I H B) (g : Bound I G B) (u : UnitRows I H) (v : UnitRows I G)
    (l : Covered d I H) (r : Covered d I G) :
    Seen I H G [0,1] ↔ Leaves.ReachEq I H G ∧ Sweep d B I H G := by
  have m : Mixed [0,1] := mixedLaw.mp (by decide)
  rw [HistoryShape.law h g m]
  constructor
  · intro z
    refine ⟨z.1,?_⟩
    intro x y p q
    apply (chainLaw h g u v p q).mpr
    intro c n _
    let F := fun i : Nat => if i=0 then x else y
    have t : [0,1].map F=[x,y] := by simp [F]
    rw [← t]
    exact z.2 _ (.inl rfl) m _ (by rw [t];simp [Over,p,q]) c n
  rintro ⟨t,a⟩
  refine ⟨t,?_⟩
  intro w j z F y c n
  rw [HistoryPairProbe.face j z] at y ⊢
  have p : I (F 0) := y _ (List.mem_map_of_mem (by simp))
  have q : I (F 1) := y _ (List.mem_map_of_mem (by simp))
  have a' : Sweep d B I G H := fun x y i j k l b c => (a x y i j k l b c).symm
  exact ⟨readAll h g u v l a p q,readAll g h v u r a' p q⟩

theorem cover (l : Ceiling C I H) (t : C=0 ∨ 2*C+2≤d) (u : UnitRows I H) :
    Covered d I H := by
  intro x y p q z c n b
  have a := HistoryPairProbe.cap l p q b
  have m : 0<n := by
    obtain ⟨i,j,r,s,rfl⟩ := HistoryPairCost.split b.1
    have f : i=0 → x=c := fun k => u.zero _ _ (k ▸ r)
    have g : j=0 → y=c := fun k => u.zero _ _ (k ▸ s)
    omega
  unfold Shows HistoryPairRead.length HistoryPairRead.offset
  split <;> split <;> omega

#print axioms readAll
#print axioms key
#print axioms cover
end HistoryUnknown
end Envelope
