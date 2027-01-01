import RecordFactors
namespace CutModel
namespace Parity
open Records

theorem insert (ts : List Factor) (p : Pair) (c : Int) (ks : List Pair) (n : ks.Nodup)
    (x : Bits) : evalPairs ks (monomial ((p,c)::ts)) x =
      (if p∈ks then c*prod p.1 p.2 x else 0) + evalPairs ks (monomial ts) x := by
  induction ks with
  | nil => simp [evalPairs]
  | cons q qs ih =>
    obtain ⟨a,b⟩ := List.nodup_cons.mp n
    rw [evalPairs,evalPairs,ih b]
    have law : monomial ((p,c)::ts) q (x q.1) (x q.2)=
        (if p=q then c*prod p.1 p.2 x else 0)+monomial ts q (x q.1) (x q.2) := by
      by_cases e : p=q
      · subst p
        simp [monomial,weight,prod]
        split <;> simp
      simp [monomial,weight,e]
    rw [law]
    by_cases e : p=q
    · subst p
      simp [a,Int.add_assoc]
    simp only [List.mem_cons,e,false_or,ite_false]
    omega

theorem sum (ts : List Factor) (ks : List Pair) (n : ks.Nodup)
    (m : ∀ t∈ts, t.1∈ks) (x : Bits) : evalPairs ks (monomial ts) x=terms ts x := by
  induction ts with
  | nil =>
    clear n m
    induction ks with
    | nil => rfl
    | cons p ps ih =>
      rw [evalPairs,ih]
      simp [monomial,weight]
  | cons t ts ih =>
    obtain ⟨p,c⟩ := t
    have a : p∈ks := m (p,c) (by simp)
    rw [insert _ _ _ _ n,ite_eq_left a,ih (fun _ r => m _ (by simp [r]))]
    rfl

theorem factorLaw (fs : List File) (x : Bits) :
    price fs x=price fs Flow.probe+
      evalPairs (basis (factors fs)) (monomial (factors fs)) x := by
  rw [expansion fs x,sum _ (basis (factors fs)) (distinct _)]
  intro t h
  simp [basis,List.mem_map_of_mem h]

theorem zero (ts : List Factor) (ks : List Pair) (i : Nat) (n : ks.Nodup) :
    evalPairs ks (monomial ts) (pulse i)=if (i,i)∈ks then weight ts (i,i) else 0 := by
  induction ks with
  | nil => simp [evalPairs]
  | cons p ps ih =>
    obtain ⟨a,b⟩ := List.nodup_cons.mp n
    rw [evalPairs,ih b]
    by_cases h : p=(i,i)
    · subst p
      simp [monomial,pulse,a]
    have t : ¬(p.1=i ∧ p.2=i) := fun z => h (Prod.ext z.1 z.2)
    simp [monomial,pulse,t,Ne.symm h]

#print axioms factorLaw
end Parity
end CutModel
