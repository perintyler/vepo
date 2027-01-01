import PrivateLoss
namespace Envelope
namespace Length
open Copies
variable {I : Nat → Prop} {H G : Row} {E : Extension} {B d k m i j n : Nat} {w : Word}
variable {x c : Nat} {b : Bool}

theorem retainedTo {keep : Nat → Prop} :
    ExactTo I H (retain keep H) m ↔
    ∀ w, Over I w → w.length ≤ m → ∀ c, Picks H w c → keep c := by
  have t := minimal (H:=H) (K:=keep) (fun w => Over I w ∧ w.length ≤ m)
  constructor
  · intro h v o a
    exact t.mp (fun w s l => h w s.1 l s.2) v ⟨o,a⟩
  exact fun h w o l a => t.mpr (fun v s => h v s.1 s.2) w ⟨o,a⟩ l

theorem carry (h : Pure I H G) {keep : Nat → Prop} :
    ExactTo I H (retain keep H) m → ExactTo I G (retain keep G) m := by
  rw [retainedTo,retainedTo]
  rintro t w o r c ⟨l,n,b⟩
  exact t w o r c ⟨l,n,(h w o l c n).mpr b⟩

theorem pureTight (a : 2 ≤ d) :
    ExactTo (· < d) (network k d true) (network k d false) m ↔ m < mass k d := by
  rw [cutOff,← tight a]
  exact ⟨carry (pure k d),carry (fun v o l i n => (pure k d v o l i n).symm)⟩

theorem graphReach (k d : Nat) :
    Leaves.ReachEq (· < d) (network k d true) (network k d false) := by
  rw [cutOff]
  intro x y _ iy
  exact ⟨fun ⟨n,t⟩ => ⟨n,by omega,t⟩,fun ⟨n,t⟩ => ⟨n,t.2⟩⟩

theorem graphLaw (a : 2 ≤ d) :
    SameTo (· < d) (network k d true) (network k d false) m ↔ m < mass k d := by
  constructor
  · intro h
    by_cases l : 2 ≤ m
    · exact (pureTight a).mp ((boundedLaw (netCap k d _) (netCap k d _) l).mp h).2
    have := growMass k d
    omega
  exact fun b => sufficesTo (graphReach k d) ((pureTight a).mpr b)

theorem concrete (k : Nat) (a : 2 ≤ d) :
    Picks (network k d true) (seed k d) (2*d) ∧
      ¬ Picks (network k d false) (seed k d) (2*d) := by
  obtain ⟨o,_,⟨l,n,p⟩,_⟩ := witness k a
  refine ⟨⟨l,n,(pure k d _ o l _ _).mpr p⟩,?_⟩
  rw [cutOff]
  rintro ⟨_,_,q⟩
  exact ((kept (by intro e;rw [e] at l;contradiction)).mp q.1).1 rfl

theorem exponential (a : 2 ≤ d) :
    SameTo (· < d) (network 1 d true) (network 1 d false) m ↔ m < 2^d-1 := by
  rw [graphLaw a,← powerMass]
  omega

#print axioms graphLaw
#print axioms concrete
#print axioms exponential
end Length
end Envelope
