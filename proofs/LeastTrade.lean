import LeastLength
namespace Envelope
namespace HistoryLeast
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver

def src : List Word := [[0,0,1]]
def dst : List Word := [[0,1,2],[0,0,0,1]]

theorem trade : Attains (listed src) (listed dst) 2 4 ∧
    Attains (listed src) (listed dst) 3 3 ∧ ¬Attains (listed src) (listed dst) 2 3 := by
  simp only [← region]
  decide +kernel

theorem noJoint :
    ¬∃ v, Miss (listed src) (listed dst) v ∧
      ∀ u, Miss (listed src) (listed dst) u → width v≤width u ∧ v.length≤u.length := by
  rintro ⟨v,m,h⟩
  obtain ⟨x,t,l,_⟩ := trade.1
  obtain ⟨y,r,_,b⟩ := trade.2.1
  exact trade.2.2 ⟨v,m,Nat.le_trans (h x t).1 l,Nat.le_trans (h y r).2 b⟩

theorem notPruned :
    (∀ w∈tests 3 [[0,1,2]], width w=3) ∧
    ¬Within 2 (listed [[0,1]]) (listed [[0,1,2]]) := by
  constructor
  · have e : (tests 3 [[0,1,2]]).all (fun w => width w==3)=true := by decide +kernel
    exact fun w p => eq_of_beq (List.all_eq_true.mp e w p)
  rw [← acceptLaw]
  decide +kernel

#print axioms trade
#print axioms noJoint
#print axioms notPruned
end HistoryLeast
end Envelope
