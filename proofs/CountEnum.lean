import CountBlocks
namespace Envelope
namespace HistoryCounts
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistoryKCost

def tuples : Nat → Nat → List Word
  | 0,_ => [[]]
  | k+1,d => (List.range d).flatMap fun i =>
      (tuples k (d-(i+1))).map ((i+1)::·)

theorem tuple : w∈tuples k d ↔ w.length=k ∧ Pos w ∧ w.sum≤d := by
  induction k generalizing w d with
  | zero =>
    cases w <;> simp [tuples,Pos]
  | succ k ih =>
    cases w with
    | nil => simp [tuples]
    | cons x xs =>
      simp only [tuples,List.mem_flatMap,List.mem_range,List.mem_map,List.cons.injEq,
        List.length_cons,List.sum_cons,Nat.succ.injEq]
      constructor
      · rintro ⟨i,t,v,r,rfl,rfl⟩
        obtain ⟨l,a,b⟩ := ih.mp r
        exact ⟨l,by simp [Pos] at a ⊢;exact a,by omega⟩
      rintro ⟨l,a,b⟩
      have := a x (by simp)
      exact ⟨x-1,by omega,xs,ih.mpr ⟨l,fun i h => a i (by simp [h]),by omega⟩,by omega,rfl⟩

def balanced (w : Word) : Bool :=
  w.eraseDups.all fun i => w.length == width w * w.count i

theorem balance : balanced w=true ↔ Uniform w := by
  simp only [balanced,List.all_eq_true,beq_iff_eq,List.mem_eraseDups]
  constructor
  · intro h i
    by_cases q : i∈w
    · rw [unitCount (Arms.distinct _) (List.mem_eraseDups.mpr q),Nat.mul_one]
      exact h i q
    simp [List.count_eq_zero_of_not_mem q,
      List.count_eq_zero_of_not_mem (show i∉w.eraseDups by simpa)]
  intro r i q
  have h := r i
  rw [unitCount (Arms.distinct _) (List.mem_eraseDups.mpr q),Nat.mul_one] at h
  exact h

#print axioms tuple
#print axioms balance
end HistoryCounts
end Envelope
