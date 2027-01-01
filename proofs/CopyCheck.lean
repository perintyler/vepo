import CopyDocuments
namespace CutModel
namespace Allocation

def check (vs : List Nat) : List Lot → Volume → Volume → Bool
  | [],s,t => vs.all fun i => decide (0≤s i ∧ 0≤t i)
  | e::es,s,t =>
    let values := List.range ((supply e).toNat+1)
    values.any fun a => values.any fun b =>
      check vs es (pay s e a b) (pay t e (supply e-b) (supply e-a))

theorem checkLaw (vs : List Nat) (es : List Lot) (s t : Volume)
    (h : ∀ e∈es, good e ∧ e.i∈vs ∧ e.j∈vs)
    (m : ∀ i, i∉vs → 0≤s i ∧ 0≤t i) :
    check vs es s t=true ↔ route es s t := by
  induction es generalizing s t with
  | nil =>
    simp only [check,List.all_eq_true,decide_eq_true_eq,route]
    exact ⟨fun a i => if d : i∈vs then a _ d else m _ d,fun a i _ => a i⟩
  | cons e es ih =>
    have z := h e (by simp)
    have u := (space e z.1).1
    have g (a b : Int) := ih (pay s e a b) (pay t e (supply e-b) (supply e-a))
      (fun _ d => h _ (by simp [d])) (by
        intro i d
        have p : i≠e.i := by rintro rfl;exact d z.2.1
        have q : i≠e.j := by rintro rfl;exact d z.2.2
        simpa [pay,amount,p,q] using m i d)
    simp only [check,List.any_eq_true,List.mem_range,route]
    constructor
    · rintro ⟨a,c,b,d,v⟩
      exact ⟨a,b,by omega,by omega,by omega,by omega,(g ..).mp v⟩
    rintro ⟨a,b,c,d,f,i,j⟩
    refine ⟨a.toNat,by omega,b.toNat,by omega,?_⟩
    rw [Int.toNat_of_nonneg c,Int.toNat_of_nonneg f]
    exact (g ..).mpr j

#print axioms checkLaw
end Allocation
end CutModel
