import DoubleMax
namespace Envelope
namespace DoubleQuery
open QueryDAG Transcript Pool
variable {m a b i j k x y n : Nat} {w : Word} {q : Q} {E : Extension}

def zFee (m a k : Nat) := Scalar.fee m a 0 k + 1
def yFee (m a k : Nat) := Scalar.fee m a 1 k + 1

theorem zPrice (p : Pair m i j) (h : x=0 ∨ x=twin m) :
    graph m a i j x (sink m k) n ↔ candidate m k ∧ n=zFee m a k := by
  have o : vis m x := by unfold vis N;unfold twin at h;omega
  have z : source m x=0 := by unfold source;unfold twin at h;grind
  rw [old p o,atSink o,z]
  simp [Scalar.data,Scalar.avail,Scalar.domain,candidate,zFee];grind

def eligibleAt (m x k : Nat) :=
  k=Scalar.A m ∨ k=Scalar.B m ∨ (Scalar.privateID m k ∧ k=x)

theorem yPrice (h : Scalar.privateID m x) :
    row m a x (sink m k) n ↔ eligibleAt m x k ∧ n=yFee m a k := by
  obtain ⟨o,e⟩ := Pool.eligible h
  rw [atSink o,e]
  have z : Scalar.domain m x := Nat.le_succ_of_le h.2
  simp [Scalar.data,Scalar.avail,z,Scalar.fee,Nat.ne_of_gt h.1,eligibleAt,yFee,eq_comm];grind

theorem topPrice (p : Pair m i j) :
    graph m a i j (top m) (sink m k) n ↔
    (eligibleAt m i k ∨ eligibleAt m j k) ∧ n=yFee m a k+1 ∨
    sink m k=top m ∧ n=0 := by
  have g : Scalar.privateID m i := ⟨p.1,Nat.le_trans p.2.1 p.2.2⟩
  have f : Scalar.privateID m j := ⟨Nat.lt_of_lt_of_le p.1 p.2.1,p.2.2⟩
  rw [node p]
  simp only [yPrice g,yPrice f]
  grind

theorem shared (p : Pair m i j) (b : Sum (graph m a i j) (0::twin m::w) x n) :
    ∃ k, x=sink m k ∧ candidate m k := by
  obtain ⟨u,_,r,⟨v,_,t,_⟩,_⟩ := b
  have o : vis m 0 := by unfold vis N;omega
  have g : vis m (twin m) := by unfold vis twin N;omega
  have f : Sum (row m a) [0,twin m] x (u+v) :=
    ⟨u,v,(old p o).mp r,⟨v,0,(old p g).mp t,rfl,by omega⟩,rfl⟩
  obtain ⟨k,rfl⟩ := QueryDAG.shared (show Mixed [0,twin m] from
    ⟨0,by simp,twin m,by simp,by unfold twin;omega⟩) f
  exact ⟨_,rfl,((zPrice p (.inl rfl)).mp r).1⟩

#print axioms shared
end DoubleQuery
end Envelope
