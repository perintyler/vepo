import GuaranteedLight
namespace Envelope
namespace Guaranteed
open FixedLoss PairOracle
variable {Q R : Type} {m a b i j n k : Nat} {ps : List Pair} {xs : Word}

theorem bulk (xs : Word) (ps : List Pair) (p : ∀ i ∈ xs, 0<hits i ps) :
    2*xs.length ≤ (xs.map (fun i => hits i ps)).sum +
      (xs.filter (fun i => hits i ps == 1)).length := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    have y := ih (fun i z => p i (List.mem_cons_of_mem _ z))
    have t := p x List.mem_cons_self
    simp only [List.length_cons,List.map_cons,List.sum_cons,List.filter_cons,beq_iff_eq]
    split <;> (try rw [List.length_cons]) <;> omega

def cost (m : Nat) := if m≤1 then 0 else (2*m+2)/3

theorem lowerBound (h : Separated m (oracle m) ps) : cost m ≤ ps.length := by
  have d : (PrivateQuery.labels m).Nodup := List.nodup_range'
  have l : (PrivateQuery.labels m).length=m := List.length_range'
  unfold cost
  split
  · omega
  rename_i g
  have x := h 1 ⟨by decide,by omega⟩ 2 ⟨by decide,by omega⟩ (by decide)
  have y := Nat.le_trans x (size _ _ _)
  by_cases z : ∃ i ∈ PrivateQuery.labels m, hits i ps=0
  · obtain ⟨i,r,t⟩ := z
    have f : Cover ((PrivateQuery.labels m).erase i) 2 ps := by
      intro j w
      obtain ⟨b,u⟩ := d.mem_erase_iff.mp w
      have := h i (PrivateQuery.listed.mp r) j (PrivateQuery.listed.mp u) (Ne.symm b)
      have := meeting ps m i j
      omega
    have q := capacity f (d.erase i)
    rw [List.length_erase_of_mem r,l,need] at q
    split at q <;> omega
  have f := bulk (PrivateQuery.labels m) ps (fun i r => Nat.pos_of_ne_zero (fun t => z ⟨i,r,t⟩))
  have r := DirectSum.monotone (PrivateQuery.labels m) (fun i => hits i ps)
    (fun i => (Promise.points ps).count i) (fun i _ => (unroll ps i).1)
  have b := Nat.le_trans r (DirectSum.disjoint _ _ d)
  rw [Promise.count] at b
  have u := small h
  unfold light at u
  omega

#print axioms lowerBound
end Guaranteed
end Envelope
