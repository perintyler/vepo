import SpreadUpper
namespace Occupancy
namespace Spread
open Batch Price Envelope Envelope.Histogram
variable {n k m t r : Nat} {f g : Row}

def twos (r : Nat) := if r=1 then 0 else (2*r)%3
def padRow (r : Nat) : Row := triple (r-2*twos r) (twos r) 0

theorem fits (r : Nat) : 2*twos r ≤ r := by
  unfold twos
  split <;> omega

theorem residual (n r : Nat) :
    Valid (n+2) r (padRow r) ∧ credit (n+2) (padRow r)=(twos r:Int) := by
  have e : ∀ i, 0≤padRow r i := by
    intro i
    unfold padRow triple
    split <;> repeat' first | split | omega
  induction n with
  | zero =>
    refine ⟨⟨fun i _ => e i,?_⟩,?_⟩
    · have := fits r
      simp [mass,sum,padRow,triple];omega
    simp [credit,sum,padRow,triple,half]
  | succ n ih =>
    have z : padRow r (n+2+1)=0 := by simp [padRow,triple]
    obtain ⟨⟨_,a⟩,b⟩ := ih
    refine ⟨⟨fun i _ => e i,?_⟩,?_⟩
    · unfold mass at *
      rw [sum,z,Int.mul_zero,Int.add_zero,a]
    unfold credit at *
    rw [sum,z,Int.zero_mul,Int.add_zero,b]

theorem scaled (n m t r : Nat) :
    Match (n+4) m (mix t (pos (n+4)) (padRow r)) (mix t (neg (n+4)) (padRow r)) (n+3) := by
  have v (i : Nat) (f p : Row) :
      forecast (n+4) m (mix t f p) i = t*forecast (n+4) m f i + forecast (n+4) m p i := by
    simp only [forecast,mix,Int.add_mul,Int.mul_assoc,plus,times]
  intro i l
  rw [v,v]
  have u := indistinguishable (n+3) m (fun _ => 0) i l
  simp only [Int.add_zero] at u
  rw [u]

theorem realizeMix (e : t*block n+r=m) (u : mass (n+4) f=↑(block n))
    (v : ∀ i, 0≤f i) :
    ∃ xs : List Nat, xs.length=m ∧ Bounded xs (n+4) ∧
      (∀ i, occupancy xs i=forecast (n+4) m (mix t f (padRow r)) i) ∧
      (pairs xs (unique xs):Int)=(t:Int)*credit (n+4) f + twos r := by
  obtain ⟨⟨h,g⟩,w⟩ := residual (n+2) r
  have a : Valid (n+4) m (mix t f (padRow r)) := by
    constructor
    · intro i l
      exact Int.add_nonneg (Int.mul_nonneg (by omega) (v i)) (h i l)
    rw [weigh,u,g,← Int.natCast_mul,← Int.natCast_add,e]
  obtain ⟨xs,b,s⟩ := realize a.1
  have z := sameForecast s m 1
  rw [one,one,(valid b).2,a.2] at z
  have c : xs.length=m := by omega
  refine ⟨xs,c,b,fun i => ?_,?_⟩
  · rw [← matchesDraws b,c,sameForecast s]
  rw [← balance b,equalCredit s,value,w]

#print axioms realizeMix
end Spread
end Occupancy
