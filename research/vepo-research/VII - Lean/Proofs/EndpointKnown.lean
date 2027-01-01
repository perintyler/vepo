import EndpointSmall
namespace Envelope
namespace HistoryEndpoint
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

def edge (i : Nat) : Row := fun x y n =>
  Visible x ∧ ((x=y ∧ n=0) ∨ (x=0 ∧ y=1 ∧ n=i))

theorem known (l : 1≤i) (a : i≤C) :
    Known C Visible 2 0 1 1 (HistoryEndpoint.edge i) i (bit i) := by
  have h : Bound Visible (HistoryEndpoint.edge i) 2 := by
    constructor <;> simp only [HistoryEndpoint.edge,Visible] <;> intros <;> omega
  have u : UnitRows Visible (HistoryEndpoint.edge i) := by
    exact ⟨fun _ v => ⟨v,.inl ⟨rfl,rfl⟩⟩,by unfold HistoryEndpoint.edge;intros;omega⟩
  have p : Visible 0 := by simp [Visible]
  have q : Visible 1 := by simp [Visible]
  have b : Best (HistoryEndpoint.edge i) [0,1] 1 i := by
    refine ⟨pairSum (i:=i) (j:=0) ⟨p,.inr ⟨rfl,rfl,rfl⟩⟩ (u.refl _ q),?_⟩
    intro c n t
    obtain ⟨_,_,r,s,e⟩ := HistoryPairCost.split t
    unfold HistoryEndpoint.edge at r s
    unfold Before
    omega
  refine ⟨h,u,?_,p,q,by decide,b,?_⟩
  · rintro x y _ ⟨n,t⟩
    apply Nat.le_trans ((Copies.shortest ⟨n,t⟩).2 n t)
    unfold HistoryEndpoint.edge at t
    omega
  intro L z _
  rw [physical h u p q (by decide) b z]
  simp [bit,Before]

theorem lower {s : Nat → Nat → Dual} (p : HistoryEndpoint.Tests C e d k s) :
    All C (List.range' 1 C) (s 0 1) e d k := by
  intro i t j r
  have g : ∀ n∈List.range' 1 C, 1≤n ∧ n≤C := by
    intro n z;obtain ⟨_,_,rfl⟩ := List.mem_range'.mp z;omega
  exact p _ _ _ _ _ _ _ _ _ _ (HistoryEndpoint.known (g _ t).1 (g _ t).2)
    (HistoryEndpoint.known (g _ r).1 (g _ r).2)

#print axioms known
#print axioms lower
end HistoryEndpoint
end Envelope
