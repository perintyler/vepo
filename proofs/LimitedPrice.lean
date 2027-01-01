import LimitedBill
namespace Envelope
namespace ForkLimited
open RankedFork AuditWalk ForkClass ForkHorizon
variable {ids w hs : Word} {es : Edges} {a b x y z c d i B h k m n : Nat} {tests : List Word}

def predicted (ids : Word) (i h k : Nat) :=
  let N := ids.length
  let b := (ids.filter (· < i)).length
  if k=2 ∨ h=1 then N*(N-1)/2 else
    if h=2 then N*(N-1)-b*(b-1)/2 else N*(N-1)

theorem formula (t : 2≤k) (l : 1≤h) : fee ids i h k=predicted ids i h k := by
  by_cases a : k=2 ∨ h=1
  · have e : group ids i h k=ids := by
      apply List.filter_eq_self.mpr
      intro x _
      simp [short];omega
    simp [fee,e,predicted,a,cost]
  by_cases e : h=2
  · subst h
    have r : k≠2 := by omega
    have f : group ids i 2 k=ids.filter (· < i) := by
      apply List.filter_congr
      intro x _
      simp [short,r]
    have u := twice (ids.filter (· < i)) 2
    simp only [ite_true] at u
    have q := List.length_filter_le (fun w : Word => w.all (short i 2 k)) (panel k ids)
    rw [trim _ t,price,price] at q
    change cost k (group ids i 2 k).length≤_ at q
    rw [f] at q
    simp only [cost,ite_eq_right r] at q
    simp [fee,f,predicted,cost,r]
    omega
  have f : group ids i h k=[] := by
    apply List.filter_eq_nil_iff.mpr
    intro x _
    simp [short];omega
  have r : k≠2 := by omega
  have j : h≠1 := by omega
  simp [fee,f,predicted,cost,r,e,j]

theorem priceLaw (d : ids.Nodup) (m : Many (visible ids)) (u : Below (visible ids) B)
    (v : i∉ids) (r : i<B) (t : 2≤k) (l : 1≤h) :
    (∃ tests, Certifies ids B i h k tests ∧ tests.length≤n) ↔ predicted ids i h k≤n := by
  rw [budget d m u v r t l,formula t l]

#print axioms formula
#print axioms priceLaw
end ForkLimited
end Envelope
