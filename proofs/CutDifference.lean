import CutCompile
namespace CutModel

def pulse (i : Nat) : Bits := fun k => decide (k=i)
def diff (p : Pair) (f : Energy) :=
  let x := pulse p.1
  let y := pulse p.2
  f (hi x y)+f (lo x y)-f x-f y

theorem diffOne (p q : Pair) (a : p.1<p.2) (b : q.1≤q.2) (t : Table) :
    diff p (fun x => t (x q.1) (x q.2)) = if p=q then delta t else 0 := by
  rcases p with ⟨i,j⟩
  rcases q with ⟨k,l⟩
  simp only [diff,hi,lo,pulse,delta,Prod.mk.injEq] at *
  have ij : i≠j := by omega
  by_cases h : k=i <;> by_cases g : l=j <;>
    by_cases r : k=j <;> by_cases s : l=i <;>
    first | omega | (simp [h,g,r,s,ij,eq_comm] <;> omega)

theorem isolate (p : Pair) (a : p.1<p.2) (ks : List Pair) (F : Pair → Table)
    (n : ks.Nodup) (s : ∀ q∈ks, q.1≤q.2) :
    diff p (evalPairs ks F) = if p∈ks then delta (F p) else 0 := by
  induction ks with
  | nil => simp [diff,evalPairs]
  | cons q qs ih =>
    obtain ⟨m,b⟩ := List.nodup_cons.mp n
    specialize ih b (fun r t => s r (by simp [t]))
    have e := diffOne p q a (s q (by simp)) (F q)
    simp only [diff,evalPairs,List.mem_cons] at ih e ⊢
    by_cases r : p=q
    · subst q
      simp only [m,ite_true,ite_false,true_or] at ih e ⊢
      omega
    simp only [r,ite_false,false_or] at e ⊢
    omega

#print axioms isolate
end CutModel
