import PriceQuery
namespace Envelope
namespace Pricing
open Copies Cells SignedFace
variable {I : Nat → Prop} {H : Row} {w s u v : Word} {i j n : Nat}

def delta (v : Word) (a b : Nat) : Int := (b : Int) - ↑((v.length+1)*a)

theorem bracket {a b : Nat} (p : Best H w i a) (l : 2 ≤ w.length)
    (x : u ⊆ w) (y : v ⊆ w) (q : Best H (adjust w u v) j b) :
    val H u v j ≤ delta v a b ∧ delta v a b ≤ val H u v i ∧
      (val H u v i ≤ val H u v j → i=j) := by
  have m := p.2 j _ (realize (show Common H w j from
    fun k t => common q.1 k (retain w u v t)))
  have n := q.2 i _ (realize (show Common H (adjust w u v) i from
    fun k t => common p.1 k (stay x t)))
  have e := (unique p (Residual.rawCost (show Picks H w i from ⟨l,a,p⟩))).2
  have f := (unique q (Residual.rawCost (show Picks H (adjust w u v) j from
    ⟨ready l,b,q⟩))).2
  subst a b
  have g := amount y H u i
  have h := amount y H u j
  have k : (v.length+1)*cost H w i ≤ (v.length+1)*cost H w j :=
    Nat.mul_le_mul_left _ (by unfold Before at m;omega)
  have z (r : cost H w i < cost H w j) :
      (v.length+1)*cost H w i < (v.length+1)*cost H w j :=
    Nat.mul_lt_mul_of_pos_left r (Nat.succ_pos _)
  unfold val delta
  unfold Before at m n
  by_cases t : cost H w i < cost H w j
  · have := z t
    omega
  omega

#print axioms bracket
end Pricing
end Envelope
